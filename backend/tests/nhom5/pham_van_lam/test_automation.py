"""AUTOMATION TESTS — Phạm Văn Lâm — Epic 2 (50 Unit / 30 Automation)"""
import pytest
from app import db
from app.models import (
    ChapterPublication,
    MangaPublication,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    seed_manga as _seed,
)


@pytest.mark.automation
class TestAutoEpic2VanLam(BaseSuiteTestCase):
    """[AUTOMATION - 15 tests] Phạm Văn Lâm — Luồng Catalog, Trending, AI Recommend & Health."""

    def test_a11_catalog_returns_only_published_mangas(self):
        """Catalog công khai chỉ trả về truyện đã xuất bản, ẩn draft và archived."""
        self._seed_manga("pub-a", title="Truyện Công Khai", published=True)
        self._seed_manga("draft-a", title="Truyện Nháp", published=False)
        self._seed_manga("arch-a", title="Truyện Lưu Trữ", published=True, archived=True)
        res = self.client.get("/api/manga/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([m["id"] for m in res.json["data"]], ["pub-a"])

    def test_a12_catalog_includes_latest_published_chapter_info(self):
        """Catalog trả kèm thông tin chương mới nhất đã xuất bản của từng truyện."""
        self._seed_manga("m-lat", chapters_count=3)
        res = self.client.get("/api/manga/")
        self.assertEqual(res.json["data"][0]["latest_chapter"]["chapter_number"], 3.0)

    def test_a13_catalog_skips_draft_latest_chapter(self):
        """Nếu chương mới nhất đang là nháp, catalog hiển thị chương xuất bản liền trước."""
        self._seed_manga("m-lat2", chapters_count=2)
        db.session.get(ChapterPublication, "m-lat2-ch-2").published = False
        db.session.commit()
        res = self.client.get("/api/manga/")
        self.assertEqual(res.json["data"][0]["latest_chapter"]["chapter_number"], 1.0)

    def test_a14_trending_day_ranks_by_unique_readers(self):
        """Bảng xếp hạng Trending theo ngày sắp xếp đúng theo số người đọc duy nhất."""
        self._seed_manga("m-hot", chapters_count=1)
        self._seed_manga("m-mid", chapters_count=1)
        self._create_user("t1@raiku.vn")
        self._create_user("t2@raiku.vn")
        tok1, tok2 = self._login("t1@raiku.vn"), self._login("t2@raiku.vn")
        self.client.post("/api/reads/m-hot/m-hot-ch-1", headers=self._auth_header(tok1))
        self.client.post("/api/reads/m-hot/m-hot-ch-1", headers=self._auth_header(tok2))
        self.client.post("/api/reads/m-mid/m-mid-ch-1", headers=self._auth_header(tok1))
        res = self.client.get("/api/trending?period=day")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["data"][0]["manga_id"], "m-hot")
        self.assertEqual(res.json["data"][0]["views"], 2)

    def test_a15_trending_deduplicates_same_user_multiple_views_same_day(self):
        """Một người đọc mở lại cùng 1 chương nhiều lần trong ngày chỉ tính 1 lượt duy nhất."""
        self._seed_manga("m-dedup", chapters_count=1)
        self._create_user("t3@raiku.vn")
        tok = self._login("t3@raiku.vn")
        for _ in range(5):
            self.client.post("/api/reads/m-dedup/m-dedup-ch-1", headers=self._auth_header(tok))
        res = self.client.get("/api/trending?period=day")
        self.assertEqual(res.json["data"][0]["views"], 1)

    def test_a16_trending_supports_week_period(self):
        """API /api/trending?period=week tổng hợp đúng lượt đọc trong 7 ngày gần nhất."""
        self._seed_manga("m-wk", chapters_count=1)
        self.client.post("/api/reads/m-wk/m-wk-ch-1", headers={"X-Reader-Id": "guest-wk-1"})
        res = self.client.get("/api/trending?period=week")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["data"][0]["manga_id"], "m-wk")

    def test_a17_trending_supports_month_period(self):
        """API /api/trending?period=month tổng hợp đúng lượt đọc trong 30 ngày gần nhất."""
        self._seed_manga("m-mo", chapters_count=1)
        self.client.post("/api/reads/m-mo/m-mo-ch-1", headers={"X-Reader-Id": "guest-mo-1"})
        res = self.client.get("/api/trending?period=month")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["data"][0]["manga_id"], "m-mo")

    def test_a18_trending_unknown_period_falls_back_safely_to_week(self):
        """API /api/trending xử lý an toàn khi nhận period lạ (mặc định về 7 ngày, không lỗi 500)."""
        self._seed_manga("m-fb", chapters_count=1)
        self.client.post("/api/reads/m-fb/m-fb-ch-1", headers={"X-Reader-Id": "guest-fb-1"})
        res = self.client.get("/api/trending?period=unknown")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json["data"]), 1)

    def test_a19_trending_excludes_archived_manga(self):
        """Truyện bị lưu trữ không còn xuất hiện trên bảng xếp hạng Trending."""
        self._seed_manga("m-arch-t", published=True, archived=False, chapters_count=1)
        self.client.post("/api/reads/m-arch-t/m-arch-t-ch-1", headers={"X-Reader-Id": "guest-arch"})
        db.session.get(MangaPublication, "m-arch-t").archived = True
        db.session.commit()
        res = self.client.get("/api/trending?period=day")
        self.assertEqual(res.json["data"], [])

    def test_a20_ai_recommend_rejects_empty_prompt(self):
        """POST /api/ai/recommend trả 400 khi người dùng gửi prompt rỗng."""
        res = self.client.post("/api/ai/recommend", json={"prompt": "   "})
        self.assertEqual(res.status_code, 400)

    def test_a21_ai_recommend_rejects_prompt_over_500_chars(self):
        """POST /api/ai/recommend chặn prompt quá dài (> 500 ký tự) với mã 400."""
        res = self.client.post("/api/ai/recommend", json={"prompt": "A" * 501})
        self.assertEqual(res.status_code, 400)

    def test_a22_ai_recommend_returns_smart_local_match(self):
        """POST /api/ai/recommend gợi ý chính xác truyện hành động từ kho đã xuất bản."""
        self._seed_manga("m-ai1", title="Chainsaw Man", genres="Action, Dark Fantasy")
        self._seed_manga("m-ai2", title="Spy x Family", genres="Comedy, Slice of Life")
        res = self.client.post("/api/ai/recommend", json={"prompt": "truyện hành động chiến đấu"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["recommendations"][0]["id"], "m-ai1")

    def test_a23_ai_recommend_never_leaks_draft_mangas(self):
        """AI Recommender chỉ gợi ý truyện đã xuất bản, tuyệt đối không lộ truyện nháp."""
        self._seed_manga("m-pub-ai", title="Published Hero", genres="Action", published=True)
        self._seed_manga("m-draft-ai", title="Secret Action Draft", genres="Action", published=False)
        res = self.client.post("/api/ai/recommend", json={"prompt": "Secret Action Draft"})
        ids = [r["id"] for r in res.json["recommendations"]]
        self.assertNotIn("m-draft-ai", ids)
        self.assertIn("m-pub-ai", ids)

    def test_a24_ai_recommend_handles_empty_library_gracefully(self):
        """POST /api/ai/recommend trả mảng rỗng và thông báo lịch sự khi kho chưa có truyện."""
        res = self.client.post("/api/ai/recommend", json={"prompt": "phiêu lưu hải tặc"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["recommendations"], [])

    def test_a25_health_endpoint_reports_database_ok(self):
        """GET /api/health trả 200 xác nhận kết nối Flask + SQLite hoạt động bình thường."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["status"], "ok")


@pytest.mark.automation
@pytest.mark.parametrize(
    "period,expected_status",
    [
        ("day", 200),
        ("week", 200),
        ("month", 200),
        ("all", 200),
        ("", 200),
    ],
)
def test_vanlam_auto_trending_periods_matrix(app_ctx, period, expected_status):
    """[AUTOMATION - Văn Lâm] Kiểm thử tự động API /api/trending trên tất cả chu kỳ thống kê."""
    _, client = app_ctx
    _seed("m-tr", chapters=1)
    client.post("/api/reads/m-tr/m-tr-ch-1", headers={"X-Reader-Id": "reader-period-test"})
    url = f"/api/trending?period={period}" if period else "/api/trending"
    res = client.get(url)
    assert res.status_code == expected_status
    assert len(res.json["data"]) == 1


@pytest.mark.automation
@pytest.mark.parametrize(
    "payload,expected_status",
    [
        ({"prompt": "hành động"}, 200),
        ({"prompt": "a"}, 200),
        ({"prompt": "a" * 500}, 200),
        ({"prompt": ""}, 400),
        ({"prompt": "a" * 501}, 400),
    ],
)
def test_vanlam_auto_ai_recommend_boundary_matrix(app_ctx, payload, expected_status):
    """[AUTOMATION - Văn Lâm] Kiểm thử biên độ dài prompt [1..500] của API /api/ai/recommend."""
    _, client = app_ctx
    _seed("m-aib", title="Chainsaw Man", genres="Action")
    res = client.post("/api/ai/recommend", json=payload)
    assert res.status_code == expected_status

@pytest.mark.automation
@pytest.mark.parametrize(
    "query_text,expected_title",
    [
        ("hành động kiếm thuật", "Solo Leveling"),
        ("hài hước gia đình", "Spy x Family"),
        ("phép thuật chữa lành", "Frieren"),
        ("tâm lý bí ẩn", "Monster"),
        ("phiêu lưu hải tặc", "One Piece"),
    ],
)
def test_vanlam_auto_ai_recommend_multi_genre_matrix(app_ctx, query_text, expected_title):
    """[AUTOMATION - Văn Lâm] Kiểm thử tự động /api/ai/recommend trên 5 nhóm sở thích khác nhau."""
    _, client = app_ctx
    _seed("g1", title="Solo Leveling", genres="Action, Shounen")
    _seed("g2", title="Spy x Family", genres="Comedy, Slice of Life")
    _seed("g3", title="Frieren", genres="Fantasy, Drama")
    _seed("g4", title="Monster", genres="Mystery, Drama")
    _seed("g5", title="One Piece", genres="Adventure, Action")
    res = client.post("/api/ai/recommend", json={"prompt": query_text})
    assert res.status_code == 200
    assert len(res.json["recommendations"]) >= 1
    assert any(r["title"] == expected_title for r in res.json["recommendations"])

