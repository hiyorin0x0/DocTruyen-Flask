"""Replace only known seed image URLs with bundled demonstration pages."""
from pathlib import Path
import sqlite3
from datetime import datetime
from app import create_app, db
from app.models import ChapterImage

KNOWN = [
    'photo-1618005182384-a83a8bd57fbe', 'photo-1579783902614-a3fb3927b675',
    'photo-1534447677768-be436bb09401', 'photo-1607604276583-eef5d076aa5f',
    'photo-1578632767115-351597cf2477',
]

def repair():
    app = create_app()
    with app.app_context():
        source = Path(db.engine.url.database)
        backup = source.with_name('app-before-demo-repair-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '.db')
        if source.exists():
            with sqlite3.connect(source) as src, sqlite3.connect(backup) as dst:
                src.backup(dst)
        count = 0
        for page in ChapterImage.query.all():
            for i, identifier in enumerate(KNOWN, 1):
                if (page.image_url or '').startswith('https://images.unsplash.com/' + identifier):
                    page.image_url = '/demo-pages/page-' + str(i) + '.svg'
                    count += 1
                    break
        db.session.commit()
        print(f'Repaired {count} seed pages; custom content unchanged. Backup: {backup.name}')

if __name__ == '__main__':
    repair()
