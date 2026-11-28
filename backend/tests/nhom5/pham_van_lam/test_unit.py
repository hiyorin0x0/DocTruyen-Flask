"""UNIT TESTS — Phạm Văn Lâm — Epic 2 (50 Unit / 30 Automation)"""
import json
from datetime import (
    datetime,
    timezone,
)
import pytest
from werkzeug.exceptions import HTTPException
from app import db
from app.ai_recommend import (
    _extract_json_block,
    _fallback_recommend,
)
from app.catalog import (
    manga_visible,
    public_manga,
)
from app.features import iso
from app.manga.routes import chapter_summary
from app.models import (
    Chapter,
    Manga,
)
from tests.nhom5.conftest import BaseSuiteTestCase


@pytest.mark.unit
class TestUnitEpic2VanLam(BaseSuiteTestCase):
    """[UNIT - 20 tests] Phạm Văn Lâm — Epic 2: Khám phá, Tìm kiếm, Trending & AI Recommender."""

    def _sample_catalog(self):
        return [
            {
                "id": "m1",
                "title": "Solo Leveling",
                "author": "Chugong",
                "genres": "Action, Fantasy",
                "status": "Completed",
                "description": "Thợ săn hạng E thăng cấp chiến đấu quái vật ngầu",
            },
            {
                "id": "m2",
                "title": "Spy x Family",
                "author": "Tatsuya Endo",
                "genres": "Comedy, Action",
                "status": "Ongoing",
                "description": "Gia đình điệp viên hài hước nhẹ nhàng vui vẻ",
            },
            {
                "id": "m3",
                "title": "Frieren",
                "author": "Kanehito Yamada",
                "genres": "Fantasy, Drama",
                "status": "Ongoing",
                "description": "Pháp sư phép thuật phiêu lưu chữa lành cảm động",
            },
            {
                "id": "m4",
                "title": "Monster",
                "author": "Naoki Urasawa",
                "genres": "Drama, Mystery",
                "status": "Completed",
                "description": "Tâm lý bí ẩn hồi hộp sâu sắc",
            },
        ]

    def test_u21_extract_json_block_parses_plain_json(self):
        """_extract_json_block() parse được chuỗi JSON thuần."""
        parsed = _extract_json_block('{"summary":"OK","recommendations":[]}')
        self.assertEqual(parsed["summary"], "OK")

    def test_u22_extract_json_block_strips_markdown_code_fence(self):
        """_extract_json_block() bóc được JSON bọc trong ```json ... ```."""
        raw = '```json\n{"summary":"Hay","recommendations":[{"id":"m1"}]}\n```'
        parsed = _extract_json_block(raw)
        self.assertEqual(parsed["recommendations"][0]["id"], "m1")

    def test_u23_extract_json_block_extracts_embedded_object(self):
        """_extract_json_block() trích được JSON nằm giữa văn bản giải thích của LLM."""
        raw = 'Đây là gợi ý của bạn: {"summary":"Tuyệt","recommendations":[]} chúc vui!'
        parsed = _extract_json_block(raw)
        self.assertEqual(parsed["summary"], "Tuyệt")

    def test_u24_extract_json_block_raises_on_invalid_text(self):
        """_extract_json_block() ném JSONDecodeError khi dữ liệu hoàn toàn hỏng."""
        with self.assertRaises(json.JSONDecodeError):
            _extract_json_block("khong co json nao o day")

    def test_u25_fallback_recommend_action_mood_ranks_action_top(self):
        """Fallback AI chấm điểm cao cho truyện hành động khi user hỏi về chiến đấu."""
        res = _fallback_recommend("truyện hành động chiến đấu quái vật", self._sample_catalog())
        self.assertEqual(res["recommendations"][0]["id"], "m1")

    def test_u26_fallback_recommend_comedy_mood_ranks_comedy_top(self):
        """Fallback AI chấm điểm cao cho Spy x Family khi user muốn truyện hài nhẹ nhàng."""
        res = _fallback_recommend("truyện hài vui nhẹ nhàng giải trí", self._sample_catalog())
        self.assertEqual(res["recommendations"][0]["id"], "m2")

    def test_u27_fallback_recommend_fantasy_mood_matches_frieren(self):
        """Fallback AI nhận diện từ khóa phép thuật / chữa lành cho Frieren."""
        res = _fallback_recommend("phép thuật phiêu lưu chữa lành", self._sample_catalog())
        ids = [r["id"] for r in res["recommendations"]]
        self.assertIn("m3", ids[:2])

    def test_u28_fallback_recommend_drama_mood_matches_monster(self):
        """Fallback AI nhận diện từ khóa tâm lý bí ẩn cho Monster."""
        res = _fallback_recommend("tâm lý bí ẩn hồi hộp sâu sắc", self._sample_catalog())
        self.assertEqual(res["recommendations"][0]["id"], "m4")

    def test_u29_fallback_recommend_completed_filter_boosts_completed(self):
        """Fallback AI cộng điểm cho truyện đã hoàn thành khi user yêu cầu full/completed."""
        res = _fallback_recommend("truyện đã hoàn thành full kết thúc", self._sample_catalog())
        top_ids = [r["id"] for r in res["recommendations"][:2]]
        self.assertTrue(set(top_ids).issubset({"m1", "m4"}))

    def test_u30_fallback_recommend_limits_max_3_results(self):
        """Fallback AI luôn trả về tối đa 3 bộ truyện ngay cả khi kho có nhiều hơn."""
        res = _fallback_recommend("truyện hay", self._sample_catalog())
        self.assertEqual(len(res["recommendations"]), 3)

    def test_u31_fallback_recommend_handles_empty_catalog(self):
        """Fallback AI không crash khi kho truyện rỗng."""
        res = _fallback_recommend("hành động", [])
        self.assertEqual(res["recommendations"], [])

    def test_u32_fallback_recommend_caps_match_score_at_98(self):
        """Điểm phù hợp match_score của AI luôn bị chặn trần ≤ 98."""
        res = _fallback_recommend(
            "Solo Leveling Chugong Action Fantasy Completed chiến đấu quái vật ngầu hành động",
            self._sample_catalog(),
        )
        for item in res["recommendations"]:
            self.assertLessEqual(item["match_score"], 98)

    def test_u33_fallback_recommend_returns_vietnamese_summary_and_reason(self):
        """Fallback AI luôn trả summary và reason bằng tiếng Việt không rỗng."""
        res = _fallback_recommend("tìm truyện gì đó hay", self._sample_catalog())
        self.assertTrue(len(res["summary"]) > 5)
        self.assertTrue(all(len(r["reason"]) > 5 for r in res["recommendations"]))

    def test_u34_manga_visible_includes_published_non_archived(self):
        """Bộ lọc manga_visible() hiển thị truyện đã xuất bản và không lưu trữ."""
        self._seed_manga("pub-1", published=True, archived=False)
        rows = Manga.query.filter(manga_visible()).all()
        self.assertEqual([m.id for m in rows], ["pub-1"])

    def test_u35_manga_visible_excludes_draft_manga(self):
        """Bộ lọc manga_visible() ẩn truyện ở trạng thái nháp (published=False)."""
        self._seed_manga("draft-1", published=False, archived=False)
        rows = Manga.query.filter(manga_visible()).all()
        self.assertEqual(rows, [])

    def test_u36_manga_visible_excludes_archived_manga(self):
        """Bộ lọc manga_visible() ẩn truyện đã lưu trữ (archived=True)."""
        self._seed_manga("arch-1", published=True, archived=True)
        rows = Manga.query.filter(manga_visible()).all()
        self.assertEqual(rows, [])

    def test_u37_manga_visible_allows_legacy_manga_without_publication_row(self):
        """Truyện cũ chưa có bản ghi MangaPublication vẫn được coi là hiển thị."""
        db.session.add(Manga(id="legacy-1", title="Legacy Manga"))
        db.session.commit()
        self.assertIsNotNone(public_manga("legacy-1"))

    def test_u38_public_manga_aborts_404_for_hidden_or_missing_id(self):
        """public_manga() ném HTTP 404 nếu truyện đang là draft hoặc không tồn tại."""
        self._seed_manga("hidden-1", published=False)
        for mid in ("hidden-1", "does-not-exist"):
            with self.assertRaises(HTTPException) as ctx:
                public_manga(mid)
            self.assertEqual(ctx.exception.code, 404)

    def test_u39_chapter_summary_formats_number_and_id(self):
        """chapter_summary() serialize đầy đủ id, title, chapter_number và trả None khi None."""
        self.assertIsNone(chapter_summary(None))
        self._seed_manga("sum-1", chapters_count=1)
        chap = db.session.get(Chapter, "sum-1-ch-1")
        summary = chapter_summary(chap)
        self.assertEqual(summary["id"], "sum-1-ch-1")
        self.assertEqual(summary["chapter_number"], 1.0)
        self.assertEqual(summary["title"], "Chương 1")

    def test_u40_iso_helper_formats_datetime_with_utc_z_suffix(self):
        """Hàm iso() trả chuỗi chuẩn ISO kết thúc bằng 'Z' và trả None nếu đầu vào None."""
        self.assertIsNone(iso(None))
        dt = datetime(2026, 11, 25, 10, 30, 0, tzinfo=timezone.utc)
        self.assertTrue(iso(dt).endswith("Z"))


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw,ok",
    [
        ('{"a":1}', True),
        ('```json\n{"a":2}\n```', True),
        ('```\n{"a":3}\n```', True),
        ('Prefix text {"a":4} suffix text', True),
        ('{"summary":"Tiếng Việt","recommendations":[]}', True),
        ('  \n {"nested":{"k":[1,2]}} \n ', True),
        ("", False),
        ("plain text only", False),
        ("{broken json", False),
        ("[]", False),
    ],
)
def test_vanlam_unit_extract_json_matrix(raw, ok):
    """[UNIT - Văn Lâm] Kiểm thử parser _extract_json_block() cho phản hồi từ LLM."""
    if ok:
        assert isinstance(_extract_json_block(raw), dict)
    else:
        if raw == "[]":
            assert isinstance(_extract_json_block(raw), list)
        else:
            with pytest.raises(json.JSONDecodeError):
                _extract_json_block(raw)


