"""UNIT TESTS — Lê Minh Phát — Epic 4 (55 Unit / 25 Automation)"""
from datetime import date
import pytest
from app import db
from app.models import (
    NotificationRead,
    ReadEvent,
)
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    auth_hdr as _hdr,
    login_token as _tok,
    mk_user as _mk_user,
    seed_manga as _seed,
)


@pytest.mark.unit
class TestUnitEpic4MinhPhat(BaseSuiteTestCase):
    """[UNIT - 20 tests] Lê Minh Phát — Epic 4: Thư viện cá nhân, Theo dõi, Lịch sử, Bình luận & Đánh giá."""

    def test_u61_follow_legacy_post_requires_manga_id(self):
        """POST /api/follow trả 400 khi thiếu trường manga_id."""
        self._create_user("p1@raiku.vn")
        token = self._login("p1@raiku.vn")
        res = self.client.post("/api/follow", headers=self._auth_header(token), json={"manga_name": "Test"})
        self.assertEqual(res.status_code, 400)

    def test_u62_follow_legacy_rejects_duplicate_follow(self):
        """POST /api/follow trả 409 khi người dùng theo dõi trùng 1 bộ truyện."""
        self._create_user("p2@raiku.vn")
        token = self._login("p2@raiku.vn")
        r1 = self.client.post("/api/follow", headers=self._auth_header(token), json={"manga_id": "m-dup"})
        r2 = self.client.post("/api/follow", headers=self._auth_header(token), json={"manga_id": "m-dup"})
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r2.status_code, 409)

    def test_u63_follow_legacy_check_returns_boolean_state(self):
        """GET /api/follow/check/<manga_id> trả đúng is_following true/false."""
        self._create_user("p3@raiku.vn")
        token = self._login("p3@raiku.vn")
        r_before = self.client.get("/api/follow/check/m-chk", headers=self._auth_header(token))
        self.assertFalse(r_before.json["is_following"])
        self.client.post("/api/follow", headers=self._auth_header(token), json={"manga_id": "m-chk"})
        r_after = self.client.get("/api/follow/check/m-chk", headers=self._auth_header(token))
        self.assertTrue(r_after.json["is_following"])

    def test_u64_follow_legacy_delete_missing_returns_404(self):
        """DELETE /api/follow/<manga_id> trả 404 khi chưa theo dõi truyện đó."""
        self._create_user("p4@raiku.vn")
        token = self._login("p4@raiku.vn")
        res = self.client.delete("/api/follow/never-followed", headers=self._auth_header(token))
        self.assertEqual(res.status_code, 404)

    def test_u65_follow_legacy_get_returns_paginated_list(self):
        """GET /api/follow trả cấu trúc phân trang gồm data, total, pages, current_page."""
        self._create_user("p5@raiku.vn")
        token = self._login("p5@raiku.vn")
        self.client.post("/api/follow", headers=self._auth_header(token), json={"manga_id": "m-1", "manga_name": "One"})
        res = self.client.get("/api/follow", headers=self._auth_header(token))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["total"], 1)
        self.assertEqual(res.json["current_page"], 1)

    def test_u66_history_legacy_post_requires_manga_and_source_id(self):
        """POST /api/history trả 400 nếu thiếu manga_id hoặc source_id."""
        self._create_user("p6@raiku.vn")
        token = self._login("p6@raiku.vn")
        res = self.client.post("/api/history", headers=self._auth_header(token), json={"manga_id": "m-1"})
        self.assertEqual(res.status_code, 400)

    def test_u67_history_legacy_ep_read_empty_when_no_history(self):
        """GET /api/history/ep-read/<manga>/<source> trả mảng rỗng khi chưa đọc."""
        self._create_user("p7@raiku.vn")
        token = self._login("p7@raiku.vn")
        res = self.client.get("/api/history/ep-read/m-none/local", headers=self._auth_header(token))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["data"], [])

    def test_u68_history_legacy_last_read_none_when_no_history(self):
        """GET /api/history/last-read/<manga>/<source> trả data=None khi chưa đọc."""
        self._create_user("p8@raiku.vn")
        token = self._login("p8@raiku.vn")
        res = self.client.get("/api/history/last-read/m-none/local", headers=self._auth_header(token))
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(res.json["data"])

    def test_u69_library_follow_rejects_unpublished_manga(self):
        """PUT /api/library/follow/<id> trả 404 nếu truyện đang là draft."""
        self._create_user("p9@raiku.vn")
        self._seed_manga("m-hidden", published=False)
        token = self._login("p9@raiku.vn")
        res = self.client.put("/api/library/follow/m-hidden", headers=self._auth_header(token), json={"followed": True})
        self.assertEqual(res.status_code, 404)

    def test_u70_library_history_rejects_negative_page(self):
        """PUT /api/library/history/<id> từ chối số trang âm < 0 (PTPMCN-54)."""
        self._create_user("p10@raiku.vn")
        self._seed_manga("m-pg", chapters_count=1, pages_per_chapter=3)
        token = self._login("p10@raiku.vn")
        res = self.client.put(
            "/api/library/history/m-pg",
            headers=self._auth_header(token),
            json={"chapterId": "m-pg-ch-1", "page": -1},
        )
        self.assertEqual(res.status_code, 400)

    def test_u71_library_history_rejects_page_exceeding_total(self):
        """PUT /api/library/history/<id> từ chối số trang vượt tổng số trang thực tế."""
        self._create_user("p11@raiku.vn")
        self._seed_manga("m-pg2", chapters_count=1, pages_per_chapter=3)
        token = self._login("p11@raiku.vn")
        res = self.client.put(
            "/api/library/history/m-pg2",
            headers=self._auth_header(token),
            json={"chapterId": "m-pg2-ch-1", "page": 10},
        )
        self.assertEqual(res.status_code, 400)

    def test_u72_comment_rejects_empty_or_whitespace_body(self):
        """POST /api/manga/<id>/comments từ chối bình luận rỗng hoặc chỉ có dấu cách."""
        self._create_user("p12@raiku.vn")
        self._seed_manga("m-cmt")
        token = self._login("p12@raiku.vn")
        res = self.client.post("/api/manga/m-cmt/comments", headers=self._auth_header(token), json={"body": "   "})
        self.assertEqual(res.status_code, 400)

    def test_u73_comment_rejects_body_exceeding_max_length(self):
        """POST /api/manga/<id>/comments từ chối bình luận quá 2000 ký tự."""
        self._create_user("p13@raiku.vn")
        self._seed_manga("m-cmt2")
        token = self._login("p13@raiku.vn")
        res = self.client.post("/api/manga/m-cmt2/comments", headers=self._auth_header(token), json={"body": "A" * 2001})
        self.assertEqual(res.status_code, 400)

    def test_u74_comment_rejects_nonexistent_parent_reply(self):
        """POST /api/manga/<id>/comments từ chối reply tới parent_id không tồn tại (400)."""
        self._create_user("p14@raiku.vn")
        self._seed_manga("m-cmt3")
        token = self._login("p14@raiku.vn")
        res = self.client.post(
            "/api/manga/m-cmt3/comments",
            headers=self._auth_header(token),
            json={"body": "Reply test", "parent_id": "khong-ton-tai"},
        )
        self.assertEqual(res.status_code, 400)

    def test_u75_rating_rejects_score_below_1(self):
        """PUT /api/manga/<id>/rating từ chối điểm đánh giá < 1 (0 sao)."""
        self._create_user("p15@raiku.vn")
        self._seed_manga("m-rt1")
        token = self._login("p15@raiku.vn")
        res = self.client.put("/api/manga/m-rt1/rating", headers=self._auth_header(token), json={"score": 0})
        self.assertEqual(res.status_code, 400)

    def test_u76_rating_rejects_score_above_5(self):
        """PUT /api/manga/<id>/rating từ chối điểm đánh giá > 5 (6 sao)."""
        self._create_user("p16@raiku.vn")
        self._seed_manga("m-rt2")
        token = self._login("p16@raiku.vn")
        res = self.client.put("/api/manga/m-rt2/rating", headers=self._auth_header(token), json={"score": 6})
        self.assertEqual(res.status_code, 400)

    def test_u77_rating_rejects_boolean_and_string_score(self):
        """PUT /api/manga/<id>/rating từ chối kiểu bool hoặc string cho score."""
        self._create_user("p17@raiku.vn")
        self._seed_manga("m-rt3")
        token = self._login("p17@raiku.vn")
        r_bool = self.client.put("/api/manga/m-rt3/rating", headers=self._auth_header(token), json={"score": True})
        r_str = self.client.put("/api/manga/m-rt3/rating", headers=self._auth_header(token), json={"score": "5"})
        self.assertEqual(r_bool.status_code, 400)
        self.assertEqual(r_str.status_code, 400)

    def test_u78_rating_empty_manga_returns_zero_average(self):
        """GET /api/manga/<id>/rating trả average=0 và count=0 khi chưa có đánh giá."""
        self._seed_manga("m-rt0")
        res = self.client.get("/api/manga/m-rt0/rating")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["count"], 0)
        self.assertEqual(res.json["average"], 0)

    def test_u79_notification_read_model_stores_per_user_chapter(self):
        """Model NotificationRead lưu đúng trạng thái đã đọc thông báo theo từng user."""
        user = self._create_user("p19@raiku.vn")
        db.session.add(NotificationRead(user_id=user.id, chapter_id="ch-notify-1"))
        db.session.commit()
        self.assertEqual(NotificationRead.query.filter_by(user_id=user.id).count(), 1)

    def test_u80_read_event_model_stores_unique_daily_view_key(self):
        """Model ReadEvent lưu được bản ghi lượt đọc theo ngày phục vụ Trending."""
        self._seed_manga("m-ev", chapters_count=1)
        ev = ReadEvent(manga_id="m-ev", chapter_id="m-ev-ch-1", visitor="hash-visitor-1", day=date.today())
        db.session.add(ev)
        db.session.commit()
        self.assertEqual(ReadEvent.query.filter_by(manga_id="m-ev").count(), 1)


