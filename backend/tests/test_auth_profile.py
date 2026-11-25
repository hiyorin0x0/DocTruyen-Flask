"""Unit & Integration Tests for Epic 1: Tài khoản & Xác thực (PTPMCN-7 .. PTPMCN-13)."""
import unittest
from app import create_app, db
from app.models import User, Profile


class AuthTestConfig:
    TESTING = True
    SECRET_KEY = "auth-unit-test-secret"
    JWT_SECRET_KEY = "auth-unit-test-jwt-secret-key-at-least-32-chars"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    OAUTH_ENABLED = False
    PASSWORD_RESET_ENABLED = False
    SMTP_HOST = ""
    FRONTEND_URL = "http://localhost:4200"


class TestAuthAndProfile(unittest.TestCase):
    """Covers Jira Stories PTPMCN-7 through PTPMCN-13."""

    def setUp(self):
        self.app = create_app(AuthTestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _register_and_login(self, email="reader1@doctruyen.test", password="Password123!", full_name="Hải Đăng"):
        reg = self.client.post(
            "/api/auth/register",
            json={"email": email, "password": password, "full_name": full_name},
        )
        self.assertEqual(reg.status_code, 201)
        login = self.client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        self.assertEqual(login.status_code, 200)
        return login.json["access_token"], login.json["user"]

    # PTPMCN-7: Đăng ký tài khoản
    def test_ptpmcn_7_register_success_and_validation(self):
        res = self.client.post(
            "/api/auth/register",
            json={"email": "newuser@example.com", "password": "strongpassword", "full_name": "Độc Giả Mới"},
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(User.query.filter_by(email="newuser@example.com").count(), 1)

        # Duplicate email -> 409
        dup = self.client.post(
            "/api/auth/register",
            json={"email": "NEWUSER@example.com", "password": "strongpassword"},
        )
        self.assertEqual(dup.status_code, 409)

        # Invalid email / short password -> 400
        self.assertEqual(
            self.client.post("/api/auth/register", json={"email": "not-an-email", "password": "strongpassword"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post("/api/auth/register", json={"email": "short@example.com", "password": "123"}).status_code,
            400,
        )

    # PTPMCN-8: Đăng nhập
    def test_ptpmcn_8_login_valid_and_invalid_credentials(self):
        token, user = self._register_and_login()
        self.assertTrue(token)
        self.assertEqual(user["email"], "reader1@doctruyen.test")
        self.assertEqual(user["role"], "reader")

        # Wrong password -> 401
        wrong = self.client.post(
            "/api/auth/login",
            json={"email": "reader1@doctruyen.test", "password": "wrong-password"},
        )
        self.assertEqual(wrong.status_code, 401)

        # Non-existent email -> 401
        missing = self.client.post(
            "/api/auth/login",
            json={"email": "ghost@doctruyen.test", "password": "Password123!"},
        )
        self.assertEqual(missing.status_code, 401)

    # PTPMCN-9: Đăng xuất (JWT revocation)
    def test_ptpmcn_9_logout_revokes_token(self):
        token, _ = self._register_and_login()
        headers = {"Authorization": f"Bearer {token}"}

        self.assertEqual(self.client.get("/api/auth/me", headers=headers).status_code, 200)
        out = self.client.post("/api/auth/logout", headers=headers)
        self.assertEqual(out.status_code, 204)

        # Revoked token can no longer access protected endpoints
        self.assertEqual(self.client.get("/api/auth/me", headers=headers).status_code, 401)

    # PTPMCN-10: Quên mật khẩu (disabled by default when SMTP not configured)
    def test_ptpmcn_10_forgot_password_disabled_default(self):
        res = self.client.post("/api/auth/forgot-password", json={"email": "reader1@doctruyen.test"})
        self.assertEqual(res.status_code, 404)

    # PTPMCN-11: Xem hồ sơ cá nhân
    def test_ptpmcn_11_view_profile_me_and_alias(self):
        token, _ = self._register_and_login(full_name="Phan Hải Đăng")
        headers = {"Authorization": f"Bearer {token}"}

        me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json["full_name"], "Phan Hải Đăng")
        self.assertEqual(me.json["email"], "reader1@doctruyen.test")

        # Unauthenticated -> 401
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    # PTPMCN-12: Cập nhật hồ sơ cá nhân
    def test_ptpmcn_12_update_profile_validation_and_persistence(self):
        token, _ = self._register_and_login()
        headers = {"Authorization": f"Bearer {token}"}

        updated = self.client.put(
            "/api/auth/profile",
            headers=headers,
            json={
                "full_name": "Hải Đăng Updated",
                "avatar_url": "/assets/avatar_login.webp",
                "genre": True,
                "birthday": "2004-05-15",
            },
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json["full_name"], "Hải Đăng Updated")
        self.assertEqual(updated.json["birthday"], "2004-05-15")
        self.assertTrue(updated.json["genre"])

        # Reject invalid avatar URL scheme (XSS protection)
        bad_avatar = self.client.put(
            "/api/auth/profile",
            headers=headers,
            json={"avatar_url": "javascript:alert(1)"},
        )
        self.assertEqual(bad_avatar.status_code, 400)

        # Reject invalid birthday format
        bad_date = self.client.put(
            "/api/auth/profile",
            headers=headers,
            json={"birthday": "15/05/2004"},
        )
        self.assertEqual(bad_date.status_code, 400)

    # PTPMCN-13: Đổi mật khẩu
    def test_ptpmcn_13_change_password_and_relogin(self):
        token, _ = self._register_and_login(password="OldPassword123")
        headers = {"Authorization": f"Bearer {token}"}

        # Wrong current password -> 400
        bad = self.client.put(
            "/api/auth/password",
            headers=headers,
            json={"current_password": "WrongPassword", "password": "NewPassword456"},
        )
        self.assertEqual(bad.status_code, 400)

        # Valid password change -> 200
        ok = self.client.put(
            "/api/auth/password",
            headers=headers,
            json={"current_password": "OldPassword123", "password": "NewPassword456"},
        )
        self.assertEqual(ok.status_code, 200)

        # Old password fails, new password succeeds
        self.assertEqual(
            self.client.post("/api/auth/login", json={"email": "reader1@doctruyen.test", "password": "OldPassword123"}).status_code,
            401,
        )
        self.assertEqual(
            self.client.post("/api/auth/login", json={"email": "reader1@doctruyen.test", "password": "NewPassword456"}).status_code,
            200,
        )


if __name__ == "__main__":
    unittest.main()
