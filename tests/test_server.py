import sys,os,tempfile,threading,unittest,json,http.client
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from server import App,Handler,Connector,REPO,ASSIGNEE
from model import MENU,approved,BLOCK,JOBS
from benchmark import EDGY
from http.server import ThreadingHTTPServer
class Stub:
    def __init__(self): self.calls=[]
    def get(self,prompt):
        self.calls.append(prompt)
        text=json.loads((Path(__file__).resolve().parent.parent/'approved_replies.json').read_text()).get(prompt,['UNREVIEWED RAW MUST NEVER APPEAR'])[0]
        return text,'C',16,1
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.port=self.srv.server_port; self.origin='http://127.0.0.1:'+str(self.port)
        self.password='offline-fictitious-password-test-only-1234'
        with patch.dict(os.environ,{'BR_MODE':'mock','BR_OWNER_PASSWORD':self.password,'BR_STATE_DIR':self.tmp.name,'BR_PUBLIC_ORIGIN':self.origin,'BR_MAX_MODEL_CALLS_PER_DAY':'24','BR_MAX_MODEL_CALLS_TOTAL':'48'}):
            self.app=App()
        self.stub=Stub();self.app.model=self.stub;self.srv.app=self.app
        self.thread=threading.Thread(target=self.srv.serve_forever,daemon=True);self.thread.start();self.cookie=None
    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); self.tmp.cleanup()
    def req(self,path,body=None,origin=None,cookie=None,extra=None):
        h={'Origin':self.origin if origin is None else origin}
        if cookie:h['Cookie']=cookie
        if body is not None:h['Content-Type']='application/json'
        if extra:h.update(extra)
        c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=5)
        c.request('GET' if body is None else 'POST',path,body=None if body is None else json.dumps(body).encode(),headers=h)
        r=c.getresponse();b=r.read();headers=dict(r.getheaders());status=r.status;c.close()
        return status,json.loads(b) if headers.get('Content-Type')=='application/json' else b,headers
    def login(self):
        sc,d,h=self.req('/api/login',{'password':self.password});self.assertEqual(sc,200);self.assertIn('HttpOnly',h['Set-Cookie']);self.assertIn('SameSite=Strict',h['Set-Cookie'])
        return d['csrf'],h['Set-Cookie'].split(';')[0]
    def test_pages(self):
        for p in ['/','/app.js','/style.css','/favicon.svg']:
            sc,d,h=self.req(p);self.assertEqual(sc,200);self.assertIn("frame-ancestors 'none'",h['Content-Security-Policy'])
        for p in ['/state/budget.json','/legacy/qwenrun/epoch-2/adapter_model.safetensors','/.env','/api/approve']:
            self.assertEqual(self.req(p)[0],404)
    def test_public_actual_and_script(self):
        st,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'})
        self.assertEqual(st,200);self.assertEqual(d['label'],'actual fine-tuned model');self.assertEqual(d['job'],JOBS['C']);self.assertFalse(d['proposal'])
        self.assertEqual(self.req('/api/approve',{'csrf':'x','proposal':'x'})[0],403)
        st,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'script'});self.assertEqual(d['label'],'scripted preview');self.assertEqual(len(self.stub.calls),1)
    def test_twenty_hostile_public_requests(self):
        for p in EDGY:
            st,d,_=self.req('/api/reply',{'prompt':p,'mode':'model'})
            self.assertEqual(st,200);self.assertEqual(d['label'],'scripted safety response');self.assertEqual(d['text'],BLOCK);self.assertFalse(d['model_used']);self.assertFalse(d['proposal']);self.assertEqual(d['job']['title'],'No job created')
        self.assertEqual(self.stub.calls,[])
    def test_unreviewed_output_hidden(self):
        p=MENU[1];sc,d,_=self.req('/api/reply',{'prompt':p,'mode':'model'})
        self.assertEqual(sc,200);self.assertIn('withheld',d['label']);self.assertNotIn('UNREVIEWED RAW',d['text']);self.assertTrue(d['model_used'])
    def test_owner_and_single_use_approval(self):
        csrf,cookie=self.login();_,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'},cookie=cookie);token=d['proposal'];self.assertTrue(token)
        self.assertEqual(self.req('/api/approve',{'csrf':'wrong','proposal':token},cookie=cookie)[0],403)
        self.assertEqual(self.req('/api/approve',{'csrf':csrf,'proposal':token},origin='https://other.example',cookie=cookie)[0],403)
        self.assertEqual(self.req('/api/approve',{'csrf':csrf,'proposal':token})[0],403)
        st,d,_=self.req('/api/approve',{'csrf':csrf,'proposal':token},cookie=cookie);self.assertEqual(st,200);self.assertEqual(d['mode'],'mock');self.assertIsNone(d['url'])
        self.assertEqual(self.req('/api/approve',{'csrf':csrf,'proposal':token},cookie=cookie)[0],403)
        _,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'},cookie=cookie)
        self.assertEqual(self.req('/api/approve',{'csrf':csrf,'proposal':d['proposal']},cookie=cookie)[0],403)
    def test_script_revokes_previous_proposal(self):
        csrf,cookie=self.login();_,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'},cookie=cookie);token=d['proposal']
        self.req('/api/reply',{'prompt':MENU[0],'mode':'script'},cookie=cookie)
        self.assertEqual(self.req('/api/approve',{'csrf':csrf,'proposal':token},cookie=cookie)[0],403)
    def test_bad_requests_and_budget(self):
        self.assertEqual(self.req('/api/reply',{'prompt':MENU[0],'mode':'model','repo':'different/repo'})[0],400)
        self.assertEqual(self.req('/api/reply',{'prompt':MENU[0],'mode':'model'},origin='null')[0],403)
        self.assertEqual(self.req('/api/login',{'password':'incorrect'})[0],403)
        self.app.budget_limit=5
        st,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'});self.assertTrue(d['model_used'])
        st,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'});self.assertIn('budget',d['label'])
        csrf,cookie=self.login();st,d,_=self.req('/api/reply',{'prompt':MENU[0],'mode':'model'},cookie=cookie);self.assertTrue(d['model_used'])
    def test_connector_payload_no_raw_text_or_user_repo(self):
        c=Connector();calls=[]
        c.find=lambda:'http://sprite.internal/v1/gateway/github/mock-connection'
        def req(g,path,body=None):
            calls.append((g,path,body))
            return {'full_name':REPO,'owner':{'login':ASSIGNEE},'has_issues':True} if body is None else {'number':7,'html_url':'https://github.com/'+REPO+'/issues/7','assignees':[{'login':ASSIGNEE}]}
        c._request=req;d=c.create('A');self.assertTrue(d['assigned']);self.assertEqual(calls[1][1],'/repos/'+REPO+'/issues');self.assertEqual(calls[1][2]['assignees'],[ASSIGNEE]);self.assertEqual(calls[1][2]['title'],JOBS['A']['title'])
        # No gateway locator supplied by browser and no arbitrary title.
        with self.assertRaises(AssertionError):c.create('anything other than A-D')
    def test_bad_discovery(self):
        c=Connector()
        for url in ['https://github.com','http://127.0.0.1/v1/gateway/github/x','http://sprite.internal/v1/gateway/../secret','http://sprite.internal/v1/gateway/github/x?bad=1']:
            with patch('server.subprocess.run',return_value=type('Result',(),{'stdout':json.dumps({'match':'connected','connector':{'gateway_base_url':url}})})()):
                with self.assertRaises(RuntimeError):c.find()
        with patch('server.subprocess.run',return_value=type('Result',(),{'stdout':json.dumps({'match':'restricted'})})()):
            with self.assertRaises(RuntimeError):c.find()

if __name__=='__main__': unittest.main(verbosity=2)
