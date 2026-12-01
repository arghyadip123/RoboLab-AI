import os,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import main
class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); main.DB=Path(self.temp.name)/'test.db'; os.environ['ROBOLAB_TEACHER_KEY']='test-key'; self.c=TestClient(main.api)
    def tearDown(self): self.c.close(); self.temp.cleanup()
    def test_accounts_and_reports(self):
        self.assertEqual(self.c.get('/api/me').status_code,401)
        self.assertEqual(self.c.post('/api/register',json={'name':'Teacher','password':'password123','role':'teacher'}).status_code,403)
        self.assertEqual(self.c.post('/api/register',json={'name':'Student','password':'password123'}).status_code,200)
        self.assertEqual(self.c.get('/api/classroom').status_code,403)
        self.assertEqual(self.c.put('/api/progress',json={'lessons':['robotics'],'quiz':5}).status_code,200)
        self.assertEqual(self.c.get('/api/progress').json()['quiz'],5)
        record={'at':'2026-01-01T00:00:00Z','kind':'autonomous','algorithm':'astar','scenario':'warehouse','status':'reached','steps':14,'collisions':0,'elapsed_ms':100,'efficiency':100}
        payload={'quiz':5,'runs':1,'records':[record]}
        self.assertEqual(self.c.put('/api/progress',json=payload).status_code,200)
        self.assertEqual(self.c.get('/api/progress').json()['records'][0]['steps'],14)
        self.assertEqual(self.c.put('/api/progress',json={'records':[{**record,'steps':-1}]}).status_code,422)
        self.assertEqual(self.c.post('/api/logout').status_code,200)
        self.assertEqual(self.c.get('/api/progress').status_code,401)
        self.assertEqual(self.c.post('/api/login',json={'name':'Student','password':'wrongpass'}).status_code,401)
        self.assertEqual(self.c.post('/api/login',json={'name':'Student','password':'password123'}).status_code,200)
        self.assertEqual(self.c.get('/api/progress').json()['quiz'],5)
        self.c.post('/api/logout')
        self.assertEqual(self.c.post('/api/register',json={'name':'Teacher','password':'password123','role':'teacher','teacher_key':'test-key'}).status_code,200)
        self.assertEqual(self.c.get('/api/classroom').json()[0]['name'],'Student')
        self.assertEqual(self.c.get('/api/classroom').json()[0]['quiz'],5)
    def test_static(self):
        self.assertEqual(self.c.get('/').status_code,200)
        self.assertEqual(self.c.get('/main.js').status_code,200)
if __name__=='__main__': unittest.main()
