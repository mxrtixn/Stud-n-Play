"""Curated real-life room modes, secure tile puzzles, and deterministic learning checks.

Word banks are built on the server from editor-reviewed complete sentences; no answer
key is sent to the browser. Optional AI dialogue complements, never replaces, checks.
"""
from __future__ import annotations

import random
import re
import hashlib
import hmac
import secrets
from v4_content import NEW_ROOMS, EXTRA_PUZZLES, VARIATIONS

ROOM_MODES = {
    # Structured word-order learning is deliberately offered for beginner situations.
    'coffee-order': 'vocabulary',
    'first-day-campus': 'vocabulary',
    'restaurant-reservation': 'vocabulary',
    'shopping-return': 'vocabulary',
    # Conversation choices and branching are most useful for complex social situations.
    'lost-luggage': 'adventure',
    'new-roommate': 'adventure',
    'flat-hunt': 'adventure',
    'team-meeting': 'adventure',
    'networking-event': 'adventure',
    # The student must practice speaking rather than typing in these rooms.
    'job-interview': 'voice',
    'doctor-visit': 'voice',
    'train-delay': 'voice',
}

# Each 3-part mission has context, one natural target sentence, short distractors,
# a meaning/grammar explanation, and a hint. This avoids scoring random word salad.
WORD_PUZZLES = {
    'coffee-order': [
        ('Order your drink politely', 'Could I have a medium coffee, please?', ['does', 'are', 'tomorrow'], '“Could I have ...?” is a polite request; “a” comes before the singular drink.', 'Start with “Could I ...”'),
        ('Ask for a customization', 'Could you make it with oat milk?', ['how', 'have', 'there'], '“Could you make it with ...?” politely requests a change to an existing order.', 'Start with “Could you ...”'),
        ('Ask about the price', 'How much does the coffee cost?', ['buy', 'is', 'are'], '“How much does ... cost?” is a question. The main verb stays “cost” after “does”.', 'Start with “How much ...”'),
    ],
    'first-day-campus': [
        ('Find your building', 'Excuse me, where is the engineering building?', ['are', 'what', 'did'], '“Excuse me” gets attention politely. Use “where is” for one building.', 'Start with “Excuse me, ...”'),
        ('Ask for directions', 'Could you show me the way to classroom twelve?', ['can', 'my', 'has'], '“Could you show me the way to ...?” asks politely for directions.', 'Start with “Could you ...”'),
        ('Introduce your major', 'I am studying computer science this year.', ['are', 'an', 'will'], '“I am studying ...” uses the present continuous for your current studies.', 'Start with “I am ...”'),
    ],
    'restaurant-reservation': [
        ('Make a reservation', 'I would like to reserve a table for two.', ['has', 'before', 'who'], '“I would like to ...” is polite; “for two” gives the number of guests.', 'Start with “I would like ...”'),
        ('Ask about availability', "Is seven o'clock available this evening?", ['are', 'where', 'yesterday'], '“Is ... available?” is a yes/no question with the singular verb “is” before the subject.', 'Start with “Is seven ...”'),
        ('Confirm the booking', 'Could you please confirm my reservation?', ['did', 'has', 'where'], '“Could you please ...?” makes a courteous request for confirmation.', 'Start with “Could you please ...”'),
    ],
    'shopping-return': [
        ('Explain the problem', 'These shoes are too small for me.', ['is', 'buy', 'this'], '“These shoes” is plural, so use “are”, not “is”; “too small” explains the problem.', 'Start with “These shoes ...”'),
        ('Request an exchange', 'Could I exchange them for a larger size?', ['did', 'will', 'are'], '“Could I exchange ...?” politely requests a different size.', 'Start with “Could I exchange ...”'),
        ('Clarify the return policy', 'Do I need my receipt for the exchange?', ['does', 'are', 'when'], '“Do I need ...?” forms a question correctly with the auxiliary “do”.', 'Start with “Do I ...”'),
    ],
}


