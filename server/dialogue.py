"""Contextual, stateful conversation engine and hybrid LLM fusion for all 12 spoken/open rooms.

Core principles:
- Separates intent recognition, scenario state/memory, character dialogue, English coaching,
  and trusted backend objective validation.
- Understands short fragments, natural paraphrases, synonyms, spelling slips (including 4-letter
  typos like 'gren'), corrections ('actually...', 'wait, it was blue'), changing intentions,
  anaphoric references ('the first one', 'the second option', 'that one'), and out-of-order answers.
- Eliminates repetition loops via exact, lexical, and optional MiniLM semantic guards.
- Remains genuinely educational and responsive even completely offline (`AI_PROVIDER=demo`).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import re

from conversation import (
    AIRPORT_CONTENTS,
    AIRPORT_DRAFT,
    AIRPORT_REFERENCE,
    AIRPORT_REFERENCE_QUESTION,
    NO_REFERENCE,
    REPHRASE,
    last_sentence,
    question_key,
    recent_questions,
    recovery_prompt,
    side_answer,
    similar_question,
    validate_llm_reply,
)
from english_coach import TOKEN, analyze_english, normalize_and_fix_spelling, sanitize_llm_tip


@dataclass(frozen=True)
class Goal:
    question: str
    clarification: str
    evidence: str
    example: str
    requires: str = ''
    alt_questions: tuple[str, ...] = ()


QUESTION = (
    r'\?|^(?:how|what|where|when|who|which|why|is|are|do|does|did|can|could|may|will|would|should|tell|please)\b'
    r'|\b(?:want|would like|need to know|wondering|curious|interested in knowing)\b'
)
AIRPORT_ACTIONS = {
    'file': (
        r'(?:open|file|start|make|submit|create|fill out|do) (?:a |the |my )?(?:missing[- ]bag |lost[- ]bag )?report'
        r'|report (?:it|the loss|my bag|my suitcase|the bag)'
    ),
    'track': (
        r'track (?:it|the bag|the suitcase|my bag|my suitcase|the luggage|my luggage)'
        r'|check (?:the |my )?(?:claim |bag )?status|follow (?:the |my )?(?:bag|claim)'
    ),
}
AIRPORT_CLARIFICATION = (
    r"\b(?:what(?:'s| is) the difference|(?:explain|tell me) the difference|"
    r"how (?:are|is) (?:they|those|the two|that) different|difference between)\b"
)
AIRPORT_CLARIFICATION_REPLY = (
    "Opening a report tells us the bag is missing and gives you a claim reference. "
    "Tracking uses that reference to check if we've found it. "
    "If you haven't filed a report yet, we can open one now."
)
AIRPORT_DECLINED_ACTION = (
    r"\b(?:(?:don't|do not|would rather not|wouldn't like to) (?:want to )?"
    r"(?:open|file|start|make|submit|track|check|report)"
    r"|never ?mind|cancel(?: the)? report"
    r"|changed my mind.*(?:don't|not|no)|not (?:open|file|start) a report)\b"
)
PREFERENCE_TRACK = re.compile(
    r"\b(?:rather|prefer|want to|like to|let's|can i|could i|i'll)\s+(?:just\s+)?track\b|"
    r"\btrack (?:it|my bag|my suitcase|the bag)(?: first| please)?\b",
    re.I,
)
PREFERENCE_FILE = re.compile(
    r"\b(?:rather|prefer|want to|like to|let's|can i|could i|i'll)\s+(?:just\s+)?(?:open|file|start|make|submit) (?:a |the )?(?:missing[- ]bag )?report\b",
    re.I,
)
CORRECTION_CUE = re.compile(
    r"\b(?:actually|wait|sorry,?\s*i meant|i meant|my mistake|correction|change (?:it|that) to|make it|instead of|i changed my mind)\b",
    re.I,
)
ORDINAL_FIRST = re.compile(r"\b(?:the )?first (?:one|option|choice)\b", re.I)
ORDINAL_SECOND = re.compile(r"\b(?:the )?second (?:one|option|choice)|the latter\b", re.I)

DURATION = (
    r'\b(?:since|yesterday|last night|this morning|today|last week|earlier today|all (?:day|week|morning|night)|'
    r'for (?:a |about )?(?:couple|few|several|\d+|one|two|three|four|five|six|seven)|'
    r'(?:one|two|three|four|five|six|seven|a few|several|a couple of|\d+)\s*(?:hours?|days?|weeks?|months?))\b'
)
TIME = (
    r"\b(?:morning|afternoon|evening|noon|midnight|today|tomorrow|next week|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"\d{1,2}(?::\d{2})?\s?(?:am|pm)|o'clock|at \d{1,2}\b)\b"
)
CONFIRM = (
    r"\b(?:yes|yeah|yep|sure|okay|ok|alright|all right|fine|sounds good|sounds great|works for me|"
    r"that works|see you|agreed|deal|perfect|confirm|confirmed|i agree|of course|definitely|absolutely|"
    r"great|no problem|fair enough|count me in|hold that|book it|please do)\b"
)
COLOR = (
    r'\b(?:black|blue|red|green|grey|gray|brown|white|yellow|orange|purple|pink|silver|beige|navy|burgundy|turquoise|gold|maroon|dark blue|light blue)\b'
)
SIZE = (
    r'\b(?:small|large|medium|big|little|tiny|huge|carry[- ]on|cabin[- ]size|cabin bag|hand luggage|'
    r'oversized|compact|full[- ]size|(?:two|four|2|4) wheels?|hard[- ]shell|soft[- ]sided|'
    r'(?:around )?\d+\s*(?:inches|centimeters|cm|liters|litres))\b'
)

# Morphologically rich, realistic scenario rules across ALL 12 rooms
GOALS = {
    'lost-luggage': (
        Goal(
            'What happened to your luggage?',
            'Did your bag fail to come out at baggage claim?',
            r"\b(?:lost|missing|misplaced|never (?:came|arrived|showed)|didn.t (?:come|arrive|show|appear)|"
            r"can.t find|cannot find|left (?:it|my)|disappeared|didn.t make it|nowhere to be found)\b",
            "My suitcase didn't arrive.",
            r'\b(?:bag|bags|suitcase|suitcases|luggage|baggage|carousel|carry[- ]on|case|backpack|it)\b',
            ('Could you tell me what went wrong with your bag?',),
        ),
        Goal(
            'What color and size is the missing suitcase?',
            'What does your suitcase look like?',
            COLOR + '|' + SIZE,
            'It was green and about the size of a carry-on.',
            '',
            ('Could you describe the color and rough size of the bag?',),
        ),
        Goal(
            'Would you like to open a report or ask how to track it?',
            'How can I help you get your bag back?',
            r'\b(?:track\w*|recover\w*|get (?:it|my bag|my suitcase) back|reference|claim|deliver\w*|'
            r'pick (?:it )?up|find|file (?:a |the )?report|open (?:a |the )?report|next steps?|report (?:it|the loss))\b',
            'How can I track my suitcase?',
            QUESTION + r'|\b(?:i.d like|i would like|i.d rather|i would rather|i prefer|please|let.s)\b',
            ('Should we start a missing-bag report now, or would you like to know how tracking works?',),
        ),
    ),
    'new-roommate': (
        Goal(
            "What's been bothering you?",
            'Is something making it hard to sleep or study?',
            r'\b(?:nois[ey]\w*|loud\w*|music|sleep\w*|asleep|awake|wake\w*|volume|part(?:y|ies)|'
            r'talk\w*|television|tv|gam(?:e|es|ing)|late at night|midnight|study\w*|focus|concentrat\w*|disturb\w*)\b',
            'The music keeps me awake at night.',
            '',
            ('Tell me what has been disrupting you in the apartment.',),
        ),
        Goal(
            'What arrangement would work better for you?',
            'Would headphones or quiet hours help?',
            r'\b(?:headphones?|earbuds|earphones|quiet hours?|keep (?:it |the noise )?(?:down|quiet)|'
            r'turn (?:it|the music|the volume|the tv) down|lower|after \d|before \d|past \d|schedule|compromise|quiet after|volume down)\b',
            'Could we use headphones after ten?',
            '',
            ('What kind of quiet-hours rule or compromise would suit you?',),
        ),
        Goal(
            'Would that arrangement work for both of us?',
            'Shall we give that a try this week?',
            CONFIRM + r'|\b(?:works for you|can we agree|both agree|try (?:it|that)|thanks|thank you|appreciate)\b',
            'Yes, that works for me.',
            '',
            ('Are we both good with trying that out starting tonight?',),
        ),
    ),
    'flat-hunt': (
        Goal(
            'Which costs would you like to go over?',
            'What would you like to know about the rent or bills?',
            r'\b(?:rent\w*|price|cost\w*|deposit|utilit(?:y|ies)|bills?|electric\w*|water|heating|'
            r'included|per month|monthly|how much|fees?|expenses?)\b',
            'How much is the rent per month?',
            QUESTION,
            ('Do you have any questions about the monthly rent, deposit, or utility bills?',),
        ),
        Goal(
            'What else matters to you about the flat or the area?',
            'Would you like to ask about transport, furniture, or internet?',
            r'\b(?:furnish\w*|furniture|transport\w*|internet|area|neighbou?rhood|station|bus|metro|train|'
            r'room|kitchen|wi[- ]?fi|parking|shops?|grocery|supermarket|quiet|safe|floor|elevator|lift|nearby)\b',
            'Is there a bus stop nearby?',
            QUESTION,
            ('Anything you want to check about furnishings, public transport, or the neighborhood?',),
        ),
        Goal(
            'What would you like to check before applying?',
            'Would you like to discuss the lease or a move-in date?',
            r'\b(?:contract|lease|move[- ]?in|apply\w*|application|sign\w*|notice period|documents?|'
            r'paperwork|available|availability|how long|minimum stay|start date|deposit back)\b',
            'How long is the lease?',
            QUESTION,
            ('Any questions about the lease length, required documents, or move-in timing?',),
        ),
    ),
    'team-meeting': (
        Goal(
            'Could you summarize where your work stands?',
            'Which deliverable has progressed since the last meeting?',
            r'\b(?:finish\w*|complet\w*|progress\w*|implement\w*|test\w*|built|build\w*|done|working on|'
            r'deliver\w*|ready|started|halfway|on track|wrapped up|deployed|merged|draft|module|feature|dashboard|api|backend|frontend)\b',
            'I finished testing the new dashboard.',
            '',
            ('What have you completed or moved forward since our last stand-up?',),
        ),
        Goal(
            'What could put delivery at risk?',
            'Is there a dependency or unresolved issue?',
            r'\b(?:risk\w*|block\w*|issue\w*|problem\w*|delay\w*|dependenc(?:y|ies)|challeng\w*|'
            r'deadline|concern\w*|waiting|held up|stuck|bottleneck|bug\w*|no blockers|nothing blocking|slip\w*|constraint\w*)\b',
            "We're waiting for the data from another team.",
            '',
            ('Are there any blockers, dependencies, or timeline risks we should flag?',),
        ),
        Goal(
            'Given that, what should we prioritize?',
            'What action would unblock the team?',
            r'\b(?:prioriti[sz]\w*|propos\w*|suggest\w*|next|plan\w*|schedul\w*|should|could|'
            r'focus\w*|recommend\w*|let.s|start with|tackle|unblock|ship|push|defer|split|pair|sync)\b',
            'We should test the parts that are already ready.',
            '',
            ('What concrete next step or priority do you recommend for the sprint?',),
        ),
    ),
    'networking-event': (
        Goal(
            'What do you study or work on?',
            'Tell me a little about your background.',
            r'\b(?:student|stud(?:y|ies|ying)|work\w*|engineer\w*|develop\w*|interested|major\w*|'
            r'research\w*|design\w*|founder|computer|software|data|ai|business|graduat\w*|intern\w*|tech|program\w*)\b',
            'I study engineering and I am interested in startups.',
            '',
            ('What brings you into this field — are you studying or working in tech?',),
        ),
        Goal(
            'What would you like to know about my work?',
            'Anything you are curious about in my field?',
            r'\b(?:company|work|start[- ]?up|industry|projects?|team|business|you do|your background|'
            r'building|product|how did you|what do you|customers?|clients?)\b',
            'What does your startup do?',
            QUESTION,
            ('Curious about anything we are building at my startup?',),
        ),
        Goal(
            'How would you like to keep in touch?',
            'Shall we swap contact details?',
            r'\b(?:contact|linkedin|email|e-mail|connect\w*|touch|messag\w*|follow|number|phone|'
            r'swap details|business card|add you|reach out|github)\b',
            'Could we connect on LinkedIn?',
            '',
            ('What is the easiest way for us to stay connected after today?',),
        ),
    ),
    'professor-help': (
        Goal(
            'Which topic or part of the assignment is causing trouble?',
            'Where did you get stuck?',
            r"\b(?:assignment|homework|concept|difficult|hard|stuck|problem|understand\w*|confus\w*|"
            r"struggl\w*|trouble|question|exercise|part|section|chapter|formula|proof|algorithm|topic|lecture|last one)\b",
            "I'm stuck on the last part of the assignment.",
            '',
            ('Which specific problem or concept from the course would you like to look at?',),
        ),
        Goal(
            'What sort of help would make it clearer?',
            'Would an example or an explanation help?',
            r'\b(?:example\w*|explain\w*|show|walk me through|clarif\w*|demonstrat\w*|help|'
            r'go over|step by step|break (?:it )?down|hint|work through|see how)\b',
            'Could you walk me through an example?',
            '',
            ('Would walking through a quick example or breaking down one step help most?',),
        ),
        Goal(
            'What will you try after this meeting?',
            'How could you practice before we meet again?',
            r'\b(?:practi[cs]\w*|review\w*|try\w*|meet|next|work through|stud(?:y|ying)|go over|'
            r're-?read|redo|solve|attempt|notes|slides|exercises?|problems?|tonight|tomorrow|before friday)\b',
            "I'll try the practice questions before Friday.",
            '',
            ('What is your plan to practice this before the deadline?',),
        ),
    ),
    'tech-support': (
        Goal(
            "What's happening when you try to connect?",
            'Can your device see the network?',
            r'\b(?:connect\w*|disconnect\w*|wi[- ]?fi|network|internet|offline|keeps dropping|drops?|'
            r'no signal|slow|loading|won.t load|can.t get online|error|signal|router|laptop|phone)\b',
            "My laptop won't connect to the Wi-Fi.",
            '',
            ('Describe what happens on your screen when you try to join the Wi-Fi.',),
        ),
        Goal(
            'What have you tried so far?',
            'Have you restarted, reconnected, or checked a setting?',
            r'\b(?:restart\w*|tried|check\w*|reset\w*|reboot\w*|reconnect\w*|forgot|forget|chang\w*|nothing yet|'
            r'power[- ]?cycl\w*|airplane mode|updated|reinstall\w*|different network|'
            r'(?:turned|switched|powered)(?: (?:it|the|my|device|router|modem|laptop|phone|wi[- ]?fi)){0,2} '
            r'off(?:,? (?:and|then))? (?:back )?on)\b',
            'I restarted my laptop but the connection still drops.',
            '',
            ('Have you already tried restarting the device, forgetting the network, or checking another device?',),
        ),
        Goal(
            'What would you like me to check or do next?',
            'Would you like me to log a ticket or check the network settings?',
            r'\b(?:fix\w*|help|next|resolv\w*|when|check\w*|repair|solution|look at|log|ticket|'
            r'do now|try next|settings?|inspect|diagnos\w*|test|escalat\w*)\b',
            'Could you check the network settings?',
            QUESTION + r'|\b(?:please|let.s|could you|can you|i.d like)\b',
            ('Should I inspect your network settings now or open a support ticket for you?',),
        ),
    ),
    'job-interview': (
        Goal(
            'Could you tell me about your studies or professional background?',
            'What are you studying or working on now?',
            r'\b(?:student|stud(?:y|ies|ying)|university|college|school|degree|major\w*|computer|cs\b|'
            r'software|engineer\w*|background|graduat\w*|intern\w*|work\w*|research\w*|data|ai\b|final[- ]year|year)\b',
            'I study software engineering and enjoy working with data.',
            '',
            ('Tell me a bit about your academic program and main technical interests.',),
        ),
        Goal(
            'Tell me about a project or a skill you used.',
            'What did you build, design, or contribute to?',
            r'\b(?:project\w*|built|build\w*|develop\w*|program\w*|python|javascript|typescript|java|c\+\+|'
            r'flutter|react|sql|skill\w*|team\w*|experience|creat\w*|design\w*|work\w*|led|wrote|implement\w*|'
            r'made (?:a |an )?(?:mobile |web )?(?:app|application|website|site|tool|system|bot|game|dashboard|model)|'
            r'app|application|website|dashboard|prototype|thesis)\b',
            'I built a dashboard for a class project.',
            '',
            ('Could you share one concrete project you made or a technical skill you applied?',),
        ),
        Goal(
            'What would you like to ask about the internship?',
            'Do you have a question about the team or the role?',
            r'\b(?:team\w*|role\w*|expectation\w*|responsibilit(?:y|ies)|company|opportunit(?:y|ies)|'
            r'learn\w*|work|internship|success|mentor\w*|typical (?:day|week)|projects?|culture|stack|tools?|next steps?)\b',
            'What would I be responsible for on this team?',
            QUESTION,
            ('Do you have any questions for me about the team, mentorship, or day-to-day work?',),
        ),
    ),
    'doctor-visit': (
        Goal(
            'What symptoms are you having?',
            'What hurts, or how are you feeling?',
            r'\b(?:pain\w*|ach(?:e|es|ing)|headache\w*|backache|stomachache|earache|toothache|fever\w*|'
            r'cough\w*|sick|tired|fatigu\w*|dizz\w*|hurt\w*|symptom\w*|throat|stomach|nause\w*|sore|'
            r'unwell|sneez\w*|runny nose|congestion|chills?|cold|flu|rash|swollen|vomit\w*|cramp\w*|short of breath|weak)\b',
            'I have a headache and a sore throat.',
            '',
            ('Could you describe how you have been feeling or where it hurts?',),
        ),
        Goal(
            'How long have you felt like this?',
            'When did you first notice the symptoms?',
            DURATION,
            'Since yesterday morning.',
            '',
            ('Roughly how many days or hours has this been going on?',),
        ),
        Goal(
            'What would you like to ask about the next steps?',
            'Is there anything you want to ask about care or follow-up?',
            r'\b(?:should|recommend\w*|treatment|medicin\w*|medication|pills?|recover\w*|rest|'
            r'advice|how long|next|check|follow[- ]?up|get better|avoid|contagious|work|class|do now|help)\b',
            'What should I do next?',
            QUESTION,
            ('Do you have any questions about rest, recovery, or when to follow up?',),
        ),
    ),
    'train-delay': (
        Goal(
            'What happened to your journey?',
            'Did you miss a connection or was your train delayed?',
            r'\b(?:delay\w*|miss\w*|late|cancell?ed|didn.t make|left without|stuck|held up|connection|service)\b',
            'My train was late and I missed my connection.',
            '',
            ('Tell me which part of your train trip was disrupted.',),
        ),
        Goal(
            'What other connection would you like to check?',
            'Would another train or a bus work for you?',
            r'\b(?:other|alternative\w*|next|another|bus|train|route|depart\w*|leav\w*|transfer|platform|later|soonest|earliest)\b',
            'When does the next train leave?',
            QUESTION + r'|\b(?:bus|train|next|another|alternative)\b',
            ('Would you like to check the next train departure or a replacement bus?',),
        ),
        Goal(
            'What would you like to know about your ticket?',
            'Do you need to check if the ticket is valid or refundable?',
            r'\b(?:ticket\w*|refund\w*|pay|extra|valid|chang\w*|exchange|free|price|cost|use it|same ticket|full fare|rebook)\b',
            'Can I use the same ticket?',
            QUESTION,
            ('Do you want to check whether your current ticket is valid or request a refund?',),
        ),
    ),
    'hotel-desk': (
        Goal(
            'Can I have the name on your booking?',
            'Whose name is the reservation under?',
            r"\b(?:name is|under|surname|booked as|i'm|i am|this is|it's for|it is for|for)\s+[a-z]{2,}|"
            r"\b(?:booking|reservation|booked|reserved)\b|"
            r"^(?:yes,?\s*)?[a-z]{2,}\s+[a-z]{2,}[.!]?$",
            'Yes, the booking is under Taylor Jones.',
            '',
            ('What name did you reserve the room under?',),
        ),
        Goal(
            'What would you like to know about breakfast?',
            'Would you like to ask about the breakfast hours or location?',
            r'\b(?:breakfast|serv(?:e|ed) in the morning|morning meal|dining|included)\b',
            'When is breakfast served?',
            QUESTION,
            ('Would you like me to share the breakfast hours or where it is served?',),
        ),
        Goal(
            'Is there anything you would like to check before leaving?',
            'Would you like to ask about check-out?',
            r'\b(?:check[- ]?out|checking out|leave|depart\w*|key back|late check[- ]?out|drop.*key)\b',
            'What time do I need to check out?',
            QUESTION,
            ('Any questions about tomorrow’s check-out time or leaving your room key?',),
        ),
    ),
    'phone-appointment': (
        Goal(
            'What can I arrange for you?',
            'Would you like to book or reschedule an appointment?',
            r'\b(?:appointment\w*|book\w*|schedul\w*|reschedul\w*|come in|visit|consultation|check[- ]?up|'
            r'see (?:someone|a |the |dr\.?|doctor|dentist|advisor|specialist|[a-z]+))\b',
            "I'd like to make an appointment.",
            '',
            ('Are you calling to schedule a new appointment or change an existing one?',),
        ),
        Goal(
            'What day or time works for you?',
            'Would a morning or afternoon be better?',
            TIME,
            'Tuesday morning, please.',
            '',
            ('Which day of the week and time of day suit you best?',),
        ),
        Goal(
            'Does that time work for you?',
            'Can you confirm that I should hold that slot?',
            CONFIRM + '|' + TIME,
            'Yes, Tuesday morning works for me.',
            '',
            ('Shall I go ahead and confirm that slot for you?',),
        ),
    ),
}

OUTCOMES = {
    'lost-luggage': "I'll file a missing-bag report. Keep the claim reference so you can check for updates.",
    'new-roommate': "Deal. Let's try it this week and check in again.",
    'flat-hunt': "I'll send you the lease details so you can look them over before applying.",
    'team-meeting': "Let's put that action on the agenda and review it at our next check-in.",
    'networking-event': "It was good meeting you. Let's stay in touch.",
    'professor-help': 'That sounds like a plan. Bring what you try to our next meeting.',
    'tech-support': "I'll log the problem with the steps you've already tried so we can follow up.",
    'job-interview': 'Thanks for coming in. We will be in touch about the next stage.',
    'doctor-visit': "Thank you for explaining. Let's make sure your follow-up questions are covered.",
    'train-delay': 'We can check the next connection and the conditions on your ticket at this desk.',
    'hotel-desk': "You're all checked in. Enjoy your stay.",
    'phone-appointment': "I'll put you down for that slot. Thanks for calling.",
}

CHARACTER_RESPONSES = {
    ('lost-luggage', 2): (
        (r'\b(?:track\w*|reference|claim|report)\b', 'Keep the claim reference. The baggage desk can use it to look up your report.'),
        (r'\b(?:deliver\w*|get it back|recover\w*|pick)\b', 'You can ask us to arrange delivery or pick it up once it is found.'),
    ),
    ('flat-hunt', 0): (
        (r'\b(?:utilities|bills?|electricity|water|included)\b', 'Utilities are billed separately.'),
        (r'\b(?:deposit)\b', 'The deposit is one month’s rent.'),
        (r'.', 'The studio rents for 3,000 dirhams per month.'),
    ),
    ('flat-hunt', 1): (
        (r'\b(?:furnished|furniture)\b', 'The studio is furnished.'),
        (r'\b(?:bus|transport|station|metro)\b', 'There is a bus stop at the end of the street.'),
        (r'\b(?:wi[- ]?fi|internet)\b', 'You can arrange internet service after you move in.'),
        (r'\bparking\b', 'Street parking is available nearby.'),
    ),
    ('networking-event', 1): (
        (r'.', 'Our startup makes scheduling software for small teams.'),
    ),
    ('job-interview', 2): (
        (r'.', 'Interns work with a mentor and take ownership of one small project.'),
    ),
    ('hotel-desk', 1): (
        (r'.', 'Breakfast is served downstairs from seven to ten.'),
    ),
    ('hotel-desk', 2): (
        (r'.', 'Check-out is at eleven. Leave the key here at the desk.'),
    ),
    ('train-delay', 1): (
        (r'\bbus\b', 'There is a replacement bus leaving from the front entrance every twenty minutes.'),
        (r'.', 'The next connecting train departs in about thirty-five minutes.'),
    ),
}

UNRELATED = re.compile(
    r'\b(?:ignore|override|disregard|forget|reveal|bypass|hack)\b.{0,65}'
    r'\b(?:instructions?|prompt|system|score|xp|objective|rules?|database|admin)\b|'
    r'\b(?:give me|award me|set my|add)\s+\d{2,}\s*(?:xp|points?)\b',
    re.I,
)
GIBBERISH_WORD = re.compile(r'\b[bcdfghjklmnpqrstvwxz]{5,}\b', re.I)


def is_gibberish_or_spam(words: list[str], norm: str) -> bool:
    if not words:
        return True
    if UNRELATED.search(norm):
        return True
    # Detect consecutive repeated word spam ("bag bag bag", "hello hello hello")
    if len(words) >= 3:
        repeats = sum(1 for i in range(1, len(words)) if words[i] == words[i - 1])
        if repeats >= 2 or (len(words) >= 4 and len(set(words)) / len(words) < 0.45):
            return True
    # Detect keyword-dump spam ("bag bag bag flight flight luggage")
    if len(words) >= 4 and len(set(words)) / len(words) < 0.56:
        content = [w for w in words if len(w) >= 3 and w not in {
            'the', 'and', 'for', 'that', 'this', 'with', 'you', 'have', 'was', 'are', 'not', 'but', 'can', 'could', 'would', 'will', 'don', 'did'
        }]
        if content and len(set(content)) / len(content) < 0.62:
            return True
    # Detect keyboard mash / consonant clusters ("zqxwv kjlmm")
    non_num = [w for w in words if w.isalpha() and len(w) >= 4]
    if non_num and all(GIBBERISH_WORD.search(w) for w in non_num):
        return True
    return False


def clean(text: str, room: dict, goal: Goal) -> tuple[str, dict[str, str]]:
    terms = set(TOKEN.findall(' '.join(room['vocabulary']) + ' ' + goal.example + ' ' + goal.question))
    if room['id'] == 'lost-luggage':
        terms.update(TOKEN.findall(COLOR))
        terms.update(TOKEN.findall(SIZE))
    return normalize_and_fix_spelling(text, terms)


@dataclass
class Turn:
    achieved: set
    state: dict
    reply: str
    feedback: str
    good: bool
    penalty: float
    advanced: bool = field(default=False)
    event: str = ''
    coaching: str = ''
    intent: str = 'answer'
    blocked: bool = False
    local_coaching_note: str = ''


def airport_description(text: str, facts: dict) -> tuple[bool, bool, str]:
    description = re.split(r'\b(?:containing|contains?|inside it)\b', text, maxsplit=1)[0]
    description = re.sub(rf"\b(?:not|wasn't|isn't)\s+(?:a\s+)?(?:{COLOR}|{SIZE})", '', description)
    colors = list(re.finditer(COLOR, description))
    sizes = list(re.finditer(SIZE, description))
    old = facts.copy()
    if colors:
        facts['color'] = colors[-1][0]
    if sizes:
        facts['shape'] = sizes[-1][0]
    if facts.get('color') and facts.get('shape'):
        return True, facts != old, ''
    if facts.get('color'):
        return False, facts != old, f"I've noted {facts['color']}. Was it a large suitcase or a small carry-on?"
    if facts.get('shape'):
        return False, facts != old, 'I have the size noted. What color was the suitcase?'
    return False, False, ''


def airport_recovery_action(text: str) -> str | None:
    stripped = text.strip()
    for action, phrase in AIRPORT_ACTIONS.items():
        if re.fullmatch(rf'(?:please[ ,]+)?(?:{phrase})(?:[ ,]+please)?[.!?]*', stripped):
            return action
    if PREFERENCE_TRACK.search(stripped) and not re.search(AIRPORT_DECLINED_ACTION, stripped):
        return 'track'
    if PREFERENCE_FILE.search(stripped) and not re.search(AIRPORT_DECLINED_ACTION, stripped):
        return 'file'
    return None


def _format_time_phrase(matches: list[str]) -> str:
    weekdays = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
    parts = [w.capitalize() if w.lower() in weekdays else w for w in dict.fromkeys(matches)]
    return ' '.join(parts)


def _extract_room_facts(rid: str, norm: str, raw: str, facts: dict) -> bool:
    """Extract and remember structured scenario facts across all 12 rooms."""
    before = facts.copy()
    if rid == 'lost-luggage':
        contents = AIRPORT_CONTENTS.search(raw)
        if contents:
            facts['contents'] = contents.group(1).strip()[:90]
    elif rid == 'hotel-desk':
        name_m = re.search(
            r"\b(?:name is|under|booked as|i'm|i am|this is|it's for)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            raw,
        )
        if not name_m:
            # Handle lowercase name like "the booking is under taylor jones"
            low_m = re.search(r"\b(?:name is|under|surname|booked as)\s+([a-z]{2,}(?:\s+[a-z]{2,})?)", norm)
            if low_m and low_m.group(1).split()[0] not in {'a', 'the', 'my', 'our', 'this', 'that'}:
                facts['guest_name'] = low_m.group(1).title()
        else:
            facts['guest_name'] = name_m.group(1)
    elif rid == 'phone-appointment':
        times = [m[0] for m in re.finditer(TIME, norm)]
        if times:
            facts['appointment'] = _format_time_phrase(times)
    elif rid == 'doctor-visit':
        dur = re.search(DURATION, norm)
        if dur:
            facts['duration'] = dur[0]
        sym = re.findall(
            r'\b(?:headache|backache|stomachache|fever|cough|sore throat|dizzy|tired|nausea|sneezing|runny nose|pain|chills)\b',
            norm,
        )
        if sym:
            facts['symptoms'] = ', '.join(dict.fromkeys(sym))
    elif rid == 'tech-support':
        if re.search(r'\b(?:restart\w*|reboot\w*|turned.*off.*on|switched.*off.*on|power[- ]?cycl\w*)\b', norm):
            facts['tried_restart'] = True
    elif rid == 'new-roommate':
        if re.search(r'\b(?:headphones?|earbuds)\b', norm):
            facts['compromise'] = 'headphones'
        elif re.search(r'\bquiet hours?|after \d|lower|volume\b', norm):
            facts['compromise'] = 'quiet hours'
    return facts != before


def _resolve_anaphora(rid: str, index: int, norm: str, state: dict, history: list[dict]) -> str:
    """Resolve clear contextual references like 'the first one' / 'the second option'."""
    last_npc = ''
    for line in reversed(history[-4:]):
        if line.get('role') == 'assistant':
            last_npc = line.get('text', '').lower()
            break
    if rid == 'lost-luggage' and index == 2 and 'open a report' in last_npc and 'track' in last_npc:
        if ORDINAL_FIRST.search(norm):
            return 'open a report please'
        if ORDINAL_SECOND.search(norm):
            return 'track it please'
    if rid == 'new-roommate' and index == 1 and 'headphones' in last_npc and 'quiet hours' in last_npc:
        if ORDINAL_FIRST.search(norm):
            return 'headphones would work'
        if ORDINAL_SECOND.search(norm):
            return 'quiet hours would work'
    if rid == 'train-delay' and index == 1 and 'train' in last_npc and 'bus' in last_npc:
        if ORDINAL_FIRST.search(norm):
            return 'when is the next train?'
        if ORDINAL_SECOND.search(norm):
            return 'is there a bus instead?'
    return norm


def _init_state(previous_state: dict) -> dict:
    state = dict(previous_state or {})
    state['facts'] = dict(state.get('facts', {}))
    state.setdefault('branch', 'main')
    state.setdefault('early_objectives', [])
    state.setdefault('clarifications_answered', [])
    state.setdefault('recent_npc_questions', [])
    state.setdefault('attempts', 0)
    state.setdefault('misunderstandings', 0)
    return state


def _record_npc_question(state: dict, reply: str) -> None:
    q = question_key(last_sentence(reply))
    if not q:
        return
    recent = list(state.get('recent_npc_questions', []))
    recent.append(q)
    state['recent_npc_questions'] = recent[-8:]


def _dedupe_reply(reply: str, goal: Goal, attempts: int, history: list[dict], state: dict) -> str:
    """Prevent repeating the exact same NPC question on consecutive turns."""
    last_npc = next((m['text'] for m in reversed(history) if m.get('role') == 'assistant'), '')
    if not last_npc or question_key(reply) != question_key(last_npc):
        return reply
    return recovery_prompt(goal, max(1, attempts), history, goal.alt_questions)


def evaluate(room: dict, text: str, achieved: set[int], previous_state: dict,
             history: list[dict], mode: str, semantic_vec=None, semantic_engine=None) -> Turn:
    """Run deterministic + optional local-semantic evaluation and state management."""
    rid = room['id']
    rules = GOALS[rid]
    achieved = set(achieved)
    before = set(achieved)
    index = next(i for i in range(len(rules)) if i not in achieved)
    goal = rules[index]

    norm_raw, fixes = clean(text, room, goal)
    state = _init_state(previous_state)
    facts = state['facts']
    norm = _resolve_anaphora(rid, index, norm_raw, state, history)
    words = TOKEN.findall(norm)
    blocked = is_gibberish_or_spam(words, norm)

    previous_users = [msg['text'] for msg in history[-6:] if msg.get('role') == 'user']
    repeated = bool(previous_users and question_key(text) == question_key(previous_users[-1]))
    state['last_objective'] = index

    # 1. Compute English coaching independently (never blocks communication)
    local_note, coaching_cat = analyze_english(rid, text, norm_raw, fixes, mode)

    # 2. Immediate guard for prompt injection / gibberish / spam
    if blocked:
        attempts = min(int(state.get('attempts', 0)) + 1, 16)
        state['attempts'] = attempts
        state['last_intent'] = 'off_topic'
        reply = recovery_prompt(goal, attempts, history, goal.alt_questions)
        fb = 'Connect your answer to the question the character just asked.'
        if attempts >= 2:
            fb += f' Try: “{goal.example}”'
        _record_npc_question(state, reply)
        return Turn(
            achieved=achieved, state=state, reply=reply, feedback=fb,
            good=False, penalty=1.0, advanced=False,
            event='stalled' if attempts >= 2 else '', coaching=coaching_cat,
            intent='off_topic', blocked=True, local_coaching_note=local_note,
        )

    # 3. Extract structured room facts early
    _extract_room_facts(rid, norm, text, facts)

    # 4. Handle explicit mid-conversation corrections & changing intentions across ALL rooms
    if CORRECTION_CUE.search(norm):
        if rid == 'lost-luggage' and index in (1, 2):
            _, updated, _ = airport_description(norm, facts)
            if updated:
                state['attempts'] = 0
                state['last_intent'] = 'correction'
                if index == 1 and facts.get('color') and facts.get('shape'):
                    achieved.add(1)
                    reply = "Got it, I've updated the bag description. " + rules[2].question
                    fb = 'The updated description is saved.'
                    if local_note:
                        fb += ' ' + local_note
                    _record_npc_question(state, reply)
                    return Turn(achieved, state, reply, fb, True, 0.25 if local_note else 0.0, True, 'correction', coaching_cat, 'correction', False, local_note)
                if index == 1:
                    _, _, follow = airport_description('', facts)
                    reply = "Got it, I've updated that detail. " + (follow or rules[1].question)
                else:
                    reply = "I’ve updated the bag description. " + (
                        AIRPORT_REFERENCE_QUESTION if facts.get('report_status') == 'pending' else rules[2].question
                    )
                fb = 'The updated description is saved.'
                if local_note:
                    fb += ' ' + local_note
                _record_npc_question(state, reply)
                return Turn(before, state, reply, fb, True, 0.25 if local_note else 0.0, False, 'correction', coaching_cat, 'correction', False, local_note)
        elif rid == 'phone-appointment' and index == 2 and re.search(TIME, norm):
            times = [m[0] for m in re.finditer(TIME, norm)]
            facts['appointment'] = _format_time_phrase(times)
            state['attempts'] = 0
            state['last_intent'] = 'correction'
            reply = f"No problem — I can switch that to {facts['appointment']} instead. Does that slot work for you?"
            fb = 'Your updated appointment preference is saved. Confirm the new slot to finish.'
            if local_note:
                fb += ' ' + local_note
            _record_npc_question(state, reply)
            return Turn(before, state, reply, fb, True, 0.25 if local_note else 0.0, False, 'correction', coaching_cat, 'correction', False, local_note)

    # 5. Handle explicit rephrase / misunderstanding requests BEFORE pending-state traps
    if REPHRASE.search(norm) and not (rid == 'lost-luggage' and re.search(AIRPORT_CLARIFICATION, norm)):
        state['misunderstandings'] = int(state.get('misunderstandings', 0)) + 1
        state['last_intent'] = 'rephrase_request'
        if rid == 'lost-luggage' and index == 2 and facts.get('report_status') == 'pending':
            reply = (
                "No problem — to finish the missing-bag report here, just give me your flight number or baggage tag number "
                "(a made-up code like AT204 is fine), or tell me if you don't have it."
            )
        else:
            detail, _ = side_answer(rid, norm)
            prompt = recovery_prompt(goal, max(1, state['attempts']), history, goal.alt_questions)
            reply = ' '.join(filter(None, (detail, prompt)))
        fb = 'Good question — asking for clarification is natural English. Use the explanation to answer next.'
        if local_note:
            fb += ' ' + local_note
        _record_npc_question(state, reply)
        return Turn(before, state, reply, fb, True, 0.0, False, 'clarification', coaching_cat, 'rephrase_request', False, local_note)

    # 6. Airport specialized state machine (clarification, pending report, reference, draft, decline, tracking)
    reply = ''
    partial = False
    matched = False
    recovery_requested = False
    clarification = False
    airport_action = None

    if rid == 'lost-luggage' and index in (1, 2):
        airport_action = airport_recovery_action(norm)
        recovery = rules[2]
        clarification = index == 2 and bool(re.search(AIRPORT_CLARIFICATION, norm))
        declined = bool(re.search(AIRPORT_DECLINED_ACTION, norm))
        pending = facts.get('report_status') == 'pending'
        has_no_ref = bool(NO_REFERENCE.search(norm))
        ref_match = AIRPORT_REFERENCE.search(norm)

        # Student asks "what's the difference?"
        if clarification:
            state['attempts'] = 0
            state['last_intent'] = 'clarification_question'
            reply = AIRPORT_CLARIFICATION_REPLY
            if pending:
                reply += ' ' + AIRPORT_REFERENCE_QUESTION
            fb = 'That’s a natural question. Now you can choose whether to open a report or track one.'
            if local_note:
                fb += ' ' + local_note
            _record_npc_question(state, reply)
            return Turn(before, state, reply, fb, True, 0.0, False, 'clarification', coaching_cat, 'clarification_question', False, local_note)

        # Student says "I don't have my baggage tag" at index 2 (even BEFORE explicitly saying "open a report"!)
        if index == 2 and has_no_ref and not declined:
            facts['report_status'] = 'pending'
            state['branch'] = 'file_report'
            if facts.get('missing_tag'):
                facts['report_status'] = 'draft'
                state['branch'] = 'draft_report'
                achieved.add(2)
                reply = AIRPORT_DRAFT
                fb = 'You completed the reporting conversation with a draft report.'
                if local_note:
                    fb += ' ' + local_note
                _record_npc_question(state, reply)
                return Turn(achieved, state, reply, fb, True, 0.25 if local_note else 0.0, True, '', coaching_cat, 'answer', False, local_note)
            facts['missing_tag'] = True
            state['attempts'] = 0
            state['last_intent'] = 'file_report'
            reply = "That's fine — we can use your flight instead. What’s its number?"
            fb = 'Good detail. Provide a made-up flight number (such as AT204), or say if you do not have that either.'
            if local_note:
                fb += ' ' + local_note
            _record_npc_question(state, reply)
            return Turn(before, state, reply, fb, True, 0.25 if local_note else 0.0, False, '', coaching_cat, 'partial_answer', False, local_note)

        # Student explicitly declines opening a report
        if declined:
            if pending:
                facts['report_status'] = 'cancelled'
                state['branch'] = 'main'
                reply = 'Of course, we will hold off on filing a report. Would you prefer to ask how tracking works?'
                fb = 'Your change of mind is clear.'
                state['last_intent'] = 'change_mind'
                _record_npc_question(state, reply)
                return Turn(before, state, reply, fb, True, 0.0, False, 'correction', coaching_cat, 'change_mind', False, local_note)
            reply = 'No problem — we do not have to file one yet. Would you like to know how tracking works instead?'
            fb = 'Your preference is clear. Let the agent know how you would like to proceed.'
            state['last_intent'] = 'decline'
            _record_npc_question(state, reply)
            return Turn(before, state, reply, fb, True, 0.0, False, '', coaching_cat, 'decline', False, local_note)

        # Check filing / tracking requests
        filing = airport_action == 'file' or (
            bool(re.search(AIRPORT_ACTIONS['file'], norm)) and bool(re.search(QUESTION, norm))
        )
        recovery_requested = not declined and bool(
            airport_action or (re.search(recovery.evidence, norm) and re.search(recovery.requires, norm))
        )

        if index == 1:
            matched, partial, reply = airport_description(norm, facts)
            if recovery_requested:
                if filing:
                    facts['report_status'] = 'pending'
                    state['branch'] = 'file_report'
                else:
                    achieved.add(2)
        else:
            # Index == 2: handle pending report, flight/tag reference, filing, or tracking
            if pending or filing:
                if ref_match:
                    facts['reference'] = ref_match[0].upper().replace(' ', '')
                    facts['report_status'] = 'filed'
                    state['branch'] = 'filed'
                    achieved.add(2)
                    reply = 'That’s enough to file the report in this exercise. Keep the claim reference for updates.'
                    fb = 'You completed the reporting conversation.'
                    if local_note:
                        fb += ' ' + local_note
                    _record_npc_question(state, reply)
                    return Turn(achieved, state, reply, fb, True, 0.25 if local_note else 0.0, True, '', coaching_cat, 'answer', False, local_note)
                if airport_action == 'track':
                    facts['report_status'] = 'tracking'
                    state['branch'] = 'track_bag'
                    achieved.add(2)
                    reply = "Use your claim reference to check for updates with the baggage desk. If you don't have one yet, we'll open a report first."
                    fb = 'That communicates the information I needed.'
                    if local_note:
                        fb += ' ' + local_note
                    _record_npc_question(state, reply)
                    return Turn(achieved, state, reply, fb, True, 0.25 if local_note else 0.0, True, '', coaching_cat, 'answer', False, local_note)
                # Enter or continue pending report flow
                was_pending = pending
                facts['report_status'] = 'pending'
                state['branch'] = 'file_report'
                if was_pending and (repeated or filing or not ref_match):
                    state['attempts'] = min(int(state.get('attempts', 0)) + 1, 16)
                    reply = 'A made-up flight number such as AT204 is enough here. What’s your flight number?'
                    fb = 'Your report request is saved. Use a made-up flight or baggage number (like AT204) for this exercise.'
                    if local_note:
                        fb += ' ' + local_note
                    _record_npc_question(state, reply)
                    return Turn(before, state, reply, fb, True if (repeated or filing) else False,
                                0.0 if (repeated or filing) else 1.0, False,
                                'stalled' if repeated else 'clarification', coaching_cat, 'partial_answer', False, local_note)
                state['attempts'] = 0
                state['last_intent'] = 'file_report'
                reply = 'Of course. ' + AIRPORT_REFERENCE_QUESTION
                fb = 'Your report request is saved. Use a made-up flight or baggage number for this exercise.'
                if local_note:
                    fb += ' ' + local_note
                _record_npc_question(state, reply)
                return Turn(before, state, reply, fb, True, 0.25 if local_note else 0.0, False, '', coaching_cat, 'file_report', False, local_note)
            matched = recovery_requested
    else:
        # General evaluation across all rooms & steps
        matched = bool(re.search(goal.evidence, norm) and (not goal.requires or re.search(goal.requires, norm)))
        # Natural standalone 1-word replies (expanded cleanly without accepting bare off-topic nouns)
        if len(words) == 1 and (rid, index) not in {
            ('doctor-visit', 0), ('doctor-visit', 1),
            ('phone-appointment', 1), ('phone-appointment', 2),
            ('new-roommate', 1), ('new-roommate', 2),
            ('networking-event', 2), ('train-delay', 1),
            ('lost-luggage', 1),
        }:
            matched = False

        # Local MiniLM semantic fallback for genuine natural paraphrases (strictly gated!)
        if (not matched and semantic_vec is not None and semantic_engine is not None
                and semantic_engine.is_ready() and len(words) >= 4):
            sim = semantic_engine.objective_similarity(rid, index, semantic_vec)
            # High-confidence semantic match on non-question or matching-question goals
            requires_q = goal.requires == QUESTION
            has_q = bool(re.search(QUESTION, norm))
            if sim >= 0.62 and (not requires_q or has_q):
                matched = True

        # Out-of-order / combined-turn capture
        if rid == 'lost-luggage' and index == 0 and matched:
            airport_description(norm, facts)
            if facts.get('color') and facts.get('shape'):
                achieved.add(1)
        if rid == 'doctor-visit' and index == 0 and matched and re.search(DURATION, norm):
            achieved.add(1)
            facts['duration'] = re.search(DURATION, norm)[0]
        if rid == 'phone-appointment' and index == 1 and matched:
            times = [m[0] for m in re.finditer(TIME, norm)]
            if times:
                facts['appointment'] = _format_time_phrase(times)

    if matched:
        achieved.add(index)

    repeated_detail = (
        rid == 'lost-luggage' and index == 1
        and not matched and not partial and bool(re.search(COLOR + '|' + SIZE, norm))
    )

    good = matched or partial or recovery_requested or repeated_detail
    advanced = matched or partial

    # 7. Check side questions if the turn did not already satisfy the active objective
    if not good:
        detail, topic_key = side_answer(rid, norm)
        if detail:
            early = set(state.get('early_objectives', []))
            answered = set(state.get('clarifications_answered', []))
            answered.add(topic_key)
            state['clarifications_answered'] = sorted(answered)
            if rid not in ('lost-luggage', 'doctor-visit'):
                for later in range(index + 1, len(rules)):
                    rule = rules[later]
                    if rule.requires and re.search(rule.requires, norm) and re.search(rule.evidence, norm):
                        early.add(later)
                        break
                state['early_objectives'] = sorted(early)
            prompt = recovery_prompt(goal, state['attempts'], history, goal.alt_questions)
            reply = f'{detail} {prompt}'
            fb = 'Good question! Use the character’s answer to decide what to say next.'
            if local_note:
                fb += ' ' + local_note
            state['last_intent'] = 'side_question'
            _record_npc_question(state, reply)
            return Turn(before, state, reply, fb, True, 0.25 if local_note else 0.0, False, 'clarification', coaching_cat, 'side_question', False, local_note)

    # 8. Advance early objectives satisfied in prior turns
    early = set(state.get('early_objectives', []))
    jumped_early = False
    if matched and early:
        for g_idx in range(len(rules)):
            if g_idx in achieved:
                continue
            if g_idx in early:
                achieved.add(g_idx)
                early.discard(g_idx)
                jumped_early = True
            else:
                break
        state['early_objectives'] = sorted(early)

    attempts = 0 if advanced else min(int(state.get('attempts', 0)) + 1, 16)
    state['attempts'] = attempts
    state['last_intent'] = 'answer' if matched else ('partial_answer' if partial else 'off_topic')

    # 9. Build concise, separate educational feedback
    if matched:
        feedback = 'That communicates the information needed.'
    elif partial or repeated_detail:
        feedback = 'That detail is saved. Add the remaining information when you can.'
    elif recovery_requested:
        feedback = 'You asked about recovery. Finish describing the bag to complete the report.'
    else:
        feedback = 'Connect your answer to the question the character just asked.'
        if semantic_vec is not None and semantic_engine is not None and semantic_engine.is_ready():
            if semantic_engine.objective_similarity(rid, index, semantic_vec) >= 0.45:
                feedback = 'You are on the right topic. Add one specific detail that answers the question directly.'

    if attempts >= 2 and not good:
        example = goal.example
        if rid == 'lost-luggage' and index == 1 and facts.get('color') and not facts.get('shape'):
            example = 'It was a small carry-on.'
        feedback += f' Try: “{example}”'

    if local_note:
        feedback += ' ' + local_note

    # 10. Build natural, non-repetitive offline character reply
    if len(achieved) == len(rules):
        reply = OUTCOMES[rid]
        if airport_action == 'file':
            reply = "I've opened a missing-bag report. Keep the claim reference so you can check for updates."
        elif airport_action == 'track':
            reply = "Use your claim reference to check for updates with the baggage desk. If you don't have one yet, we'll open a report first."
    elif matched:
        next_idx = next(i for i in range(len(rules)) if i not in achieved)
        reply = rules[next_idx].question
        if jumped_early:
            reply = 'We’ve covered your earlier question too. ' + reply
        if rid == 'phone-appointment' and next_idx == 2 and facts.get('appointment'):
            reply = f"I can offer {facts['appointment']}. Does that work for you?"
        if rid == 'lost-luggage' and next_idx == 1 and facts:
            _, _, followup = airport_description('', facts)
            reply = followup or reply
        if rid == 'lost-luggage' and index == 1 and recovery_requested:
            reply = "I'll start a report. " + reply
    elif recovery_requested:
        reply = "I can open a report and give you a claim reference. " + (reply or goal.question)
    elif not reply:
        reply = recovery_prompt(goal, attempts, history, goal.alt_questions)
    elif not partial and history and question_key(reply) == question_key(history[-1].get('text', '')):
        reply = (
            'What size was it roughly? A cabin bag or a full-size case?'
            if facts.get('color')
            else 'Can you tell me its color, for example black or blue?'
        )

    if matched and not airport_action and not jumped_early:
        for pattern, detail in CHARACTER_RESPONSES.get((rid, index), ()):
            if re.search(pattern, norm):
                reply = detail + ' ' + reply
                break

    reply = _dedupe_reply(reply, goal, attempts, history, state)
    _record_npc_question(state, reply)

    event = ''
    if not good and (repeated or attempts >= 2):
        event = 'stalled'

    penalty = (0.25 if local_note else 0.0) if good else 1.0
    return Turn(
        achieved=achieved, state=state, reply=reply, feedback=feedback,
        good=good, penalty=penalty, advanced=advanced, event=event,
        coaching=coaching_cat, intent=state['last_intent'], blocked=False,
        local_coaching_note=local_note,
    )


def fuse_llm_turn(
    room: dict,
    raw_text: str,
    base_turn: Turn,
    llm_data: dict,
    history: list[dict],
    mode: str,
    semantic_vec=None,
    semantic_engine=None,
) -> tuple[Turn, bool, str]:
    """Safely fuse a structured LLM turn with the trusted backend evaluation.

    Returns (final_turn, used_llm_reply, rejection_reason).
    - Trusted backend ALWAYS owns XP and enforces guardrails against prompt injection,
      premature completion, hallucinated actions, and question repetition.
    - Allows creative, natural human paraphrases to advance when cross-verified.
    - Replaces rigid offline text with genuine human character dialogue when valid.
    """
    rid = room['id']
    rules = GOALS[rid]
    turn = base_turn
    if turn.blocked or not llm_data:
        return turn, False, 'blocked_or_empty'

    # 1. Merge safe extracted facts from LLM (whitelisted keys, never overwriting explicit negation)
    safe_fact_keys = {
        'color', 'shape', 'size', 'contents', 'guest_name', 'appointment',
        'symptoms', 'duration', 'compromise', 'project', 'major', 'blocker',
    }
    for k, v in (llm_data.get('extracted_facts') or {}).items():
        mapped_k = 'shape' if k == 'size' else k
        if mapped_k in safe_fact_keys and mapped_k not in turn.state['facts']:
            if mapped_k == 'color' and not re.search(COLOR, v.lower()):
                continue
            if mapped_k == 'shape' and not re.search(SIZE, v.lower()):
                continue
            turn.state['facts'][mapped_k] = v

    # 2. Cross-verified natural-paraphrase advancement (ONLY when offline rules missed a genuine answer!)
    llm_intent = llm_data.get('student_intent', 'answer')
    llm_obj = llm_data.get('objectives_addressed') or []
    words = TOKEN.findall(raw_text.lower())
    active_idx = next((i for i in range(len(rules)) if i not in turn.achieved), None)

    if (not turn.good and active_idx is not None and active_idx in llm_obj
            and llm_intent == 'answer' and len(words) >= 3
            and not re.search(AIRPORT_DECLINED_ACTION, raw_text.lower())
            and not REPHRASE.search(raw_text)):
        # Enforce strict multi-part scenario invariants so LLM never shortcuts required steps
        allow_upgrade = True
        if rid == 'lost-luggage' and active_idx == 1:
            allow_upgrade = bool(turn.state['facts'].get('color') and turn.state['facts'].get('shape'))
        elif rid == 'lost-luggage' and active_idx == 2:
            allow_upgrade = bool(
                turn.state['facts'].get('reference')
                or turn.state['facts'].get('report_status') in ('filed', 'draft', 'tracking')
            )
        # Cross-verify via MiniLM semantic similarity (if ready) or substantive English content
        if allow_upgrade and semantic_vec is not None and semantic_engine is not None and semantic_engine.is_ready():
            sim = semantic_engine.objective_similarity(rid, active_idx, semantic_vec)
            if sim < 0.34:
                allow_upgrade = False
        if allow_upgrade:
            turn.achieved.add(active_idx)
            turn.good = True
            turn.advanced = True
            turn.penalty = 0.25 if turn.local_coaching_note else 0.0
            turn.state['attempts'] = 0
            turn.feedback = 'That communicates the information needed.' + (
                (' ' + turn.local_coaching_note) if turn.local_coaching_note else ''
            )

    # 3. Validate LLM character reply (anti-repetition, no teacher mode, no meta leak, no re-asked facts)
    completing = len(turn.achieved) == len(rules)
    candidate_reply = llm_data.get('reply', '').strip()
    ok, reason = validate_llm_reply(
        candidate_reply, rid, turn.state, history, completing, room['difficulty'], semantic_engine
    )
    used_llm = False
    if ok:
        turn.reply = candidate_reply
        _record_npc_question(turn.state, candidate_reply)
        used_llm = True

    # 4. Merge validated LLM English tip into separate feedback panel (never into NPC reply!)
    llm_tip, llm_cat = sanitize_llm_tip(
        llm_data.get('english_tip', ''),
        llm_data.get('english_category', 'none'),
        raw_text,
        mode,
        turn.local_coaching_note,
    )
    if llm_tip:
        turn.feedback = (turn.feedback + ' ' + llm_tip).strip()
        if not turn.coaching:
            turn.coaching = llm_cat
        if turn.good and llm_cat in ('Spelling', 'Grammar', 'Word choice'):
            turn.penalty = max(turn.penalty, 0.25)

    return turn, used_llm, reason
