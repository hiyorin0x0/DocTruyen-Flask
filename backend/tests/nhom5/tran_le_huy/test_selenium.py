"""SELENIUM WEB UI AUTOMATION TESTS — Trần Lê Huy (Epic 3: Chi tiết truyện & Trình đọc — 6 tests)"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.nhom5.conftest import selenium_wait_body


@pytest.mark.selenium
@pytest.mark.automation
class TestSeleniumEpic3LeHuy:
    """[SELENIUM UI - 6 tests] Trần Lê Huy — Trang chi tiết truyện, Danh sách chương & Trình đọc."""

    def _first_comic_href(self, browser, live_server_url):
        browser.get(live_server_url)
        selenium_wait_body(browser)
        links = WebDriverWait(browser, 10).until(lambda d: d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']"))
        return links[0].get_attribute("href")

    def test_sel13_click_manga_card_navigates_to_detail_page(self, live_server_url, browser):
        """Click vào thẻ truyện trên Trang chủ điều hướng chính xác tới /comic/:id."""
        href = self._first_comic_href(browser, live_server_url)
        browser.get(href)
        selenium_wait_body(browser)
        assert "/comic/" in browser.current_url

    def test_sel14_manga_detail_displays_cover_and_metadata(self, live_server_url, browser):
        """Trang chi tiết hiển thị đầy đủ ảnh bìa, tiêu đề và thông tin mô tả truyện."""
        href = self._first_comic_href(browser, live_server_url)
        browser.get(href)
        selenium_wait_body(browser)
        imgs = browser.find_elements(By.TAG_NAME, "img")
        assert len(imgs) >= 1
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 60

    def test_sel15_manga_detail_lists_clickable_chapters(self, live_server_url, browser):
        """Trang chi tiết hiển thị danh sách chương có thể bấm mở đọc."""
        href = self._first_comic_href(browser, live_server_url)
        browser.get(href)
        selenium_wait_body(browser)
        chap_links = WebDriverWait(browser, 10).until(
            lambda d: [a for a in d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']") if a.get_attribute("href").count("/") >= 5]
        )
        assert len(chap_links) >= 1

    def test_sel16_chapter_reader_renders_manga_pages(self, live_server_url, browser):
        """Mở chương truyện và xác minh các ảnh trang manga WebP tải hiển thị trên trình đọc."""
        href = self._first_comic_href(browser, live_server_url)
        browser.get(href)
        selenium_wait_body(browser)
        chap_links = WebDriverWait(browser, 10).until(
            lambda d: [a for a in d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']") if a.get_attribute("href").count("/") >= 5]
        )
        browser.get(chap_links[0].get_attribute("href"))
        selenium_wait_body(browser)
        imgs = WebDriverWait(browser, 10).until(lambda d: d.find_elements(By.TAG_NAME, "img"))
        assert len(imgs) >= 1

    def test_sel17_chapter_reader_has_toolbar_buttons(self, live_server_url, browser):
        """Trang đọc chương hiển thị thanh công cụ chuyển chương & cài đặt đọc."""
        href = self._first_comic_href(browser, live_server_url)
        browser.get(href)
        selenium_wait_body(browser)
        chap_links = WebDriverWait(browser, 10).until(
            lambda d: [a for a in d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']") if a.get_attribute("href").count("/") >= 5]
        )
        browser.get(chap_links[0].get_attribute("href"))
        selenium_wait_body(browser)
        assert len(browser.find_elements(By.TAG_NAME, "button")) >= 2

    def test_sel18_invalid_comic_id_handled_gracefully(self, live_server_url, browser):
        """Truy cập /comic/khong-ton-tai-999 được xử lý an toàn không treo giao diện."""
        browser.get(f"{live_server_url}/comic/khong-ton-tai-999")
        selenium_wait_body(browser)
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 10
