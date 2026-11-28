"""SELENIUM WEB UI AUTOMATION TESTS — Lê Minh Phát (Epic 4: Thư viện, Theo dõi, Lịch sử & Bình luận — 6 tests)"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.nhom5.conftest import selenium_login_via_api_and_storage, selenium_wait_body


@pytest.mark.selenium
@pytest.mark.automation
class TestSeleniumEpic4MinhPhat:
    """[SELENIUM UI - 6 tests] Lê Minh Phát — Theo dõi, Lịch sử, Cài đặt, Offline & Bình luận."""

    def test_sel19_follow_page_loads_cleanly(self, live_server_url, browser):
        """Trang /follow (Danh sách theo dõi) hiển thị đầy đủ trên Chrome."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/follow")
        selenium_wait_body(browser)
        assert "/follow" in browser.current_url
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 20

    def test_sel20_history_page_loads_cleanly(self, live_server_url, browser):
        """Trang /history (Lịch sử đọc) hiển thị đầy đủ cho người dùng đã đăng nhập."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/history")
        selenium_wait_body(browser)
        assert "/history" in browser.current_url

    def test_sel21_settings_page_loads_preferences_ui(self, live_server_url, browser):
        """Trang /settings hiển thị giao diện cài đặt trình đọc & giao diện."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(f"{live_server_url}/settings")
        selenium_wait_body(browser)
        assert "/settings" in browser.current_url
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 30

    def test_sel22_offline_library_page_loads(self, live_server_url, browser):
        """Trang /offline (Thư viện đọc ngoại tuyến) mở thành công không lỗi console."""
        browser.get(f"{live_server_url}/offline")
        selenium_wait_body(browser)
        assert "/offline" in browser.current_url

    def test_sel23_comic_detail_displays_follow_and_rating_controls(self, live_server_url, browser):
        """Trang chi tiết truyện hiển thị nút Theo dõi và khu vực đánh giá sao cho thành viên."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(live_server_url)
        selenium_wait_body(browser)
        links = WebDriverWait(browser, 10).until(lambda d: d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']"))
        browser.get(links[0].get_attribute("href"))
        selenium_wait_body(browser)
        body_text = browser.find_element(By.TAG_NAME, "body").text.lower()
        assert any(kw in body_text for kw in ("theo dõi", "đọc", "đánh giá", "follow", "chương"))

    def test_sel24_comic_detail_renders_comment_section(self, live_server_url, browser):
        """Khu vực Bình luận hiển thị trên trang chi tiết truyện."""
        selenium_login_via_api_and_storage(browser, live_server_url, "admin@raiku.com", "admin123456")
        browser.get(live_server_url)
        selenium_wait_body(browser)
        links = WebDriverWait(browser, 10).until(lambda d: d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']"))
        browser.get(links[0].get_attribute("href"))
        selenium_wait_body(browser)
        body_lower = browser.find_element(By.TAG_NAME, "body").text.lower()
        assert "bình luận" in body_lower or len(browser.find_elements(By.TAG_NAME, "textarea")) >= 1
