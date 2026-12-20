"""Independent English language assessment, typo repair, and coaching engine.

Separates linguistic feedback from conversational roleplay and objective scoring:
- Supports both British and American English without false corrections.
- Repairs realistic spelling slips (including 4-letter domain typos like 'gren' -> 'green')
  while protecting valid everyday English words.
- Detects high-precision grammar, preposition, article, tense, and uncountable-noun issues.
- Validates and merges optional LLM coaching notes while stripping meta-commentary.
"""
from __future__ import annotations

import re

TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")

# Explicit British <-> American accepted equivalents (never flag either form!)
UK_US_VARIANTS = {
    'colour', 'color', 'colours', 'colors', 'coloured', 'colored',
    'cancelled', 'canceled', 'cancelling', 'canceling',
    'favourite', 'favorite', 'favourites', 'favorites',
    'neighbourhood', 'neighborhood', 'centre', 'center',
    'programme', 'program', 'practise', 'practice', 'practising', 'practicing',
    'apologise', 'apologize', 'prioritise', 'prioritize', 'organise', 'organize',
    'travelled', 'traveled', 'travelling', 'traveling', 'cheque', 'check',
    'flat', 'apartment', 'lift', 'elevator', 'timetable', 'schedule',
    'queue', 'line', 'autumn', 'fall', 'holiday', 'vacation',
    'grey', 'gray', 'catalogue', 'catalog', 'dialogue', 'dialog',
    'analyse', 'analyze', 'realise', 'realize', 'recognise', 'recognize',
    'labelled', 'labeled', 'behaviour', 'behavior', 'defence', 'defense',
    'licence', 'license', 'metre', 'meter', 'litre', 'liter', 'theatre', 'theater',
    'mobile', 'cellphone', 'surname', 'lastname', 'cheque', 'bill',
}

