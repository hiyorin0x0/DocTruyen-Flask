"""Automated End-to-End (E2E) Workflow Test Suite.
Simulates full cross-epic user journeys from CMS publishing -> Reader discovery ->
Reading -> Library/Comments/Ratings -> Moderation -> Audit verification.
"""
import io
import tempfile
import unittest
from PIL import Image
from app import create_app, db
from app.models import User, StaffRole


class E2EConfig:
    TESTING = True
    SECRET_KEY = "e2e-automation-secret"
    JWT_SECRET_KEY = "e2e-automation-jwt-secret-key-at-least-32-chars"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestDocTruyenE2EAutomation(unittest.TestCase):
    """Automated E2E Journey covering all 5 Epics in one continuous flow."""

    def setUp(self):
        self.app = create_app(E2EConfig)
        self.tmpdir = tempfile.TemporaryDirectory()
        self.app.instance_path = self.tmpdir.name
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()
        self.tmpdir.cleanup()

    def _png_bytes(self, color="navy"):
        buf = io.BytesIO()
        Image.new("RGB", (64, 96), color).save(buf, "PNG")
        buf.seek(0)
        return buf

    def _register_and_login(self, email, password, full_name, role="reader"):
        self.assertEqual(
            self.client.post("/api/auth/register", json={"email": email, "password": password, "full_name": full_name}).status_code,
            201,
        )
        if role != "reader":
            u = User.query.filter_by(email=email).one()
            db.session.add(StaffRole(user_id=u.id, role=role))
            db.session.commit()
        res = self.client.post("/api/auth/login", json={"email": email, "password": password})
        self.assertEqual(res.status_code, 200)
        return {"Authorization": "Bearer " + res.json["access_token"]}

    def test_full_end_to_end_platform_lifecycle(self):
        # 1. Admin registers, logs in, uploads cover + pages, creates & publishes Manga + Chapter
        admin_h = self._register_and_login("admin@doctruyen.test", "AdminPass123", "Thu Hiền", role="admin")
        upload = self.client.post(
            "/api/admin/media",
            headers=admin_h,
            data={"files": [(self._png_bytes("red"), "cover.png"), (self._png_bytes("blue"), "p1.png"), (self._png_bytes("green"), "p2.png")]},
        )
        self.assertEqual(upload.status_code, 201)
        assets = upload.json["data"]

        manga = self.client.post(
            "/api/admin/mangas",
            headers=admin_h,
            json={"title": "Doraemon", "author": "Fujiko F. Fujio", "genres": "Comedy, Sci-Fi", "description": "Mèo máy tương lai"},
        ).json
        chapter = self.client.post(
            f"/api/admin/mangas/{manga['id']}/chapters",
            headers=admin_h,
            json={"title": "Chương 1: Người bạn đến từ tương lai", "chapter_number": 1},
        ).json
        self.assertEqual(
            self.client.put(
                f"/api/admin/chapters/{chapter['id']}",
                headers=admin_h,
                json={"version": 1, "images": [{"image_url": assets[1]["url"]}, {"image_url": assets[2]["url"]}], "published": True},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                f"/api/admin/mangas/{manga['id']}",
                headers=admin_h,
                json={"version": 1, "cover_image_url": assets[0]["url"], "published": True},
            ).status_code,
            200,
        )

        # 2. Reader registers, logs in, discovers manga, opens detail & reads chapter
        reader_h = self._register_and_login("reader@doctruyen.test", "ReaderPass123", "Văn Lâm", role="reader")
        catalog = self.client.get("/api/manga/").json["data"]
        self.assertEqual(len(catalog), 1)
        self.assertEqual(catalog[0]["title"], "Doraemon")

        detail = self.client.get(f"/api/manga/{manga['id']}").json
        self.assertEqual(len(detail["chapters"]), 1)

        ch_read = self.client.get(f"/api/manga/{manga['id']}/chapters/{chapter['id']}").json
        self.assertEqual(len(ch_read["images"]), 2)

        # 3. Reader records read view, saves progress, follows, comments, and rates 5 stars
        self.assertEqual(self.client.post(f"/api/reads/{manga['id']}/{chapter['id']}", headers=reader_h).status_code, 204)
        self.assertEqual(
            self.client.put(f"/api/library/history/{manga['id']}", headers=reader_h, json={"chapterId": chapter["id"], "page": 1}).status_code,
            200,
        )
        self.assertEqual(self.client.put(f"/api/library/follow/{manga['id']}", headers=reader_h, json={"followed": True}).status_code, 200)
        cmt = self.client.post(f"/api/manga/{manga['id']}/comments", headers=reader_h, json={"body": "Kỷ niệm tuổi thơ!"}).json
        self.assertEqual(self.client.put(f"/api/manga/{manga['id']}/rating", headers=reader_h, json={"score": 5}).status_code, 200)

        # 4. Verify library, trending, and admin moderation/audit
        lib = self.client.get("/api/library", headers=reader_h).json
        self.assertEqual(lib["follows"], [manga["id"]])
        self.assertEqual(lib["history"][0]["page"], 1)

        self.assertEqual(self.client.put(f"/api/admin/comments/{cmt['id']}", headers=admin_h, json={"hidden": True}).status_code, 200)
        self.assertEqual(
            self.client.get(f"/api/manga/{manga['id']}/comments").json["data"][0]["body"],
            "[Bình luận đã được ẩn]",
        )
        self.assertGreater(self.client.get("/api/admin/audit", headers=admin_h).json["total"], 0)

        # 5. Reader logs out and token is invalidated
        self.assertEqual(self.client.post("/api/auth/logout", headers=reader_h).status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me", headers=reader_h).status_code, 401)


if __name__ == "__main__":
    unittest.main()
