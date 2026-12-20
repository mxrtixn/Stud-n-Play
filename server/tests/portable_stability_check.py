"""Run separately: python server/tests/portable_stability_check.py
Real HTTP integration, isolated temporary SQLite; no live API or model downloads.
"""
import os,sys,tempfile,threading,time,unittest,asyncio,json,socket,concurrent.futures
from pathlib import Path
from urllib.request import build_opener,HTTPCookieProcessor,Request
from urllib.error import HTTPError
from unittest.mock import patch
os.environ['FQ_PORTABLE']='1'
os.environ['AI_PROVIDER']='demo'
os.environ['HF_SEMANTIC']='0'
os.environ['HF_WHISPER']='0'
os.environ['HF_KOKORO']='0'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main
from portable import build_server
from resilience import WorkerPool
from http.cookiejar import CookieJar

class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();main.DB_PATH=Path(cls.tmp.name)/'test.sqlite';main.init_db()
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
            probe.connect(('192.0.2.1',9));cls.ip=probe.getsockname()[0]
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        cls.server=build_server(main.app,main.ROOT/'web'/'standalone',port,lan=True,addresses=[cls.ip]);cls.base=f'http://{cls.ip}:{port}'
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.tmp.cleanup()
    def req(self,op,path,data=None):
        req=Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
        try:
            with op.open(req,timeout=45) as r:return r.status,json.loads(r.read())
        except HTTPError as e:return e.code,json.loads(e.read())
    def student(self,name):
        op=build_opener(HTTPCookieProcessor(CookieJar()))
        code,_=self.req(op,'/api/auth/signup',dict(name=name,email=name+'@example.test',password='password-12345',country='Morocco',institution='ESTBM',major='IDIA',class_code='IDIA-2'));self.assertEqual(code,201);return op
    def start(self,op):
        code,body=self.req(op,'/api/sessions/start',dict(room_id='lost-luggage',play_style='ranked'));self.assertEqual(code,201);return body['session']
    def answer(self,op,s,text):
        return self.req(op,'/api/sessions/'+s['id']+'/message',dict(text=text,source='text',expected_turn=s['turns']))
    def test_multiuser_and_duplicate(self):
        ops=[self.student('Learner'+str(i)) for i in range(4)]
        sessions=[self.start(op) for op in ops]
        answers=['I lost my suitcase after my flight arrived.','My suitcase is black and has two wheels.','Could you tell me how to track my luggage?']
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            for answer in answers:
                results=list(pool.map(lambda pair:self.answer(pair[0],pair[1],answer),zip(ops,sessions)))
                for status,data in results:self.assertEqual(status,200,data)
                old=sessions;sessions=[d['session'] for _,d in results];time.sleep(.48)
            for op,s,previous in zip(ops,sessions,old):
                self.assertEqual(s['status'],'completed');self.assertGreater(s['ranked_xp'],0)
                self.assertEqual(self.answer(op,previous,answers[-1])[0],409)
                self.assertEqual(self.req(op,'/api/sessions/'+s['id'])[1]['session']['turns'],3)
                self.assertEqual(self.req(op,'/api/admin/config')[0],403)
        with main.db() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM xp_events').fetchone()[0],4)
    def test_timeout_recovery(self):
        op=self.student('Timeout');s=self.start(op)
        # Artificially shorten only the worker deadline; a hung underlying operation keeps running.
        from ai_provider import NETWORK
        original=NETWORK.run
        async def short(fn,timeout):return await original(fn,.1)
        def stuck(*args,**kwargs):time.sleep(2);return ({'reply':'Thank you.','student_intent':'answer','extracted_facts':{},'objectives_addressed':[],'english_tip':'','english_category':'none'}, {})
        with patch.object(main, 'AI_PROVIDER', 'gemini'), \
                patch.object(main.PROVIDERS, 'gemini', stuck), \
                patch.object(main.PROVIDERS, 'gemini_turn', stuck), \
                patch.object(main.PROVIDERS, 'discover', return_value=()), \
                patch.object(main.PROVIDERS, 'ollama', side_effect=ConnectionError), \
                patch.object(main.PROVIDERS, 'ollama_turn', side_effect=ConnectionError), \
                patch.object(NETWORK, 'run', short):
            t=time.monotonic();code,d=self.answer(op,s,'I lost my suitcase after my flight arrived.');self.assertEqual(code,200,d);self.assertLess(time.monotonic()-t,1.5);self.assertTrue(d['correct'])
            self.assertEqual(self.req(op,'/api/health')[0],200)
    def test_bounded_worker(self):
        async def test():
            pool=WorkerPool('test',1)
            from resilience import Busy
            with self.assertRaises(TimeoutError):await pool.run(lambda:time.sleep(.4),.03)
            with self.assertRaises(Busy):await pool.run(lambda:1,.1)
            await asyncio.sleep(.45);self.assertEqual(await pool.run(lambda:7,.2),7)
        asyncio.run(test())
if __name__=='__main__':unittest.main(verbosity=2)
