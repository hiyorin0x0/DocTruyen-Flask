"""Publication rules shared by the reader API and staff console."""
from sqlalchemy import or_
from app import db
from app.models import Manga, Chapter, MangaPublication, ChapterPublication, StaffRole

def staff_role(uid):
    row = db.session.get(StaffRole, uid) if uid else None
    return row.role if row else 'reader'

def manga_visible():
    return ~db.session.query(MangaPublication.manga_id).filter(
        MangaPublication.manga_id == Manga.id,
        or_(MangaPublication.published.is_(False), MangaPublication.archived.is_(True))
    ).correlate(Manga).exists()

def chapter_visible():
    return ~db.session.query(ChapterPublication.chapter_id).filter(
        ChapterPublication.chapter_id == Chapter.id,
        or_(ChapterPublication.published.is_(False), ChapterPublication.archived.is_(True))
    ).correlate(Chapter).exists()

def public_manga(mid):
    return Manga.query.filter(Manga.id == mid, manga_visible()).first_or_404()

def public_chapter(mid, cid):
    public_manga(mid)
    return Chapter.query.filter(Chapter.id == cid, Chapter.manga_id == mid, chapter_visible()).first_or_404()

def is_chapter_visible(chapter):
    state = db.session.get(ChapterPublication, chapter.id)
    return state is None or (state.published and not state.archived)
