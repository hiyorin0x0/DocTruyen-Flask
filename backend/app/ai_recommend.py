"""AI Manga Recommendation Blueprint using free online LLM (Pollinations AI) with smart fallback."""
import json
import re
import urllib.request
import urllib.error
from flask import Blueprint, request, jsonify, current_app, abort
from sqlalchemy.orm import selectinload
from app.models import Manga
from app.catalog import manga_visible, is_chapter_visible

ai_bp = Blueprint('ai', __name__)

POLLINATIONS_URL = 'https://text.pollinations.ai/openai'

# Vietnamese mood/theme keyword hints for resilient fallback scoring
MOOD_KEYWORDS = {
    'action': ['hành động', 'action', 'chiến đấu', 'đánh nhau', 'kịch tính', 'bá đạo', 'ngầu', 'shounen', 'quái vật', 'kiếm'],
    'comedy': ['hài', 'vui', 'comedy', 'cười', 'nhẹ nhàng', 'giải trí', 'học đường', 'tình cảm', 'romance', 'dễ thương'],
    'fantasy': ['phép thuật', 'fantasy', 'dị giới', 'phiêu lưu', 'adventure', 'huyền bí', 'thần thoại', 'chữa lành', 'ma thuật'],
    'drama': ['buồn', 'cảm động', 'drama', 'tâm lý', 'sâu sắc', 'trả thù', 'bí ẩn', 'mystery', 'hồi hộp'],
    'completed': ['hoàn thành', 'full', 'đã xong', 'completed', 'kết thúc'],
    'ongoing': ['đang ra', 'ongoing', 'mới nhất', 'tiếp tục'],
}


def _extract_json_block(text):
    text = (text or '').strip()
    if text.startswith('```'):
        text = re.sub(r'^```(?:json)?\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
    start = text.find('{')
    end = text.rfind('}')
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start:end + 1])
    return json.loads(text)


def _call_free_online_ai(user_prompt, catalog):
    """Call Pollinations AI free OpenAI-compatible endpoint (no API key required)."""
    compact_catalog = [
        {
            'id': m['id'],
            'title': m['title'],
            'author': m['author'],
            'genres': m['genres'],
            'status': m['status'],
            'description': (m['description'] or '')[:220],
        }
        for m in catalog[:30]
    ]
    system_prompt = (
        "Bạn là trợ lý AI gợi ý truyện tranh thông minh của website Raiku/DocTruyen. "
        "Dựa vào nhu cầu người dùng và danh sách truyện có sẵn, hãy chọn tối đa 3 bộ truyện PHÙ HỢP NHẤT. "
        "CHỈ được chọn id có trong danh sách. Trả về DUY NHẤT JSON hợp lệ theo mẫu: "
        '{"summary":"1 câu nhận xét ngắn gọn bằng tiếng Việt","recommendations":[{"id":"...","match_score":95,"reason":"Lý do phù hợp ngắn gọn bằng tiếng Việt (1-2 câu)"}]}'
    )
    payload = {
        'model': 'openai',
        'temperature': 0.4,
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {
                'role': 'user',
                'content': f"Sở thích của tôi: {user_prompt}\n\nDanh sách truyện có sẵn:\n{json.dumps(compact_catalog, ensure_ascii=False)}",
            },
        ],
    }
    req = urllib.request.Request(
        POLLINATIONS_URL,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'DocTruyen-Flask/1.0',
        },
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read().decode('utf-8', errors='replace')
    parsed = json.loads(raw)
    content = parsed.get('choices', [{}])[0].get('message', {}).get('content', '')
    return _extract_json_block(content)


