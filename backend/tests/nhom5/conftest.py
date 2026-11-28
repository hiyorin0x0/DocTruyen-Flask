"""Shared fixtures & base helpers for Nhóm 5 modular test suite."""
import io
import unittest
from PIL import Image
import pytest
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import (
    Chapter,
    ChapterImage,
    ChapterPublication,
    Manga,
    MangaPublication,
    Profile,
    StaffRole,
    User,
)


class SuiteConfig:
    TESTING = True
    SECRET_KEY = "nhom5-comprehensive-test-secret"
    JWT_SECRET_KEY = "nhom5-comprehensive-jwt-secret-key-32-bytes"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    OAUTH_ENABLED = False
    PASSWORD_RESET_ENABLED = False
    SMTP_HOST = ""
    FRONTEND_URL = "http://localhost:4200"


class BaseSuiteTestCase(unittest.TestCase):
    """Lớp cơ sở dùng SQLite in-memory cô lập cho từng test case."""

    def setUp(self):
        self.app = create_app(SuiteConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _create_user(self, email="user@raiku.vn", password="Password123!", full_name="Người Dùng", role=None):
        user = User(email=email.lower(), password_hash=generate_password_hash(password))
        user.profile = Profile(full_name=full_name)
        db.session.add(user)
        db.session.flush()
        if role:
            db.session.add(StaffRole(user_id=user.id, role=role))
        db.session.commit()
        return user

    def _login(self, email="user@raiku.vn", password="Password123!"):
        res = self.client.post("/api/auth/login", json={"email": email, "password": password})
        self.assertEqual(res.status_code, 200, res.get_data(as_text=True))
        return res.json["access_token"]

    def _auth_header(self, token):
        return {"Authorization": f"Bearer {token}"}

    def _seed_manga(
        self,
        manga_id="manga-1",
        title="Frieren: Pháp Sư Tiễn Táng",
        author="Kanehito Yamada",
        genres="Fantasy, Adventure, Drama",
        status="Ongoing",
        published=True,
        archived=False,
        chapters_count=2,
        pages_per_chapter=3,
    ):
        manga = Manga(
            id=manga_id,
            title=title,
            author=author,
            description=f"Mô tả chi tiết cho {title}",
            genres=genres,
            status=status,
            cover_image_url="/assets/cover-demo.webp",
        )
        db.session.add(manga)
        db.session.add(MangaPublication(manga_id=manga_id, published=published, archived=archived, version=1))
        for idx in range(1, chapters_count + 1):
            chap_id = f"{manga_id}-ch-{idx}"
            chap = Chapter(id=chap_id, manga_id=manga_id, title=f"Chương {idx}", chapter_number=float(idx))
            db.session.add(chap)
            db.session.add(ChapterPublication(chapter_id=chap_id, published=True, archived=False, version=1))
            for p in range(1, pages_per_chapter + 1):
                db.session.add(
                    ChapterImage(chapter_id=chap_id, image_url=f"/assets/{chap_id}-p{p}.webp", page_number=p)
                )
        db.session.commit()
        return manga

    def _make_png_bytes(self, color=(240, 128, 180), size=(32, 32)):
        buf = io.BytesIO()
        Image.new("RGB", size, color=color).save(buf, format="PNG")
        return buf.getvalue()

    def _upload_sample_image(self, admin_token, filename="sample.png"):
        png = self._make_png_bytes()
        res = self.client.post(
            "/api/admin/media",
            headers=self._auth_header(admin_token),
            data={"files": (io.BytesIO(png), filename)},
            content_type="multipart/form-data",
        )
        self.assertEqual(res.status_code, 201, res.get_data(as_text=True))
        return res.json["data"][0]["url"]


@pytest.fixture
def app_ctx():
    app = create_app(SuiteConfig)
    ctx = app.app_context()
    ctx.push()
    db.create_all()
    yield app, app.test_client()
    db.session.remove()
    db.drop_all()
    ctx.pop()


def mk_user(email, password="Password123!", full_name="Member", role=None):
    u = User(email=email.lower(), password_hash=generate_password_hash(password))
    u.profile = Profile(full_name=full_name)
    db.session.add(u)
    db.session.flush()
    if role:
        db.session.add(StaffRole(user_id=u.id, role=role))
    db.session.commit()
    return u


def login_token(client, email, password="Password123!"):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json["access_token"]


def auth_hdr(token):
    return {"Authorization": f"Bearer {token}"}


def seed_manga(mid="m-p1", title="Solo Leveling", genres="Action, Fantasy", status="Ongoing", published=True, archived=False, chapters=2, pages=3):
    m = Manga(id=mid, title=title, author="Author", description=f"Desc {title}", genres=genres, status=status, cover_image_url="/assets/c.webp")
    db.session.add(m)
    db.session.add(MangaPublication(manga_id=mid, published=published, archived=archived, version=1))
    for i in range(1, chapters + 1):
        cid = f"{mid}-ch-{i}"
        db.session.add(Chapter(id=cid, manga_id=mid, title=f"Chương {i}", chapter_number=float(i)))
        db.session.add(ChapterPublication(chapter_id=cid, published=True, archived=False, version=1))
        for p in range(1, pages + 1):
            db.session.add(ChapterImage(chapter_id=cid, image_url=f"/assets/{cid}-p{p}.webp", page_number=p))
    db.session.commit()
    return m


# ==============================================================================
# SELENIUM WEBDRIVER LIVE-SERVER & BROWSER FIXTURES (Dùng chung cho 5 thành viên)
# ==============================================================================
import os
import socket
import threading
import time


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def live_server_url():
    """Khởi động Flask server thật (phục vụ Angular build + SQLite instance/app.db) trên cổng trống."""
    from werkzeug.serving import make_server

    app = create_app()
    port = _free_port()
    server = make_server("127.0.0.1", port, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}"
    yield url
    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture(scope="session")
def browser():
    """Mở trình duyệt Google Chrome thật qua Selenium 4 + ChromeDriver (Service).
    Mặc định chạy headless nhanh; đặt SELENIUM_HEADED=1 (hoặc chạy run_selenium_chrome.py) để hiện cửa sổ Chrome trực tiếp."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    opts = Options()
    if os.environ.get("SELENIUM_HEADED") != "1":
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    service = Service()  # Selenium Manager tự động quản lý chromedriver khớp phiên bản Chrome trên máy
    driver = webdriver.Chrome(service=service, options=opts)
    driver.implicitly_wait(4)
    yield driver
    driver.quit()


def selenium_wait_body(driver, timeout=10):
    """Chờ Angular SPA render nội dung thực trên trang."""
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait

    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
        and len(d.find_element(By.TAG_NAME, "body").text.strip()) > 0
    )


def selenium_login_via_api_and_storage(driver, base_url, email, password):
    """Đăng nhập nhanh qua API rồi đồng bộ JWT vào localStorage trình duyệt để test UI có xác thực."""
    import json as _json
    import urllib.request

    req = urllib.request.Request(
        f"{base_url}/api/auth/login",
        data=_json.dumps({"email": email, "password": password}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        payload = _json.loads(resp.read().decode("utf-8"))
    token = payload["access_token"]
    user = payload["user"]
    driver.get(base_url)
    selenium_wait_body(driver)
    driver.execute_script(
        """
        localStorage.setItem('raiku_token', arguments[0]);
        localStorage.setItem('raiku_user', JSON.stringify(arguments[1]));
        """,
        token,
        user,
    )
    return token, user
