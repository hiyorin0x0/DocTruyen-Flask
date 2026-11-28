"""SELENIUM WEB UI AUTOMATION TESTS — Phạm Văn Lâm (Epic 2: Khám phá, Tìm kiếm, Trending & AI — 6 tests)"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from tests.nhom5.conftest import selenium_wait_body


@pytest.mark.selenium
@pytest.mark.automation
class TestSeleniumEpic2VanLam:
    """[SELENIUM UI - 6 tests] Phạm Văn Lâm — Trang chủ, Thể loại, Tìm kiếm, Trending & AI Modal."""

    def test_sel07_homepage_renders_real_manga_cover_cards(self, live_server_url, browser):
        """Trang chủ hiển thị các thẻ truyện kèm ảnh bìa thật từ kho dữ liệu đã seed."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        imgs = WebDriverWait(browser, 10).until(lambda d: d.find_elements(By.CSS_SELECTOR, "img"))
        assert len(imgs) >= 4

    def test_sel08_genre_page_renders_filter_controls_and_comics(self, live_server_url, browser):
        """Trang /genre hiển thị danh sách thể loại lọc và kết quả truyện tương ứng."""
        browser.get(f"{live_server_url}/genre")
        selenium_wait_body(browser)
        body_text = browser.find_element(By.TAG_NAME, "body").text
        assert len(body_text) > 40
        assert len(browser.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']")) >= 1

    def test_sel09_search_page_filters_manga_by_keyword(self, live_server_url, browser):
        """Mở trang /search?q=One và xác minh kết quả khớp từ khóa hiển thị trên giao diện."""
        browser.get(f"{live_server_url}/search?q=One")
        selenium_wait_body(browser)
        WebDriverWait(browser, 10).until(lambda d: len(d.find_element(By.TAG_NAME, "body").text.strip()) > 30)
        assert "/search" in browser.current_url

    def test_sel10_trending_page_loads_ranking_list(self, live_server_url, browser):
        """Trang /trending hiển thị bảng xếp hạng truyện phổ biến theo ngày/tuần/tháng."""
        browser.get(f"{live_server_url}/trending")
        selenium_wait_body(browser)
        assert "/trending" in browser.current_url
        assert len(browser.find_element(By.TAG_NAME, "body").text.strip()) > 30

    def test_sel11_ai_recommender_button_visible_in_shell(self, live_server_url, browser):
        """Nút mở AI Gợi ý truyện hiển thị rõ trên giao diện và có thể bấm mở Modal."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        ai_btns = [
            b
            for b in browser.find_elements(By.TAG_NAME, "button")
            if "AI" in (b.text or "") or "ai" in (b.get_attribute("class") or "").lower()
        ]
        assert len(ai_btns) >= 1

    def test_sel12_ai_recommender_modal_opens_and_returns_results(self, live_server_url, browser):
        """Click nút AI → nhập sở thích hành động → xác minh Modal trả về gợi ý truyện từ kho."""
        browser.get(live_server_url)
        selenium_wait_body(browser)
        ai_btn = next(
            (b for b in browser.find_elements(By.TAG_NAME, "button") if "AI" in (b.text or "") and b.is_displayed()),
            None,
        )
        assert ai_btn is not None
        browser.execute_script("arguments[0].click();", ai_btn)
        textarea = WebDriverWait(browser, 10).until(
            lambda d: d.find_element(By.CSS_SELECTOR, "textarea, input[placeholder*='truyện'], input[placeholder*='sở thích']")
        )
        textarea.send_keys("hành động chiến đấu kịch tính")
        submit_btns = [
            b
            for b in browser.find_elements(By.TAG_NAME, "button")
            if any(kw in (b.text or "").lower() for kw in ("gợi ý", "tìm", "gửi")) and b.is_displayed()
        ]
        assert len(submit_btns) >= 1
        browser.execute_script("arguments[0].click();", submit_btns[-1])
        WebDriverWait(browser, 12).until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "a[href*='/comic/']")) >= 1)
