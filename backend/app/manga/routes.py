from flask import jsonify, request
from app.manga import manga_bp
from app.models import Manga, Chapter, ChapterImage
from app import db
from sqlalchemy.orm import selectinload
from app.catalog import manga_visible, public_manga, public_chapter, is_chapter_visible

def chapter_summary(chapter):
    if chapter is None:
        return None
    return {
        "id": chapter.id,
        "title": chapter.title,
        "chapter_number": chapter.chapter_number,
        "created_at": chapter.created_at.isoformat() if chapter.created_at else None
    }

@manga_bp.route('/', methods=['GET'])
def get_mangas():
    mangas = Manga.query.filter(manga_visible()).options(selectinload(Manga.chapters)).order_by(Manga.updated_at.desc()).all()
    return jsonify({
        "data": [
            {
                "id": m.id,
                "title": m.title,
                "description": m.description,
                "author": m.author,
                "cover_image_url": m.cover_image_url,
                "genres": m.genres,
                "status": m.status,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None,
                "latest_chapter": chapter_summary(max((c for c in m.chapters if is_chapter_visible(c)), key=lambda c: c.chapter_number, default=None))
            } for m in mangas
        ]
    }), 200

@manga_bp.route('/<string:manga_id>', methods=['GET'])
def get_manga(manga_id):
    m = public_manga(manga_id)
    return jsonify({
        "id": m.id,
        "title": m.title,
        "description": m.description,
        "author": m.author,
        "cover_image_url": m.cover_image_url,
        "genres": m.genres,
        "status": m.status,
        "chapters": [
            {
                "id": c.id,
                "title": c.title,
                "chapter_number": c.chapter_number,
                "created_at": c.created_at.isoformat() if c.created_at else None
            } for c in sorted(m.chapters, key=lambda c: c.chapter_number) if is_chapter_visible(c)
        ]
    }), 200

@manga_bp.route('/<string:manga_id>/chapters/<string:chapter_id>', methods=['GET'])
def get_chapter(manga_id, chapter_id):
    c = public_chapter(manga_id, chapter_id)
    return jsonify({
        "id": c.id,
        "manga_id": c.manga_id,
        "title": c.title,
        "chapter_number": c.chapter_number,
        "images": [
            {
                "id": img.id,
                "image_url": img.image_url,
                "page_number": img.page_number
            } for img in sorted(c.images, key=lambda image: image.page_number)
        ]
    }), 200