# Protected common short/everyday words so edit-distance typo repair NEVER corrupts valid English.
PROTECTED_WORDS = {
    'able', 'about', 'after', 'again', 'agree', 'also', 'always', 'area', 'back',
    'bags', 'been', 'before', 'best', 'bill', 'bills', 'blue', 'book', 'both',
    'bring', 'busy', 'call', 'came', 'card', 'care', 'case', 'cash', 'check',
    'city', 'class', 'clear', 'close', 'club', 'coat', 'cold', 'come', 'cost',
    'could', 'date', 'days', 'deal', 'desk', 'does', 'done', 'door', 'down',
    'drop', 'each', 'early', 'east', 'easy', 'else', 'even', 'ever', 'exam',
    'face', 'fact', 'fair', 'fall', 'fast', 'feel', 'felt', 'file', 'fill',
    'find', 'fine', 'fire', 'firm', 'five', 'flat', 'flow', 'food', 'foot',
    'form', 'four', 'free', 'from', 'full', 'game', 'gave', 'gear', 'gets',
    'girl', 'give', 'glad', 'goal', 'goes', 'gold', 'gone', 'good', 'gray',
    'great', 'green', 'grey', 'grow', 'half', 'hall', 'hand', 'hard', 'have',
    'head', 'hear', 'heat', 'held', 'help', 'here', 'high', 'hold', 'home',
    'hope', 'hour', 'hurt', 'idea', 'info', 'into', 'item', 'join', 'just',
    'keep', 'kept', 'kind', 'knew', 'know', 'lack', 'land', 'last', 'late',
    'lead', 'leak', 'left', 'less', 'life', 'like', 'line', 'link', 'list',
    'live', 'load', 'loan', 'lock', 'long', 'look', 'lose', 'loss', 'lost',
    'lots', 'loud', 'love', 'made', 'mail', 'main', 'make', 'male', 'many',
    'mark', 'math', 'meal', 'mean', 'meet', 'menu', 'mess', 'mild', 'milk',
    'mind', 'mine', 'miss', 'mode', 'more', 'most', 'move', 'much', 'must',
    'name', 'near', 'neck', 'need', 'news', 'next', 'nice', 'nine', 'none',
    'noon', 'nose', 'note', 'okay', 'once', 'only', 'onto', 'open', 'ours',
    'over', 'pack', 'page', 'paid', 'pain', 'pair', 'park', 'part', 'pass',
    'past', 'path', 'pays', 'peak', 'pick', 'pink', 'plan', 'play', 'plus',
    'poor', 'port', 'post', 'pull', 'push', 'quit', 'race', 'rain', 'rate',
    'read', 'real', 'rent', 'rest', 'rich', 'ride', 'ring', 'rise', 'risk',
    'road', 'role', 'room', 'rule', 'runs', 'rush', 'safe', 'said', 'sake',
    'sale', 'same', 'save', 'seat', 'seem', 'seen', 'self', 'sell', 'send',
    'sent', 'shoe', 'shop', 'show', 'shut', 'sick', 'side', 'sign', 'site',
    'size', 'skin', 'slip', 'slow', 'snow', 'soft', 'sold', 'some', 'soon',
    'sore', 'sort', 'spot', 'star', 'stay', 'step', 'stop', 'such', 'suit',
    'sure', 'swap', 'take', 'talk', 'tall', 'tape', 'task', 'team', 'tell',
    'term', 'test', 'text', 'than', 'that', 'them', 'then', 'they', 'thin',
    'this', 'time', 'tiny', 'told', 'tone', 'took', 'tool', 'tour', 'town',
    'trip', 'true', 'turn', 'type', 'unit', 'upon', 'used', 'user', 'very',
    'view', 'wait', 'wake', 'walk', 'wall', 'want', 'warm', 'warn', 'wash',
    'weak', 'wear', 'week', 'well', 'went', 'were', 'west', 'what', 'when',
    'whom', 'wide', 'wife', 'wifi', 'wild', 'will', 'wind', 'wine', 'wish',
    'with', 'word', 'wore', 'work', 'wrap', 'yard', 'yeah', 'year', 'your',
    'zero', 'zone', 'also', 'been', 'here', 'wait', 'want', 'what', 'when',
} | UK_US_VARIANTS

# High-confidence common student spelling mistakes
FIXES = {
    'suitecase': 'suitcase', 'sutcase': 'suitcase', 'suitcace': 'suitcase', 'suitcas': 'suitcase',
    'luggge': 'luggage', 'lugage': 'luggage', 'lugagge': 'luggage', 'bagage': 'baggage',
    'gren': 'green', 'grean': 'green', 'blak': 'black', 'blck': 'black', 'blu': 'blue',
    'wite': 'white', 'whiet': 'white', 'yello': 'yellow', 'broun': 'brown', 'sliver': 'silver',
    'smal': 'small', 'larg': 'large', 'meduim': 'medium', 'carryon': 'carry-on',
    'xould': 'would', 'wuold': 'would', 'cuold': 'could', 'shoud': 'should', 'woud': 'would',
    'hte': 'the', 'teh': 'the', 'taht': 'that', 'waht': 'what', 'hwat': 'what', 'woudl': 'would',
    'recieve': 'receive', 'reciept': 'receipt', 'recipt': 'receipt',
    'apointment': 'appointment', 'appoinment': 'appointment', 'appointement': 'appointment',
    'conection': 'connection', 'conect': 'connect', 'conected': 'connected', 'disconected': 'disconnected',
    'brekfast': 'breakfast', 'breakfest': 'breakfast', 'braekfast': 'breakfast',
    'tommorow': 'tomorrow', 'tomorow': 'tomorrow', 'tommorrow': 'tomorrow', 'yestarday': 'yesterday',
    'reservaton': 'reservation', 'resrvation': 'reservation', 'reservetion': 'reservation',
    'symtoms': 'symptoms', 'symptons': 'symptoms', 'headake': 'headache', 'hedache': 'headache',
    'stomache': 'stomachache', 'feaver': 'fever', 'throath': 'throat', 'medecine': 'medicine',
    'headfones': 'headphones', 'headphons': 'headphones', 'roomate': 'roommate', 'appartment': 'apartment',
    'intership': 'internship', 'internshp': 'internship', 'experiance': 'experience', 'exprience': 'experience',
    'engeneering': 'engineering', 'enginering': 'engineering', 'univeristy': 'university', 'univerty': 'university',
    'asignemnt': 'assignment', 'asignment': 'assignment', 'assignement': 'assignment',
    'diffrent': 'different', 'diferent': 'different', 'diference': 'difference', 'diffrence': 'difference',
    'restaraunt': 'restaurant', 'resturant': 'restaurant', 'depature': 'departure', 'platfrom': 'platform',
    'cancelld': 'cancelled', 'delayd': 'delayed', 'tickt': 'ticket', 'refnd': 'refund',
    'wify': 'wifi', 'wi-fy': 'wi-fi', 'roter': 'router', 'rebot': 'reboot', 'restrat': 'restart',
    'pasword': 'password', 'passwrod': 'password', 'bussiness': 'business', 'colleague': 'colleague',
    'depndency': 'dependency', 'deadlin': 'deadline', 'availble': 'available', 'avilable': 'available',
    'plase': 'please', 'pleas': 'please', 'thnaks': 'thanks', 'thankyou': 'thank you',
    'becuase': 'because', 'becouse': 'because', 'befor': 'before', 'afternon': 'afternoon',
    'moring': 'morning', 'evning': 'evening', 'wendsday': 'wednesday', 'wensday': 'wednesday',
    'thrusday': 'thursday', 'tuesady': 'tuesday', 'firday': 'friday', 'saterday': 'saturday',
}


