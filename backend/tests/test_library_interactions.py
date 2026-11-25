"""Unit & Integration Tests for Epic 4: Thư viện cá nhân & Tương tác (PTPMCN-27 .. PTPMCN-31)."""
import unittest
from app import create_app, db
from app.models import Manga, Chapter, ChapterImage


class LibraryTestConfig:
    TESTING = True
    SECRET_KEY = "library-unit-test-secret"
    JWT_SECRET_KEY = "library-unit-test-jwt-secret-key-at-least-32-chars"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestLibraryAndInteractions(unittest.TestCase):
    """Covers Jira Stories PTPMCN-27 through PTPMCN-31."""

    def setUp(self):
        self.app = create_app(LibraryTestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

        manga = Manga(id="bleach", title="Bleach", genres="Action, Supernatural", status="Completed")
        manga.chapters = [
            Chapter(
                id="bl-ch-1",
                chapter_number=1,
                title="Chương 1",
                images=[ChapterImage(image_url=f"/p{i}.png", page_number=i) for i in range(4)],
            )
        ]
        db.session.add(manga)
        db.session.commit()

        self.user_a = self._create_user("phat@doctruyen.test", "Minh Phát")
        self.user_b = self._create_user("huy@doctruyen.test", "Lê Huy")

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _create_user(self, email, full_name):
        self.client.post("/api/auth/register", json={"email": email, "password": "Password123", "full_name": full_name})
        login = self.client.post("/api/auth/login", json={"email": email, "password": "Password123"})
        return {"Authorization": "Bearer " + login.json["access_token"]}

    # PTPMCN-27 & PTPMCN-28: Theo dõi, bỏ theo dõi và xem danh sách truyện yêu thích
    def test_ptpmcn_27_28_follow_unfollow_and_favorites_list(self):
        # Follow
        res = self.client.put("/api/library/follow/bleach", headers=self.user_a, json={"followed": True})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json["followed"])

        # Check favorites list for user_a vs user_b
        lib_a = self.client.get("/api/library", headers=self.user_a).json
        lib_b = self.client.get("/api/library", headers=self.user_b).json
        self.assertEqual(lib_a["follows"], ["bleach"])
        self.assertEqual(lib_b["follows"], [])

        # Unfollow
        un = self.client.put("/api/library/follow/bleach", headers=self.user_a, json={"followed": False})
        self.assertEqual(un.status_code, 200)
        self.assertEqual(self.client.get("/api/library", headers=self.user_a).json["follows"], [])

    # PTPMCN-29: Lưu lịch sử đọc & tiếp tục đọc đúng trang
    def test_ptpmcn_29_reading_history_and_continue_reading(self):
        save = self.client.put(
            "/api/library/history/bleach",
            headers=self.user_a,
            json={"chapterId": "bl-ch-1", "page": 2},
        )
        self.assertEqual(save.status_code, 200)
        self.assertEqual(save.json["chapterId"], "bl-ch-1")
        self.assertEqual(save.json["page"], 2)

        # Page out of range -> 400
        bad = self.client.put(
            "/api/library/history/bleach",
            headers=self.user_a,
            json={"chapterId": "bl-ch-1", "page": 10},
        )
        self.assertEqual(bad.status_code, 400)

        # Delete history
        self.assertEqual(self.client.delete("/api/library/history/bleach", headers=self.user_a).status_code, 204)
        self.assertEqual(self.client.get("/api/library", headers=self.user_a).json["history"], [])

    # PTPMCN-30: Bình luận, trả lời, sửa, thích và xóa bình luận
    def test_ptpmcn_30_comments_reply_edit_like_delete(self):
        create = self.client.post(
            "/api/manga/bleach/comments",
            headers=self.user_a,
            json={"body": "Truyện rất hay!"},
        )
        self.assertEqual(create.status_code, 201)
        cid = create.json["id"]

        # Edit own comment (returns 204 No Content)
        edit = self.client.put(
            f"/api/comments/{cid}",
            headers=self.user_a,
            json={"body": "Truyện cực kỳ cuốn!"},
        )
        self.assertIn(edit.status_code, (200, 204))
        updated_list = self.client.get("/api/manga/bleach/comments", headers=self.user_a).json["data"]
        self.assertEqual(next(c for c in updated_list if c["id"] == cid)["body"], "Truyện cực kỳ cuốn!")

        # User B cannot edit or delete User A's comment -> 403
        self.assertEqual(
            self.client.put(f"/api/comments/{cid}", headers=self.user_b, json={"body": "Hack"}).status_code,
            403,
        )
        self.assertEqual(self.client.delete(f"/api/comments/{cid}", headers=self.user_b).status_code, 403)

        # User B replies and likes
        reply = self.client.post(
            "/api/manga/bleach/comments",
            headers=self.user_b,
            json={"body": "Đồng ý!", "parent_id": cid},
        )
        self.assertEqual(reply.status_code, 201)
        like = self.client.put(f"/api/comments/{cid}/like", headers=self.user_b, json={"liked": True})
        self.assertIn(like.status_code, (200, 204))

        comments = self.client.get("/api/manga/bleach/comments", headers=self.user_b).json["data"]
        root = next(c for c in comments if c["id"] == cid)
        self.assertEqual(root["likes"], 1)

        # Owner deletes comment
        self.assertEqual(self.client.delete(f"/api/comments/{cid}", headers=self.user_a).status_code, 204)

    # PTPMCN-31: Đánh giá truyện từ 1 đến 5 sao
    def test_ptpmcn_31_star_rating_bounds_and_average(self):
        # Out of bounds -> 400
        self.assertEqual(self.client.put("/api/manga/bleach/rating", headers=self.user_a, json={"score": 0}).status_code, 400)
        self.assertEqual(self.client.put("/api/manga/bleach/rating", headers=self.user_a, json={"score": 6}).status_code, 400)

        # Two users rate 5 and 3 -> average 4.0
        self.assertEqual(self.client.put("/api/manga/bleach/rating", headers=self.user_a, json={"score": 5}).status_code, 200)
        self.assertEqual(self.client.put("/api/manga/bleach/rating", headers=self.user_b, json={"score": 3}).status_code, 200)

        summary = self.client.get("/api/manga/bleach/rating", headers=self.user_a).json
        self.assertEqual(summary["average"], 4.0)
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["mine"], 5)


if __name__ == "__main__":
    unittest.main()
