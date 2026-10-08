from app import db
import uuid
from datetime import datetime, timezone

def generate_uuid():
    return str(uuid.uuid4())

def get_utc_now():
    return datetime.now(timezone.utc)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')
    follows = db.relationship('Follow', backref='user', cascade='all, delete-orphan')
    histories = db.relationship('HistoryManga', backref='user', cascade='all, delete-orphan')

class Profile(db.Model):
    __tablename__ = 'profiles'
    id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)
    updated_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now)
    full_name = db.Column(db.String(100))
    avatar_url = db.Column(db.Text)
    genre = db.Column(db.Boolean)
    birthday = db.Column(db.Date)

class Follow(db.Model):
    __tablename__ = 'follow'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    manga_param = db.Column(db.Text)
    image = db.Column(db.Text)
    manga_name = db.Column(db.Text)
    manga_id = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    source_id = db.Column(db.Text)
    
    __table_args__ = (db.UniqueConstraint('manga_id', 'user_id', name='uq_follow_manga_user'),)

class HistoryManga(db.Model):
    __tablename__ = 'history_manga'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now)
    manga_name = db.Column(db.Text)
    image = db.Column(db.Text)
    manga_param = db.Column(db.Text)
    manga_id = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    source_id = db.Column(db.Text)
    last_ch_id = db.Column(db.Text)
    last_ch_name = db.Column(db.Text)
    last_ch_param = db.Column(db.Text)
    
    chapters = db.relationship('HistoryChapter', backref='history_manga', cascade='all, delete-orphan')
    
    __table_args__ = (db.Index('ix_history_manga_user_source', 'manga_id', 'user_id', 'source_id'),)

class HistoryChapter(db.Model):
    __tablename__ = 'history_chapter'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now)
    h_manga_id = db.Column(db.Integer, db.ForeignKey('history_manga.id'), nullable=False)
    ep_id = db.Column(db.Text, nullable=False)
    current_page = db.Column(db.SmallInteger, default=0)
    max_page = db.Column(db.SmallInteger, default=0)
    
    __table_args__ = (db.UniqueConstraint('h_manga_id', 'ep_id', name='uq_hist_chap_manga_ep'),)

class Manga(db.Model):
    __tablename__ = 'mangas'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    author = db.Column(db.String(100))
    cover_image_url = db.Column(db.Text)
    genres = db.Column(db.String(255))
    status = db.Column(db.String(50), default="Ongoing")
    
    chapters = db.relationship('Chapter', backref='manga', cascade='all, delete-orphan')

class Chapter(db.Model):
    __tablename__ = 'chapters'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    manga_id = db.Column(db.String(36), db.ForeignKey('mangas.id'), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    title = db.Column(db.String(255))
    chapter_number = db.Column(db.Float, nullable=False)
    
    images = db.relationship('ChapterImage', backref='chapter', cascade='all, delete-orphan', order_by='ChapterImage.page_number')
    __table_args__ = (db.Index('uq_chapter_manga_number', 'manga_id', 'chapter_number', unique=True),)

class ChapterImage(db.Model):
    __tablename__ = 'chapter_images'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    chapter_id = db.Column(db.String(36), db.ForeignKey('chapters.id'), nullable=False)
    image_url = db.Column(db.Text, nullable=False)
    page_number = db.Column(db.Integer, nullable=False)



class ReaderSettings(db.Model):
    __tablename__ = 'reader_settings'
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)
    value = db.Column(db.JSON, nullable=False, default=dict)

class MangaComment(db.Model):
    __tablename__ = 'manga_comments'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    manga_id = db.Column(db.String(36), db.ForeignKey('mangas.id'), nullable=False, index=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    parent_id = db.Column(db.String(36), db.ForeignKey('manga_comments.id'))
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)
    user = db.relationship('User')

class CommentLike(db.Model):
    __tablename__ = 'comment_likes'
    comment_id = db.Column(db.String(36), db.ForeignKey('manga_comments.id'), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)

class MangaRating(db.Model):
    __tablename__ = 'manga_ratings'
    manga_id = db.Column(db.String(36), db.ForeignKey('mangas.id'), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)
    score = db.Column(db.Integer, nullable=False)

class ReadEvent(db.Model):
    __tablename__ = 'read_events'
    id = db.Column(db.Integer, primary_key=True)
    manga_id = db.Column(db.String(36), db.ForeignKey('mangas.id'), nullable=False, index=True)
    chapter_id = db.Column(db.String(36), db.ForeignKey('chapters.id'), nullable=False)
    visitor = db.Column(db.String(64), nullable=False)
    day = db.Column(db.Date, nullable=False, index=True)
    __table_args__ = (db.UniqueConstraint('chapter_id', 'visitor', 'day', name='uq_daily_read'),)

class NotificationRead(db.Model):
    __tablename__ = 'notification_reads'
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)
    chapter_id = db.Column(db.String(36), db.ForeignKey('chapters.id'), primary_key=True)

class RevokedToken(db.Model):
    __tablename__ = 'revoked_tokens'
    jti = db.Column(db.String(64), primary_key=True)

class PasswordReset(db.Model):
    __tablename__ = 'password_resets'
    digest = db.Column(db.String(64), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)

class OAuthIdentity(db.Model):
    __tablename__ = 'oauth_identities'
    provider = db.Column(db.String(20), primary_key=True)
    subject = db.Column(db.String(255), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)

class OAuthState(db.Model):
    __tablename__ = 'oauth_states'
    digest = db.Column(db.String(64), primary_key=True)
    provider = db.Column(db.String(20), nullable=False)
    verifier = db.Column(db.String(128), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)

class OAuthTicket(db.Model):
    __tablename__ = 'oauth_tickets'
    digest = db.Column(db.String(64), primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)

class StaffRole(db.Model):
    __tablename__ = 'staff_roles'
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), primary_key=True)
    role = db.Column(db.String(20), nullable=False)

class MangaPublication(db.Model):
    __tablename__ = 'manga_publication'
    manga_id = db.Column(db.String(36), db.ForeignKey('mangas.id'), primary_key=True)
    published = db.Column(db.Boolean, nullable=False, default=False)
    archived = db.Column(db.Boolean, nullable=False, default=False)
    version = db.Column(db.Integer, nullable=False, default=1)

class ChapterPublication(db.Model):
    __tablename__ = 'chapter_publication'
    chapter_id = db.Column(db.String(36), db.ForeignKey('chapters.id'), primary_key=True)
    published = db.Column(db.Boolean, nullable=False, default=False)
    archived = db.Column(db.Boolean, nullable=False, default=False)
    version = db.Column(db.Integer, nullable=False, default=1)

class MediaAsset(db.Model):
    __tablename__ = 'media_assets'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    url = db.Column(db.Text, nullable=False, unique=True)
    filename = db.Column(db.String(255), nullable=False)
    width = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Integer, nullable=False)
    size = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=get_utc_now)

class AdminAudit(db.Model):
    __tablename__ = 'admin_audit'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(80), nullable=False)
    target_id = db.Column(db.String(36), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=get_utc_now)

class CommentModeration(db.Model):
    __tablename__ = 'comment_moderation'
    comment_id = db.Column(db.String(36), db.ForeignKey('manga_comments.id'), primary_key=True)
    hidden = db.Column(db.Boolean, nullable=False, default=False)
