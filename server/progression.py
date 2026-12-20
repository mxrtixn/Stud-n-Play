"""Progression helpers: server-owned review answers, streaks, and ranked reward limits."""
from datetime import datetime, timedelta, timezone
import json, random, secrets
from learning import WORD_TIPS

EXTRA_REVIEW_DEFS = {
    'compromise': 'An agreement reached by each side giving up part of what they wanted.',
    'priority': 'Something regarded as more important and handled first.',
    'blocker': 'An obstacle that prevents a task or project from progressing.',
    'milestone': 'A significant stage or event in the development of a project.',
    'treatment': 'Medical care given to help someone recover from an illness.',
    'contract': 'A written or spoken legal agreement, especially for renting or employment.',
    'neighborhood': 'The local area or community around a home or building.',
    'network': 'A system of connected computers or devices sharing data.',
    'restart': 'Turn a device off and back on to clear temporary issues.',
    'headphones': 'Audio speakers worn over or inside the ears for private listening.',
    'reference': 'A unique code or number used to track a report or booking.',
    'delivery': 'The transport of goods or luggage to a specified address.',
    'claim': 'A formal request for missing property, compensation, or assistance.',
}
REVIEW_WORDS = {
    **{k: v for k, v in WORD_TIPS.items() if k in set(
        'ticket borrow platform departure return library reservation refund deposit deadline '
        'assignment connection symptoms available delay internship checkout utilities furnished '
        'lease schedule receipt exchange luggage suitcase appointment coffee cost engineering '
        'confirm reserve size'.split()
    )},
    **EXTRA_REVIEW_DEFS,
}

def learning_stats(c, uid, now):
    today=now[:10]
    dates={r[0] for r in c.execute("SELECT DISTINCT substr(finished_at,1,10) FROM sessions WHERE user_id=? AND status='completed' AND finished_at IS NOT NULL",(uid,))}
    day=datetime.fromisoformat(today).date()
    cursor=day if today in dates else day-timedelta(days=1)
    streak=0
    while cursor.isoformat() in dates:
        streak+=1;cursor-=timedelta(days=1)
    completed_today=c.execute("SELECT COUNT(*) FROM sessions WHERE user_id=? AND status='completed' AND substr(finished_at,1,10)=?",(uid,today)).fetchone()[0]
    completed=c.execute("SELECT COUNT(DISTINCT room_id) FROM sessions WHERE user_id=? AND status='completed'",(uid,)).fetchone()[0]
    modes=c.execute("SELECT COUNT(DISTINCT mode) FROM sessions WHERE user_id=? AND status='completed'",(uid,)).fetchone()[0]
    reviewed_today=c.execute("SELECT COUNT(*) FROM review_attempts WHERE user_id=? AND substr(answered_at,1,10)=? AND correct=1",(uid,today)).fetchone()[0]
    mastered=c.execute("SELECT COUNT(*) FROM word_reviews WHERE user_id=? AND level>=3",(uid,)).fetchone()[0]
    return dict(streak=streak, completed_today=completed_today, unique_rooms=completed, modes_completed=modes, reviewed_today=reviewed_today, mastered=mastered)

def update_words(c,uid,words,now):
    for word in set(words) & REVIEW_WORDS.keys():
        c.execute('INSERT OR IGNORE INTO word_reviews(user_id,word,level,due_at) VALUES(?,?,0,?)',(uid,word,now))

def review_list(c,uid,now):
    return [dict(r)|{'definition':REVIEW_WORDS.get(r['word'],''),'due':r['due_at']<=now} for r in c.execute('SELECT word,level,due_at FROM word_reviews WHERE user_id=? ORDER BY due_at,word',(uid,))]

def create_review(c,uid,now):
    row=c.execute('''SELECT w.word FROM word_reviews w
        LEFT JOIN review_attempts last ON last.id=(
            SELECT a.id FROM review_attempts a WHERE a.user_id=w.user_id AND a.word=w.word
            ORDER BY a.answered_at DESC, a.rowid DESC LIMIT 1
        )
        WHERE w.user_id=? AND w.due_at<=?
        ORDER BY CASE WHEN last.correct=0 THEN 0 ELSE 1 END, w.due_at, w.word LIMIT 1''',
        (uid,now)).fetchone()
    if not row: return None
    word=row['word']; options=random.sample([v for k,v in REVIEW_WORDS.items() if k!=word and v!=REVIEW_WORDS[word]],3)+[REVIEW_WORDS[word]]
    random.shuffle(options); rid=secrets.token_urlsafe(20)
    c.execute('DELETE FROM review_questions WHERE user_id=?',(uid,))
    c.execute('INSERT INTO review_questions VALUES(?,?,?,?,?)',(rid,uid,word,json.dumps(options),now))
    return dict(id=rid,word=word,options=options)

def answer_review(c,uid,rid,choice,now):
    row=c.execute('SELECT * FROM review_questions WHERE id=? AND user_id=?',(rid,uid)).fetchone()
    if not row or choice not in json.loads(row['options']): return None
    word=row['word']; correct=choice==REVIEW_WORDS[word]
    level=c.execute('SELECT level FROM word_reviews WHERE user_id=? AND word=?',(uid,word)).fetchone()[0]
    level=min(5,level+1) if correct else max(0,level-1)
    due=(datetime.fromisoformat(now)+timedelta(days=[0,1,3,7,14,30][level] if correct else 0,minutes=0 if correct else 10)).isoformat(timespec='seconds')
    c.execute('DELETE FROM review_questions WHERE id=?',(rid,))
    c.execute('UPDATE word_reviews SET level=?,due_at=? WHERE user_id=? AND word=?',(level,due,uid,word))
    c.execute('INSERT INTO review_attempts VALUES(?,?,?,?,?)',(rid,uid,word,int(correct),now))
    return dict(correct=correct,definition=REVIEW_WORDS[word],level=level,due_at=due)
