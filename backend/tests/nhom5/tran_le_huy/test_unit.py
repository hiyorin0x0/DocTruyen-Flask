"""UNIT TESTS — Trần Lê Huy — Epic 3 (55 Unit / 20 Automation)"""
import pytest
from werkzeug.exceptions import HTTPException
from app import db
from app.catalog import (
    chapter_visible,
    is_chapter_visible,
    public_chapter,
)
from app.models import (
    Chapter,
    ChapterImage,
    ChapterPublication,
    Manga,
    ReaderSettings,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    auth_hdr as _hdr,
    login_token as _tok,
    mk_user as _mk_user,
)


@pytest.mark.unit
class TestUnitEpic3LeHuy(BaseSuiteTestCase):
    """[UNIT - 20 tests] Trần Lê Huy — Epic 3: Chi tiết truyện, Danh sách chương & Trình đọc."""

    def test_u41_chapter_visible_includes_published_chapter(self):
        """chapter_visible() hiển thị chương đã xuất bản."""
        self._seed_manga("m-ch", chapters_count=1)
        chaps = Chapter.query.filter(chapter_visible()).all()
        self.assertEqual(len(chaps), 1)

    def test_u42_chapter_visible_excludes_draft_chapter(self):
        """chapter_visible() ẩn chương đang ở trạng thái nháp."""
        self._seed_manga("m-ch", chapters_count=1)
        db.session.get(ChapterPublication, "m-ch-ch-1").published = False
        db.session.commit()
        self.assertEqual(Chapter.query.filter(chapter_visible()).all(), [])

    def test_u43_is_chapter_visible_false_for_archived_chapter(self):
        """is_chapter_visible(chapter) trả False với chương đã lưu trữ (archived=True)."""
        self._seed_manga("m-ch", chapters_count=1)
        db.session.get(ChapterPublication, "m-ch-ch-1").archived = True
        db.session.commit()
        chap = db.session.get(Chapter, "m-ch-ch-1")
        self.assertFalse(is_chapter_visible(chap))

    def test_u44_is_chapter_visible_true_for_legacy_without_pub_row(self):
        """Chương cũ chưa có ChapterPublication mặc định được hiển thị."""
        db.session.add(Manga(id="m-leg", title="Legacy"))
        chap = Chapter(id="c-leg", manga_id="m-leg", title="Ch 1", chapter_number=1.0)
        db.session.add(chap)
        db.session.commit()
        self.assertTrue(is_chapter_visible(chap))

    def test_u45_public_chapter_aborts_404_under_draft_manga(self):
        """public_chapter() ném HTTP 404 nếu truyện cha đang là bản nháp dù chương đã publish."""
        self._seed_manga("m-draft-parent", published=False, chapters_count=1)
        with self.assertRaises(HTTPException) as ctx:
            public_chapter("m-draft-parent", "m-draft-parent-ch-1")
        self.assertEqual(ctx.exception.code, 404)

    def test_u46_public_chapter_returns_chapter_when_both_published(self):
        """public_chapter() trả đúng bản ghi khi cả truyện và chương đều published."""
        self._seed_manga("m-pub", published=True, chapters_count=1)
        chap = public_chapter("m-pub", "m-pub-ch-1")
        self.assertIsNotNone(chap)
        self.assertEqual(chap.id, "m-pub-ch-1")

    def test_u47_public_chapter_aborts_404_for_mismatched_manga_id(self):
        """public_chapter() ném HTTP 404 khi chapter_id không thuộc manga_id truyền vào."""
        self._seed_manga("m-a", chapters_count=1)
        self._seed_manga("m-b", chapters_count=1)
        with self.assertRaises(HTTPException) as ctx:
            public_chapter("m-a", "m-b-ch-1")
        self.assertEqual(ctx.exception.code, 404)

    def test_u48_chapter_images_relationship_ordered_by_page_number(self):
        """Quan hệ Chapter.images luôn tự động sắp xếp tăng dần theo page_number."""
        db.session.add(Manga(id="m-ord", title="Ord"))
        db.session.add(Chapter(id="c-ord", manga_id="m-ord", title="Ch 1", chapter_number=1.0))
        db.session.add_all(
            [
                ChapterImage(chapter_id="c-ord", image_url="/p3.webp", page_number=3),
                ChapterImage(chapter_id="c-ord", image_url="/p1.webp", page_number=1),
                ChapterImage(chapter_id="c-ord", image_url="/p2.webp", page_number=2),
            ]
        )
        db.session.commit()
        chap = db.session.get(Chapter, "c-ord")
        self.assertEqual([img.page_number for img in chap.images], [1, 2, 3])

    def test_u49_manga_cascade_delete_removes_chapters_and_images(self):
        """Xóa Manga phải cascade xóa toàn bộ Chapter và ChapterImage liên quan."""
        self._seed_manga("m-del", chapters_count=2, pages_per_chapter=2)
        manga = db.session.get(Manga, "m-del")
        db.session.delete(manga)
        db.session.commit()
        self.assertEqual(Chapter.query.filter_by(manga_id="m-del").count(), 0)
        self.assertEqual(ChapterImage.query.count(), 0)

    def test_u50_reader_settings_model_persists_json_value(self):
        """Model ReaderSettings lưu trữ đối tượng cấu hình JSON theo user_id."""
        user = self._create_user("reader-def@raiku.vn")
        rs = ReaderSettings(user_id=user.id, value={"mode": "single", "zoom": 110})
        db.session.add(rs)
        db.session.commit()
        loaded = db.session.get(ReaderSettings, user.id)
        self.assertEqual(loaded.value["mode"], "single")
        self.assertEqual(loaded.value["zoom"], 110)

    def test_u51_settings_api_rejects_zoom_below_50(self):
        """API /api/settings từ chối mức zoom dưới biên tối thiểu (< 50%)."""
        self._create_user("z1@raiku.vn")
        token = self._login("z1@raiku.vn")
        res = self.client.put("/api/settings", headers=self._auth_header(token), json={"zoom": 40})
        self.assertEqual(res.status_code, 400)

    def test_u52_settings_api_rejects_zoom_above_200(self):
        """API /api/settings từ chối mức zoom vượt biên tối đa (> 200%)."""
        self._create_user("z2@raiku.vn")
        token = self._login("z2@raiku.vn")
        res = self.client.put("/api/settings", headers=self._auth_header(token), json={"zoom": 250})
        self.assertEqual(res.status_code, 400)

    def test_u53_settings_api_rejects_invalid_reading_mode(self):
        """API /api/settings chỉ chấp nhận mode trong tập vertical/single/double."""
        self._create_user("z3@raiku.vn")
        token = self._login("z3@raiku.vn")
        res = self.client.put("/api/settings", headers=self._auth_header(token), json={"mode": "3d-vr"})
        self.assertEqual(res.status_code, 400)

    def test_u54_settings_api_rejects_invalid_reading_direction(self):
        """API /api/settings chỉ chấp nhận direction là ltr hoặc rtl."""
        self._create_user("z4@raiku.vn")
        token = self._login("z4@raiku.vn")
        res = self.client.put("/api/settings", headers=self._auth_header(token), json={"direction": "ttb"})
        self.assertEqual(res.status_code, 400)

    def test_u55_settings_api_rejects_brightness_out_of_bounds(self):
        """API /api/settings từ chối độ sáng ngoài biên [30..100]."""
        self._create_user("z5@raiku.vn")
        token = self._login("z5@raiku.vn")
        res_low = self.client.put("/api/settings", headers=self._auth_header(token), json={"brightness": 10})
        res_high = self.client.put("/api/settings", headers=self._auth_header(token), json={"brightness": 150})
        self.assertEqual(res_low.status_code, 400)
        self.assertEqual(res_high.status_code, 400)

    def test_u56_settings_api_accepts_double_rtl_and_valid_bounds(self):
        """API /api/settings chấp nhận mode=double, direction=rtl, zoom=120, brightness=90."""
        self._create_user("z6@raiku.vn")
        token = self._login("z6@raiku.vn")
        res = self.client.put(
            "/api/settings",
            headers=self._auth_header(token),
            json={"mode": "double", "direction": "rtl", "zoom": 120, "brightness": 90},
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["mode"], "double")
        self.assertEqual(res.json["direction"], "rtl")

    def test_u57_get_manga_returns_404_for_unknown_id(self):
        """GET /api/manga/<id> trả 404 khi truyện không tồn tại."""
        res = self.client.get("/api/manga/khong-ton-tai")
        self.assertEqual(res.status_code, 404)

    def test_u58_get_chapter_returns_404_for_unknown_chapter(self):
        """GET /api/manga/<id>/chapters/<chap> trả 404 khi chương không tồn tại."""
        self._seed_manga("m-404", chapters_count=1)
        res = self.client.get("/api/manga/m-404/chapters/ch-999")
        self.assertEqual(res.status_code, 404)

    def test_u59_chapter_with_null_title_serializes_safely(self):
        """Chương không đặt tiêu đề (title=None) vẫn serialize hợp lệ không lỗi."""
        self._seed_manga("m-null-title", chapters_count=0)
        db.session.add(Chapter(id="c-nt", manga_id="m-null-title", title=None, chapter_number=1.5))
        db.session.add(ChapterPublication(chapter_id="c-nt", published=True, archived=False, version=1))
        db.session.commit()
        res = self.client.get("/api/manga/m-null-title")
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(res.json["chapters"][0]["title"])
        self.assertEqual(res.json["chapters"][0]["chapter_number"], 1.5)

    def test_u60_chapter_list_sorts_decimal_chapter_numbers(self):
        """Danh sách chương sắp xếp đúng cả chương lẻ (1, 1.5, 2, 10)."""
        self._seed_manga("m-dec", chapters_count=0)
        for num in (10.0, 1.5, 2.0, 1.0):
            cid = f"c-{num}"
            db.session.add(Chapter(id=cid, manga_id="m-dec", title=f"Ch {num}", chapter_number=num))
            db.session.add(ChapterPublication(chapter_id=cid, published=True, archived=False, version=1))
        db.session.commit()
        res = self.client.get("/api/manga/m-dec")
        nums = [c["chapter_number"] for c in res.json["chapters"]]
        self.assertEqual(nums, [1.0, 1.5, 2.0, 10.0])