WORD_TIPS = {
 'a':'Indefinite article for one non-specific item.', 'am':'Present form of be with I.',
 'an':'Indefinite article before a vowel sound.', 'are':'Present form of be for you or plural subjects.',
 'available':'Adjective meaning free or possible to book.', 'before':'Preposition of time / earlier than.',
 'building':'A place with rooms or offices.', 'buy':'Verb meaning purchase.', 'can':'Modal verb expressing ability or permission.',
 'classroom':'The room where a class is taught.', 'coffee':'A drink; a noun.', 'computer':'Noun that modifies science.',
 'confirm':'Verb meaning officially verify details.', 'cost':'Verb meaning have a price.',
 'could':'Modal often used for polite requests.', 'did':'Past-tense question auxiliary.',
 'do':'Question auxiliary in the present for I/you/we/they.', 'does':'Question auxiliary for he/she/it.',
 'engineering':'An area of technical study.', 'evening':'The later part of the day.',
 'exchange':'Replace a purchase with another.', 'excuse':'Part of the polite expression “Excuse me”.',
 'for':'Preposition expressing purpose or recipient.', 'has':'Present perfect auxiliary or possession for he/she/it.',
 'have':'Verb used in requests like “Could I have ...?”', 'how':'Question word asking about manner or amount.',
 'i':'Pronoun for the person speaking.', 'is':'Present form of be for one subject.',
 'it':'Pronoun referring to a previously mentioned thing.', 'larger':'Comparative adjective meaning bigger.',
 'like':'In “would like”, expresses a polite wish.', 'make':'Verb meaning prepare or change.',
 'me':'Object pronoun referring to the speaker.', 'medium':'Adjective describing size.',
 'milk':'An ingredient; a noun.', 'much':'Used with “how” to ask about an amount.',
 'my':'Possessive determiner indicating ownership.', 'need':'Verb expressing necessity.',
 "o'clock":'Used when stating an exact hour.', 'oat':'Describes the type of milk.',
 'please':'Polite word used in requests.', 'receipt':'Proof of purchase.',
 'reservation':'An advance booking.', 'reserve':'Verb meaning book in advance.',
 'science':'Field of systematic knowledge.', 'seven':'The number 7.',
 'shoes':'Plural noun for footwear.', 'show':'Verb meaning demonstrate or point out.',
 'size':'A measurement or fit category.', 'small':'Adjective meaning little in size.',
 'studying':'Verb form used with am/is/are for ongoing study.', 'table':'A place to sit at a restaurant.',
 'the':'Definite article pointing to a particular item.', 'them':'Object pronoun for multiple things.',
 'there':'Adverb or introductory word indicating existence/location.',
 'these':'Plural demonstrative meaning the things near you.', 'this':'Singular demonstrative meaning this thing.',
 'to':'Preposition indicating direction, or infinitive marker.',
 'tomorrow':'Adverb meaning the next day.', 'too':'Adverb meaning excessively in “too small”.',
 'twelve':'The number 12.', 'two':'The number 2.', 'way':'Route or direction.',
 'what':'Question word asking for information.', 'when':'Question word asking about time.',
 'where':'Question word asking about location.', 'who':'Question word asking about a person.',
 'will':'Modal marking future intentions.', 'with':'Preposition showing accompaniment or an ingredient.',
 'would':'Modal used for polite wishes and requests.', 'year':'A period of twelve months.',
 'yesterday':'Adverb meaning the day before today.', 'you':'Pronoun referring to the listener.',
}


