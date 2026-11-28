"""AUTOMATION TESTS — Phan Nguyễn Hải Đăng — Epic 1 (100 Unit / 20 Automation)"""
import pytest
from tests.nhom5.conftest import BaseSuiteTestCase


@pytest.mark.automation
class TestAutoEpic1HaiDang(BaseSuiteTestCase):
    """[AUTOMATION - 10 tests] Phan Nguyễn Hải Đăng — Luồng Xác thực, Hồ sơ & E2E toàn hệ thống."""

    def test_a01_full_register_login_me_flow(self):
        """Kịch bản tự động: Đăng ký → Đăng nhập → Gọi /api/auth/me xác minh JWT."""
        reg = self.client.post(
            "/api/auth/register",
            json={"email": "a1@raiku.vn", "password": "Password123!", "full_name": "Đăng"},
        )
        self.assertEqual(reg.status_code, 201)
        token = self._login("a1@raiku.vn")
        me = self.client.get("/api/auth/me", headers=self._auth_header(token))
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json["email"], "a1@raiku.vn")

    def test_a02_duplicate_registration_returns_409(self):
        """Kịch bản tự động: Đăng ký trùng email bị chặn với mã 409 Conflict."""
        self._create_user("dup@raiku.vn")
        res = self.client.post("/api/auth/register", json={"email": "DUP@raiku.vn", "password": "Password123!"})
        self.assertEqual(res.status_code, 409)

    def test_a03_invalid_login_password_returns_401(self):
        """Kịch bản tự động: Đăng nhập sai mật khẩu bị từ chối với HTTP 401."""
        self._create_user("wrong@raiku.vn")
        res = self.client.post("/api/auth/login", json={"email": "wrong@raiku.vn", "password": "WrongPassword!"})
        self.assertEqual(res.status_code, 401)

    def test_a04_logout_immediately_revokes_jwt_across_endpoints(self):
        """Kịch bản tự động: Đăng xuất → Token cũ bị thu hồi, gọi lại /me và /settings đều nhận 401."""
        self._create_user("out@raiku.vn")
        token = self._login("out@raiku.vn")
        out = self.client.post("/api/auth/logout", headers=self._auth_header(token))
        self.assertEqual(out.status_code, 204)
        self.assertEqual(self.client.get("/api/auth/me", headers=self._auth_header(token)).status_code, 401)
        self.assertEqual(self.client.get("/api/settings", headers=self._auth_header(token)).status_code, 401)

    def test_a05_profile_update_persists_and_blocks_xss_avatar(self):
        """Kịch bản tự động: Cập nhật hồ sơ hợp lệ thành công, nhưng chặn XSS javascript: ở avatar_url."""
        self._create_user("prof@raiku.vn")
        token = self._login("prof@raiku.vn")
        bad = self.client.put(
            "/api/auth/profile",
            headers=self._auth_header(token),
            json={"avatar_url": "javascript:alert(1)"},
        )
        self.assertEqual(bad.status_code, 400)
        ok = self.client.put(
            "/api/auth/profile",
            headers=self._auth_header(token),
            json={"full_name": "Hải Đăng Updated", "birthday": "2004-05-15", "genre": True},
        )
        self.assertEqual(ok.status_code, 200)
        me = self.client.get("/api/auth/me", headers=self._auth_header(token))
        self.assertEqual(me.json["full_name"], "Hải Đăng Updated")
        self.assertEqual(me.json["birthday"], "2004-05-15")

    def test_a06_legacy_profile_blueprint_get_and_put(self):
        """Kịch bản tự động: Kiểm thử route /api/profile GET & PUT đồng bộ với bảng Profile."""
        self._create_user("legp@raiku.vn", full_name="Old Name")
        token = self._login("legp@raiku.vn")
        r_get = self.client.get("/api/profile", headers=self._auth_header(token))
        self.assertEqual(r_get.status_code, 200)
        self.assertEqual(r_get.json["full_name"], "Old Name")
        r_put = self.client.put("/api/profile", headers=self._auth_header(token), json={"full_name": "New Name"})
        self.assertEqual(r_put.status_code, 200)
        self.assertEqual(self.client.get("/api/profile", headers=self._auth_header(token)).json["full_name"], "New Name")

    def test_a07_password_change_invalidates_old_and_allows_new(self):
        """Kịch bản tự động: Đổi mật khẩu → Mật khẩu cũ không đăng nhập được, mật khẩu mới thành công."""
        self._create_user("pwd@raiku.vn", password="OldPassword123!")
        token = self._login("pwd@raiku.vn", "OldPassword123!")
        chg = self.client.put(
            "/api/auth/password",
            headers=self._auth_header(token),
            json={"current_password": "OldPassword123!", "password": "NewPassword456!"},
        )
        self.assertEqual(chg.status_code, 200)
        self.assertEqual(
            self.client.post("/api/auth/login", json={"email": "pwd@raiku.vn", "password": "OldPassword123!"}).status_code,
            401,
        )
        self.assertEqual(
            self.client.post("/api/auth/login", json={"email": "pwd@raiku.vn", "password": "NewPassword456!"}).status_code,
            200,
        )

    def test_a08_password_change_rejects_wrong_current_password(self):
        """Kịch bản tự động: Đổi mật khẩu sai mật khẩu hiện tại bị từ chối với HTTP 400."""
        self._create_user("pwd2@raiku.vn", password="OldPassword123!")
        token = self._login("pwd2@raiku.vn", "OldPassword123!")
        res = self.client.put(
            "/api/auth/password",
            headers=self._auth_header(token),
            json={"current_password": "WrongOldPassword!", "password": "NewPassword456!"},
        )
        self.assertEqual(res.status_code, 400)

    def test_a09_forgot_password_disabled_returns_404(self):
        """Kịch bản tự động: Quên mật khẩu khi tắt PASSWORD_RESET_ENABLED trả 404 an toàn."""
        res = self.client.post("/api/auth/forgot-password", json={"email": "anyone@raiku.vn"})
        self.assertEqual(res.status_code, 404)

    def test_a10_cross_epic_e2e_admin_publish_to_reader_interact(self):
        """Kịch bản Automation E2E xuyên suốt 5 Epics: Admin upload/xuất bản → Reader đọc/theo dõi/bình luận/đánh giá → Logout."""
        self._create_user("admin-e2e@raiku.vn", role="admin")
        admin_tok = self._login("admin-e2e@raiku.vn")
        cover_url = self._upload_sample_image(admin_tok, "cover.png")
        page_url = self._upload_sample_image(admin_tok, "page1.png")

        created = self.client.post(
            "/api/admin/mangas",
            headers=self._auth_header(admin_tok),
            json={"title": "E2E Manga", "author": "Nhóm 5", "genres": "Action, Fantasy", "status": "Ongoing"},
        )
        self.assertEqual(created.status_code, 201)
        mid = created.json["id"]

        chap = self.client.post(
            f"/api/admin/mangas/{mid}/chapters",
            headers=self._auth_header(admin_tok),
            json={"title": "Chương 1", "chapter_number": 1},
        )
        cid = chap.json["id"]
        self.assertEqual(
            self.client.put(
                f"/api/admin/chapters/{cid}",
                headers=self._auth_header(admin_tok),
                json={"version": chap.json["version"], "images": [{"image_url": page_url}], "published": True},
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(
                f"/api/admin/mangas/{mid}",
                headers=self._auth_header(admin_tok),
                json={"version": created.json["version"], "cover_image_url": cover_url, "published": True},
            ).status_code,
            200,
        )

        self._create_user("reader-e2e@raiku.vn")
        r_tok = self._login("reader-e2e@raiku.vn")
        self.assertEqual(self.client.get(f"/api/manga/{mid}").status_code, 200)
        self.assertEqual(
            self.client.put(f"/api/library/follow/{mid}", headers=self._auth_header(r_tok), json={"followed": True}).status_code,
            200,
        )
        self.assertEqual(
            self.client.put(f"/api/manga/{mid}/rating", headers=self._auth_header(r_tok), json={"score": 5}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(f"/api/manga/{mid}/comments", headers=self._auth_header(r_tok), json={"body": "Rất hay!"}).status_code,
            201,
        )
        self.assertEqual(self.client.post("/api/auth/logout", headers=self._auth_header(r_tok)).status_code, 204)


@pytest.mark.automation
@pytest.mark.parametrize(
    "endpoint,method,headers,expected_status",
    [
        ("/api/auth/me", "GET", {}, 401),
        ("/api/auth/me", "GET", {"Authorization": "Bearer invalid.jwt.token"}, 422),
        ("/api/auth/profile", "PUT", {}, 401),
        ("/api/auth/password", "PUT", {}, 401),
        ("/api/auth/logout", "POST", {}, 401),
        ("/api/profile", "GET", {}, 401),
        ("/api/profile", "PUT", {}, 401),
        ("/api/settings", "GET", {}, 401),
        ("/api/notifications", "GET", {}, 401),
        ("/api/admin/dashboard", "GET", {}, 401),
    ],
)
def test_haidang_auto_jwt_protection_matrix(app_ctx, endpoint, method, headers, expected_status):
    """[AUTOMATION - Hải Đăng] Xác minh tự động toàn bộ endpoint bảo mật từ chối request không có/sai JWT."""
    _, client = app_ctx
    fn = getattr(client, method.lower())
    res = fn(endpoint, headers=headers, json={} if method != "GET" else None)
    assert res.status_code == expected_status