@pytest.mark.unit
@pytest.mark.parametrize(
    "prompt,expected_top_id",
    [
        ("hành động chiến đấu quái vật", "m1"),
        ("action kiếm thuật ngầu", "m1"),
        ("bá đạo shounen đánh nhau", "m1"),
        ("hài hước nhẹ nhàng giải trí", "m2"),
        ("vui vẻ học đường dễ thương", "m2"),
        ("comedy cười thả ga", "m2"),
        ("phép thuật dị giới phiêu lưu", "m3"),
        ("fantasy chữa lành ma thuật", "m3"),
        ("tâm lý bí ẩn hồi hộp", "m4"),
        ("drama sâu sắc trả thù", "m4"),
        ("Solo Leveling", "m1"),
        ("Spy x Family", "m2"),
        ("Frieren", "m3"),
        ("Monster", "m4"),
        ("Chugong", "m1"),
        ("Tatsuya Endo", "m2"),
        ("Kanehito Yamada", "m3"),
        ("Naoki Urasawa", "m4"),
        ("mystery thriller", "m4"),
        ("adventure magic", "m3"),
    ],
)
def test_vanlam_unit_ai_fallback_semantic_matrix(prompt, expected_top_id):
    """[UNIT - Văn Lâm] Kiểm thử thuật toán chấm điểm gợi ý AI fallback với 20 truy vấn thực tế."""
    catalog = [
        {"id": "m1", "title": "Solo Leveling", "author": "Chugong", "genres": "Action, Shounen", "status": "Completed", "description": "chiến đấu quái vật kiếm ngầu bá đạo"},
        {"id": "m2", "title": "Spy x Family", "author": "Tatsuya Endo", "genres": "Comedy, School", "status": "Ongoing", "description": "hài hước vui nhẹ nhàng giải trí học đường dễ thương"},
        {"id": "m3", "title": "Frieren", "author": "Kanehito Yamada", "genres": "Fantasy, Adventure", "status": "Ongoing", "description": "phép thuật dị giới phiêu lưu chữa lành ma thuật magic"},
        {"id": "m4", "title": "Monster", "author": "Naoki Urasawa", "genres": "Drama, Mystery", "status": "Completed", "description": "tâm lý bí ẩn hồi hộp sâu sắc trả thù thriller"},
    ]
    res = _fallback_recommend(prompt, catalog)
    assert res["recommendations"][0]["id"] == expected_top_id
