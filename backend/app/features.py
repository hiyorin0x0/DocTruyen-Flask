"""Central-library features replacing the Vue source/plugin-specific services."""
import hashlib
from datetime import datetime, timedelta, timezone
from flask import Blueprint, request, jsonify, current_app, abort
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from app import db
from app.catalog import public_manga, public_chapter, manga_visible, chapter_visible
from app.models import (Manga, Chapter, Follow, HistoryManga, HistoryChapter, ReaderSettings,
                        MangaComment, CommentLike, MangaRating, ReadEvent, NotificationRead, User, CommentModeration)

features = Blueprint('features', __name__)

def data():
    value = request.get_json(silent=True)
    if not isinstance(value, dict):
        abort(400, description='Dữ liệu không hợp lệ')
    return value

def require_manga(manga_id):
    return public_manga(manga_id)

def iso(value):
    return value.isoformat() + 'Z' if value else None

def library_history(h):
    progress = HistoryChapter.query.filter_by(h_manga_id=h.id, ep_id=h.last_ch_id).first()
    return dict(mangaId=h.manga_id, mangaTitle=h.manga_name, coverUrl=h.image,
                chapterId=h.last_ch_id, chapterTitle=h.last_ch_name, readAt=iso(h.updated_at),
                page=progress.current_page if progress else 0)

@features.get('/library')
@jwt_required()
def library():
    uid = get_jwt_identity()
    return jsonify(follows=[f.manga_id for f in Follow.query.filter_by(user_id=uid).all()],
                   history=[library_history(h) for h in HistoryManga.query.filter_by(user_id=uid).order_by(HistoryManga.updated_at.desc()).all()])

@features.put('/library/follow/<manga_id>')
@jwt_required()
def set_follow(manga_id):
    m = require_manga(manga_id)
    uid = get_jwt_identity()
    value = data().get('followed')
    if type(value) is not bool:
        abort(400)
    existing = Follow.query.filter_by(user_id=uid, manga_id=manga_id).first()
    if value and not existing:
        db.session.add(Follow(user_id=uid, manga_id=m.id, manga_name=m.title, image=m.cover_image_url, source_id='central'))
    elif not value and existing:
        db.session.delete(existing)
    db.session.commit()
    return jsonify(followed=value)

@features.put('/library/history/<manga_id>')
@jwt_required()
def save_history(manga_id):
    m = require_manga(manga_id)
    value = data()
    chapter = public_chapter(m.id, value.get('chapterId'))
    page = value.get('page', 0)
    if type(page) is not int or page < 0 or page > max(0, len(chapter.images)-1):
        abort(400, description='Trang đọc không hợp lệ')
    uid = get_jwt_identity()
    h = HistoryManga.query.filter_by(user_id=uid, manga_id=m.id).first()
    if not h:
        h = HistoryManga(user_id=uid, manga_id=m.id, source_id='central')
        db.session.add(h)
        db.session.flush()
    h.manga_name, h.image = m.title, m.cover_image_url
    h.last_ch_id, h.last_ch_name = chapter.id, chapter.title
    h.updated_at = datetime.now(timezone.utc)
    progress = HistoryChapter.query.filter_by(h_manga_id=h.id, ep_id=chapter.id).first()
    if not progress:
        progress = HistoryChapter(h_manga_id=h.id, ep_id=chapter.id)
        db.session.add(progress)
    progress.current_page = page
    progress.max_page = max(progress.max_page or 0, page)
    db.session.commit()
    return jsonify(library_history(h))

@features.delete('/library/history/<manga_id>')
@jwt_required()
def remove_history(manga_id):
    h = HistoryManga.query.filter_by(user_id=get_jwt_identity(), manga_id=manga_id).first()
    if h:
        db.session.delete(h)
        db.session.commit()
    return '', 204

@features.route('/settings', methods=['GET', 'PUT'])
@jwt_required()
def settings():
    uid = get_jwt_identity()
    row = db.session.get(ReaderSettings, uid)
    if request.method == 'PUT':
        value = data()
        allowed = {'mode', 'direction', 'width', 'zoom', 'brightness', 'autoNext', 'notifications', 'locale'}
        if set(value) - allowed or value.get('mode', 'vertical') not in ['vertical','single','double'] or value.get('direction', 'ltr') not in ['ltr','rtl'] or value.get('locale','vi') not in ['vi','en','ja','zh']:
            abort(400)
        for key, lo, hi in [('width',320,1600),('zoom',50,200),('brightness',30,100)]:
            if key in value and (type(value[key]) is not int or not lo <= value[key] <= hi): abort(400)
        for key in ['autoNext','notifications']:
            if key in value and type(value[key]) is not bool: abort(400)
        if not row:
            row = ReaderSettings(user_id=uid)
            db.session.add(row)
        row.value = value
        db.session.commit()
    return jsonify(row.value if row else {})

@features.post('/reads/<manga_id>/<chapter_id>')
@jwt_required(optional=True)
def record_read(manga_id, chapter_id):
    public_chapter(manga_id, chapter_id)
    visitor = get_jwt_identity() or request.headers.get('X-Reader-Id', '')
    if not visitor or len(visitor) > 100: abort(400)
    visitor = hashlib.sha256(visitor.encode()).hexdigest()
    db.session.add(ReadEvent(manga_id=manga_id, chapter_id=chapter_id, visitor=visitor, day=datetime.now(timezone.utc).date()))
    try: db.session.commit()
    except IntegrityError: db.session.rollback()
    return '', 204

