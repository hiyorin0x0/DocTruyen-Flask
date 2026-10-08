"""Authenticated CMS for a server-owned comic library."""
import io
import math
import uuid
import warnings
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageOps, UnidentifiedImageError
from flask import Blueprint, jsonify, request, abort, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_, func
from app import db
from app.catalog import staff_role, manga_visible, chapter_visible
from app.models import (Manga, Chapter, ChapterImage, MangaPublication, ChapterPublication,
                        StaffRole, MediaAsset, User, MangaComment, AdminAudit, CommentModeration)

admin = Blueprint('admin', __name__)

@admin.before_request
@jwt_required()
def authorize_staff():
    if staff_role(get_jwt_identity()) not in ('admin', 'editor'):
        abort(403, description='Bạn không có quyền quản trị nội dung')

def administrator():
    if staff_role(get_jwt_identity()) != 'admin':
        abort(403, description='Chỉ quản trị viên được thực hiện thao tác này')

def body():
    value = request.get_json(silent=True)
    if not isinstance(value, dict): abort(400, description='Dữ liệu không hợp lệ')
    return value

def text(value, key, maximum, required=False):
    result = value.get(key, '')
    if not isinstance(result, str) or len(result) > maximum or (required and not result.strip()):
        abort(400, description='Trường không hợp lệ: ' + key)
    return result.strip()

def audit(action, target):
    db.session.add(AdminAudit(user_id=get_jwt_identity(), action=action, target_id=target))

def pagination(query, serializer):
    page = max(1, request.args.get('page', 1, type=int))
    result = query.paginate(page=page, per_page=20, error_out=False)
    return jsonify(data=[serializer(row) for row in result.items], total=result.total, pages=result.pages, page=page)

def manga_state(manga):
    state = db.session.get(MangaPublication, manga.id)
    if state is None:
        state = MangaPublication(manga_id=manga.id, published=True, archived=False, version=1)
        db.session.add(state)
    return state

def chapter_state(chapter):
    state = db.session.get(ChapterPublication, chapter.id)
    if state is None:
        state = ChapterPublication(chapter_id=chapter.id, published=True, archived=False, version=1)
        db.session.add(state)
    return state

def ensure_version(state, value):
    if type(value.get('version')) is not int or state.version != value['version']:
        abort(409, description='Nội dung đã được sửa ở phiên khác. Hãy tải lại trước khi lưu.')
    db.session.flush()
    cls=type(state)
    key=cls.manga_id if isinstance(state,MangaPublication) else cls.chapter_id
    identity=state.manga_id if isinstance(state,MangaPublication) else state.chapter_id
    claimed=db.session.query(cls).filter(key==identity,cls.version==value['version']).update({cls.version:cls.version+1},synchronize_session=False)
    if claimed!=1:abort(409,description='Nội dung đã được sửa ở phiên khác. Hãy tải lại trước khi lưu.')
    db.session.refresh(state)

def publication(value, state):
    for key in ('published', 'archived'):
        if key in value:
            if type(value[key]) is not bool: abort(400, description='Trạng thái không hợp lệ')
            setattr(state, key, value[key])

def manga_json(manga, detail=False):
    state = db.session.get(MangaPublication, manga.id)
    result = dict(id=manga.id, title=manga.title, author=manga.author or '', description=manga.description or '',
                  genres=manga.genres or '', status=manga.status, cover_image_url=manga.cover_image_url or '',
                  published=state.published if state else True, archived=state.archived if state else False,
                  version=state.version if state else 1, chapter_count=len(manga.chapters),
                  updated_at=manga.updated_at.isoformat() if manga.updated_at else None)
    if detail: result['chapters'] = [chapter_json(c) for c in sorted(manga.chapters, key=lambda c: c.chapter_number)]
    return result

def chapter_json(chapter, detail=False):
    state = db.session.get(ChapterPublication, chapter.id)
    result = dict(id=chapter.id, manga_id=chapter.manga_id, title=chapter.title, chapter_number=chapter.chapter_number,
                  published=state.published if state else True, archived=state.archived if state else False,
                  version=state.version if state else 1, page_count=len(chapter.images))
    if detail: result['images'] = [dict(id=p.id, image_url=p.image_url, page_number=p.page_number) for p in chapter.images]
    return result

def valid_media(url, existing=''):
    if not isinstance(url, str): abort(400, description='Ảnh không hợp lệ')
    if url == existing and url: return url
    if not MediaAsset.query.filter_by(url=url).first():
        abort(400, description='Hãy tải ảnh lên server trước khi sử dụng')
    return url

@admin.get('/dashboard')
def dashboard():
    return jsonify(mangas=Manga.query.count(), published=Manga.query.filter(manga_visible()).count(),
                   chapters=Chapter.query.count(), users=User.query.count(), comments=MangaComment.query.count(),
                   media=MediaAsset.query.count(), media_bytes=db.session.query(func.coalesce(func.sum(MediaAsset.size),0)).scalar(),
                   role=staff_role(get_jwt_identity()))

