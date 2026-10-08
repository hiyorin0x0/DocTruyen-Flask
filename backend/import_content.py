"""Import a managed JSON library without crawler plugins or resetting user data."""
import argparse
import math
from flask import current_app
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse
from sqlalchemy.exc import IntegrityError
from app import create_app, db
from app.models import Manga, Chapter, ChapterImage

IMAGE_TYPES = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif'}

def image_url(value, base, media):
    if isinstance(value, str):
        url = urlparse(value)
        if url.scheme in ('http', 'https') and url.netloc:
            return value
        if value.startswith('/') and not value.startswith('//') and '\\' not in value:
            return value
        raise ValueError('Image URL must use http(s) or a same-origin path')
    if not isinstance(value, dict) or not isinstance(value.get('file'), str):
        raise ValueError('Image must be a URL or {"file": "relative/image.png"}')
    source = (base / value['file']).resolve()
    if source.suffix.lower() not in IMAGE_TYPES or not source.is_file():
        raise ValueError('Local image is missing or has an unsupported format')
    content = source.read_bytes()
    if not content:
        raise ValueError('Local image is empty')
    name = hashlib.sha256(content).hexdigest() + source.suffix.lower()
    media.mkdir(parents=True, exist_ok=True)
    destination = media / name
    if not destination.exists():
        destination.write_bytes(content)
    return '/media/' + name

def import_library(manifest, base):
    if not isinstance(manifest, dict) or not isinstance(manifest.get('mangas'), list):
        raise ValueError('Manifest must contain a mangas array')
    media = Path(current_app.instance_path) / 'media'
    seen = set()
    count = 0
    try:
        for item in manifest['mangas']:
            if not isinstance(item, dict):
                raise ValueError('Manga must be an object')
            mid = item.get('id')
            title = item.get('title')
            if not isinstance(mid, str) or not 1 <= len(mid) <= 36 or mid in seen:
                raise ValueError('Manga id must be unique and between 1 and 36 characters')
            seen.add(mid)
            if not isinstance(title, str) or not title.strip() or len(title) > 255:
                raise ValueError('Manga title is required (maximum 255 characters)')
            manga = db.session.get(Manga, mid)
            if not manga:
                manga = Manga(id=mid)
                db.session.add(manga)
            manga.title = title.strip()
            for key, maximum in [('author',100),('genres',255),('status',50),('description',100000)]:
                if key in item:
                    if not isinstance(item[key], str) or len(item[key]) > maximum:
                        raise ValueError('Invalid manga field: ' + key)
                    setattr(manga, key, item[key])
            if 'cover' in item:
                manga.cover_image_url = image_url(item['cover'], base, media)
            db.session.flush()
            chapters = item.get('chapters', [])
            if not isinstance(chapters, list):
                raise ValueError('Chapters must be an array')
            chapter_ids = set()
            for value in chapters:
                if not isinstance(value, dict):
                    raise ValueError('Chapter must be an object')
                cid = value.get('id')
                number = value.get('number')
                if not isinstance(cid, str) or not 1 <= len(cid) <= 36 or cid in chapter_ids:
                    raise ValueError('Chapter id must be unique and between 1 and 36 characters')
                chapter_ids.add(cid)
                if type(number) not in (int,float) or not math.isfinite(number) or number < 0:
                    raise ValueError('Chapter number must be non-negative')
                name = value.get('title', 'Chapter ' + str(number))
                if not isinstance(name, str) or len(name) > 255:
                    raise ValueError('Invalid chapter title')
                chapter = db.session.get(Chapter, cid)
                if chapter and chapter.manga_id != mid:
                    raise ValueError('Chapter id belongs to another manga')
                if not chapter:
                    chapter = Chapter(id=cid, manga_id=mid)
                    db.session.add(chapter)
                chapter.title = name
                chapter.chapter_number = number
                if 'pages' in value:
                    if not isinstance(value['pages'], list) or not value['pages']:
                        raise ValueError('Chapter pages must be a non-empty array')
                    urls = [image_url(page, base, media) for page in value['pages']]
                    old = {page.page_number:page for page in chapter.images}
                    for n, url in enumerate(urls, 1):
                        page = old.pop(n, None)
                        if not page:
                            page = ChapterImage(chapter_id=cid,page_number=n)
                            db.session.add(page)
                        page.image_url = url
                    for page in old.values():
                        db.session.delete(page)
                db.session.flush()
            count += 1
        db.session.commit()
        return count
    except Exception:
        db.session.rollback()
        raise

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    app = create_app()
    with app.app_context():
        try:
            manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
            print(f'Imported {import_library(manifest,args.manifest.resolve().parent)} manga records.')
        except (OSError, ValueError) as error:
            parser.exit(1, str(error) + '\n')
        except IntegrityError:
            parser.exit(1, 'Import rejected: duplicate chapter number or invalid database relationship. No database changes were committed.\n')
