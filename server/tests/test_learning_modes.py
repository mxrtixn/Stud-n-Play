"""Run: python -m unittest discover -s server/tests -v"""
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['AI_PROVIDER'] = 'demo'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main
from learning import WORD_PUZZLES, ROOM_MODES, target_for, tokens
from fastapi.testclient import TestClient


class LearningModesTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.original_path = main.DB_PATH
        main.DB_PATH = Path(self.temporary.name) / 'test.sqlite'
        main.init_db()
        main.AI_PROVIDER = 'demo'
        self.c = TestClient(main.app)
        res = self.c.post('/api/auth/signup', json={
            'name':'Regular Student', 'email':'regular@example.net',
            'password':'some-long-password', 'country':'Morocco',
            'institution':'Sample University', 'major':'Computing', 'class_code':'S1'
        })
        self.assertEqual(res.status_code, 201, res.text)

    def tearDown(self):
        self.c.close()
        main.DB_PATH = self.original_path
        self.temporary.cleanup()

    def answer(self, session, text=None, tile_ids=None, source='text'):
        time.sleep(0.47)
        payload={'source':source}
        if text is not None:
            payload['text'] = text
        if tile_ids is not None:
            payload['tile_ids'] = tile_ids
        return self.c.post(f"/api/sessions/{session['id']}/message", json=payload)

    def correct_tiles(self, session):
        puzzle=session['puzzle']
        target=tokens(target_for(session['room_id'],len(session['achieved']),session['id'])[1])
        used=set()
        result=[]
        for word in target:
            item=next(t for t in puzzle['tiles'] if t['word']==word and t['id'] not in used)
            used.add(item['id']);result.append(item['id'])
        return result

    def test_categories_are_fixed_and_word_builder_checks_order(self):
        rooms = self.c.get('/api/rooms').json()['rooms']
        self.assertEqual(len(rooms), 18)
        self.assertEqual({r['mode'] for r in rooms}, {'vocabulary','adventure','voice'})
        self.assertTrue(all(r['mode']==ROOM_MODES[r['id']] for r in rooms))
        res = self.c.post('/api/sessions/start', json={'room_id':'coffee-order','mode':'voice'})
        self.assertEqual(res.status_code,201, res.text)
        session=res.json()['session']
        self.assertEqual(session['mode'],'vocabulary')
        self.assertTrue(session['puzzle']['tiles'])
        self.assertNotIn('answer',str(session['puzzle']))
        self.assertEqual(self.answer(session,text='coffee please',source='text').status_code,400)
        wrong=[t['id'] for t in session['puzzle']['tiles'][:4]]
        bad=self.answer(session,tile_ids=wrong,source='tiles')
        self.assertEqual(bad.status_code,200,bad.text)
        self.assertFalse(bad.json()['correct'])
        self.assertEqual(bad.json()['session']['achieved'],[])
        self.assertEqual(bad.json()['session']['mistakes'],1)
        session=bad.json()['session']
        for i in range(3):
            success=self.answer(session,tile_ids=self.correct_tiles(session),source='tiles')
            self.assertEqual(success.status_code,200,success.text)
            self.assertTrue(success.json()['correct'])
            session=success.json()['session']
        self.assertEqual(session['status'],'completed')
        self.assertGreater(session['xp_awarded'],0)
        self.assertLess(session['xp_awarded'],main.calculate_xp('vocabulary','A1',0,0,3))
        self.assertEqual(self.c.get('/api/me').json()['stats']['rooms_completed'],1)
        self.assertEqual(self.answer(session,tile_ids=[],source='tiles').status_code,409)
        board=self.c.get('/api/leaderboards?scope=class').json()['entries']
        # No phantom global leaderboard users: unseeded test database is empty.
        self.assertEqual(sum(e['is_demo'] for e in board), 0)
        self.assertNotIn('password_hash',str(board))

    def test_adventure_rejects_keyword_dump_and_accepts_full_answers(self):
        session=self.c.post('/api/sessions/start',json={'room_id':'lost-luggage'}).json()['session']
        self.assertEqual(session['mode'],'adventure')
        bad=self.answer(session,text='bag bag bag flight flight luggage',source='text')
        self.assertEqual(bad.status_code,200,bad.text)
        self.assertFalse(bad.json()['correct'])
        self.assertEqual(bad.json()['session']['achieved'],[])
        session=bad.json()['session']
        answers=[
            'I lost my suitcase after my flight arrived this morning.',
            'My suitcase is large and blue with a white label.',
            'Could you help me track the missing bag and explain the next steps?'
        ]
        for answer in answers:
            result=self.answer(session,text=answer)
            self.assertEqual(result.status_code,200,result.text)
            self.assertTrue(result.json()['correct'],result.text)
            session=result.json()['session']
        self.assertEqual(session['status'],'completed')

    def test_voice_requires_spoken_input_and_scores_separately(self):
        with patch.dict(os.environ, {'HF_WHISPER': '0'}):
            session=self.c.post('/api/sessions/start',json={'room_id':'job-interview'}).json()['session']
        self.assertEqual(session['mode'],'voice')
        denied=self.answer(session,text='I am studying engineering at my university.',source='text')
        self.assertEqual(denied.status_code,400,denied.text)
        answers=[
            'I am a student studying software engineering at my university.',
            'I have created a dashboard for a team and worked with real data.',
            'Could you tell me more about the team and the internship responsibilities?'
        ]
        for answer in answers:
            result=self.answer(session,text=answer,source='speech')
            self.assertEqual(result.status_code,200,result.text)
            self.assertTrue(result.json()['correct'],result.text)
            session=result.json()['session']
        self.assertEqual(session['status'],'completed')
        self.assertEqual(session['speech_turns'],3)
        self.assertGreater(session['xp_awarded'],0)
        self.assertEqual(session['ranked_xp'],0)
        self.assertEqual(session['play_style'],'practice')
        self.assertEqual(self.c.get('/api/admin/config').status_code,403)


if __name__=='__main__':
    unittest.main()
