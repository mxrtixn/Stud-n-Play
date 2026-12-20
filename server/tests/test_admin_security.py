"""Run: python -m unittest discover -s server/tests -v (from project root)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ['AI_PROVIDER'] = 'demo'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main
import admin_bootstrap
from fastapi.testclient import TestClient


class AdminSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.original_db = main.DB_PATH
        self.original_data = main.DATA_DIR
        self.original_creds = admin_bootstrap.CREDENTIAL_FILE
        path = Path(self.temporary.name)
        main.DB_PATH = path / 'test.sqlite'
        main.DATA_DIR = path
        admin_bootstrap.CREDENTIAL_FILE = path / 'ADMIN_FIRST_LOGIN.txt'
        main.init_db()
        self.student = TestClient(main.app)
        self.admin = TestClient(main.app)

    def tearDown(self):
        self.student.close()
        self.admin.close()
        main.DB_PATH = self.original_db
        main.DATA_DIR = self.original_data
        admin_bootstrap.CREDENTIAL_FILE = self.original_creds
        self.temporary.cleanup()

    def test_student_cannot_view_admin_settings_even_by_direct_request(self):
        payload = {'name': 'A Student', 'email': 'student@example.org', 'password': 'student-password',
                   'country': 'Morocco', 'institution': 'Example University', 'major': 'Computing', 'class_code': 'A'}
        res = self.student.post('/api/auth/signup', json=payload)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.json()['user']['role'], 'student')
        self.assertEqual(self.student.get('/api/admin/config').status_code, 403)
        self.assertEqual(self.student.get('/api/admin/overview').status_code, 403)
        self.assertEqual(self.student.post('/api/admin/password', json={'current_password': 'x', 'new_password': 'SomeStrong#PasswordFor2026'}).status_code, 403)
        self.assertEqual(self.student.get('/api/ai/status').status_code, 404)
        f = self.student.get('/api/features')
        self.assertEqual(f.status_code, 200)
        self.assertSetEqual(set(f.json()), {'server_transcription', 'server_speech'})
        self.assertEqual(self.student.get('/api/leaderboards').status_code, 200)
        self.assertEqual(self.student.post('/api/auth/signup', json=payload | {'email':'new@example.org', 'name':'Hamza'}).status_code, 400)
        self.assertEqual(TestClient(main.app).get('/api/admin/config').status_code, 401)

    def test_admin_bootstrap_login_masked_status_password_change_and_reset(self):
        self.assertTrue(admin_bootstrap.setup())
        first = admin_bootstrap.CREDENTIAL_FILE.read_text()
        password = next(line.split(': ', 1)[1] for line in first.splitlines() if line.startswith('Password: '))
        self.assertEqual(len(password), 36)
        self.assertFalse(admin_bootstrap.setup())
        self.assertEqual(self.admin.post('/api/auth/login', json={'email': 'Hamza', 'password': password}).status_code, 200)
        self.assertFalse(admin_bootstrap.CREDENTIAL_FILE.exists())
        self.assertEqual(self.admin.get('/api/me').json()['user']['role'], 'admin')
        overview = self.admin.get('/api/admin/overview')
        self.assertEqual(overview.status_code, 200)
        self.assertEqual(overview.json()['students'], 0)
        cfg = self.admin.get('/api/admin/config')
        self.assertEqual(cfg.status_code, 200)
        self.assertNotIn(password, cfg.text)
        self.assertNotIn('GEMINI_API_KEY=', cfg.text)
        self.assertFalse(any(k in cfg.json() for k in ['password_hash', 'api_key', 'secret', 'token']))
        # Not reachable as a student or via admin's internal email identity.
        other = TestClient(main.app)
        self.assertEqual(other.post('/api/auth/login', json={'email': 'hamza@admin.fluentquest.local', 'password':password}).status_code, 401)
        new_pw = 'Very#Secure#NewPassword2030!'
        res = self.admin.post('/api/admin/password', json={'current_password': password, 'new_password': new_pw})
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(self.admin.get('/api/admin/config').status_code, 401)
        self.assertEqual(self.admin.post('/api/auth/login', json={'email':'Hamza', 'password':password}).status_code, 401)
        self.assertEqual(self.admin.post('/api/auth/login', json={'email':'Hamza', 'password':new_pw}).status_code, 200)
        self.assertTrue(admin_bootstrap.setup(reset=True))
        self.assertEqual(self.admin.get('/api/admin/config').status_code, 401)
        self.assertTrue(admin_bootstrap.CREDENTIAL_FILE.exists())
        other.close()

    def test_admin_login_brute_force_limit(self):
        admin_bootstrap.setup()
        for _ in range(5):
            self.assertEqual(self.admin.post('/api/auth/login', json={'email':'Hamza','password':'wrong'}).status_code, 401)
        self.assertEqual(self.admin.post('/api/auth/login', json={'email':'Hamza','password':'wrong'}).status_code, 429)

    def test_cross_origin_post_denied(self):
        response = self.student.post('/api/auth/login', json={'email':'any@example.org','password':'no'},
                                     headers={'Origin':'https://malicious.example'})
        self.assertEqual(response.status_code, 403)


if __name__ == '__main__':
    unittest.main()
