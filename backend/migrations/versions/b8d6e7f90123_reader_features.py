"""Add central reader features without replacing existing tables."""
from alembic import op
revision='b8d6e7f90123'
down_revision='da01adba01a3'
branch_labels=None
depends_on=None
names=['reader_settings','manga_comments','comment_likes','manga_ratings','read_events','notification_reads','revoked_tokens','password_resets','oauth_identities','oauth_states','oauth_tickets']
def upgrade():
 from app import db,models
 for name in names:db.metadata.tables[name].create(bind=op.get_bind(),checkfirst=True)
def downgrade():
 from app import db,models
 for name in reversed(names):db.metadata.tables[name].drop(bind=op.get_bind(),checkfirst=True)