def _fallback_recommend(user_prompt, catalog):
    """Smart local Vietnamese semantic fallback when offline or rate-limited."""
    q = user_prompt.lower()
    tokens = [w for w in re.split(r'[\s,.;:!?/\\()]+', q) if len(w) >= 2]
    scored = []
    for m in catalog:
        haystack = f"{m['title']} {m['author']} {m['genres']} {m['status']} {m['description']}".lower()
        score = 62
        reasons = []
        for tok in tokens:
            if tok in haystack:
                score += 10
        for group, kws in MOOD_KEYWORDS.items():
            if any(k in q for k in kws):
                if group in haystack or any(k in haystack for k in kws):
                    score += 14
                    if group == 'action':
                        reasons.append('nhịp độ hành động cuốn hút')
                    elif group == 'comedy':
                        reasons.append('không khí giải trí, gần gũi')
                    elif group == 'fantasy':
                        reasons.append('thế giới giả tưởng giàu cảm xúc')
                    elif group == 'drama':
                        reasons.append('cốt truyện có chiều sâu tâm lý')
                    elif group == 'completed':
                        reasons.append('đã hoàn thành, dễ đọc liền mạch')
        score = min(98, score)
        reason = (
            f"Phù hợp với gu của bạn nhờ {', '.join(dict.fromkeys(reasons[:2]))} "
            f"(Thể loại: {m['genres'] or 'Đa dạng'})."
            if reasons
            else f"Thuộc thể loại {m['genres'] or 'nổi bật'} ({m['status']}), cốt truyện hấp dẫn rất đáng thử."
        )
        scored.append((score, m, reason))
    scored.sort(key=lambda item: (-item[0], item[1]['title']))
    top = scored[:3]
    return {
        'summary': f"Dựa trên sở thích \"{user_prompt}\", đây là {len(top)} bộ truyện phù hợp nhất trong thư viện Raiku:",
        'recommendations': [
            {'id': m['id'], 'match_score': sc, 'reason': rsn} for sc, m, rsn in top
        ],
    }


@ai_bp.post('/recommend')
def recommend_manga():
    value = request.get_json(silent=True)
    if not isinstance(value, dict):
        abort(400, description='Dữ liệu yêu cầu không hợp lệ')
    user_prompt = (value.get('prompt') or '').strip()
    if not user_prompt or len(user_prompt) > 500:
        abort(400, description='Vui lòng nhập mô tả sở thích từ 1 đến 500 ký tự')

    mangas = (
        Manga.query.filter(manga_visible())
        .options(selectinload(Manga.chapters))
        .order_by(Manga.updated_at.desc())
        .all()
    )
    if not mangas:
        return jsonify(
            model='Pollinations AI (Free)',
            summary='Thư viện hiện chưa có truyện nào được xuất bản.',
            recommendations=[],
        ), 200

    catalog = []
    by_id = {}
    for m in mangas:
        visible_chaps = [c for c in m.chapters if is_chapter_visible(c)]
        latest = max(visible_chaps, key=lambda c: c.chapter_number, default=None)
        item = {
            'id': m.id,
            'title': m.title,
            'author': m.author or 'Đang cập nhật',
            'cover_image_url': m.cover_image_url or '/assets/empty.png',
            'genres': m.genres or '',
            'status': m.status or 'Ongoing',
            'description': m.description or '',
            'chapter_count': len(visible_chaps),
            'latest_chapter_number': latest.chapter_number if latest else None,
        }
        catalog.append(item)
        by_id[m.id] = item

    model_used = 'Pollinations AI (Free Online Model)'
    ai_data = None
    if not current_app.config.get('TESTING'):
        try:
            ai_data = _call_free_online_ai(user_prompt, catalog)
        except Exception:
            ai_data = None

    if not isinstance(ai_data, dict) or not isinstance(ai_data.get('recommendations'), list):
        model_used = 'Raiku AI Smart Engine (Local Fallback)'
        ai_data = _fallback_recommend(user_prompt, catalog)

    enriched = []
    seen = set()
    for rec in ai_data.get('recommendations', []):
        if not isinstance(rec, dict):
            continue
        mid = rec.get('id')
        if mid in by_id and mid not in seen:
            seen.add(mid)
            score = rec.get('match_score', 90)
            try:
                score = max(60, min(99, int(score)))
            except (TypeError, ValueError):
                score = 90
            enriched.append({
                **by_id[mid],
                'match_score': score,
                'reason': str(rec.get('reason') or 'Phù hợp với thể loại và phong cách bạn tìm kiếm.'),
            })

    if not enriched:
        model_used = 'Raiku AI Smart Engine (Local Fallback)'
        fb = _fallback_recommend(user_prompt, catalog)
        ai_data['summary'] = fb['summary']
        for rec in fb['recommendations']:
            enriched.append({**by_id[rec['id']], 'match_score': rec['match_score'], 'reason': rec['reason']})

    return jsonify(
        model=model_used,
        summary=str(ai_data.get('summary') or 'Gợi ý bộ truyện phù hợp dành riêng cho bạn:'),
        recommendations=enriched[:3],
    ), 200