ROOM_MODES.update({r[0]:r[-1] for r in NEW_ROOMS})
WORD_PUZZLES.update(EXTRA_PUZZLES)
WORD_TIPS.update({
    'ticket': 'A document that allows you to travel or enter.',
    'borrow': 'Take something temporarily and return it later.',
    'platform': 'The place where passengers board a train or bus.',
    'departure': 'The time or act of leaving.',
    'return': 'Give something back or go back.',
    'library': 'A place where books are available to borrow.',
    'reservation': 'A booking made in advance.',
    'refund': 'Money returned after a purchase.',
    'deposit': 'Money paid in advance as security.',
    'deadline': 'The latest time something must be done.',
    'assignment': 'A task given by a teacher.',
    'connection': 'A link or a transport transfer.',
    'symptoms': 'Signs of illness.',
    'available': 'Free or possible to use or book.',
    'delay': 'A situation in which something happens later than planned.',
    'internship': 'A temporary position for gaining work experience.',
    'checkout': 'The process of leaving a hotel or paying for items.',
    'utilities': 'Services such as water and electricity.',
    'furnished': 'Provided with furniture.',
    'lease': 'A contract to rent something.',
    'schedule': 'A plan of times for activities.',
    'receipt': 'Proof of purchase.',
    'exchange': 'Replace something with another item.',
    'luggage': 'Bags carried while travelling.',
    'suitcase': 'A case used to carry clothes on a trip.',
    'appointment': 'An arranged meeting at a particular time.',
    'at': 'Preposition indicating a specific place or time.',
    'books': 'Plural noun for written works you can read or borrow.',
    'boots': 'Plural noun for tall shoes covering the ankle.',
    'bus': 'A large passenger vehicle that runs on a regular route.',
    'campus': 'The grounds and buildings of a university or college.',
    'card': 'A small official pass used for membership or identification.',
    'eight': 'The number 8.',
    'four': 'The number 4.',
    'from': 'Preposition indicating the starting place or origin.',
    'large': 'Adjective describing a big size.',
    'last': 'Adjective meaning final in a sequence or schedule.',
    'leave': 'Verb meaning depart from a place.',
    'magazines': 'Plural noun for periodical publications.',
    'many': 'Determiner used with countable plural nouns (“how many”).',
    'next': 'Adjective meaning coming immediately after the current one.',
    'smaller': 'Comparative adjective meaning less large in size.',
    'soy': 'A plant-based milk alternative made from soybeans.',
    'tea': 'A hot or iced drink brewed from leaves; a noun.',
    'ten': 'The number 10.',
    'town': 'A populated area or city center.',
    'went': 'Past tense of the verb “go”.',
    'which': 'Question word used to select from a known set of options.',
})
_TILE_SECRET = secrets.token_bytes(32)

def set_tile_secret(value):
    global _TILE_SECRET
    _TILE_SECRET = value

def tokens(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())

def target_for(room_id, index, session_id):
    label, answer, distractors, explanation, hint = WORD_PUZZLES[room_id][index]
    options = VARIATIONS.get(room_id, [])
    if index < len(options) and random.Random(session_id+':variant').randrange(2):
        for old,new in options[index].items():
            answer = re.sub(r'\b'+re.escape(old)+r'\b',new,answer,flags=re.I)
            hint = re.sub(r'\b'+re.escape(old)+r'\b',new,hint,flags=re.I)
            explanation = re.sub(r'\b'+re.escape(old)+r'\b',new,explanation,flags=re.I)
    return label, answer, distractors, explanation, hint

def accepted_sequences(answer):
    base = tokens(answer)
    result = [base]
    # Polite adverbs can naturally move without changing the requested meaning.
    if 'please' in base:
        bare = [w for w in base if w != 'please']
        result += [bare, ['please'] + bare, bare + ['please']]
        if bare and bare[0] in ('could','would','can') and len(bare)>2:
            result.append(bare[:2]+['please']+bare[2:])
    if base[:2] == ['which', 'platform'] and base[-1:] == ['from']:
        result.append(['from'] + base[:-1])
    if base[-2:] == ['this', 'year'] and base[:3] == ['i', 'am', 'studying']:
        result.append(base[-2:] + base[:-2])
    if base[:2] == ['excuse', 'me'] and len(base) > 3:
        result.append(base[2:] + ['excuse', 'me'])
    if base[-2:] == ['this', 'evening'] and base[0] == 'is':
        result.append(base[-2:] + base[:-2])
    return result


