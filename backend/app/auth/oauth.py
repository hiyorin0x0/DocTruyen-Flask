"""OAuth code + PKCE. Provider credentials never leave the Flask server."""
import base64
import hashlib
import json
import secrets
from datetime import datetime,timedelta
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from flask import current_app,request,session,redirect,jsonify,abort
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash
from app import db
from app.auth import auth_bp
from app.auth.routes import payload,user_json
from app.models import User,Profile,OAuthIdentity,OAuthState,OAuthTicket
PROVIDERS={
 'google':dict(authorize='https://accounts.google.com/o/oauth2/v2/auth',token='https://oauth2.googleapis.com/token',userinfo='https://openidconnect.googleapis.com/v1/userinfo',scope='openid email profile'),
 'twitter':dict(authorize='https://x.com/i/oauth2/authorize',token='https://api.x.com/2/oauth2/token',userinfo='https://api.x.com/2/users/me?user.fields=profile_image_url',scope='tweet.read users.read')
}
def digest(value):return hashlib.sha256(value.encode()).hexdigest()
def credentials(provider):
 if provider not in PROVIDERS:abort(404)
 config=current_app.config
 return config.get(provider.upper()+'_CLIENT_ID',''),config.get(provider.upper()+'_CLIENT_SECRET','')
def remote_json(url,form=None,headers=None):
 req=Request(url,data=urlencode(form).encode() if form else None,headers=headers or {})
 with urlopen(req,timeout=15) as response:return json.load(response)
@auth_bp.get('/oauth/providers')
def providers():
 return jsonify(data=[dict(id=p,enabled=all(credentials(p))) for p in PROVIDERS] if current_app.config.get('OAUTH_ENABLED',False) else [],password_reset=bool(current_app.config.get('PASSWORD_RESET_ENABLED',False) and current_app.config.get('SMTP_HOST')))

@auth_bp.before_request
def disabled_auth_features():
 path=request.path
 if '/oauth/' in path and not path.endswith('/oauth/providers') and not current_app.config.get('OAUTH_ENABLED',False):
  abort(404,description='Tính năng đăng nhập ngoài đang tắt')
 if path.endswith(('/forgot-password','/reset-password')) and not current_app.config.get('PASSWORD_RESET_ENABLED',False):
  abort(404,description='Tính năng đặt lại mật khẩu qua email đang tắt')
@auth_bp.get('/oauth/<provider>/start')
def start(provider):
 client_id,secret=credentials(provider)
 if not client_id or not secret:abort(503,description='Nhà cung cấp đăng nhập chưa được cấu hình')
 state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
 db.session.add(OAuthState(digest=digest(state),provider=provider,verifier=verifier,expires_at=datetime.utcnow()+timedelta(minutes=10)));db.session.commit()
 session['oauth_state']=state
 callback=current_app.config['OAUTH_BASE_URL'].rstrip('/')+'/api/auth/oauth/'+provider+'/callback'
 challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
 return redirect(PROVIDERS[provider]['authorize']+'?'+urlencode(dict(client_id=client_id,redirect_uri=callback,response_type='code',scope=PROVIDERS[provider]['scope'],state=state,code_challenge=challenge,code_challenge_method='S256')))
@auth_bp.get('/oauth/<provider>/callback')
def callback(provider):
 client_id,secret=credentials(provider)
 state=request.args.get('state','')
 if not state or not secrets.compare_digest(session.get('oauth_state',''),state):abort(400,description='OAuth state không hợp lệ')
 session.pop('oauth_state',None)
 row=db.session.get(OAuthState,digest(state))
 if not row or row.provider!=provider or row.expires_at<datetime.utcnow():abort(400)
 verifier=row.verifier
 if OAuthState.query.filter_by(digest=row.digest).delete()!=1:abort(400)
 db.session.commit()
 if request.args.get('error'):return redirect(current_app.config['FRONTEND_URL'].rstrip('/')+'/account?oauth_error=cancelled')
 code=request.args.get('code','')
 if not code:abort(400)
 callback_url=current_app.config['OAUTH_BASE_URL'].rstrip('/')+'/api/auth/oauth/'+provider+'/callback'
 form=dict(grant_type='authorization_code',code=code,redirect_uri=callback_url,client_id=client_id,code_verifier=verifier)
 headers={'Content-Type':'application/x-www-form-urlencoded'}
 if provider=='google':form['client_secret']=secret
 else:headers['Authorization']='Basic '+base64.b64encode((client_id+':'+secret).encode()).decode()
 try:
  token=remote_json(PROVIDERS[provider]['token'],form,headers)['access_token']
  info=remote_json(PROVIDERS[provider]['userinfo'],headers={'Authorization':'Bearer '+token})
  if provider=='google':
   if info.get('email_verified') is not True:abort(400,description='Email Google chưa được xác minh')
   subject=info['sub'];email=info['email'].lower();name=info.get('name','');avatar=info.get('picture','')
  else:
   info=info['data'];subject=info['id'];email='x-'+subject+'@oauth.invalid';name=info.get('name','');avatar=info.get('profile_image_url','')
 except (OSError,ValueError,KeyError):abort(502,description='Không xác thực được với nhà cung cấp')
 identity=db.session.get(OAuthIdentity,(provider,subject))
 if identity:user=db.get_or_404(User,identity.user_id)
 else:
  # Never silently link an unverified local account by matching email.
  if User.query.filter_by(email=email).first():return redirect(current_app.config['FRONTEND_URL'].rstrip('/')+'/account?oauth_error=email_exists')
  user=User(email=email,password_hash=generate_password_hash(secrets.token_urlsafe(64)))
  user.profile=Profile(full_name=name[:100],avatar_url=avatar)
  db.session.add(user);db.session.flush();db.session.add(OAuthIdentity(provider=provider,subject=subject,user_id=user.id))
 ticket=secrets.token_urlsafe(32);db.session.add(OAuthTicket(digest=digest(ticket),user_id=user.id,expires_at=datetime.utcnow()+timedelta(seconds=60)));db.session.commit()
 return redirect(current_app.config['FRONTEND_URL'].rstrip('/')+'/oauth?ticket='+ticket)
@auth_bp.post('/oauth/exchange')
def exchange():
 ticket=payload().get('ticket','')
 if not isinstance(ticket,str):abort(400)
 row=db.session.get(OAuthTicket,digest(ticket))
 if not row or row.expires_at<datetime.utcnow():abort(400,description='Phiên đăng nhập đã hết hạn')
 uid=row.user_id
 if OAuthTicket.query.filter_by(digest=row.digest).delete()!=1:abort(400)
 db.session.commit();user=db.get_or_404(User,uid)
 return jsonify(access_token=create_access_token(identity=user.id),user=user_json(user))
