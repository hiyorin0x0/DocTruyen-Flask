import unittest
from datetime import datetime,timedelta
from unittest.mock import patch
from app import create_app,db
from app.models import Manga,Chapter,ChapterImage,Follow
class Config:
 OAUTH_ENABLED=True
 PASSWORD_RESET_ENABLED=True
 SECRET_KEY="isolated-session-secret"
 TESTING=True
 SQLALCHEMY_DATABASE_URI='sqlite://'
 SQLALCHEMY_TRACK_MODIFICATIONS=False
 JWT_SECRET_KEY='isolated-test-secret-at-least-thirty-two-characters'
 SMTP_HOST=''
 FRONTEND_URL='http://localhost:4200'
class Features(unittest.TestCase):
 def setUp(self):
  self.app=create_app(Config);self.ctx=self.app.app_context();self.ctx.push();db.create_all();self.c=self.app.test_client()
  m=Manga(id='m',title='Test',genres='Action');m.chapters=[Chapter(id='c',chapter_number=1,title='One',images=[ChapterImage(image_url='/page.png',page_number=i) for i in range(3)])];db.session.add(m);db.session.commit()
  self.a=self.user('a@example.test');self.b=self.user('b@example.test')
 def tearDown(self):db.session.remove();db.drop_all();self.ctx.pop()
 def user(self,email):
  self.assertEqual(self.c.post('/api/auth/register',json=dict(email=email,password='test-password',full_name='Reader')).status_code,201)
  r=self.c.post('/api/auth/login',json=dict(email=email.upper(),password='test-password'));self.assertEqual(r.status_code,200)
  return {'Authorization':'Bearer '+r.json['access_token']}
 def test_auth(self):
  self.assertEqual(self.c.get('/api/auth/me',headers=self.a).json['full_name'],'Reader')
  self.assertEqual(self.c.put('/api/auth/profile',headers=self.a,json={'birthday':'bad'}).status_code,400)
  self.assertEqual(self.c.put('/api/auth/profile',headers=self.a,json={'birthday':'2000-02-29'}).json['birthday'],'2000-02-29')
  self.assertEqual(self.c.put('/api/auth/password',headers=self.a,json={'current_password':'wrong','password':'new-password'}).status_code,400)
  self.assertEqual(self.c.put('/api/auth/password',headers=self.a,json={'current_password':'test-password','password':'new-password'}).status_code,200)
  self.c.post('/api/auth/logout',headers=self.a);self.assertEqual(self.c.get('/api/library',headers=self.a).status_code,401)
 def test_disabled_external_auth(self):
  self.app.config.update(OAUTH_ENABLED=False,PASSWORD_RESET_ENABLED=False,GOOGLE_CLIENT_ID='configured',GOOGLE_CLIENT_SECRET='configured',SMTP_HOST='configured')
  self.assertEqual(self.c.get('/api/auth/oauth/providers').json,{'data':[],'password_reset':False})
  with patch('app.auth.oauth.remote_json') as remote,patch('app.auth.routes.smtplib.SMTP') as smtp:
   for method,path in [('get','/api/auth/oauth/google/start'),('get','/api/auth/oauth/google/callback'),('post','/api/auth/oauth/exchange'),('post','/api/auth/forgot-password'),('post','/api/auth/reset-password')]:
    self.assertEqual(getattr(self.c,method)(path).status_code,404)
   remote.assert_not_called();smtp.assert_not_called()
  self.assertEqual(self.c.get('/api/auth/me',headers=self.a).status_code,200)
 def test_follow_isolation(self):
  self.assertEqual(self.c.put('/api/library/follow/m',json={'followed':True}).status_code,401)
  self.assertEqual(self.c.put('/api/library/follow/missing',headers=self.a,json={'followed':True}).status_code,404)
  for _ in range(2):self.assertEqual(self.c.put('/api/library/follow/m',headers=self.a,json={'followed':True}).status_code,200)
  self.assertEqual(self.c.get('/api/library',headers=self.a).json['follows'],['m']);self.assertEqual(self.c.get('/api/library',headers=self.b).json['follows'],[])
  self.c.put('/api/library/follow/m',headers=self.a,json={'followed':False});self.assertEqual(self.c.get('/api/library',headers=self.a).json['follows'],[])
 def test_progress(self):
  self.assertEqual(self.c.put('/api/library/history/m',headers=self.a,json={'chapterId':'c','page':2}).status_code,200)
  self.assertEqual(self.c.get('/api/library',headers=self.a).json['history'][0]['page'],2)
  self.assertEqual(self.c.get('/api/library',headers=self.b).json['history'],[])
  self.assertEqual(self.c.put('/api/library/history/m',headers=self.a,json={'chapterId':'c','page':99}).status_code,400)
  self.c.delete('/api/library/history/m',headers=self.b);self.assertEqual(len(self.c.get('/api/library',headers=self.a).json['history']),1)
  self.c.delete('/api/library/history/m',headers=self.a);self.assertEqual(self.c.get('/api/library',headers=self.a).json['history'],[])
 def test_comments_and_rating(self):
  r=self.c.post('/api/manga/m/comments',headers=self.a,json={'body':'Comment'});self.assertEqual(r.status_code,201);cid=r.json['id']
  self.assertEqual(self.c.delete('/api/comments/'+cid,headers=self.b).status_code,403)
  self.assertEqual(self.c.post('/api/manga/m/comments',headers=self.b,json={'body':'Reply','parent_id':cid}).status_code,201)
  self.c.put('/api/comments/'+cid+'/like',headers=self.b,json={'liked':True});items=self.c.get('/api/manga/m/comments',headers=self.b).json['data'];self.assertEqual(next(c for c in items if c['id']==cid)['likes'],1)
  self.assertEqual(self.c.put('/api/manga/m/rating',headers=self.a,json={'score':6}).status_code,400)
  self.c.put('/api/manga/m/rating',headers=self.a,json={'score':4});self.c.put('/api/manga/m/rating',headers=self.b,json={'score':2});self.assertEqual(self.c.get('/api/manga/m/rating').json,{'average':3.0,'count':2,'mine':0})
 def test_trending_deduplication(self):
  for _ in range(3):self.assertEqual(self.c.post('/api/reads/m/c',headers={'X-Reader-Id':'visitor-1'}).status_code,204)
  self.assertEqual(self.c.get('/api/trending?period=day').json['data'][0]['views'],1)
  self.c.post('/api/reads/m/c',headers={'X-Reader-Id':'visitor-2'});self.assertEqual(self.c.get('/api/trending?period=week').json['data'][0]['views'],2)
 def test_notifications(self):
  self.c.put('/api/library/follow/m',headers=self.a,json={'followed':True});Follow.query.first().created_at=datetime.utcnow()-timedelta(days=1);db.session.commit()
  self.assertFalse(self.c.get('/api/notifications',headers=self.a).json['data'][0]['read'])
  self.c.put('/api/notifications/read',headers=self.a,json={'ids':['c']});self.assertTrue(self.c.get('/api/notifications',headers=self.a).json['data'][0]['read']);self.assertEqual(self.c.get('/api/notifications',headers=self.b).json['data'],[])
 def test_settings(self):
  self.assertEqual(self.c.put('/api/settings',headers=self.a,json={'mode':'double','width':1000,'locale':'ja'}).status_code,200)
  self.assertEqual(self.c.get('/api/settings',headers=self.b).json,{})
  self.assertEqual(self.c.put('/api/settings',headers=self.a,json={'brightness':101}).status_code,400)
 def test_reset_mail_and_single_use(self):
  self.assertEqual(self.c.post('/api/auth/forgot-password',json={'email':'a@example.test'}).status_code,503)
  self.app.config.update(SMTP_HOST='mail.test',SMTP_PORT=587,SMTP_TLS=True,SMTP_FROM='test@example.test',SMTP_USER='')
  with patch('app.auth.routes.smtplib.SMTP') as smtp,patch('app.auth.routes.secrets.token_urlsafe',return_value='test-reset'):
   self.assertEqual(self.c.post('/api/auth/forgot-password',json={'email':'a@example.test'}).status_code,200);smtp.return_value.__enter__.return_value.send_message.assert_called_once()
  value={'token':'test-reset','password':'reset-password'}
  self.assertEqual(self.c.post('/api/auth/reset-password',json=value).status_code,200)
  self.assertEqual(self.c.post('/api/auth/reset-password',json=value).status_code,400)
 def test_oauth_state_and_single_use_ticket(self):
  from urllib.parse import urlparse,parse_qs
  self.app.config.update(GOOGLE_CLIENT_ID='test-client',GOOGLE_CLIENT_SECRET='test-secret',OAUTH_BASE_URL='http://localhost:5000')
  self.assertEqual(self.c.get('/api/auth/oauth/twitter/start').status_code,503)
  start=self.c.get('/api/auth/oauth/google/start');self.assertEqual(start.status_code,302)
  query=parse_qs(urlparse(start.location).query);state=query['state'][0]
  self.assertEqual(query['code_challenge_method'],['S256'])
  self.assertEqual(self.app.test_client().get('/api/auth/oauth/google/callback?state='+state+'&code=test').status_code,400)
  with patch('app.auth.oauth.remote_json',side_effect=[{'access_token':'provider-token'},{'sub':'g1','email':'google@example.test','email_verified':True,'name':'Google Reader'}]):
   callback=self.c.get('/api/auth/oauth/google/callback?state='+state+'&code=test')
  self.assertEqual(callback.status_code,302)
  ticket=parse_qs(urlparse(callback.location).query)['ticket'][0]
  exchange=self.c.post('/api/auth/oauth/exchange',json={'ticket':ticket});self.assertEqual(exchange.status_code,200)
  self.assertEqual(exchange.json['user']['full_name'],'Google Reader')
  self.assertEqual(self.c.post('/api/auth/oauth/exchange',json={'ticket':ticket}).status_code,400)
  self.assertEqual(self.c.get('/api/auth/oauth/google/callback?state='+state+'&code=test').status_code,400)
 def test_oauth_does_not_link_existing_local_email(self):
  from urllib.parse import urlparse,parse_qs
  self.app.config.update(GOOGLE_CLIENT_ID='client',GOOGLE_CLIENT_SECRET='secret',OAUTH_BASE_URL='http://localhost:5000')
  state=parse_qs(urlparse(self.c.get('/api/auth/oauth/google/start').location).query)['state'][0]
  with patch('app.auth.oauth.remote_json',side_effect=[{'access_token':'token'},{'sub':'g2','email':'a@example.test','email_verified':True}]):
   callback=self.c.get('/api/auth/oauth/google/callback?state='+state+'&code=test')
  self.assertIn('oauth_error=email_exists',callback.location)
 def test_content_import_is_atomic_and_preserves_users(self):
  from pathlib import Path
  from import_content import import_library
  value={'mangas':[{'id':'imported','title':'Imported','cover':'/cover.png','chapters':[{'id':'imported-c','number':1,'pages':['/one.png','/two.png']}]}]}
  self.assertEqual(import_library(value,Path('.')),1)
  self.assertEqual(len(self.c.get('/api/manga/imported/chapters/imported-c').json['images']),2)
  value['mangas'][0]['title']='Changed'
  value['mangas'][0]['chapters'][0]['pages']=['/new.png']
  import_library(value,Path('.'))
  self.assertEqual(self.c.get('/api/manga/imported').json['title'],'Changed')
  self.assertEqual(len(self.c.get('/api/manga/imported/chapters/imported-c').json['images']),1)
  value['mangas'][0]['title']='Should roll back'
  value['mangas'][0]['chapters'][0]['pages']=['javascript:alert(1)']
  with self.assertRaises(ValueError):import_library(value,Path('.'))
  self.assertEqual(self.c.get('/api/manga/imported').json['title'],'Changed')
  self.assertEqual(self.c.get('/api/auth/me',headers=self.a).status_code,200)
 def test_reader_zoom_limits(self):
  self.assertEqual(self.c.put('/api/settings',headers=self.a,json={'zoom':150}).status_code,200)
  self.assertEqual(self.c.get('/api/settings',headers=self.a).json['zoom'],150)
  self.assertEqual(self.c.put('/api/settings',headers=self.a,json={'zoom':201}).status_code,400)
  self.assertEqual(self.c.put('/api/settings',headers=self.a,json={'zoom':True}).status_code,400)
 def test_x_oauth_flow(self):
  from urllib.parse import urlparse,parse_qs
  self.app.config.update(TWITTER_CLIENT_ID='client',TWITTER_CLIENT_SECRET='secret',OAUTH_BASE_URL='http://localhost:5000')
  state=parse_qs(urlparse(self.c.get('/api/auth/oauth/twitter/start').location).query)['state'][0]
  with patch('app.auth.oauth.remote_json',side_effect=[{'access_token':'token'},{'data':{'id':'x1','name':'X Reader'}}]) as remote:
   callback=self.c.get('/api/auth/oauth/twitter/callback?state='+state+'&code=test')
   self.assertTrue(remote.call_args_list[0].args[2]['Authorization'].startswith('Basic '))
  ticket=parse_qs(urlparse(callback.location).query)['ticket'][0]
  self.assertEqual(self.c.post('/api/auth/oauth/exchange',json={'ticket':ticket}).json['user']['full_name'],'X Reader')
 def test_register_rejects_invalid_email(self):
  self.assertEqual(self.c.post('/api/auth/register',json={'email':'bad@@mail','password':'test-password'}).status_code,400)
if __name__=='__main__':unittest.main()
