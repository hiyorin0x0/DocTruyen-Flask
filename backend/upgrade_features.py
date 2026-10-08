"""Add new feature tables without replacing or reseeding existing data."""
from app import create_app, db
from app import models
app = create_app()
with app.app_context():
    db.create_all()
    for index in models.Chapter.__table__.indexes:
        index.create(bind=db.engine, checkfirst=True)
    print('Feature schema ready; existing library preserved.')