def one_typo(word: str, option: str) -> bool:
    if len(word) == len(option):
        differences = [i for i, pair in enumerate(zip(word, option)) if pair[0] != pair[1]]
        return len(differences) == 1 or (
            len(differences) == 2
            and differences[1] == differences[0] + 1
            and word[differences[0]:differences[1] + 1] == option[differences[0]:differences[1] + 1][::-1]
        )
    if abs(len(word) - len(option)) != 1:
        return False
    short, long = sorted((word, option), key=len)
    return any(long[:i] + long[i + 1:] == short for i in range(len(long)))


def normalize_and_fix_spelling(text: str, domain_terms: set[str]) -> tuple[str, dict[str, str]]:
    """Normalize text and conservatively fix spelling slips without touching valid English."""
    lowered = text.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    changed: dict[str, str] = {}
    safe_terms = {t for t in domain_terms if t.isalpha() and len(t) >= 4}

    def replace(match):
        word = match[0]
        if word in PROTECTED_WORDS or word in safe_terms:
            return word
        fixed = (
            'could'
            if word == 'xould' and re.search(r'\b(?:you|i)\b', lowered[match.end():match.end() + 7])
            else FIXES.get(word)
        )
        # Allow safe 1-edit typo repair for words >= 4 chars when unambiguous against domain terms
        if not fixed and word.isalpha() and len(word) >= 4:
            min_target = 5 if len(word) == 4 else 5
            candidates = [
                t for t in safe_terms
                if len(t) >= min_target
                and t[:2] == word[:2]
                and abs(len(t) - len(word)) <= 1
                and one_typo(word, t)
                and (len(word) < len(t) or sorted(word) == sorted(t))
            ]
            if len(candidates) == 1:
                fixed = candidates[0]
        if fixed and fixed != word:
            changed[word] = fixed
            return fixed
        return word

    return TOKEN.sub(replace, lowered), changed