@pytest.mark.unit
@pytest.mark.parametrize(
    "score,expected_status",
    [
        (1, 200),
        (2, 200),
        (3, 200),
        (4, 200),
        (5, 200),
        (0, 400),
        (-1, 400),
        (6, 400),
        (100, 400),
        (3.5, 400),
        (True, 400),
        (False, 400),
        ("5", 400),
        (None, 400),
    ],
)
def test_minhphat_unit_rating_score_matrix(app_ctx, score, expected_status):
    """[UNIT - Minh Phát] Ma trận kiểm thử giá trị biên 1–5 sao & kiểu dữ liệu cho đánh giá truyện."""
    _, client = app_ctx
    _seed("m-rmx")
    _mk_user("phat@raiku.vn")
    tok = _tok(client, "phat@raiku.vn")
    res = client.put("/api/manga/m-rmx/rating", headers=_hdr(tok), json={"score": score})
    assert res.status_code == expected_status


@pytest.mark.unit
@pytest.mark.parametrize(
    "page,expected_status",
    [
        (0, 200),
        (1, 200),
        (2, 200),
        (-1, 400),
        (-100, 400),
        (3, 400),
        (99, 400),
        ("1", 400),
        (True, 400),
        (None, 400),
    ],
)
def test_minhphat_unit_history_page_bounds_matrix(app_ctx, page, expected_status):
    """[UNIT - Minh Phát] Kiểm thử biên chỉ số trang đọc [0..2] cho chương có 3 trang (PTPMCN-54)."""
    _, client = app_ctx
    _seed("m-hmx", chapters=1, pages=3)
    _mk_user("phat2@raiku.vn")
    tok = _tok(client, "phat2@raiku.vn")
    res = client.put("/api/library/history/m-hmx", headers=_hdr(tok), json={"chapterId": "m-hmx-ch-1", "page": page})
    assert res.status_code == expected_status