@admin.route('/mangas', methods=['GET', 'POST'])
def mangas():
    if request.method == 'GET':
        query = Manga.query
        q = request.args.get('q','')[:255]
        if q: query = query.filter(Manga.title.contains(q, autoescape=True))
        state = request.args.get('state','all')
        query = query.outerjoin(MangaPublication)
        if state == 'archived': query = query.filter(MangaPublication.archived.is_(True))
        else:
            query = query.filter(or_(MangaPublication.manga_id.is_(None), MangaPublication.archived.is_(False)))
            if state == 'draft': query = query.filter(MangaPublication.published.is_(False))
            if state == 'published': query = query.filter(manga_visible())
        return pagination(query.order_by(Manga.updated_at.desc(), Manga.id), manga_json)
    value = body()
    manga = Manga(title=text(value,'title',255,True), author=text(value,'author',100),
                  description=text(value,'description',100000), genres=text(value,'genres',255),
                  status=text(value,'status',50) or 'Đang tiến hành', cover_image_url='')
    db.session.add(manga); db.session.flush()
    db.session.add(MangaPublication(manga_id=manga.id, published=False, archived=False, version=1))
    audit('manga.create', manga.id); db.session.commit()
    return jsonify(manga_json(manga,True)),201

@admin.route('/mangas/<mid>', methods=['GET','PUT'])
def manga_item(mid):
    manga = db.get_or_404(Manga, mid)
    if request.method == 'PUT':
        value = body(); state = manga_state(manga); ensure_version(state, value)
        for key,limit,required in [('title',255,True),('author',100,False),('description',100000,False),('genres',255,False),('status',50,True)]:
            if key in value: setattr(manga,key,text(value,key,limit,required))
        if 'genres' in value:
            manga.genres = ', '.join(dict.fromkeys(p.strip() for p in manga.genres.split(',') if p.strip()))
        if 'cover_image_url' in value: manga.cover_image_url = valid_media(value['cover_image_url'], manga.cover_image_url)
        publication(value,state)
        if state.published and not state.archived:
            if not manga.cover_image_url or not Chapter.query.filter(Chapter.manga_id==mid,chapter_visible()).count():
                abort(400,description='Cần ảnh bìa và ít nhất một chương đã xuất bản')
        manga.updated_at = datetime.now(timezone.utc)
        audit('manga.update',mid); db.session.commit()
    return jsonify(manga_json(manga,True))

@admin.post('/mangas/<mid>/chapters')
def create_chapter(mid):
    manga = db.get_or_404(Manga,mid); value=body()
    number=value.get('chapter_number')
    validate_number(mid,number)
    chapter = Chapter(manga_id=mid,title=text(value,'title',255,True),chapter_number=number)
    db.session.add(chapter); db.session.flush()
    db.session.add(ChapterPublication(chapter_id=chapter.id,published=False,archived=False,version=1))
    audit('chapter.create',chapter.id); db.session.commit()
    return jsonify(chapter_json(chapter,True)),201

def validate_number(mid,number,cid=None):
    if type(number) not in (int,float) or not math.isfinite(number) or number<0: abort(400,description='Số chương không hợp lệ')
    query=Chapter.query.filter_by(manga_id=mid,chapter_number=number)
    if cid: query=query.filter(Chapter.id!=cid)
    if query.count(): abort(409,description='Số chương đã tồn tại trong truyện này')

@admin.route('/chapters/<cid>',methods=['GET','PUT'])
def chapter_item(cid):
    chapter=db.get_or_404(Chapter,cid)
    if request.method=='PUT':
        value=body();state=chapter_state(chapter);ensure_version(state,value)
        if 'title' in value: chapter.title=text(value,'title',255,True)
        if 'chapter_number' in value:
            validate_number(chapter.manga_id,value['chapter_number'],cid);chapter.chapter_number=value['chapter_number']
        if 'images' in value:
            images=value['images']
            if not isinstance(images,list) or len(images)>2000: abort(400,description='Danh sách trang không hợp lệ')
            old={p.id:p for p in chapter.images};seen=set()
            for n,item in enumerate(images,1):
                if not isinstance(item,dict): abort(400)
                pid=item.get('id')
                if pid and (pid not in old or pid in seen): abort(400,description='Trang không thuộc chương hoặc bị trùng')
                page=old.get(pid) if pid else ChapterImage(chapter_id=cid)
                page.image_url=valid_media(item.get('image_url'),page.image_url or '')
                page.page_number=n
                if not pid:db.session.add(page)
                else:seen.add(pid)
            for pid,page in old.items():
                if pid not in seen:db.session.delete(page)
            db.session.flush();db.session.expire(chapter,['images'])
        previously_published=state.published
        publication(value,state)
        if state.published and not state.archived and not chapter.images:abort(400,description='Chương xuất bản cần ít nhất một trang ảnh')
        if state.published and not previously_published:chapter.created_at=datetime.now(timezone.utc)
        chapter.manga.updated_at=datetime.now(timezone.utc)
        audit('chapter.update',cid);db.session.commit()
    return jsonify(chapter_json(chapter,True))

