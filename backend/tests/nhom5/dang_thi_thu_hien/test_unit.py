"""UNIT TESTS — Đặng Thị Thu Hiền — Epic 5 (45 Unit / 30 Automation)"""
import pytest
from werkzeug.exceptions import HTTPException
from app import db
from app.admin import (
    chapter_json,
    chapter_state,
    manga_json,
    manga_state,
    publication,
    text as admin_text,
    valid_media,
    validate_number,
)
from app.catalog import staff_role
from app.models import (
    AdminAudit,
    Chapter,
    CommentModeration,
    Manga,
    MangaPublication,
    MediaAsset,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    seed_manga as _seed,
)


@pytest.mark.unit
class TestUnitEpic5ThuHien(BaseSuiteTestCase):
    """[UNIT - 20 tests] Đặng Thị Thu Hiền — Epic 5: Quản trị CMS, RBAC & Kiểm duyệt."""

    def test_u81_staff_role_defaults_to_reader_for_normal_user(self):
        """staff_role() trả về 'reader' cho tài khoản thường chưa gán StaffRole."""
        user = self._create_user("norm@raiku.vn")
        self.assertEqual(staff_role(user.id), "reader")

    def test_u82_staff_role_returns_editor_when_assigned(self):
        """staff_role() trả về 'editor' khi có bản ghi StaffRole tương ứng."""
        user = self._create_user("ed@raiku.vn", role="editor")
        self.assertEqual(staff_role(user.id), "editor")

    def test_u83_staff_role_returns_admin_when_assigned(self):
        """staff_role() trả về 'admin' cho quản trị viên."""
        user = self._create_user("ad@raiku.vn", role="admin")
        self.assertEqual(staff_role(user.id), "admin")

    def test_u84_staff_role_returns_reader_for_unknown_user_id(self):
        """staff_role() an toàn trả về 'reader' với user_id không tồn tại."""
        self.assertEqual(staff_role("khong-ton-tai"), "reader")

    def test_u85_admin_text_trims_valid_string(self):
        """admin.text() cắt khoảng trắng đầu cuối với chuỗi hợp lệ."""
        self.assertEqual(admin_text({"title": "  One Piece  "}, "title", 100, required=True), "One Piece")

    def test_u86_admin_text_aborts_400_when_required_blank(self):
        """admin.text() ném HTTP 400 nếu trường bắt buộc bị bỏ trống."""
        with self.assertRaises(HTTPException) as ctx:
            admin_text({"title": "   "}, "title", 100, required=True)
        self.assertEqual(ctx.exception.code, 400)

    def test_u87_admin_text_aborts_400_when_exceeds_max_length(self):
        """admin.text() ném HTTP 400 nếu độ dài vượt ngưỡng maximum."""
        with self.assertRaises(HTTPException) as ctx:
            admin_text({"title": "A" * 51}, "title", 50)
        self.assertEqual(ctx.exception.code, 400)

    def test_u88_admin_text_aborts_400_for_non_string_value(self):
        """admin.text() ném HTTP 400 nếu giá trị không phải chuỗi."""
        with self.assertRaises(HTTPException) as ctx:
            admin_text({"title": 12345}, "title", 50)
        self.assertEqual(ctx.exception.code, 400)

    def test_u89_validate_number_accepts_non_negative_and_rejects_duplicate(self):
        """validate_number(mid, num) chấp nhận số mới và chặn 409 nếu trùng số chương."""
        self._seed_manga("m-vn", chapters_count=1)
        validate_number("m-vn", 2.5)  # không ném lỗi
        with self.assertRaises(HTTPException) as ctx:
            validate_number("m-vn", 1.0)
        self.assertEqual(ctx.exception.code, 409)

    def test_u90_validate_number_rejects_negative_and_bool(self):
        """validate_number() từ chối số âm và giá trị boolean."""
        self._seed_manga("m-vn2", chapters_count=0)
        for bad in (-1, -0.5, True, False):
            with self.assertRaises(HTTPException) as ctx:
                validate_number("m-vn2", bad)
            self.assertEqual(ctx.exception.code, 400)

    def test_u91_validate_number_rejects_nan_and_infinity(self):
        """validate_number() từ chối NaN và Infinity để tránh hỏng sắp xếp chương."""
        self._seed_manga("m-vn3", chapters_count=0)
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(HTTPException) as ctx:
                validate_number("m-vn3", bad)
            self.assertEqual(ctx.exception.code, 400)

    def test_u92_validate_number_rejects_non_numeric_string(self):
        """validate_number() từ chối chuỗi không phải số."""
        self._seed_manga("m-vn4", chapters_count=0)
        with self.assertRaises(HTTPException) as ctx:
            validate_number("m-vn4", "chuong-mot")
        self.assertEqual(ctx.exception.code, 400)

    def test_u93_manga_state_creates_default_publication_if_missing(self):
        """manga_state() tự khởi tạo MangaPublication mặc định (version=1) nếu chưa có."""
        manga = Manga(id="m-st", title="No State Yet")
        db.session.add(manga)
        db.session.commit()
        state = manga_state(manga)
        self.assertEqual(state.version, 1)
        self.assertTrue(state.published)
        self.assertFalse(state.archived)

    def test_u94_chapter_state_creates_default_publication_if_missing(self):
        """chapter_state() tự khởi tạo ChapterPublication mặc định (version=1) nếu chưa có."""
        db.session.add(Manga(id="m-cs", title="CS"))
        chap = Chapter(id="c-cs", manga_id="m-cs", title="Ch 1", chapter_number=1.0)
        db.session.add(chap)
        db.session.commit()
        state = chapter_state(chap)
        self.assertEqual(state.version, 1)
        self.assertTrue(state.published)

    def test_u95_publication_updates_boolean_flags_only(self):
        """publication() cập nhật published/archived khi nhận bool và từ chối kiểu khác."""
        self._seed_manga("m-pub-u")
        state = db.session.get(MangaPublication, "m-pub-u")
        publication({"published": False, "archived": True}, state)
        self.assertFalse(state.published)
        self.assertTrue(state.archived)
        with self.assertRaises(HTTPException) as ctx:
            publication({"published": "yes"}, state)
        self.assertEqual(ctx.exception.code, 400)

    def test_u96_valid_media_rejects_unregistered_url(self):
        """valid_media() từ chối URL ảnh chưa được tải lên MediaAsset của server."""
        with self.assertRaises(HTTPException) as ctx:
            valid_media("https://evil.site/hack.png")
        self.assertEqual(ctx.exception.code, 400)

    def test_u97_valid_media_accepts_existing_or_registered_asset(self):
        """valid_media() chấp nhận URL đã đăng ký trong MediaAsset hoặc giữ nguyên ảnh cũ."""
        self.assertEqual(valid_media("/assets/old.webp", existing="/assets/old.webp"), "/assets/old.webp")
        user = self._create_user("uploader@raiku.vn", role="admin")
        db.session.add(
            MediaAsset(url="/media/ok.webp", filename="ok.webp", width=32, height=32, size=512, user_id=user.id)
        )
        db.session.commit()
        self.assertEqual(valid_media("/media/ok.webp"), "/media/ok.webp")

    def test_u98_manga_json_detail_includes_sorted_chapters(self):
        """manga_json(detail=True) trả kèm mảng chapters sắp xếp theo chapter_number."""
        manga = self._seed_manga("m-json", chapters_count=2)
        payload = manga_json(manga, detail=True)
        self.assertEqual(payload["chapter_count"], 2)
        self.assertEqual([c["chapter_number"] for c in payload["chapters"]], [1.0, 2.0])

    def test_u99_chapter_json_detail_includes_images_list(self):
        """chapter_json(detail=True) trả đầy đủ danh sách ảnh trang truyện."""
        self._seed_manga("m-cjson", chapters_count=1, pages_per_chapter=3)
        chap = db.session.get(Chapter, "m-cjson-ch-1")
        payload = chapter_json(chap, detail=True)
        self.assertEqual(payload["page_count"], 3)
        self.assertEqual(len(payload["images"]), 3)

    def test_u100_admin_audit_and_moderation_models_persist(self):
        """Model AdminAudit và CommentModeration lưu đầy đủ thông tin kiểm toán."""
        admin_user = self._create_user("aud@raiku.vn", role="admin")
        db.session.add(AdminAudit(user_id=admin_user.id, action="manga.update", target_id="m-1"))
        db.session.add(CommentModeration(comment_id="cmt-1", hidden=True))
        db.session.commit()
        self.assertEqual(AdminAudit.query.filter_by(action="manga.update").count(), 1)
        self.assertTrue(db.session.get(CommentModeration, "cmt-1").hidden)