def validate_all_puzzles() -> list[str]:
    """Audit every Word Quest room and variant for grammar, duplicates, tips, and solvability."""
    errors: list[str] = []
    for room_id, mode in ROOM_MODES.items():
        if mode != 'vocabulary':
            continue
        puzzles = WORD_PUZZLES.get(room_id, [])
        if len(puzzles) != 3:
            errors.append(f'{room_id}: expected 3 puzzles, found {len(puzzles)}')
        for index in range(len(puzzles)):
            for sid in ('check-a', 'check-b', 'check-c', 'check-d'):
                _, ans, dist, expl, hint = target_for(room_id, index, sid)
                ans_toks = tokens(ans)
                overlap = set(ans_toks) & set(dist)
                if overlap:
                    errors.append(f'{room_id}[{index}] ({sid}): distractor overlaps answer: {sorted(overlap)}')
                if len(dist) != len(set(dist)):
                    errors.append(f'{room_id}[{index}] ({sid}): duplicate distractor in {dist}')
                for w in set(ans_toks) | set(dist):
                    if w not in WORD_TIPS:
                        errors.append(f'{room_id}[{index}]: missing WORD_TIPS for {w!r}')
                puzzle = puzzle_for(room_id, index, sid)
                for seq in accepted_sequences(ans):
                    avail = puzzle['tiles'].copy()
                    ids = []
                    for w in seq:
                        match = next((t for t in avail if t['word'] == w), None)
                        if not match:
                            errors.append(f'{room_id}[{index}]: accepted sequence {seq} missing tile {w!r}')
                            break
                        avail.remove(match)
                        ids.append(match['id'])
                    else:
                        if not check_puzzle(room_id, index, sid, ids)[0]:
                            errors.append(f'{room_id}[{index}]: accepted sequence {seq} failed check_puzzle')
    return sorted(set(errors))

def puzzle_for(room_id: str, index: int, session_id: str) -> dict | None:
    puzzles = WORD_PUZZLES.get(room_id, [])
    if not 0 <= index < len(puzzles): return None
    label, answer, distractors, explanation, hint = target_for(room_id,index,session_id)
    words = tokens(answer) + distractors
    tiles = [{'id': hmac.new(_TILE_SECRET,f'{session_id}:{index}:{i}'.encode(),hashlib.sha256).hexdigest()[:24], 'word': word,
              'tip': WORD_TIPS.get(word, 'Consider its meaning and position in the sentence.')}
             for i,word in enumerate(words)]
    random.Random(session_id + f':{index}').shuffle(tiles)
    return {'objective':label,'tiles':tiles,'explanation':explanation,'hint':hint,'step':index+1,'total':len(puzzles)}

def check_puzzle(room_id, index, session_id, tile_ids):
    puzzle = puzzle_for(room_id,index,session_id)
    if not puzzle: return False,'No further sentence is required.',''
    mapping = {t['id']:t['word'] for t in puzzle['tiles']}
    if not tile_ids or len(tile_ids)!=len(set(tile_ids)) or any(t not in mapping for t in tile_ids):
        return False,'Choose each available tile at most once.',''
    selected = [mapping[t] for t in tile_ids]
    answer = target_for(room_id,index,session_id)[1]
    body = ' '.join('I' if word == 'i' else word for word in selected)
    sentence = body[0].upper() + body[1:] + ('?' if answer.endswith('?') else '.')
    if selected not in accepted_sequences(answer):
        if answer.endswith('?'):
            explanation = 'Find the subject and the helping verb. In a question, the helping verb normally comes before the subject.'
        else:
            explanation = 'Find the subject and its verb first. Put the words that describe the thing or action next to what they describe.'
        if len(selected) not in {len(sequence) for sequence in accepted_sequences(answer)}:
            explanation = 'Use enough tiles to express a complete idea. Leave out words that do not fit the meaning.'
        return False, explanation, sentence
    return True,puzzle['explanation'],sentence
