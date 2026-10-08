import hashlib
import re
import secrets
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage
from urllib.parse import urlparse
from flask import request, jsonify, current_app, abort
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from app.auth import auth_bp
from app.models import User, Profile, RevokedToken, PasswordReset
from app import db


def payload():
    value=request.get_json(silent=True)
    if not isinstance(value,dict): abort(400,description='Dữ liệu không hợp lệ')
    return value


def user_json(user):
    from app.catalog import staff_role
    profile=user.profile
    return dict(id=user.id,email=user.email,role=staff_role(user.id),full_name=profile.full_name if profile else '',
                avatar_url=profile.avatar_url if profile and profile.avatar_url else '/assets/avatar_login.webp',
                genre=profile.genre if profile else None, birthday=profile.birthday.isoformat() if profile and profile.birthday else None)


def password_valid(password):
    return isinstance(password,str) and 8 <= len(password) <= 128

@auth_bp.post('/register')
def register():
    value=payload()
    email=value.get('email','')
    password=value.get('password')
    if not isinstance(email,str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email.strip()) or len(email)>120 or not password_valid(password):
        abort(400,description='Email hợp lệ và mật khẩu 8–128 ký tự là bắt buộc')
    email=email.strip().lower()
    if User.query.filter_by(email=email).first(): abort(409,description='Email đã được sử dụng')
    name=value.get('full_name','')
    if not isinstance(name,str) or len(name)>100: abort(400)
    user=User(email=email,password_hash=generate_password_hash(password))
    user.profile=Profile(full_name=name.strip())
    db.session.add(user)
    db.session.commit()
    return jsonify(message='Đăng ký thành công'),201

@auth_bp.post('/login')
def login():
    value=payload()
    email=value.get('email','')
    password=value.get('password','')
    if not isinstance(email,str) or not isinstance(password,str): abort(400)
    user=User.query.filter_by(email=email.strip().lower()).first()
    if not user or not check_password_hash(user.password_hash,password): abort(401,description='Email hoặc mật khẩu không đúng')
    token=create_access_token(identity=user.id)
    return jsonify(token=token,access_token=token,user=user_json(user))

@auth_bp.post('/logout')
@jwt_required()
def logout():
    db.session.add(RevokedToken(jti=get_jwt()['jti']))
    db.session.commit()
    return '',204

@auth_bp.get('/me')
@jwt_required()
def me():
    return jsonify(user_json(db.get_or_404(User,get_jwt_identity())))

@auth_bp.put('/password')
@jwt_required()
def password():
    value=payload()
    user=db.get_or_404(User,get_jwt_identity())
    old=value.get('current_password','')
    if not isinstance(old,str) or not check_password_hash(user.password_hash,old): abort(400,description='Mật khẩu hiện tại không đúng')
    if not password_valid(value.get('password')): abort(400,description='Mật khẩu cần 8–128 ký tự')
    user.password_hash=generate_password_hash(value['password'])
    db.session.commit()
    return jsonify(message='Đã đổi mật khẩu')

@auth_bp.put('/profile')
@jwt_required()
def update_auth_profile():
    user=db.get_or_404(User,get_jwt_identity())
    value=payload()
    profile=user.profile or Profile(id=user.id)
    for key in ['full_name','avatar_url']:
        if key in value:
            v=value[key]
            if not isinstance(v,str) or len(v)>(100 if key=='full_name' else 2048): abort(400)
            if key=='avatar_url' and v and not (v.startswith('/assets/') or urlparse(v).scheme in ['http','https']): abort(400)
            setattr(profile,key,v.strip())
    if 'genre' in value:
        if value['genre'] is not None and type(value['genre']) is not bool: abort(400)
        profile.genre=value['genre']
    if 'birthday' in value:
        try: profile.birthday=datetime.strptime(value['birthday'],'%Y-%m-%d').date() if value['birthday'] else None
        except (TypeError,ValueError): abort(400,description='Ngày sinh không hợp lệ')
    db.session.add(profile)
    db.session.commit()
    return jsonify(user_json(user))

@auth_bp.post('/forgot-password')
def forgot_password():
    if not current_app.config.get('SMTP_HOST'):
        return jsonify(message='Chưa cấu hình máy chủ email. Vui lòng liên hệ quản trị viên.'),503
    email=payload().get('email','')
    if not isinstance(email,str): abort(400)
    user=User.query.filter_by(email=email.strip().lower()).first()
    message='Nếu email tồn tại, liên kết đặt lại mật khẩu sẽ được gửi.'
    if user:
        recent=PasswordReset.query.filter_by(user_id=user.id,used=False).filter(PasswordReset.expires_at>datetime.utcnow()+timedelta(minutes=29)).first()
        if not recent:
            token=secrets.token_urlsafe(32)
            row=PasswordReset(digest=hashlib.sha256(token.encode()).hexdigest(),user_id=user.id,expires_at=datetime.utcnow()+timedelta(minutes=30))
            link=current_app.config['FRONTEND_URL'].rstrip('/')+'/reset-password?token='+token
            mail=EmailMessage()
            mail['Subject']='Raiku — Đặt lại mật khẩu'
            mail['From']=current_app.config['SMTP_FROM']
            mail['To']=user.email
            mail.set_content('Liên kết có hiệu lực 30 phút: '+link)
            try:
                mail_transport=smtplib.SMTP_SSL if current_app.config.get('SMTP_SSL') else smtplib.SMTP
                with mail_transport(current_app.config['SMTP_HOST'],current_app.config['SMTP_PORT'],timeout=15) as server:
                    if current_app.config['SMTP_TLS'] and not current_app.config.get('SMTP_SSL'): server.starttls()
                    if current_app.config.get('SMTP_USER'): server.login(current_app.config['SMTP_USER'],current_app.config['SMTP_PASSWORD'])
                    server.send_message(mail)
                db.session.add(row)
                db.session.commit()
            except (OSError,smtplib.SMTPException):
                current_app.logger.error('Password reset email delivery failed')
                return jsonify(message='Không gửi được email. Vui lòng thử lại sau.'),503
    return jsonify(message=message)

@auth_bp.post('/reset-password')
def reset_password():
    value=payload()
    token=value.get('token','')
    if not isinstance(token,str) or not password_valid(value.get('password')): abort(400)
    digest=hashlib.sha256(token.encode()).hexdigest()
    row=db.session.get(PasswordReset,digest)
    if not row or row.used or row.expires_at<=datetime.utcnow(): abort(400,description='Liên kết không hợp lệ hoặc đã hết hạn')
    claimed=PasswordReset.query.filter_by(digest=digest,used=False).update({'used':True})
    if claimed!=1: abort(400)
    user=db.get_or_404(User,row.user_id)
    user.password_hash=generate_password_hash(value['password'])
    db.session.commit()
    return jsonify(message='Đã đặt lại mật khẩu. Bạn có thể đăng nhập.')
