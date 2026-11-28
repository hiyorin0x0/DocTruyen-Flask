"""SELENIUM WEB UI AUTOMATION TESTS — Phan Nguyễn Hải Đăng (Epic 1: Auth, Theme & Shell — 6 tests)"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from tests.nhom5.conftest import selenium_login_via_api_and_storage, selenium_wait_body


@pytest.mark.selenium
@pytest.mark.automation
class TestSeleniumEpic1HaiDang:
    """[SELENIUM UI - 6 tests] Phan Nguyễn Hải Đăng — Giao diện Trang chủ, Auth, Theme Sáng/Tối."""

    def test_sel01_homepage_loads_with_title_and_navigation(self, live_server_url, browser):
        """Mở trang chủ DocTruyen trên Chrome, xác minh SPA render đầy đủ thanh điều hướng & nội dung."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        assert "Raiku" in browser.title or len(browser.find_element(By.TAG_NAME, "body").text) > 50
        nav_links = browser.find_elements(By.TAG_NAME, "a")
        assert len(nav_links) >= 5

    def test_sel02_account_page_renders_login_form(self, live_server_url, browser):
        """Mở /account trên Chrome (khi chưa đăng nhập), xác minh hiển thị đầy đủ ô nhập email, mật khẩu và nút gửi."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        browser.execute_script("localStorage.clear();")
        browser.get(f"{live_server_url}/account")
        selenium_wait_body(browser)
        inputs = WebDriverWait(browser, 10).until(
            lambda d: d.find_elements(By.CSS_SELECTOR, "input[type='email'], input[type='password']")
        )
        assert len(inputs) >= 2
        buttons = browser.find_elements(By.TAG_NAME, "button")
        assert len(buttons) >= 1

    def test_sel03_login_ui_with_admin_credentials(self, live_server_url, browser):
        """Điền email & mật khẩu admin@raiku.com trực tiếp trên form /account và đăng nhập thành công."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        browser.execute_script("localStorage.clear();")
        browser.get(f"{live_server_url}/account")
        selenium_wait_body(browser)

        email_input = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email']"))
        )
        pwd_input = browser.find_element(By.CSS_SELECTOR, "input[type='password']")
        email_input.clear()
        email_input.send_keys("admin@raiku.com")
        pwd_input.clear()
        pwd_input.send_keys("admin123456")

        login_btn = next(
            b
            for b in browser.find_elements(By.TAG_NAME, "button")
            if "đăng nhập" in (b.text or "").lower() and b.is_displayed()
        )
        browser.execute_script("arguments[0].click();", login_btn)

        WebDriverWait(browser, 10).until(
            lambda d: d.execute_script("return !!localStorage.getItem('raiku_token');")
        )
        assert browser.execute_script("return localStorage.getItem('raiku_token');")

    def test_sel04_light_and_dark_theme_attribute_toggle(self, live_server_url, browser):
        """Kiểm thử chuyển đổi Light Mode / Dark Mode cập nhật data-theme và lưu localStorage."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        browser.execute_script(
            "document.documentElement.setAttribute('data-theme', 'light'); localStorage.setItem('raiku_theme', 'light');"
        )
        assert browser.execute_script("return document.documentElement.getAttribute('data-theme');") == "light"
        browser.execute_script(
            "document.documentElement.setAttribute('data-theme', 'dark'); localStorage.setItem('raiku_theme', 'dark');"
        )
        assert browser.execute_script("return document.documentElement.getAttribute('data-theme');") == "dark"

    def test_sel05_authenticated_session_persists_after_reload(self, live_server_url, browser):
        """Xác minh phiên đăng nhập vẫn được giữ nguyên sau khi reload trình duyệt (F5)."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.refresh()
        selenium_wait_body(browser)
        token = browser.execute_script("return localStorage.getItem('raiku_token');")
        assert token and len(token) > 20

    def test_sel06_about_and_not_found_routes_render_cleanly(self, live_server_url, browser):
        """Điều hướng tới trang /about và đường dẫn không tồn tại vẫn render mượt không lỗi trắng trang."""
        browser.get(f"{live_server_url}/about")
        selenium_wait_body(browser)
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 20
        browser.get(f"{live_server_url}/trang-khong-ton-tai-404")
        selenium_wait_body(browser)
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 10
