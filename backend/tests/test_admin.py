import io
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from app import create_app, db
from app.models import User, StaffRole, MediaAsset, MangaPublication, ChapterPublication

class Config:
    TESTING=True
    SECRET_KEY='cms-test-session'
    JWT_SECRET_KEY='cms-test-jwt-secret-with-at-least-32-characters'
    SQLALCHEMY_DATABASE_URI='sqlite://'
    SQLALCHEMY_TRACK_MODIFICATIONS=False

class AdminCms(unittest.TestCase):
    def setUp(self):
        self.app=create_app(Config)
        self.directory=tempfile.TemporaryDirectory()
        self.app.instance_path=self.directory.name
        self.ctx=self.app.app_context();self.ctx.push();db.create_all();self.client=self.app.test_client()
        self.admin=self.account('admin@example.test','admin')
        self.editor=self.account('editor@example.test','editor')
        self.reader=self.account('reader@example.test','reader')
    def tearDown(self):
        db.session.remove();db.drop_all();self.ctx.pop();self.directory.cleanup()
    def account(self,email,role):
        self.client.post('/api/auth/register',json={'email':email,'password':'test-password','role':'admin'})
        user=User.query.filter_by(email=email).one()
        if role!='reader':db.session.add(StaffRole(user_id=user.id,role=role));db.session.commit()
        response=self.client.post('/api/auth/login',json={'email':email,'password':'test-password'})
        self.assertEqual(response.json['user']['role'],role)
        return {'Authorization':'Bearer '+response.json['access_token']}
    def get(self,path,headers=None):return self.client.get('/api/admin'+path,headers=headers or self.admin)
    def post(self,path,data):return self.client.post('/api/admin'+path,headers=self.admin,json=data)
    def put(self,path,data):return self.client.put('/api/admin'+path,headers=self.admin,json=data)
    def image(self,color='pink'):
        output=io.BytesIO();Image.new('RGB',(32,48),color).save(output,'PNG');output.seek(0);return output
    def upload(self,count=1):
        response=self.client.post('/api/admin/media',headers=self.admin,data={'files':[(self.image(),'page'+str(i)+'.png') for i in range(count)]})
        self.assertEqual(response.status_code,201)
        return response.json['data']
    def create(self):
        response=self.post('/mangas',{'title':'Server-owned comic','genres':'Action'})
        self.assertEqual(response.status_code,201)
        return response.json
    def published(self):
        manga=self.create();assets=self.upload(2)
        chapter=self.post('/mangas/'+manga['id']+'/chapters',{'title':'Chapter one','chapter_number':1}).json
        chapter=self.put('/chapters/'+chapter['id'],{'version':1,'images':[{'image_url':a['url']} for a in assets],'published':True}).json
        manga=self.put('/mangas/'+manga['id'],{'version':1,'cover_image_url':assets[0]['url'],'published':True}).json
        return manga,chapter
    def test_staff_permissions_and_role_changes(self):
        self.assertEqual(self.client.get('/api/admin/dashboard').status_code,401)
        self.assertEqual(self.get('/dashboard',self.reader).status_code,403)
        self.assertEqual(self.get('/dashboard',self.editor).status_code,200)
        self.assertEqual(self.get('/users',self.editor).status_code,403)
        reader=User.query.filter_by(email='reader@example.test').one()
        self.assertEqual(self.put('/users/'+reader.id+'/role',{'role':'editor'}).status_code,200)
        self.assertEqual(self.get('/dashboard',self.reader).status_code,200)
        self.assertEqual(self.put('/users/'+reader.id+'/role',{'role':'reader'}).status_code,200)
        self.assertEqual(self.get('/dashboard',self.reader).status_code,403)
        admin=User.query.filter_by(email='admin@example.test').one()
        self.assertEqual(self.put('/users/'+admin.id+'/role',{'role':'reader'}).status_code,400)
    def test_draft_publish_archive_restore(self):
        manga=self.create();mid=manga['id']
        self.assertEqual(self.client.get('/api/manga/'+mid).status_code,404)
        self.assertEqual(self.client.get('/api/manga/').json['data'],[])
        self.assertEqual(self.put('/mangas/'+mid,{'version':1,'published':True}).status_code,400)
        self.assertEqual(self.get('/mangas/'+mid).json['version'],1)
        manga,chapter=self.published();mid=manga['id'];cid=chapter['id']
        self.assertEqual(self.client.get('/api/manga/'+mid).json['chapters'][0]['id'],cid)
        self.assertEqual(self.client.get('/api/manga/'+mid+'/chapters/'+cid).status_code,200)
        response=self.put('/mangas/'+mid,{'version':manga['version'],'archived':True})
        self.assertEqual(response.status_code,200);manga=response.json
        for path in ['/api/manga/'+mid,'/api/manga/'+mid+'/chapters/'+cid,'/api/manga/'+mid+'/rating','/api/manga/'+mid+'/comments']:
            self.assertEqual(self.client.get(path).status_code,404)
        self.assertEqual(self.client.post('/api/reads/'+mid+'/'+cid,headers={'X-Reader-Id':'visitor'}).status_code,404)
        self.assertEqual(self.get('/mangas?state=archived').json['total'],1)
        self.assertEqual(self.put('/mangas/'+mid,{'version':manga['version'],'archived':False}).status_code,200)
        self.assertEqual(self.client.get('/api/manga/'+mid+'/chapters/'+cid).json['images'][0]['id'],chapter['images'][0]['id'])
    def test_ordering_ownership_and_stale_edits(self):
        manga,chapter=self.published();cid=chapter['id']
        images=list(reversed(chapter['images']))
        response=self.put('/chapters/'+cid,{'version':chapter['version'],'images':images})
        self.assertEqual(response.status_code,200)
        self.assertEqual([p['id'] for p in response.json['images']],[p['id'] for p in images])
        self.assertEqual(self.put('/chapters/'+cid,{'version':chapter['version'],'title':'stale'}).status_code,409)
        self.assertEqual(self.get('/chapters/'+cid).json['title'],chapter['title'])
        other=self.post('/mangas/'+manga['id']+'/chapters',{'title':'Two','chapter_number':2}).json
        self.assertEqual(self.put('/chapters/'+other['id'],{'version':1,'images':images}).status_code,400)
        self.assertEqual(self.post('/mangas/'+manga['id']+'/chapters',{'title':'Duplicate','chapter_number':1}).status_code,409)
    def test_upload_validation_atomic_batch_and_local_content(self):
        response=self.client.post('/api/admin/media',headers=self.admin,data={'files':[(self.image(),'good.png'),(io.BytesIO(b'<script>bad</script>'),'fake.png')]})
        self.assertEqual(response.status_code,400);self.assertEqual(MediaAsset.query.count(),0)
        self.assertFalse((Path(self.directory.name)/'media').exists())
        asset=self.upload()[0]
        local=Path(self.directory.name)/'media'/asset['url'].rsplit('/',1)[-1]
        with Image.open(local) as image:self.assertEqual(image.format,'WEBP')
        response=self.client.get(asset['url']);self.assertEqual(response.status_code,200);response.close()
        manga=self.create()
        self.assertEqual(self.put('/mangas/'+manga['id'],{'version':1,'cover_image_url':'https://remote.test/image.png'}).status_code,400)
    def test_moderation_keeps_replies_and_can_restore(self):
        manga,chapter=self.published();mid=manga['id']
        response=self.client.post('/api/manga/'+mid+'/comments',headers=self.reader,json={'body':'Original comment'})
        cid=response.json['id']
        self.assertEqual(self.put('/comments/'+cid,{'hidden':True}).status_code,200)
        self.assertEqual(self.client.get('/api/manga/'+mid+'/comments').json['data'][0]['body'],'[Bình luận đã được ẩn]')
        self.assertEqual(self.get('/comments').json['data'][0]['body'],'Original comment')
        self.assertEqual(self.put('/comments/'+cid,{'hidden':False}).status_code,200)
        self.assertEqual(self.client.get('/api/manga/'+mid+'/comments').json['data'][0]['body'],'Original comment')
    def test_unpublished_chapter_is_hidden_and_audited(self):
        manga,chapter=self.published();cid=chapter['id'];mid=manga['id']
        self.assertEqual(self.put('/chapters/'+cid,{'version':chapter['version'],'published':False}).status_code,200)
        self.assertEqual(self.client.get('/api/manga/'+mid).json['chapters'],[])
        self.assertEqual(self.client.get('/api/manga/'+mid+'/chapters/'+cid).status_code,404)
        self.assertEqual(self.client.get('/api/manga/').json['data'][0]['latest_chapter'],None)
        self.assertGreater(self.get('/audit').json['total'],0)
        self.assertEqual(self.get('/dashboard').json['media'],2)