# High-precision local English grammar / usage rules.
# Tuple format: (pattern, category, tip_message, skip_in_voice)
GRAMMAR_RULES = (
    # Subject-verb agreement
    (
        re.compile(r"\b(?:i is|i are|i has|he have|she have|it have|she are|he are|you is|they is|we is|it were|there is (?:two|three|four|five|many|several|some \w+s))\b", re.I),
        'Agreement',
        'Check subject–verb agreement (for example, “I am”, “he/she has”, “it was”, or “they are”).',
        False,
    ),
    # Double past after did/didn't
    (
        re.compile(r"\b(?:did|didn't|did not)\s+(?:went|came|arrived|saw|found|lost|took|made|had|bought|left|missed|worked|told|gave|got)\b", re.I),
        'Past tense',
        'After “did” or “didn’t”, use the base verb (for example, “didn’t arrive” or “did you find”).',
        False,
    ),
    # Third-person -s after does/doesn't
    (
        re.compile(r"\b(?:does|doesn't|does not)\s+(?:the\s+\w+|it|he|she|this|that)\s+(?:leaves|costs|works|includes|opens|closes|starts|ends|takes|has)\b", re.I),
        'Verb form',
        'After “does”, keep the main verb in its base form (for example, “does it cost” or “does it leave”).',
        False,
    ),
    # Modal + to + verb
    (
        re.compile(r"\b(?:can|could|should|must|will|would)\s+to\s+[a-z]+\b", re.I),
        'Verb form',
        'Do not use “to” directly after modal verbs like “can”, “could”, or “should” (for example, “Could you help?”).',
        False,
    ),
    # Yesterday + present tense
    (
        re.compile(r"\byesterday\s+i\s+(?:go|come|lose|miss|arrive|buy|see|have|feel)\b", re.I),
        'Past tense',
        'Use past tense for a completed action yesterday (for example, “Yesterday I went” or “Yesterday I lost”).',
        False,
    ),
    # Uncountable nouns made plural
    (
        re.compile(r"\b(?:informations|luggages|baggages|furnitures|advices|equipments|homeworks|feedbacks)\b", re.I),
        'Uncountable nouns',
        'Words like “luggage”, “information”, “furniture”, and “advice” are uncountable in English (no “-s”).',
        False,
    ),
    # Since + duration vs for + duration
    (
        re.compile(r"\bsince\s+(?:a\s+few|\d+|one|two|three|four|five|six|seven|several|many)\s+(?:minutes?|hours?|days?|weeks?|months?|years?)\b", re.I),
        'Prepositions',
        'Use “for” with a length of time (“for three days”) and “since” with a starting point (“since yesterday”).',
        False,
    ),
    # "I am agree" -> "I agree"
    (
        re.compile(r"\b(?:i am|i'm|we are|we're)\s+agree(?:d)?\b", re.I),
        'Word choice',
        'Use “I agree” rather than “I am agree”.',
        False,
    ),
    # Double comparative
    (
        re.compile(r"\bmore\s+(?:cheaper|bigger|smaller|larger|faster|better|easier|harder|quieter|louder|sooner|later|closer)\b", re.I),
        'Comparatives',
        'Avoid combining “more” with an “-er” comparative (say “smaller” or “quieter”, not “more smaller”).',
        False,
    ),
    # "explain me" -> "explain to me"
    (
        re.compile(r"\bexplain\s+me\b", re.I),
        'Prepositions',
        'Use “explain to me” (for example, “Could you explain that to me?”).',
        False,
    ),
    # "depend of" -> "depend on"
    (
        re.compile(r"\bdepends?\s+of\b", re.I),
        'Prepositions',
        'Use “depend on”, not “depend of”.',
        False,
    ),
    # "interested on" -> "interested in"
    (
        re.compile(r"\binterested\s+on\b", re.I),
        'Prepositions',
        'Use “interested in”, not “interested on”.',
        False,
    ),
    # High-confidence article errors (carefully excluding 'university', 'user', 'unit', 'unique', 'one', 'european', 'hour', 'honest')
    (
        re.compile(r"\ba\s+(?:appointment|apartment|example|issue|email|umbrella|orange|apple|error|update|office|internship|alternative|extension|estimate)\b", re.I),
        'Articles',
        'Use “an” before a vowel sound (for example, “an appointment”, “an example”, or “an internship”).',
        False,
    ),
    (
        re.compile(r"\ban\s+(?:suitcase|bag|ticket|train|bus|table|room|meeting|project|report|problem|headache|fever|cough|booking|receipt|laptop|router|doctor|card)\b", re.I),
        'Articles',
        'Use “a” before a consonant sound (for example, “a suitcase”, “a report”, or “a ticket”).',
        False,
    ),
)

