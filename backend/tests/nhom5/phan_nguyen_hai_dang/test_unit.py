"""UNIT TESTS — Phan Nguyễn Hải Đăng — Epic 1 (100 Unit / 20 Automation)"""
import json
import uuid
from datetime import (
    date,
    timezone,
)
import pytest
from werkzeug.security import generate_password_hash
from app import db
from app.auth.oauth import (
    digest,
    providers,
)
from app.auth.routes import (
    password_valid,
    user_json,
)
from app.models import (
    RevokedToken,
    User,
    generate_uuid,
    get_utc_now,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    auth_hdr as _hdr,
    login_token as _tok,
    mk_user as _mk_user,
)


@pytest.mark.unit
class TestUnitEpic1HaiDang(BaseSuiteTestCase):
    """[UNIT - 20 tests] Phan Nguyễn Hải Đăng — Epic 1: Tài khoản, Xác thực & Hồ sơ."""

    def test_u01_password_valid_accepts_min_8_chars(self):
        """Mật khẩu đúng biên tối thiểu 8 ký tự phải hợp lệ."""
        self.assertTrue(password_valid("12345678"))

    def test_u02_password_valid_rejects_7_chars(self):
        """Mật khẩu dưới 8 ký tự (7 ký tự) bị từ chối."""
        self.assertFalse(password_valid("1234567"))

    def test_u03_password_valid_accepts_max_128_chars(self):
        """Mật khẩu đúng biên tối đa 128 ký tự phải hợp lệ."""
        self.assertTrue(password_valid("a" * 128))

    def test_u04_password_valid_rejects_129_chars(self):
        """Mật khẩu vượt 128 ký tự bị từ chối."""
        self.assertFalse(password_valid("a" * 129))

    def test_u05_password_valid_rejects_none_and_int(self):
        """Mật khẩu không phải kiểu chuỗi (None, int, list) bị từ chối."""
        self.assertFalse(password_valid(None))
        self.assertFalse(password_valid(12345678))
        self.assertFalse(password_valid(["12345678"]))

    def test_u06_password_valid_accepts_unicode_password(self):
        """Mật khẩu tiếng Việt có dấu đủ 8 ký tự phải hợp lệ."""
        self.assertTrue(password_valid("MậtKhẩu123!"))

    def test_u07_generate_uuid_returns_valid_unique_uuid4(self):
        """Hàm generate_uuid() sinh chuỗi UUID4 hợp lệ và không trùng lặp."""
        u1, u2 = generate_uuid(), generate_uuid()
        self.assertNotEqual(u1, u2)
        self.assertEqual(uuid.UUID(u1).version, 4)

    def test_u08_get_utc_now_is_timezone_aware_utc(self):
        """Hàm get_utc_now() trả về datetime có múi giờ UTC."""
        now = get_utc_now()
        self.assertIsNotNone(now.tzinfo)
        self.assertEqual(now.tzinfo, timezone.utc)

    def test_u09_user_json_default_avatar_when_profile_missing(self):
        """user_json() trả avatar mặc định và role reader khi chưa có Profile."""
        user = User(email="noprofile@raiku.vn", password_hash=generate_password_hash("Password123!"))
        db.session.add(user)
        db.session.commit()
        data = user_json(user)
        self.assertEqual(data["avatar_url"], "/assets/avatar_login.webp")
        self.assertEqual(data["role"], "reader")
        self.assertEqual(data["full_name"], "")

    def test_u10_user_json_formats_birthday_and_staff_role(self):
        """user_json() format đúng birthday ISO và role admin từ StaffRole."""
        user = self._create_user("boss@raiku.vn", full_name="Hải Đăng", role="admin")
        user.profile.birthday = date(2004, 5, 15)
        user.profile.avatar_url = "https://cdn.raiku.vn/avt.webp"
        db.session.commit()
        data = user_json(user)
        self.assertEqual(data["birthday"], "2004-05-15")
        self.assertEqual(data["role"], "admin")
        self.assertEqual(data["avatar_url"], "https://cdn.raiku.vn/avt.webp")

    def test_u11_oauth_digest_is_deterministic_sha256(self):
        """Hàm băm digest() của OAuth luôn trả chuỗi hex 64 ký tự nhất quán."""
        h1 = digest("secret-token-value")
        h2 = digest("secret-token-value")
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)
        self.assertNotEqual(h1, digest("other-value"))

    def test_u12_oauth_providers_response_empty_when_disabled(self):
        """Khi OAUTH_ENABLED=False, hàm providers() trả Response JSON có google=False, x=False."""
        resp = providers()
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json.get("google", False))
        self.assertFalse(resp.json.get("x", False))

    def test_u13_oauth_providers_endpoint_reports_disabled_flags(self):
        """GET /api/auth/oauth/providers trả trạng thái tắt ở cấu hình mặc định."""
        res = self.client.get("/api/auth/oauth/providers")
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json.get("google", False))
        self.assertFalse(res.json.get("x", False))

    def test_u14_register_rejects_email_with_spaces(self):
        """Đăng ký từ chối email chứa khoảng trắng bên trong."""
        res = self.client.post("/api/auth/register", json={"email": "ha i@raiku.vn", "password": "Password123!"})
        self.assertEqual(res.status_code, 400)

    def test_u15_register_rejects_email_without_tld(self):
        """Đăng ký từ chối email thiếu tên miền sau dấu chấm."""
        res = self.client.post("/api/auth/register", json={"email": "user@localhost", "password": "Password123!"})
        self.assertEqual(res.status_code, 400)

    def test_u16_register_rejects_email_over_120_chars(self):
        """Đăng ký từ chối email dài vượt quá 120 ký tự."""
        long_email = ("a" * 115) + "@raiku.vn"
        res = self.client.post("/api/auth/register", json={"email": long_email, "password": "Password123!"})
        self.assertEqual(res.status_code, 400)

    def test_u17_register_normalizes_email_case_and_whitespace(self):
        """Đăng ký tự động chuẩn hóa email về chữ thường và bỏ khoảng trắng đầu cuối."""
        res = self.client.post(
            "/api/auth/register",
            json={"email": "  HaiDang@Raiku.VN  ", "password": "Password123!", "full_name": "  Hải Đăng  "},
        )
        self.assertEqual(res.status_code, 201)
        user = User.query.filter_by(email="haidang@raiku.vn").first()
        self.assertIsNotNone(user)
        self.assertEqual(user.profile.full_name, "Hải Đăng")

    def test_u18_register_rejects_fullname_over_100_chars(self):
        """Đăng ký từ chối full_name dài vượt 100 ký tự."""
        res = self.client.post(
            "/api/auth/register",
            json={"email": "ok@raiku.vn", "password": "Password123!", "full_name": "X" * 101},
        )
        self.assertEqual(res.status_code, 400)

    def test_u19_register_rejects_non_dict_json_payload(self):
        """Đăng ký từ chối payload JSON không phải object (vd: list hoặc chuỗi)."""
        res = self.client.post("/api/auth/register", data=json.dumps(["bad"]), content_type="application/json")
        self.assertEqual(res.status_code, 400)

    def test_u20_revoked_token_model_persists_jti(self):
        """Model RevokedToken lưu trữ jti chính xác để chặn JWT đã đăng xuất."""
        db.session.add(RevokedToken(jti="jti-unit-test-001"))
        db.session.commit()
        self.assertIsNotNone(db.session.get(RevokedToken, "jti-unit-test-001"))


