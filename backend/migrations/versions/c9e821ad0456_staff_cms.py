"""Add staff roles, publication workflow, media and moderation."""
from alembic import op
revision='c9e821ad0456'
down_revision='b8d6e7f90123'
branch_labels=None
depends_on=None
names=['staff_roles','manga_publication','chapter_publication','media_assets','admin_audit','comment_moderation']

def upgrade():
    from app import db,models
    for name in names:db.metadata.tables[name].create(bind=op.get_bind(),checkfirst=True)
    for index in models.Chapter.__table__.indexes:index.create(bind=op.get_bind(),checkfirst=True)

def downgrade():
    from app import db,models
    for index in models.Chapter.__table__.indexes:index.drop(bind=op.get_bind(),checkfirst=True)
    for name in reversed(names):db.metadata.tables[name].drop(bind=op.get_bind(),checkfirst=True)
