"""Create or reset the Hamza administrator locally (never bundled credentials).

Usage: python server/admin_bootstrap.py [--reset]
"""
from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
import sys
import uuid
from pathlib import Path

from main import DATA_DIR, db, digest_password, init_db, utc_now

ADMIN_USERNAME = 'Hamza'
ADMIN_EMAIL = 'hamza@admin.fluentquest.local'  # Internal login identity; no email sent.
CREDENTIAL_FILE = DATA_DIR / 'ADMIN_FIRST_LOGIN.txt'


def setup(reset=False):
    init_db()
    with db() as c:
        existing = c.execute("SELECT id FROM users WHERE role='admin' AND lower(name)='hamza'").fetchone()
        if existing and not reset:
            print('Hamza admin account already exists. No credentials were changed.')
            return False

        # 36 unpredictable characters, generated on the owner's computer.
        alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%+-_'
        while True:
            password = ''.join(secrets.choice(alphabet) for _ in range(36))
            if (any(ch.isupper() for ch in password) and any(ch.islower() for ch in password)
                    and any(ch.isdigit() for ch in password) and any(ch in '!@#$%+-_' for ch in password)):
                break
        if reset:
            c.execute('DELETE FROM login_attempts WHERE login_key=?',(hashlib.sha256(b'hamza').hexdigest(),))
        if existing:
            c.execute('UPDATE users SET password_hash=? WHERE id=?',
                      (digest_password(password), existing['id']))
            c.execute('DELETE FROM tokens WHERE user_id=?', (existing['id'],))
        else:
            norm = 'fluentquest administration'
            inst = c.execute('SELECT id FROM institutions WHERE normalized_name=? AND country=?', (norm, 'Internal')).fetchone()
            inst_id = inst['id'] if inst else str(uuid.uuid4())
            if not inst:
                c.execute('INSERT INTO institutions VALUES (?,?,?,?)',
                          (inst_id, 'FluentQuest Administration', 'Internal', norm))
            c.execute("INSERT INTO users(id,name,email,password_hash,country,institution_id,major,class_code,created_at,role) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (str(uuid.uuid4()), ADMIN_USERNAME, ADMIN_EMAIL, digest_password(password),
                       'Internal', inst_id, 'Administration', '', utc_now(), 'admin'))
    # Generated on first launch, not included in the distributed ZIP or in source code.
    CREDENTIAL_FILE.write_text(
        'STUD’N PLAY - FIRST ADMIN LOGIN\n'
        '================================\n'
        'Username: Hamza\n'
        f'Password: {password}\n\n'
        'This file will be removed after the first successful Hamza login.\n'
        'Copy the password into a secure password manager and then delete this file.\n'
        'Do not share this file or upload it to GitHub.\n', encoding='utf-8')
    try:
        os.chmod(CREDENTIAL_FILE, 0o600)
    except OSError:
        pass
    print('Hamza admin account is ready.')
    print('Your one-time password is saved locally at: ' + str(CREDENTIAL_FILE))
    print('Open it on your own PC and store the password securely before signing in.')
    if reset:
        print('All previous Hamza sessions have been revoked.')
    return True


if __name__ == '__main__':
    reset = '--reset' in sys.argv[1:]
    if reset:
        print('Resetting Hamza admin password locally...')
    setup(reset=reset)
