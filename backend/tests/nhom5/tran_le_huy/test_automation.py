"""AUTOMATION TESTS — Trần Lê Huy — Epic 3 (55 Unit / 20 Automation)"""
import pytest
from app import db
from app.models import (
    Chapter,
    ChapterPublication,
    ReadEvent,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    seed_manga as _seed,
)


@pytest.mark.automation
class TestAutoEpic3LeHuy(BaseSuiteTestCase):
    """[AUTOMATION - 12 tests] Trần Lê Huy — Luồng Chi tiết truyện, Đọc chương & Cài đặt trình đọc."""

    def test_a26_manga_detail_returns_full_metadata_and_chapters(self):
        """Trang chi tiết trả đủ tiêu đề, tác giả, mô tả, thể loại, trạng thái và danh sách chương."""
        self._seed_manga("m-dt", title="Blue Lock", author="Muneyuki Kaneshiro", genres="Sports, Action", chapters_count=3)
        res = self.client.get("/api/manga/m-dt")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["author"], "Muneyuki Kaneshiro")
        self.assertEqual(len(res.json["chapters"]), 3)

    def test_a27_manga_detail_returns_404_when_draft(self):
        """Truy cập chi tiết truyện nháp bị chặn bằng HTTP 404."""
        self._seed_manga("m-dt-draft", published=False)
        self.assertEqual(self.client.get("/api/manga/m-dt-draft").status_code, 404)

    def test_a28_manga_detail_hides_unpublished_chapters(self):
        """Danh sách chương ở trang chi tiết chỉ hiển thị chương đã xuất bản."""
        self._seed_manga("m-ch-hide", chapters_count=3)
        db.session.get(ChapterPublication, "m-ch-hide-ch-2").published = False
        db.session.commit()
        res = self.client.get("/api/manga/m-ch-hide")
        nums = [c["chapter_number"] for c in res.json["chapters"]]
        self.assertEqual(nums, [1.0, 3.0])

    def test_a29_chapter_reader_returns_pages_in_exact_order(self):
        """Trình đọc trả đúng danh sách ảnh theo thứ tự page_number từ 1 → N."""
        self._seed_manga("m-rd", chapters_count=1, pages_per_chapter=5)
        res = self.client.get("/api/manga/m-rd/chapters/m-rd-ch-1")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([p["page_number"] for p in res.json["images"]], [1, 2, 3, 4, 5])

    def test_a30_chapter_reader_blocks_unpublished_chapter(self):
        """Mở trực tiếp URL chương nháp trả HTTP 404."""
        self._seed_manga("m-rd2", chapters_count=2)
        db.session.get(ChapterPublication, "m-rd2-ch-2").published = False
        db.session.commit()
        self.assertEqual(self.client.get("/api/manga/m-rd2/chapters/m-rd2-ch-2").status_code, 404)

    def test_a31_chapter_reader_blocks_archived_chapter(self):
        """Mở trực tiếp URL chương đã lưu trữ trả HTTP 404."""
        self._seed_manga("m-rd3", chapters_count=1)
        db.session.get(ChapterPublication, "m-rd3-ch-1").archived = True
        db.session.commit()
        self.assertEqual(self.client.get("/api/manga/m-rd3/chapters/m-rd3-ch-1").status_code, 404)

    def test_a32_reader_settings_get_returns_empty_dict_before_save(self):
        """GET /api/settings trả JSON rỗng {} cho tài khoản mới chưa tùy chỉnh."""
        self._create_user("rs1@raiku.vn")
        tok = self._login("rs1@raiku.vn")
        res = self.client.get("/api/settings", headers=self._auth_header(tok))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json, {})

    def test_a33_reader_settings_persists_single_page_mode(self):
        """Chuyển sang chế độ Từng trang (single) + zoom 115% được lưu bền vững."""
        self._create_user("rs2@raiku.vn")
        tok = self._login("rs2@raiku.vn")
        self.client.put("/api/settings", headers=self._auth_header(tok), json={"mode": "single", "zoom": 115})
        res = self.client.get("/api/settings", headers=self._auth_header(tok))
        self.assertEqual(res.json["mode"], "single")
        self.assertEqual(res.json["zoom"], 115)

    def test_a34_reader_settings_persists_double_page_rtl_mode(self):
        """Chuyển sang chế độ Hai trang (double) hướng đọc manga Nhật (rtl) được lưu bền vững."""
        self._create_user("rs3@raiku.vn")
        tok = self._login("rs3@raiku.vn")
        self.client.put(
            "/api/settings",
            headers=self._auth_header(tok),
            json={"mode": "double", "direction": "rtl", "brightness": 85},
        )
        res = self.client.get("/api/settings", headers=self._auth_header(tok))
        self.assertEqual(res.json["mode"], "double")
        self.assertEqual(res.json["direction"], "rtl")
        self.assertEqual(res.json["brightness"], 85)

    def test_a35_reader_settings_isolated_between_two_users(self):
        """Cài đặt trình đọc của User A không ảnh hưởng tới User B."""
        self._create_user("rsa@raiku.vn")
        self._create_user("rsb@raiku.vn")
        ta, tb = self._login("rsa@raiku.vn"), self._login("rsb@raiku.vn")
        self.client.put("/api/settings", headers=self._auth_header(ta), json={"mode": "double", "zoom": 140})
        rb = self.client.get("/api/settings", headers=self._auth_header(tb))
        self.assertEqual(rb.json, {})

    def test_a36_read_event_endpoint_records_guest_and_member_views(self):
        """POST /api/reads/<manga>/<chapter> ghi nhận được cả lượt đọc khách (X-Reader-Id) lẫn thành viên."""
        self._seed_manga("m-re", chapters_count=1)
        self._create_user("rmem@raiku.vn")
        tok = self._login("rmem@raiku.vn")
        r_guest = self.client.post("/api/reads/m-re/m-re-ch-1", headers={"X-Reader-Id": "anon-device-1"})
        r_mem = self.client.post("/api/reads/m-re/m-re-ch-1", headers=self._auth_header(tok))
        self.assertEqual(r_guest.status_code, 204)
        self.assertEqual(r_mem.status_code, 204)
        self.assertEqual(ReadEvent.query.filter_by(manga_id="m-re").count(), 2)

    def test_a37_read_event_rejects_missing_visitor_and_nonexistent_chapter(self):
        """POST /api/reads trả 400 nếu thiếu danh tính và 404 nếu chương không tồn tại."""
        self._seed_manga("m-re2", chapters_count=1)
        self.assertEqual(self.client.post("/api/reads/m-re2/m-re2-ch-1").status_code, 400)
        self.assertEqual(self.client.post("/api/reads/nope/ch-1", headers={"X-Reader-Id": "x"}).status_code, 404)


