"""Local-only seeded student accounts for testing class/school/national rankings.

Creates five genuine login-enabled student rows, with simulated XP stored as
normal sessions/XP events. Never displays or exports passwords over an API.

Usage:
  python server/demo_bootstrap.py
  python server/demo_bootstrap.py --reset-passwords
"""
from __future__ import annotations

import os
import secrets
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from main import (DATA_DIR, db, digest_password, init_db, utc_now)
from scenarios import BY_ID
from learning import ROOM_MODES

CREDENTIAL_FILE = DATA_DIR / 'DEMO_LOGINS.txt'
# Real-world institution and academic-program abbreviations. The names and
# memberships of these profiles are ONLY illustrative; we are not claiming
# any named person is actually enrolled at an institution.
# name, email, school, major, class, weekly points, weekly sessions, older points
STUDENTS = [
    ('Hassan LOULID', 'hassan.loulid@demo.fluentquest.test', 'ESTBM', 'IDIA', 'IDIA-2', 1190, 7, 360),
    ('Chadi BLAL', 'chadi.blal@demo.fluentquest.test', 'ESTBM', 'IDIA', 'IDIA-2', 1060, 6, 490),
    ('Abdelbasset BOUZITI', 'abdelbasset.bouziti@demo.fluentquest.test', 'ESTBM', 'IDIA', 'IDIA-1', 890, 5, 280),
    ('Zainab KHETTER', 'zainab.khetter@demo.fluentquest.test', 'ENSIAS', 'GL', 'GL-1', 740, 4, 610),
    ('Inas SKOUTY', 'inas.skouty@demo.fluentquest.test', 'EMI', 'GI', 'GI-1', 580, 3, 480),
]
# Match existing, genuine rooms so dashboard activity remains coherent.
ROOM_IDS = ['job-interview', 'lost-luggage', 'coffee-order', 'hotel-checkin', 'doctor-visit',
            'shopping-return', 'student-orientation', 'work-presentation']
ROOM_IDS = [r for r in ROOM_IDS if r in BY_ID] or list(BY_ID)


def random_password() -> str:
    alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%+-_'
    while True:
        value = ''.join(secrets.choice(alphabet) for _ in range(24))
        if (any(s.isupper() for s in value) and any(s.islower() for s in value)
                and any(s.isdigit() for s in value) and any(s in '!@#$%+-_' for s in value)):
            return value


