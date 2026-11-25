"""Unit & Integration Tests for Epic 2 & Epic 3: Khám phá, Chi tiết truyện & Đọc chương
(PTPMCN-14, PTPMCN-15, PTPMCN-22 .. PTPMCN-26, PTPMCN-32 .. PTPMCN-36)."""
import unittest
from app import create_app, db
from app.models import Manga, Chapter, ChapterImage, MangaPublication, ChapterPublication


class MangaTestConfig:
    TESTING = True
    SECRET_KEY = "manga-unit-test-secret"
    JWT_SECRET_KEY = "manga-unit-test-jwt-secret-key-at-least-32-chars"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestDiscoveryAndReader(unittest.TestCase):
    """Covers catalog listing, manga details, chapter ordering, page reading & trending."""

    def setUp(self):
        self.app = create_app(MangaTestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

        # Seed published manga + chapters + pages
        m1 = Manga(
            id="one-piece",
            title="One Piece",
            description="Hành trình tìm kho báu",
            author="Eiichiro Oda",
            cover_image_url="/assets/logo.png",
            genres="Action, Adventure, Fantasy",
            status="Ongoing",
        )
        ch1 = Chapter(
            id="op-ch-1",
            chapter_number=1,
            title="Chương 1: Romance Dawn",
            images=[
                ChapterImage(image_url="/demo-pages/page-1.svg", page_number=1),
                ChapterImage(image_url="/demo-pages/page-2.svg", page_number=2),
            ],
        )
        ch2 = Chapter(
            id="op-ch-2",
            chapter_number=2,
            title="Chương 2: Họ gọi anh là Luffy",
            images=[ChapterImage(image_url="/demo-pages/page-3.svg", page_number=1)],
        )
        m1.chapters = [ch2, ch1]  # intentionally out of order to test sorting

        m2 = Manga(
            id="naruto",
            title="Naruto",
            description="Ninja làng Lá",
            author="Masashi Kishimoto",
            cover_image_url="/assets/logo.png",
            genres="Action, Shounen",
            status="Completed",
        )
        m2.chapters = [Chapter(id="nar-ch-1", chapter_number=1, title="Chương 1", images=[])]

        # Seed draft/hidden manga to verify visibility filtering
        m_draft = Manga(id="secret-draft", title="Truyện Nháp", genres="Drama", status="Ongoing")
        db.session.add_all([m1, m2, m_draft])
        db.session.flush()
        db.session.add(MangaPublication(manga_id="secret-draft", published=False, archived=False))
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    # PTPMCN-14, PTPMCN-32: Danh sách truyện & lọc hiển thị công khai
    def test_catalog_lists_only_published_mangas_with_latest_chapter(self):
        res = self.client.get("/api/manga/")
        self.assertEqual(res.status_code, 200)
        items = res.json["data"]
        ids = {m["id"] for m in items}
        self.assertIn("one-piece", ids)
        self.assertIn("naruto", ids)
        self.assertNotIn("secret-draft", ids)

        op = next(m for m in items if m["id"] == "one-piece")
        self.assertEqual(op["latest_chapter"]["id"], "op-ch-2")
        self.assertEqual(op["latest_chapter"]["chapter_number"], 2)

    # PTPMCN-22, PTPMCN-23: Xem chi tiết truyện & danh sách chương đúng thứ tự
    def test_manga_detail_and_sorted_chapter_list(self):
        res = self.client.get("/api/manga/one-piece")
        self.assertEqual(res.status_code, 200)
        body = res.json
        self.assertEqual(body["title"], "One Piece")
        self.assertEqual(body["author"], "Eiichiro Oda")
        self.assertEqual([c["chapter_number"] for c in body["chapters"]], [1, 2])

        # Hidden or non-existent manga -> 404
        self.assertEqual(self.client.get("/api/manga/secret-draft").status_code, 404)
        self.assertEqual(self.client.get("/api/manga/does-not-exist").status_code, 404)

    # PTPMCN-25, PTPMCN-26: Đọc nội dung chương & thứ tự trang
    def test_chapter_reader_returns_ordered_pages(self):
        res = self.client.get("/api/manga/one-piece/chapters/op-ch-1")
        self.assertEqual(res.status_code, 200)
        body = res.json
        self.assertEqual(body["manga_id"], "one-piece")
        self.assertEqual([img["page_number"] for img in body["images"]], [1, 2])

        # Wrong chapter for manga -> 404
        self.assertEqual(self.client.get("/api/manga/naruto/chapters/op-ch-1").status_code, 404)

    # Hidden chapter is excluded from detail & reader
    def test_unpublished_chapter_excluded_from_reader(self):
        db.session.add(ChapterPublication(chapter_id="op-ch-2", published=False, archived=False))
        db.session.commit()

        detail = self.client.get("/api/manga/one-piece").json
        self.assertEqual([c["id"] for c in detail["chapters"]], ["op-ch-1"])
        self.assertEqual(self.client.get("/api/manga/one-piece/chapters/op-ch-2").status_code, 404)

    # PTPMCN-32: Bảng xếp hạng / Trending theo lượt đọc
    def test_trending_tracks_unique_readers_by_period(self):
        self.assertEqual(
            self.client.post("/api/reads/one-piece/op-ch-1", headers={"X-Reader-Id": "guest-a"}).status_code,
            204,
        )
        self.assertEqual(
            self.client.post("/api/reads/one-piece/op-ch-1", headers={"X-Reader-Id": "guest-b"}).status_code,
            204,
        )
        self.assertEqual(
            self.client.post("/api/reads/naruto/nar-ch-1", headers={"X-Reader-Id": "guest-a"}).status_code,
            204,
        )
        trending = self.client.get("/api/trending?period=day")
        self.assertEqual(trending.status_code, 200)
        data = trending.json["data"]
        self.assertEqual(data[0]["manga_id"], "one-piece")
        self.assertEqual(data[0]["views"], 2)

    # AI Manga Recommendation endpoint
    def test_ai_recommend_returns_matching_published_mangas(self):
        # Empty prompt -> 400
        self.assertEqual(self.client.post("/api/ai/recommend", json={"prompt": ""}).status_code, 400)

        res = self.client.post(
            "/api/ai/recommend",
            json={"prompt": "Mình thích truyện hành động đã hoàn thành"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json
        self.assertIn("recommendations", body)
        self.assertGreaterEqual(len(body["recommendations"]), 1)
        ids = {r["id"] for r in body["recommendations"]}
        self.assertNotIn("secret-draft", ids)
        self.assertIn("naruto", ids)


if __name__ == "__main__":
    unittest.main()
