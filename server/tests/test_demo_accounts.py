"""Integration tests for login-enabled demo students and correctly scoped leaderboards."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main
import demo_bootstrap
from fastapi.testclient import TestClient


class DemoAccountsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.old_db, self.old_data = main.DB_PATH, main.DATA_DIR
        main.DB_PATH = self.root / 'fluentquest.sqlite'
        main.DATA_DIR = self.root
        main.init_db()
        self.flags = patch.dict(os.environ, {'DEMO_USERS_ENABLED': '1', 'DEMO_LEADERBOARD': '1', 'AI_PROVIDER': 'demo'})
        self.flags.start()
        self.credential_file = self.root / 'DEMO_LOGINS.txt'

    def tearDown(self):
        self.flags.stop()
        main.DB_PATH = self.old_db
        main.DATA_DIR = self.old_data
        self.tmp.cleanup()

    def test_credentials_memberships_scoped_boards_and_reset(self):
        result = demo_bootstrap.seed_demo_users(password_file=self.credential_file)
        self.assertEqual(result['created'], 5)
        self.assertTrue(self.credential_file.exists())
        contents = self.credential_file.read_text()
        self.assertNotIn('Hamza EL MANOUZI', contents)
        self.assertEqual(contents.count('PASSWORD:'), 5)
        self.assertEqual(contents.count('NAME:'), 5)
        self.assertFalse(demo_bootstrap.seed_demo_users(password_file=self.credential_file)['created'])
        self.assertEqual(contents, self.credential_file.read_text())
        with main.db() as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM users WHERE is_demo=1').fetchone()[0], 5)
            self.assertEqual(c.execute('SELECT COUNT(*) FROM xp_events').fetchone()[0], 35)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM users WHERE name='Hamza EL MANOUZI'").fetchone()[0], 0)
        users = {}
        for block in contents.split('\n\n'):
            if 'PASSWORD: ' not in block: continue
            values = dict(line.split(': ', 1) for line in block.splitlines() if ': ' in line)
            # Lines have alignment blanks (e.g. 'NAME:    ') so strip both sides.
            values = {k.strip():v.strip() for k,v in values.items()}
            client = TestClient(main.app)
            login = client.post('/api/auth/login', json={'email':values['EMAIL'], 'password':values['PASSWORD']})
            self.assertEqual(login.status_code, 200, login.text)
            self.assertEqual(login.json()['user']['name'], values['NAME'])
            self.assertTrue(login.json()['user']['is_demo'])
            self.assertEqual(login.json()['user']['role'], 'student')
            self.assertEqual(client.get('/api/admin/config').status_code, 403)
            users[values['NAME']] = client
        self.assertEqual(len(users), 5)
        h = users['Hassan LOULID']
        cls = h.get('/api/leaderboards?scope=class').json()['entries']
        self.assertEqual({x['name'] for x in cls}, {'Hassan LOULID','Chadi BLAL'})
        self.assertEqual({x['class_code'] for x in cls}, {'IDIA-2'})
        school = h.get('/api/leaderboards?scope=school').json()['entries']
        self.assertEqual({x['name'] for x in school}, {'Hassan LOULID','Chadi BLAL','Abdelbasset BOUZITI'})
        national = h.get('/api/leaderboards?scope=national').json()['entries']
        self.assertEqual({x['name'] for x in national}, set(users))
        self.assertTrue(all(x['is_demo'] for x in national))
        self.assertTrue(all(x['institution'] in {'ESTBM','ENSIAS','EMI'} for x in national))
        ensias = users['Zainab KHETTER'].get('/api/leaderboards?scope=school').json()['entries']
        self.assertEqual([x['name'] for x in ensias], ['Zainab KHETTER'])
        alltime = h.get('/api/leaderboards?scope=national&period=all').json()['entries']
        week = {r['name']:r['xp'] for r in national}
        total = {r['name']:r['xp'] for r in alltime}
        self.assertTrue(all(total[n] > week[n] for n in users))
        # Real signup under the removed name is permitted.
        fresh = TestClient(main.app)
        response = fresh.post('/api/auth/signup', json={
            'name':'Hamza EL MANOUZI', 'email':'hamza.real@example.com',
            'password':'Some-secure-password-2026', 'country':'Morocco',
            'institution':'ESTBM', 'major':'IDIA', 'class_code':'IDIA-2'
        })
        self.assertEqual(response.status_code,201,response.text)
        self.assertFalse(response.json()['user']['is_demo'])
        self.assertEqual(fresh.get('/api/leaderboards?scope=class').status_code,200)
        # Without flag, both login and boards hide test data.
        with patch.dict(os.environ, {'DEMO_USERS_ENABLED':'0'}):
            denied = TestClient(main.app).post('/api/auth/login',json={'email':'hassan.loulid@demo.fluentquest.test', 'password':'anything'})
            self.assertEqual(denied.status_code,401)
            self.assertEqual(fresh.get('/api/leaderboards?scope=national').json()['entries'],[])
            self.assertEqual(h.get('/api/me').status_code,403)
        # Rotate test student passwords without losing XP.
        result = demo_bootstrap.seed_demo_users(reset_passwords=True,password_file=self.credential_file)
        self.assertEqual(result['created'],0)
        self.assertEqual(result['reset'],5)
        self.assertNotEqual(contents,self.credential_file.read_text())
        self.assertEqual(h.get('/api/me').status_code,401)
        with main.db() as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM xp_events').fetchone()[0],35)
        for client in users.values(): client.close()
        fresh.close()


if __name__ == '__main__':
    unittest.main()