# Phrases that indicate an LLM returned meta-commentary or praise rather than a real correction
META_COMMENTARY = re.compile(
    r"^(?:the (?:response|agent|assistant|character|reply|user|student)|"
    r"acknowledg(?:e|ing)|explain(?:s|ing)|this (?:response|reply)|"
    r"no (?:errors?|mistakes?|issues?|corrections?)|none\b|good job|correct english|"
    r"well done|acceptable|natural english|grammatically correct|your sentence is clear|"
    r"clear and natural|great (?:job|sentence|question|response)|nicely said)|"
    r"\b(?:good job|well done|very natural|no errors? found|grammatically correct)\b",
    re.I,
)
UK_FALSE_CORRECTION = re.compile(
    r"\b(?:colour|cancelled|favourite|neighbourhood|centre|programme|practise|apologise|prioritise|organise|travelled|grey|flat)\b",
    re.I,
)


def analyze_english(room_id: str, raw_text: str, norm_text: str, fixes: dict[str, str], mode: str) -> tuple[str, str]:
    """Return (coaching_note, primary_category) from local high-precision checks."""
    notes: list[str] = []
    category = ''

    # 1. Room-specific high-value lexical coaching
    if room_id == 'lost-luggage' and re.search(r'\bcomply\s+about\b', raw_text, re.I):
        notes.append(
            'Word choice: “comply” means to follow a rule. To tell someone about a problem, use “report” or “complain”. '
            'Try “I’d like to report a missing suitcase.”'
        )
        category = 'Word choice'

    # 2. Spelling (skipped in voice mode since ASR produces orthography)
    if fixes and mode != 'voice':
        pairs = '; '.join(f'“{old}” → “{new}”' for old, new in list(fixes.items())[:3])
        notes.append(f'Spelling: {pairs}.')
        if not category:
            category = 'Spelling'

    # 3. Grammar / usage rules
    for pattern, rule_cat, tip, skip_voice in GRAMMAR_RULES:
        if skip_voice and mode == 'voice':
            continue
        if pattern.search(raw_text) or pattern.search(norm_text):
            notes.append(tip)
            if not category:
                category = rule_cat
            break  # Keep feedback concise: at most one grammar point per turn

    return ' '.join(notes).strip(), category


def sanitize_llm_tip(tip: str, category: str, raw_text: str, mode: str, existing_note: str) -> tuple[str, str]:
    """Validate an LLM-supplied student English tip so it never adds noise or false UK corrections."""
    tip = ' '.join((tip or '').split()).strip()
    if not tip or len(tip) < 8 or len(tip) > 200:
        return '', ''
    if META_COMMENTARY.search(tip):
        return '', ''
    if mode == 'voice' and (category == 'spelling' or 'spell' in tip.lower()):
        return '', ''
    # Never allow false corrections of valid British English words used by the student
    if UK_FALSE_CORRECTION.search(raw_text) and UK_FALSE_CORRECTION.search(tip):
        return '', ''
    # Deduplicate if local coach already flagged the same issue
    if existing_note:
        if category == 'spelling' and 'Spelling:' in existing_note:
            return '', ''
        if len(existing_note) > 90:
            return '', ''
    label_map = {
        'spelling': 'Spelling',
        'grammar': 'Grammar',
        'word_choice': 'Word choice',
        'clarity': 'Clarity',
    }
    return tip, label_map.get(category, 'Grammar')