@admin.post('/media')
def upload_media():
    files=request.files.getlist('files')
    if not files or len(files)>100:abort(400,description='Chọn 1–100 ảnh mỗi lần tải')
    staged=[]
    for file in files:
        raw=file.read(20*1024*1024+1)
        if len(raw)>20*1024*1024:abort(413,description='Mỗi ảnh tối đa 20 MB')
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error',Image.DecompressionBombWarning)
                image=Image.open(io.BytesIO(raw))
                if image.format not in ('JPEG','PNG','WEBP','GIF','AVIF'):raise ValueError()
                if image.width*image.height>40_000_000:raise ValueError()
                image.seek(0);image.load();image=ImageOps.exif_transpose(image)
                output=io.BytesIO();image.convert('RGB').save(output,format='WEBP',quality=90,method=4)
                content=output.getvalue()
                name=uuid.uuid4().hex+'.webp'
                asset=MediaAsset(url='/media/'+name,filename=(file.filename or 'image')[:255],width=image.width,height=image.height,size=len(content),user_id=get_jwt_identity())
                staged.append((asset,name,content))
        except (OSError,ValueError,UnidentifiedImageError,Image.DecompressionBombError,Image.DecompressionBombWarning):
            abort(400,description='File không phải ảnh hợp lệ hoặc kích thước ảnh quá lớn')
    folder=Path(current_app.instance_path)/'media';folder.mkdir(parents=True,exist_ok=True)
    written=[]
    try:
        for asset,name,content in staged:
            destination=folder/name;destination.write_bytes(content);written.append(destination);db.session.add(asset)
        db.session.flush()
        for asset,_,_ in staged:audit('media.upload',asset.id)
        db.session.commit()
    except Exception:
        db.session.rollback()
        for path in written:path.unlink(missing_ok=True)
        raise
    return jsonify(data=[dict(id=a.id,url=a.url,filename=a.filename,width=a.width,height=a.height,size=a.size) for a,_,_ in staged]),201

@admin.get('/users')
def users():
    administrator()
    query=User.query
    q=request.args.get('q','')[:120]
    if q:query=query.filter(User.email.contains(q,autoescape=True))
    return pagination(query.order_by(User.created_at.desc(),User.id),lambda u:dict(id=u.id,email=u.email,name=u.profile.full_name if u.profile else '',role=staff_role(u.id)))

@admin.put('/users/<uid>/role')
def update_role(uid):
    administrator();db.get_or_404(User,uid)
    role=body().get('role')
    if role not in ('reader','editor','admin'):abort(400)
    if uid==get_jwt_identity() and role!='admin':abort(400,description='Không thể tự gỡ quyền quản trị')
    row=db.session.get(StaffRole,uid)
    if role=='reader':
        if row:db.session.delete(row)
    elif row:row.role=role
    else:db.session.add(StaffRole(user_id=uid,role=role))
    audit('role.'+role,uid);db.session.commit()
    return jsonify(role=role)

@admin.get('/comments')
def comments():
    query=db.session.query(MangaComment,Manga.title,User.email,CommentModeration.hidden).join(Manga,Manga.id==MangaComment.manga_id).join(User,User.id==MangaComment.user_id).outerjoin(CommentModeration,CommentModeration.comment_id==MangaComment.id)
    q=request.args.get('q','')[:255]
    if q:query=query.filter(MangaComment.body.contains(q,autoescape=True))
    return pagination(query.order_by(MangaComment.created_at.desc(),MangaComment.id),lambda row:dict(id=row[0].id,body=row[0].body,manga_title=row[1],email=row[2],hidden=bool(row[3])))

@admin.put('/comments/<cid>')
def moderate_comment(cid):
    db.get_or_404(MangaComment,cid);hidden=body().get('hidden')
    if type(hidden) is not bool:abort(400)
    row=db.session.get(CommentModeration,cid)
    if not row:row=CommentModeration(comment_id=cid);db.session.add(row)
    row.hidden=hidden;audit('comment.hide' if hidden else 'comment.restore',cid);db.session.commit()
    return jsonify(hidden=hidden)

@admin.get('/audit')
def audit_log():
    administrator()
    query=db.session.query(AdminAudit,User.email).join(User,User.id==AdminAudit.user_id)
    def entry(row):
        event,email=row
        kind=event.action.split('.')[0]
        model={'manga':Manga,'chapter':Chapter,'media':MediaAsset,'role':User,'comment':MangaComment}.get(kind)
        target=db.session.get(model,event.target_id) if model else None
        title=(getattr(target,'title',None) or getattr(target,'filename',None) or getattr(target,'email',None) or getattr(target,'body',None) or 'Nội dung đã xóa')[:255]
        return dict(id=event.id,action=event.action,target_id=event.target_id,target_title=title,email=email,created_at=event.created_at.isoformat())
    return pagination(query.order_by(AdminAudit.id.desc()),entry)