@features.get('/trending')
def trending():
    days = {'day':1,'week':7,'month':30,'all':None}.get(request.args.get('period','week'),7)
    query = db.session.query(ReadEvent.manga_id,func.count(ReadEvent.id).label('views')).join(Manga,Manga.id==ReadEvent.manga_id).filter(manga_visible())
    if days: query = query.filter(ReadEvent.day >= datetime.now(timezone.utc).date()-timedelta(days=days-1))
    rows = query.group_by(ReadEvent.manga_id).order_by(func.count(ReadEvent.id).desc(), ReadEvent.manga_id).limit(100).all()
    return jsonify(data=[dict(manga_id=r.manga_id, views=r.views) for r in rows])

@features.get('/notifications')
@jwt_required()
def notifications():
    uid = get_jwt_identity()
    read_ids = {r.chapter_id for r in NotificationRead.query.filter_by(user_id=uid).all()}
    chapters = db.session.query(Chapter, Manga).join(Manga).join(Follow, Follow.manga_id==Manga.id).filter(Follow.user_id==uid,Chapter.created_at>=Follow.created_at,manga_visible(),chapter_visible()).order_by(Chapter.created_at.desc()).limit(100).all()
    return jsonify(data=[dict(id=c.id, title=m.title, desc=c.title, time=iso(c.created_at),read=c.id in read_ids,manga_id=m.id) for c,m in chapters])

@features.put('/notifications/read')
@jwt_required()
def mark_read():
    uid = get_jwt_identity()
    ids = data().get('ids', [])
    if not isinstance(ids,list) or len(ids)>100: abort(400)
    for cid in ids:
        if isinstance(cid,str) and db.session.get(Chapter,cid) and not db.session.get(NotificationRead,(uid,cid)):
            db.session.add(NotificationRead(user_id=uid,chapter_id=cid))
    db.session.commit()
    return '', 204

@features.route('/manga/<manga_id>/comments', methods=['GET','POST'])
@jwt_required(optional=True)
def comments(manga_id):
    require_manga(manga_id)
    uid = get_jwt_identity()
    if request.method == 'POST':
        if not uid: abort(401)
        value = data()
        body = value.get('body','')
        if not isinstance(body,str) or not 1<=len(body.strip())<=2000: abort(400)
        parent = value.get('parent_id')
        if parent and not MangaComment.query.filter_by(id=parent,manga_id=manga_id).first(): abort(400)
        c = MangaComment(manga_id=manga_id,user_id=uid,body=body.strip(),parent_id=parent)
        db.session.add(c)
        db.session.commit()
        return jsonify(id=c.id),201
    page=max(1,request.args.get('page',1,type=int))
    result=MangaComment.query.filter_by(manga_id=manga_id).order_by(MangaComment.created_at.desc()).paginate(page=page,per_page=30,error_out=False)
    ids=[c.id for c in result.items]
    likes=CommentLike.query.filter(CommentLike.comment_id.in_(ids)).all() if ids else []
    hidden={r.comment_id for r in CommentModeration.query.filter(CommentModeration.comment_id.in_(ids),CommentModeration.hidden.is_(True)).all()} if ids else set()
    return jsonify(total=result.total,pages=result.pages,data=[dict(id=c.id,parent_id=c.parent_id,body='[Bình luận đã được ẩn]' if c.id in hidden else c.body,created_at=iso(c.created_at),user_id=c.user_id,
        name=c.user.profile.full_name if c.user.profile and c.user.profile.full_name else 'Độc giả',
        avatar_url=c.user.profile.avatar_url if c.user.profile else None,
        likes=sum(1 for l in likes if l.comment_id==c.id),liked=any(l.comment_id==c.id and l.user_id==uid for l in likes)) for c in result.items])

@features.route('/comments/<cid>', methods=['DELETE','PUT'])
@jwt_required()
def change_comment(cid):
    c=db.get_or_404(MangaComment,cid)
    if c.user_id!=get_jwt_identity(): abort(403)
    if request.method=='DELETE':
        # Keep replies attached without retaining the removed content.
        c.body='[Bình luận đã được xóa]'
    else:
        body=data().get('body','')
        if not isinstance(body,str) or not 1<=len(body.strip())<=2000: abort(400)
        c.body=body.strip()
    db.session.commit()
    return '',204

@features.put('/comments/<cid>/like')
@jwt_required()
def like_comment(cid):
    db.get_or_404(MangaComment,cid)
    uid=get_jwt_identity()
    value=data().get('liked')
    if type(value) is not bool: abort(400)
    row=db.session.get(CommentLike,(cid,uid))
    if value and not row: db.session.add(CommentLike(comment_id=cid,user_id=uid))
    if not value and row: db.session.delete(row)
    db.session.commit()
    return '',204

@features.route('/manga/<manga_id>/rating',methods=['GET','PUT'])
@jwt_required(optional=True)
def rating(manga_id):
    require_manga(manga_id)
    uid=get_jwt_identity()
    row=db.session.get(MangaRating,(manga_id,uid)) if uid else None
    if request.method=='PUT':
        if not uid: abort(401)
        score=data().get('score')
        if type(score) is not int or not 1<=score<=5: abort(400)
        if not row:
            row=MangaRating(manga_id=manga_id,user_id=uid)
            db.session.add(row)
        row.score=score
        db.session.commit()
    avg,count=db.session.query(func.avg(MangaRating.score),func.count(MangaRating.user_id)).filter_by(manga_id=manga_id).one()
    return jsonify(average=round(avg or 0,1),count=count,mine=row.score if row else 0)

@features.get('/health')
def health():
    db.session.execute(db.text('SELECT 1'))
    return jsonify(status='ok',database='ok',mail_configured=bool(current_app.config.get('SMTP_HOST')))
