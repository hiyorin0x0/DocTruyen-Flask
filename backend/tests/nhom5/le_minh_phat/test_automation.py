"""AUTOMATION TESTS — Lê Minh Phát — Epic 4 (55 Unit / 25 Automation)"""
from datetime import (
    datetime,
    timedelta,
    timezone,
)
import pytest
from app import db
from app.models import (
    Chapter,
    ChapterPublication,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    auth_hdr as _hdr,
    login_token as _tok,
    mk_user as _mk_user,
    seed_manga as _seed,
)


@pytest.mark.automation
class TestAutoEpic4MinhPhat(BaseSuiteTestCase):
    """[AUTOMATION - 13 tests] Lê Minh Phát — Luồng Thư viện, Theo dõi, Lịch sử, Bình luận & Đánh giá."""

    def test_a38_library_follow_unfollow_cycle(self):
        """Theo dõi rồi bỏ theo dõi cập nhật chính xác danh sách /api/library."""
        self._seed_manga("m-f1")
        self._create_user("f1@raiku.vn")
        tok = self._login("f1@raiku.vn")
        self.client.put("/api/library/follow/m-f1", headers=self._auth_header(tok), json={"followed": True})
        lib1 = self.client.get("/api/library", headers=self._auth_header(tok))
        self.assertEqual(len(lib1.json["follows"]), 1)
        self.client.put("/api/library/follow/m-f1", headers=self._auth_header(tok), json={"followed": False})
        lib2 = self.client.get("/api/library", headers=self._auth_header(tok))
        self.assertEqual(lib2.json["follows"], [])

    def test_a39_library_follows_isolated_across_accounts(self):
        """Danh sách theo dõi được cô lập hoàn toàn giữa các tài khoản khác nhau."""
        self._seed_manga("m-iso")
        self._create_user("iso1@raiku.vn")
        self._create_user("iso2@raiku.vn")
        t1, t2 = self._login("iso1@raiku.vn"), self._login("iso2@raiku.vn")
        self.client.put("/api/library/follow/m-iso", headers=self._auth_header(t1), json={"followed": True})
        self.assertEqual(len(self.client.get("/api/library", headers=self._auth_header(t1)).json["follows"]), 1)
        self.assertEqual(len(self.client.get("/api/library", headers=self._auth_header(t2)).json["follows"]), 0)

    def test_a40_legacy_follow_full_lifecycle(self):
        """Luồng đầy đủ legacy /api/follow: POST → GET → CHECK → DELETE → CHECK."""
        self._create_user("lf@raiku.vn")
        tok = self._login("lf@raiku.vn")
        self.assertEqual(
            self.client.post("/api/follow", headers=self._auth_header(tok), json={"manga_id": "m-lf", "manga_name": "LF"}).status_code,
            201,
        )
        self.assertTrue(self.client.get("/api/follow/check/m-lf", headers=self._auth_header(tok)).json["is_following"])
        self.assertEqual(self.client.delete("/api/follow/m-lf", headers=self._auth_header(tok)).status_code, 200)
        self.assertFalse(self.client.get("/api/follow/check/m-lf", headers=self._auth_header(tok)).json["is_following"])

    def test_a41_legacy_history_upsert_and_ep_read_flow(self):
        """Luồng đầy đủ legacy /api/history: POST upsert → GET list → GET ep-read → GET last-read."""
        self._create_user("lh@raiku.vn")
        tok = self._login("lh@raiku.vn")
        payload = {
            "manga_id": "m-lh",
            "source_id": "local",
            "manga_name": "LH Manga",
            "last_ch_id": "ch-1",
            "last_ch_name": "Chương 1",
        }
        self.assertEqual(self.client.post("/api/history", headers=self._auth_header(tok), json=payload).status_code, 200)
        payload["last_ch_id"] = "ch-2"
        self.assertEqual(self.client.post("/api/history", headers=self._auth_header(tok), json=payload).status_code, 200)
        lst = self.client.get("/api/history", headers=self._auth_header(tok))
        self.assertEqual(lst.json["total"], 1)
        eps = self.client.get("/api/history/ep-read/m-lh/local", headers=self._auth_header(tok))
        self.assertEqual(len(eps.json["data"]), 2)
        last = self.client.get("/api/history/last-read/m-lh/local", headers=self._auth_header(tok))
        self.assertEqual(last.json["data"]["id"], "ch-2")

    def test_a42_library_history_save_resume_and_delete(self):
        """Lưu tiến độ đọc trang 2 → đọc lại đúng vị trí → xóa khỏi lịch sử."""
        self._seed_manga("m-hist", chapters_count=2, pages_per_chapter=4)
        self._create_user("h1@raiku.vn")
        tok = self._login("h1@raiku.vn")
        save = self.client.put(
            "/api/library/history/m-hist",
            headers=self._auth_header(tok),
            json={"chapterId": "m-hist-ch-1", "page": 2},
        )
        self.assertEqual(save.status_code, 200)
        lib = self.client.get("/api/library", headers=self._auth_header(tok))
        self.assertEqual(lib.json["history"][0]["page"], 2)
        self.assertEqual(
            self.client.delete("/api/library/history/m-hist", headers=self._auth_header(tok)).status_code,
            204,
        )
        self.assertEqual(self.client.get("/api/library", headers=self._auth_header(tok)).json["history"], [])

    def test_a43_comment_create_and_nested_reply(self):
        """Tạo bình luận gốc và trả lời (reply) liên kết đúng parent_id."""
        self._seed_manga("m-c1")
        self._create_user("ca@raiku.vn", full_name="User A")
        self._create_user("cb@raiku.vn", full_name="User B")
        ta, tb = self._login("ca@raiku.vn"), self._login("cb@raiku.vn")
        root = self.client.post("/api/manga/m-c1/comments", headers=self._auth_header(ta), json={"body": "Truyện đỉnh!"})
        self.assertEqual(root.status_code, 201)
        rid = root.json["id"]
        rep = self.client.post(
            "/api/manga/m-c1/comments",
            headers=self._auth_header(tb),
            json={"body": "Đồng ý!", "parent_id": rid},
        )
        self.assertEqual(rep.status_code, 201)
        tree = self.client.get("/api/manga/m-c1/comments")
        self.assertEqual(tree.json["total"], 2)
        replies = [c for c in tree.json["data"] if c["parent_id"] == rid]
        self.assertEqual(len(replies), 1)

    def test_a44_comment_edit_by_owner_and_forbidden_for_other(self):
        """Chỉ chủ bình luận được phép sửa (PUT); người khác sửa bị chặn 403."""
        self._seed_manga("m-c2")
        self._create_user("ed1@raiku.vn")
        self._create_user("ed2@raiku.vn")
        t1, t2 = self._login("ed1@raiku.vn"), self._login("ed2@raiku.vn")
        cid = self.client.post("/api/manga/m-c2/comments", headers=self._auth_header(t1), json={"body": "Gốc"}).json["id"]
        self.assertEqual(
            self.client.put(f"/api/comments/{cid}", headers=self._auth_header(t2), json={"body": "Hack"}).status_code,
            403,
        )
        ok = self.client.put(f"/api/comments/{cid}", headers=self._auth_header(t1), json={"body": "Đã sửa"})
        self.assertEqual(ok.status_code, 204)
        items = {c["id"]: c for c in self.client.get("/api/manga/m-c2/comments").json["data"]}
        self.assertEqual(items[cid]["body"], "Đã sửa")

    def test_a45_comment_delete_forbidden_for_other_allowed_for_owner(self):
        """User B xóa bình luận của User A nhận 403; User A tự xóa nhận 204."""
        self._seed_manga("m-c3")
        self._create_user("dl1@raiku.vn")
        self._create_user("dl2@raiku.vn")
        t1, t2 = self._login("dl1@raiku.vn"), self._login("dl2@raiku.vn")
        cid = self.client.post("/api/manga/m-c3/comments", headers=self._auth_header(t1), json={"body": "Xóa tôi"}).json["id"]
        self.assertEqual(self.client.delete(f"/api/comments/{cid}", headers=self._auth_header(t2)).status_code, 403)
        self.assertEqual(self.client.delete(f"/api/comments/{cid}", headers=self._auth_header(t1)).status_code, 204)

    def test_a46_comment_like_toggle_increments_and_decrements(self):
        """Bấm Thích tăng like lên 1; bấm lần nữa bỏ thích giảm về 0."""
        self._seed_manga("m-c4")
        self._create_user("lk@raiku.vn")
        tok = self._login("lk@raiku.vn")
        cid = self.client.post("/api/manga/m-c4/comments", headers=self._auth_header(tok), json={"body": "Hay"}).json["id"]
        r1 = self.client.put(f"/api/comments/{cid}/like", headers=self._auth_header(tok), json={"liked": True})
        self.assertEqual(r1.status_code, 204)
        c1 = self.client.get("/api/manga/m-c4/comments", headers=self._auth_header(tok)).json["data"][0]
        self.assertEqual(c1["likes"], 1)
        self.assertTrue(c1["liked"])
        r2 = self.client.put(f"/api/comments/{cid}/like", headers=self._auth_header(tok), json={"liked": False})
        self.assertEqual(r2.status_code, 204)
        c2 = self.client.get("/api/manga/m-c4/comments", headers=self._auth_header(tok)).json["data"][0]
        self.assertEqual(c2["likes"], 0)
        self.assertFalse(c2["liked"])

    def test_a47_rating_multi_user_average_and_update(self):
        """2 user đánh giá 5 và 3 → trung bình 4.0; user 2 đổi thành 5 → trung bình 5.0."""
        self._seed_manga("m-rat")
        self._create_user("r1@raiku.vn")
        self._create_user("r2@raiku.vn")
        t1, t2 = self._login("r1@raiku.vn"), self._login("r2@raiku.vn")
        self.client.put("/api/manga/m-rat/rating", headers=self._auth_header(t1), json={"score": 5})
        r_avg = self.client.put("/api/manga/m-rat/rating", headers=self._auth_header(t2), json={"score": 3})
        self.assertEqual(r_avg.json["average"], 4.0)
        self.assertEqual(r_avg.json["count"], 2)
        r_upd = self.client.put("/api/manga/m-rat/rating", headers=self._auth_header(t2), json={"score": 5})
        self.assertEqual(r_upd.json["average"], 5.0)

    def test_a48_notifications_lists_new_chapters_after_follow(self):
        """Thông báo hiển thị chương mới được phát hành sau thời điểm user theo dõi truyện."""
        self._seed_manga("m-noti", chapters_count=1)
        self._create_user("n1@raiku.vn")
        tok = self._login("n1@raiku.vn")
        self.client.put("/api/library/follow/m-noti", headers=self._auth_header(tok), json={"followed": True})
        new_ch = Chapter(
            id="m-noti-ch-new",
            manga_id="m-noti",
            title="Chương Mới",
            chapter_number=2.0,
            created_at=datetime.now(timezone.utc) + timedelta(seconds=5),
        )
        db.session.add(new_ch)
        db.session.add(ChapterPublication(chapter_id="m-noti-ch-new", published=True, archived=False, version=1))
        db.session.commit()
        res = self.client.get("/api/notifications", headers=self._auth_header(tok))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json["data"]), 1)
        self.assertFalse(res.json["data"][0]["read"])

    def test_a49_notifications_mark_read_updates_read_flag(self):
        """PUT /api/notifications/read đánh dấu đã đọc thành công cho các chapter id đã chọn."""
        self._seed_manga("m-noti2", chapters_count=1)
        self._create_user("n2@raiku.vn")
        tok = self._login("n2@raiku.vn")
        self.client.put("/api/library/follow/m-noti2", headers=self._auth_header(tok), json={"followed": True})
        new_ch = Chapter(
            id="m-noti2-ch-new",
            manga_id="m-noti2",
            title="Chương 2",
            chapter_number=2.0,
            created_at=datetime.now(timezone.utc) + timedelta(seconds=5),
        )
        db.session.add(new_ch)
        db.session.add(ChapterPublication(chapter_id="m-noti2-ch-new", published=True, archived=False, version=1))
        db.session.commit()
        mark = self.client.put(
            "/api/notifications/read",
            headers=self._auth_header(tok),
            json={"ids": ["m-noti2-ch-new"]},
        )
        self.assertEqual(mark.status_code, 204)
        after = self.client.get("/api/notifications", headers=self._auth_header(tok))
        self.assertTrue(after.json["data"][0]["read"])

    def test_a50_unauthenticated_library_access_returns_401(self):
        """Truy cập /api/library mà không có JWT bị từ chối với HTTP 401."""
        self.assertEqual(self.client.get("/api/library").status_code, 401)