def slices(total: int, pieces: int) -> list[int]:
    return [total // pieces + (1 if i < total % pieces else 0) for i in range(pieces)]


def seed_demo_users(reset_passwords: bool = False, password_file: Path | None = None) -> dict:
    """Idempotent. Existing account progress and passwords stay unchanged unless resetting."""
    if os.getenv('DEMO_USERS_ENABLED', '1') != '1':
        print('Demo accounts disabled by DEMO_USERS_ENABLED=0. Skipping seed.')
        return {'created': 0, 'reset': 0, 'skipped': True}
    init_db()
    password_file = password_file or CREDENTIAL_FILE
    created = 0
    reset = 0
    logins = []
    now = datetime.now(timezone.utc)
    week_monday = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    # Older progress is a distinct, prior-week score, for testing all-time ranking.
    old_time = (week_monday - timedelta(days=10)).isoformat(timespec='seconds')
    this_week = now.isoformat(timespec='seconds')

    with db() as conn:
        for name, email, school, major, classroom, weekly_xp, weekly_n, old_xp in STUDENTS:
            existing = conn.execute('SELECT id,is_demo FROM users WHERE email=?', (email,)).fetchone()
            if existing and not existing['is_demo']:
                raise RuntimeError(f'Refusing to replace a real student account: {email}')
            password = random_password() if not existing or reset_passwords else None
            if existing:
                uid = existing['id']
                if reset_passwords:
                    conn.execute('UPDATE users SET password_hash=? WHERE id=? AND is_demo=1',
                                 (digest_password(password), uid))
                    conn.execute('DELETE FROM tokens WHERE user_id=?', (uid,))
                    reset += 1
            else:
                iid = conn.execute('SELECT id FROM institutions WHERE normalized_name=? AND country=?',
                                   (school.lower(), 'Morocco')).fetchone()
                institution_id = iid['id'] if iid else str(uuid.uuid4())
                if not iid:
                    conn.execute('INSERT INTO institutions(id,name,country,normalized_name) VALUES(?,?,?,?)',
                                 (institution_id, school, 'Morocco', school.lower()))
                uid = str(uuid.uuid4())
                conn.execute('''INSERT INTO users(id,name,email,password_hash,country,institution_id,major,
                    class_code,created_at,role,is_demo) VALUES(?,?,?,?,?,?,?,?,?,'student',1)''',
                             (uid, name, email, digest_password(password), 'Morocco', institution_id,
                              major, classroom, utc_now()))
                created += 1
                # Populate authentic tables, but always mark the accounts as DEMO on the web.
                # A few events from a prior week create meaningful differences between tabs.
                awards = [(v, this_week) for v in slices(weekly_xp, weekly_n)]
                awards += [(v, old_time) for v in slices(old_xp, 2)]
                for pos, (xp, timestamp) in enumerate(awards):
                    sid = str(uuid.uuid4())
                    room_id = ROOM_IDS[pos % len(ROOM_IDS)]
                    room = BY_ID[room_id]
                    achieved = '[' + ','.join(str(i) for i in range(len(room['objectives']))) + ']'
                    conn.execute('''INSERT INTO sessions(id,user_id,room_id,mode,selected_words,achieved,
                      history,turns,status,xp_awarded,created_at,finished_at,ranked_xp)
                      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                      (sid,uid,room_id,ROOM_MODES[room_id],'[]',achieved,'[]',3,'completed',xp,timestamp,timestamp,xp))
                    conn.execute('INSERT INTO xp_events(id,user_id,session_id,points,created_at) VALUES(?,?,?,?,?)',
                                 (str(uuid.uuid4()),uid,sid,xp,timestamp))
            if password is not None:
                logins.append((name, email, password, school, major, classroom))

    if logins:
        header = ('STUD’N PLAY - PRIVATE DEVELOPMENT LOGIN DETAILS\n'
                  '================================================\n'
                  'The named students are fictional DEMO accounts: their institution\n'
                  'assignments, class membership and XP are simulated for testing.\n'
                  'They are not verified members of these schools.\n'
                  'Do not publish this file, upload it to GitHub, or use these\n'
                  'test accounts in a real public leaderboard.\n\n')
        credential_lines = []
        for name, email, password, school, major, classroom in logins:
            credential_lines += [f'NAME:     {name}', f'EMAIL:    {email}', f'PASSWORD: {password}',
                                 f'SCHOOL:   {school}', f'MAJOR:    {major}',
                                 f'CLASS:    {classroom}', '']
        if reset_passwords or created == len(STUDENTS):
            password_file.write_text(header + '\n'.join(credential_lines) + '\n', encoding='utf-8')
        elif not password_file.exists():
            password_file.write_text(header + '\n'.join(credential_lines) + '\n'
                                     + '\nOther existing demo accounts were not reset. Run RESET_DEMO_WINDOWS.bat to rotate ALL passwords and obtain the complete list.\n',
                                     encoding='utf-8')
        else:
            with password_file.open('a', encoding='utf-8') as f:
                f.write('\n'.join(credential_lines) + '\n')
        try:
            os.chmod(password_file, 0o600)
        except OSError:
            pass
    print(f'Demo accounts: {created} created; {reset} passwords reset; {len(STUDENTS)} available.')
    if password_file.exists():
        print('Private login credentials: ' + str(password_file))
    else:
        print('Existing passwords cannot be recovered. Use --reset-passwords to generate a fresh login file.')
    return {'created': created, 'reset': reset, 'skipped': False}


if __name__ == '__main__':
    seed_demo_users(reset_passwords='--reset-passwords' in sys.argv[1:])