@pytest.mark.unit
@pytest.mark.parametrize(
    "body_val,expected_status",
    [
        ("A", 201),
        ("Bình luận hợp lệ!", 201),
        ("X" * 2000, 201),
        ("", 400),
        ("   \n\t  ", 400),
        ("X" * 2001, 400),
    ],
)
def test_minhphat_unit_comment_body_length_matrix(app_ctx, body_val, expected_status):
    """[UNIT - Minh Phát] Kiểm thử biên độ dài nội dung bình luận [1..2000] ký tự."""
    _, client = app_ctx
    _seed("m-cmx")
    _mk_user("phat3@raiku.vn")
    tok = _tok(client, "phat3@raiku.vn")
    res = client.post("/api/manga/m-cmx/comments", headers=_hdr(tok), json={"body": body_val})
    assert res.status_code == expected_status

@pytest.mark.unit
@pytest.mark.parametrize(
    "followed_val,expected_status",
    [
        (True, 200),
        (False, 200),
        ("yes", 400),
        (1, 400),
        (None, 400),
    ],
)
def test_minhphat_unit_follow_boolean_type_matrix(app_ctx, followed_val, expected_status):
    """[UNIT - Minh Phát] Kiểm thử ràng buộc kiểu boolean cho payload PUT /api/library/follow/<id>."""
    _, client = app_ctx
    _seed("m-fbool")
    _mk_user("fbool@raiku.vn")
    tok = _tok(client, "fbool@raiku.vn")
    res = client.put("/api/library/follow/m-fbool", headers=_hdr(tok), json={"followed": followed_val})
    assert res.status_code == expected_status