@pytest.mark.unit
@pytest.mark.parametrize(
    "pwd,expected",
    [
        ("", False),
        ("1", False),
        ("123456", False),
        ("1234567", False),
        ("12345678", True),
        ("123456789", True),
        ("        ", True),
        ("a" * 32, True),
        ("a" * 64, True),
        ("a" * 127, True),
        ("a" * 128, True),
        ("a" * 129, False),
        ("a" * 200, False),
        ("Abc@1234!", True),
        ("TiếngViệt99", True),
        (None, False),
        (0, False),
        (12345678, False),
        (True, False),
        ({"p": "12345678"}, False),
    ],
)
def test_haidang_unit_password_matrix(pwd, expected):
    """[UNIT - Hải Đăng] Kiểm thử giá trị biên & kiểu dữ liệu của hàm password_valid()."""
    assert password_valid(pwd) is expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "email,expected_status",
    [
        ("valid1@raiku.vn", 201),
        ("user.name+tag@sub.raiku.edu.vn", 201),
        ("UPPER@RAIKU.VN", 201),
        ("  trim@raiku.vn  ", 201),
        ("a@b.co", 201),
        ("", 400),
        ("   ", 400),
        ("plainaddress", 400),
        ("@missinguser.com", 400),
        ("missingdomain@", 400),
        ("missingtld@domain", 400),
        ("two@@raiku.vn", 400),
        ("with space@raiku.vn", 400),
        ("tab\t@raiku.vn", 400),
        (("x" * 112) + "@raiku.vn", 400),
    ],
)
def test_haidang_unit_register_email_matrix(app_ctx, email, expected_status):
    """[UNIT - Hải Đăng] Phân vùng tương đương định dạng email khi đăng ký tài khoản."""
    _, client = app_ctx
    res = client.post("/api/auth/register", json={"email": email, "password": "Password123!"})
    assert res.status_code == expected_status


