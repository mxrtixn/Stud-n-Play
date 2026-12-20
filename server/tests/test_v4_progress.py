"""Regression tests for V4 additions, without live AI services."""
import os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main
from learning import target_for,tokens,accepted_sequences,puzzle_for,check_puzzle
from fastapi.testclient import TestClient
from progression import REVIEW_WORDS

class V4Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.old=main.DB_PATH;main.DB_PATH=Path(self.tmp.name)/'v4.sqlite';main.init_db();main.AI_PROVIDER='demo'
        self.client=TestClient(main.app)
        assert self.client.post('/api/auth/signup',json=dict(name='V4 Learner',email='v4@example.test',password='strong-password-123',country='Morocco',institution='ESTBM',major='IDIA',class_code='IDIA-2')).status_code==201
    def tearDown(self):
        self.client.close();main.DB_PATH=self.old;self.tmp.cleanup();main.last_message_at.clear()
    def start(self,room='coffee-order',style='ranked'):
        return self.client.post('/api/sessions/start',json={'room_id':room,'play_style':style}).json()['session']
    def answer(self,s,**payload):
        main.last_message_at.clear();return self.client.post('/api/sessions/'+s['id']+'/message',json=payload)
    def complete(self,s):
        for index in range(3):
            target=tokens(target_for(s['room_id'],index,s['id'])[1]);tile_ids=[]
            for word in target:
                tile_ids.append(next(t['id'] for t in s['puzzle']['tiles'] if t['word']==word and t['id'] not in tile_ids))
            r=self.answer(s,source='tiles',tile_ids=tile_ids);self.assertEqual(r.status_code,200,r.text);s=r.json()['session']
        return s
    def test_ranked_first_win_and_practice(self):
        first=self.complete(self.start());self.assertGreater(first['ranked_xp'],0);self.assertEqual(len(first['feedback_log']),3)
        replay=self.complete(self.start());self.assertEqual(replay['ranked_xp'],0);self.assertGreater(replay['xp_awarded'],0)
        repeat=self.complete(self.start(style='practice'));self.assertEqual(repeat['ranked_xp'],0);self.assertEqual(repeat['xp_awarded'],0)
        practice=self.complete(self.start('bus-ticket','practice'));self.assertEqual(practice['ranked_xp'],0)
        stats=self.client.get('/api/me').json()['stats'];self.assertEqual(stats['ranked_xp'],first['ranked_xp']);self.assertEqual(stats['unique_rooms'],2);self.assertEqual(stats['streak'],1);self.assertEqual(stats['completed_today'],4)
    def test_hint_limit(self):
        s=self.start();url='/api/sessions/'+s['id']+'/hint'
        self.assertEqual(self.client.post(url).status_code,200);self.assertEqual(self.client.post(url).status_code,200);self.assertEqual(self.client.post(url).status_code,400)
        s=self.start(style='practice');url='/api/sessions/'+s['id']+'/hint'
        for _ in range(4): self.assertEqual(self.client.post(url).status_code,200)
    def test_opaque_tiles_and_alternatives(self):
        s=self.start();self.assertNotIn('hint',s['puzzle']);self.assertNotIn('explanation',s['puzzle']);self.assertTrue(all(len(t['id'])==24 for t in s['puzzle']['tiles']))
        answer=target_for(s['room_id'],0,s['id'])[1];alt=next(x for x in accepted_sequences(answer) if x[0]=='please');ids=[]
        for word in alt: ids.append(next(t['id'] for t in s['puzzle']['tiles'] if t['word']==word and t['id'] not in ids))
        r=self.answer(s,source='tiles',tile_ids=ids);self.assertTrue(r.json()['correct'])
        self.assertFalse(check_puzzle(s['room_id'],0,s['id'],ids+ids[:1])[0])
    def test_reviews_grade_and_schedule_once(self):
        self.complete(self.start());question=self.client.post('/api/reviews/start').json()['question'];self.assertIsNotNone(question)
        r=self.client.post('/api/reviews/answer',json={'id':question['id'],'choice':REVIEW_WORDS[question['word']]});self.assertEqual(r.status_code,200);self.assertTrue(r.json()['correct']);self.assertEqual(r.json()['level'],1)
        self.assertEqual(self.client.post('/api/reviews/answer',json={'id':question['id'],'choice':REVIEW_WORDS[question['word']]}).status_code,409)
        self.assertEqual(self.client.get('/api/me').json()['stats']['reviewed_today'],1)
    def test_ranked_voice_cannot_forge_browser_label(self):
        with patch.dict(os.environ,{'HF_WHISPER':'1'}):
            s=self.start('job-interview');self.assertEqual(s['play_style'],'ranked');text='I am a student studying software engineering at my university.'
            self.assertEqual(self.answer(s,source='speech',text=text).status_code,400)
            self.assertEqual(self.answer(s,source='speech',text=text,voice_proof='fake').status_code,400)
            uid=self.client.get('/api/me').json()['user']['id']
            with main.db() as c: c.execute('INSERT INTO voice_proofs VALUES(?,?,?,?,?,?)',('valid-test-proof',uid,s['id'],text,main.utc_now(),s['turns']))
            r=self.answer(s,source='speech',text=text,voice_proof='valid-test-proof');self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['session']['verified_turns'],1)
            self.assertEqual(self.answer(r.json()['session'],source='speech',text=text,voice_proof='valid-test-proof').status_code,400)