@pytest.mark.unit
@pytest.mark.parametrize(
    "settings_payload,expected_status",
    [
        ({"mode": "vertical"}, 200),
        ({"mode": "single"}, 200),
        ({"mode": "double"}, 200),
        ({"mode": "scroll"}, 400),
        ({"direction": "ltr"}, 200),
        ({"direction": "rtl"}, 200),
        ({"direction": "up"}, 400),
        ({"locale": "vi"}, 200),
        ({"locale": "en"}, 200),
        ({"locale": "ja"}, 200),
        ({"locale": "zh"}, 200),
        ({"locale": "fr"}, 400),
        ({"width": 320}, 200),
        ({"width": 1600}, 200),
        ({"width": 319}, 400),
        ({"width": 1601}, 400),
        ({"zoom": 50}, 200),
        ({"zoom": 200}, 200),
        ({"zoom": 49}, 400),
        ({"zoom": 201}, 400),
        ({"brightness": 30}, 200),
        ({"brightness": 100}, 200),
        ({"brightness": 29}, 400),
        ({"brightness": 101}, 400),
        ({"autoNext": True}, 200),
        ({"autoNext": False}, 200),
        ({"autoNext": "yes"}, 400),
        ({"notifications": True}, 200),
        ({"notifications": False}, 200),
        ({"notifications": 1}, 400),
        ({"unknownField": 123}, 400),
        ({"zoom": True}, 400),
        ({"brightness": "80"}, 400),
        ({"width": 800.5}, 400),
        ({"mode": "double", "direction": "rtl", "zoom": 100, "brightness": 95}, 200),
    ],
)
def test_lehuy_unit_reader_settings_boundary_matrix(app_ctx, settings_payload, expected_status):
    """[UNIT - Lê Huy] Ma trận 35 ca kiểm thử biên & kiểu dữ liệu cho cấu hình trình đọc /api/settings."""
    _, client = app_ctx
    _mk_user("huy@raiku.vn")
    tok = _tok(client, "huy@raiku.vn")
    res = client.put("/api/settings", headers=_hdr(tok), json=settings_payload)
    assert res.status_code == expected_status