@pytest.mark.unit
@pytest.mark.parametrize(
    "avatar,expected_status",
    [
        ("", 200),
        ("/assets/avatar_login.webp", 200),
        ("https://cdn.raiku.vn/u1.webp", 200),
        ("http://localhost:5000/a.png", 200),
        ("javascript:alert(1)", 400),
        ("JAVASCRIPT:alert(document.cookie)", 400),
        ("data:text/html,<script>alert(1)</script>", 400),
        ("vbscript:msgbox(1)", 400),
        ("file:///etc/passwd", 400),
        ("ftp://evil.example/a.png", 400),
        ("//evil.example/a.png", 400),
        ("relative/path.png", 400),
        ("https://cdn.raiku.vn/" + "a" * 2040, 400),
        (12345, 400),
        (["/assets/a.png"], 400),
    ],
)
def test_haidang_unit_profile_avatar_security_matrix(app_ctx, avatar, expected_status):
    """[UNIT - Hải Đăng] Kiểm thử bảo mật chống XSS & whitelist URL cho avatar_url (PTPMCN-53)."""
    _, client = app_ctx
    _mk_user("avt@raiku.vn")
    tok = _tok(client, "avt@raiku.vn")
    res = client.put("/api/auth/profile", headers=_hdr(tok), json={"avatar_url": avatar})
    assert res.status_code == expected_status


@pytest.mark.unit
@pytest.mark.parametrize(
    "birthday,expected_status",
    [
        ("2004-05-15", 200),
        ("2000-02-29", 200),
        ("1995-12-31", 200),
        ("", 200),
        (None, 200),
        ("2023-02-29", 400),
        ("15-05-2004", 400),
        ("2004/05/15", 400),
        ("2004-13-01", 400),
        ("not-a-date", 400),
    ],
)
def test_haidang_unit_profile_birthday_matrix(app_ctx, birthday, expected_status):
    """[UNIT - Hải Đăng] Kiểm thử định dạng ngày sinh ISO YYYY-MM-DD ở hồ sơ cá nhân."""
    _, client = app_ctx
    _mk_user("bday@raiku.vn")
    tok = _tok(client, "bday@raiku.vn")
    res = client.put("/api/auth/profile", headers=_hdr(tok), json={"birthday": birthday})
    assert res.status_code == expected_status


@pytest.mark.unit
@pytest.mark.parametrize("raw_val", ["a", "token-1", "token-2", "tiếng-việt", "x" * 100, "", "123456", "!@#$%^", "k9", "k10"])
def test_haidang_unit_oauth_digest_properties(raw_val):
    """[UNIT - Hải Đăng] Kiểm thử tính toàn vẹn hàm băm SHA-256 digest() của OAuth."""
    out = digest(raw_val)
    assert len(out) == 64
    assert all(ch in "0123456789abcdef" for ch in out)


@pytest.mark.unit
@pytest.mark.parametrize(
    "genre_val,expected_status",
    [(True, 200), (False, 200), (None, 200), ("male", 400), (1, 400), (0, 400), ([], 400), ({}, 400), ("true", 400), (1.5, 400)],
)
def test_haidang_unit_profile_genre_type_matrix(app_ctx, genre_val, expected_status):
    """[UNIT - Hải Đăng] Kiểm thử ràng buộc kiểu boolean/null cho trường genre hồ sơ."""
    _, client = app_ctx
    _mk_user("gen@raiku.vn")
    tok = _tok(client, "gen@raiku.vn")
    res = client.put("/api/auth/profile", headers=_hdr(tok), json={"genre": genre_val})
    assert res.status_code == expected_status
