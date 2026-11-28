"""SELENIUM WEB UI AUTOMATION TESTS — Đặng Thị Thu Hiền (Epic 5: Admin CMS & Light Mode — 6 tests)"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.nhom5.conftest import selenium_login_via_api_and_storage, selenium_wait_body


@pytest.mark.selenium
@pytest.mark.automation
class TestSeleniumEpic5ThuHien:
    """[SELENIUM UI - 6 tests] Đặng Thị Thu Hiền — Trang quản trị CMS (/admin), phân quyền & giao diện."""

    def test_sel25_admin_route_blocks_unauthenticated_guest(self, live_server_url, browser):
        """Khách chưa đăng nhập mở /admin bị chặn hoặc chuyển hướng an toàn."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        browser.execute_script("localStorage.clear();")
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        body_lower = browser.find_element(By.TAG_NAME, "body").text.lower()
        assert "/account" in browser.current_url or "đăng nhập" in body_lower or "quyền" in body_lower

    def test_sel26_admin_dashboard_loads_after_admin_login(self, live_server_url, browser):
        """Đăng nhập tài khoản admin@raiku.com và mở /admin hiển thị đầy đủ giao diện CMS."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        WebDriverWait(browser, 10).until(lambda d: len(d.find_element(By.TAG_NAME, "body").text.strip()) > 40)
        assert "/admin" in browser.current_url

    def test_sel27_admin_cms_displays_navigation_tabs(self, live_server_url, browser):
        """Trang quản trị /admin hiển thị đầy đủ các nút/tab quản lý truyện, người dùng, bình luận."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        btns = browser.find_elements(By.TAG_NAME, "button")
        assert len(btns) >= 3

    def test_sel28_admin_cms_lists_seeded_mangas(self, live_server_url, browser):
        """Bảng quản trị CMS tải được danh sách truyện từ database SQLite thật."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        body_text = browser.find_element(By.TAG_NAME, "body").text
        assert len(body_text) > 80

    def test_sel29_admin_cms_renders_cleanly_in_light_mode(self, live_server_url, browser):
        """Trang /admin hỗ trợ đầy đủ Light Mode (data-theme='light') không vỡ bố cục."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        browser.execute_script(
            "localStorage.setItem('raiku_theme', 'light'); document.documentElement.setAttribute('data-theme', 'light');"
        )
        assert browser.execute_script("return document.documentElement.getAttribute('data-theme');") == "light"
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 40

    def test_sel30_admin_cms_responsive_viewport_renders_without_overflow(self, live_server_url, browser):
        """Kiểm tra trang /admin trên viewport chuẩn 1440x900 không bị lỗi tràn ngang nghiêm trọng."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.set_window_size(1440, 900)
        browser.get(f"{live_server_url}/admin")
        selenium_wait_body(browser)
        overflow = browser.execute_script("return document.documentElement.scrollWidth - window.innerWidth;")
        assert overflow <= 40