@pytest.mark.unit
@pytest.mark.parametrize(
    "val,maximum,required,should_pass",
    [
        ("Valid", 10, True, True),
        ("  Trim  ", 10, True, True),
        ("", 10, False, True),
        ("", 10, True, False),
        ("   ", 10, True, False),
        ("A" * 10, 10, True, True),
        ("A" * 11, 10, True, False),
        (123, 10, True, False),
        (None, 10, False, False),
        (["a"], 10, False, False),
    ],
)
def test_thuhien_unit_admin_text_matrix(app_ctx, val, maximum, required, should_pass):
    """[UNIT - Thu Hiền] Kiểm thử ma trận biên hàm admin.text() cho nhập liệu CMS."""
    if should_pass:
        assert isinstance(admin_text({"k": val}, "k", maximum, required), str)
    else:
        with pytest.raises(HTTPException) as exc:
            admin_text({"k": val}, "k", maximum, required)
        assert exc.value.code == 400


@pytest.mark.unit
@pytest.mark.parametrize(
    "num,expected_ok",
    [
        (0, True),
        (0.5, True),
        (1, True),
        (10.25, True),
        (9999, True),
        (-0.1, False),
        (-1, False),
        (True, False),
        (False, False),
        (float("nan"), False),
        (float("inf"), False),
        (float("-inf"), False),
        ("1", False),
        (None, False),
        ([], False),
    ],
)
def test_thuhien_unit_validate_number_matrix(app_ctx, num, expected_ok):
    """[UNIT - Thu Hiền] Kiểm thử 15 giá trị biên số chương cho hàm admin.validate_number()."""
    _seed("m-vnm", chapters=0)
    if expected_ok:
        validate_number("m-vnm", num)
    else:
        with pytest.raises(HTTPException) as exc:
            validate_number("m-vnm", num)
        assert exc.value.code == 400