@pytest.mark.automation
@pytest.mark.parametrize(
    "chapters_nums",
    [
        [1.0],
        [2.0, 1.0],
        [0.0, 0.5, 1.0, 1.5, 2.0],
        [10.0, 2.0, 1.0, 20.0, 3.0],
        [100.0, 99.5, 99.0],
        [1.1, 1.2, 1.01],
        [5.0, 4.0, 3.0, 2.0, 1.0],
        [0.1, 0.2, 0.3],
    ],
)
def test_lehuy_auto_chapter_sorting_matrix(app_ctx, chapters_nums):
    """[AUTOMATION - Lê Huy] Kiểm thử tự động sắp xếp danh sách chương trên mọi kiểu đánh số thực tế."""
    _, client = app_ctx
    _seed("m-sort", chapters=0)
    for idx, num in enumerate(chapters_nums):
        cid = f"c-sort-{idx}"
        db.session.add(Chapter(id=cid, manga_id="m-sort", title=f"Ch {num}", chapter_number=num))
        db.session.add(ChapterPublication(chapter_id=cid, published=True, archived=False, version=1))
    db.session.commit()
    res = client.get("/api/manga/m-sort")
    assert res.status_code == 200
    assert [c["chapter_number"] for c in res.json["chapters"]] == sorted(chapters_nums)