@pytest.mark.automation
@pytest.mark.parametrize(
    "scores,expected_avg",
    [
        ([5], 5.0),
        ([1], 1.0),
        ([5, 3], 4.0),
        ([5, 4, 3], 4.0),
        ([1, 2, 3, 4, 5], 3.0),
        ([5, 5, 4], 4.7),
        ([4, 4, 4, 4], 4.0),
        ([2, 3], 2.5),
        ([5, 1], 3.0),
        ([3, 3, 4], 3.3),
        ([5, 5, 5, 5, 4], 4.8),
        ([1, 1, 2], 1.3),
    ],
)
def test_minhphat_auto_rating_average_matrix(app_ctx, scores, expected_avg):
    """[AUTOMATION - Minh Phát] Kiểm thử tự động công thức tính điểm trung bình đánh giá nhiều độc giả."""
    _, client = app_ctx
    _seed("m-avg")
    last_res = None
    for idx, sc in enumerate(scores):
        email = f"rater{idx}@raiku.vn"
        _mk_user(email)
        tok = _tok(client, email)
        last_res = client.put("/api/manga/m-avg/rating", headers=_hdr(tok), json={"score": sc})
        assert last_res.status_code == 200
    assert last_res.json["count"] == len(scores)
    assert round(last_res.json["average"], 1) == expected_avg
