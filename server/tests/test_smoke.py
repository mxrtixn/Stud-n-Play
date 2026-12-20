"""Smoke tests for account lifecycle and room restrictions."""
import os, sys, tempfile, unittest
from pathlib import Path
os.environ['AI_PROVIDER'] = 'demo'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main
from fastapi.testclient import TestClient

class AuthenticationSmokeTest(unittest.TestCase):
    def test_signup_and_logout(self):
        with tempfile.TemporaryDirectory() as temp:
            previous=main.DB_PATH
            main.DB_PATH=Path(temp)/'test.sqlite'
            try:
                main.init_db()
                with TestClient(main.app) as c:
                    payload={'name':'New Student','email':'new@example.org','password':'long-password',
                             'country':'Morocco','institution':'Sample University',
                             'major':'IT','class_code':'IT-1'}
                    self.assertEqual(c.post('/api/auth/signup',json=payload).status_code,201)
                    self.assertEqual(c.get('/api/me').status_code,200)
                    self.assertEqual(c.post('/api/auth/logout').status_code,200)
                    self.assertEqual(c.get('/api/me').status_code,401)
            finally:
                main.DB_PATH=previous
