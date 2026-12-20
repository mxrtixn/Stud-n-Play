"""Local MiniLM semantic understanding and repetition detection engine.

Uses cached `sentence-transformers/all-MiniLM-L6-v2` weights strictly offline.
Designed for CPU efficiency:
- Never blocks a live student request with a cold 30-50s load; returns immediately
  if the model is not yet warmed (`is_ready() == False`).
- Precomputes normalized embeddings for every room's objectives and side questions
  once during background warmup, reducing per-turn semantic scoring to a single
  ~25ms encode + <0.1ms matrix dot products.
"""
from __future__ import annotations

import os
import threading
import time

# Diverse natural exemplars for each conversational room objective
OBJECTIVE_EXEMPLARS: dict[str, tuple[tuple[str, ...], ...]] = {
    'lost-luggage': (
        (
            "My suitcase never arrived at baggage claim.",
            "I lost my luggage after my flight landed.",
            "My bag didn't come out on the carousel.",
        ),
        (
            "It is a small green carry-on suitcase.",
            "My bag is large, black, hard-shell with four wheels.",
            "It's a medium blue suitcase with a white tag.",
        ),
        (
            "I'd like to open a missing bag report or track my luggage.",
            "How can I track my suitcase and get a claim reference?",
            "Could you help me file a report and deliver my bag?",
        ),
    ),
    'new-roommate': (
        (
            "The loud music and noise at night keeps me from sleeping.",
            "It's hard to study or sleep because the volume is too loud late at night.",
            "You've been playing games loudly past midnight.",
        ),
        (
            "Could we agree on quiet hours after ten or use headphones?",
            "Maybe you could lower the volume or wear earbuds at night.",
            "Let's set a quiet schedule on weeknights.",
        ),
        (
            "Yes, that sounds fair and works for both of us.",
            "Great, I agree, let's try that arrangement.",
            "Sure, deal, thanks for understanding.",
        ),
    ),
    'flat-hunt': (
        (
            "How much is the monthly rent and are utilities or bills included?",
            "What is the deposit and total monthly cost?",
            "Do I have to pay electricity and water separately?",
        ),
        (
            "Is the apartment furnished and close to public transport or a bus stop?",
            "How is the neighborhood, parking, and Wi-Fi internet?",
            "Are there shops and a train station nearby?",
        ),
        (
            "How long is the lease contract and when can I move in?",
            "What documents do I need to apply and sign the agreement?",
            "What is the notice period before moving out?",
        ),
    ),
    'team-meeting': (
        (
            "I finished building and testing the new dashboard feature.",
            "My task is on track and the first draft is ready.",
            "We completed most of the backend implementation this week.",
        ),
        (
            "We are blocked waiting for data from another team.",
            "There is a dependency and deadline risk holding us up.",
            "An unresolved API issue might delay delivery.",
        ),
        (
            "Let's prioritize testing the completed modules first.",
            "I suggest we focus on the critical path and reschedule the rest.",
            "We should unblock the integration before Friday.",
        ),
    ),
    'networking-event': (
        (
            "I'm a computer science student interested in software and startups.",
            "I study engineering and work on AI research projects.",
            "I'm a developer looking to meet people in tech.",
        ),
        (
            "What does your startup build and how did your company start?",
            "Tell me about your work, projects, and team.",
            "What industry are you working in right now?",
        ),
        (
            "Could we connect on LinkedIn or exchange email addresses?",
            "I'd love to stay in touch, can I add you on LinkedIn?",
            "Let's swap contact details so we can message later.",
        ),
    ),
    'professor-help': (
        (
            "I'm stuck on the last part of the assignment and don't understand the concept.",
            "I'm having trouble solving problem three in the homework.",
            "This topic from the lecture is confusing me.",
        ),
        (
            "Could you walk me through an example or explain how it works?",
            "Would you mind demonstrating one step so I can see the method?",
            "An explanation or worked example would really clarify it.",
        ),
        (
            "I will review the lecture notes and try the practice problems before Friday.",
            "I'll work through the exercises tonight and check back if needed.",
            "I'm going to practice the remaining questions on my own.",
        ),
    ),
    'tech-support': (
        (
            "My laptop won't connect to the campus Wi-Fi and the internet keeps dropping.",
            "My phone loses network signal and goes offline every few minutes.",
            "I can't get online because the connection keeps failing.",
        ),
        (
            "I already restarted my laptop and rebooted the router.",
            "I turned it off and back on and tried forgetting the network.",
            "I reset my network settings, but nothing changed.",
        ),
        (
            "Could you check the network settings or log a support ticket?",
            "What should I try next to resolve this issue?",
            "Can you inspect the connection or let me know when it will be fixed?",
        ),
    ),
    'job-interview': (
        (
            "I'm a university student majoring in software engineering.",
            "I study computer science and enjoy data and web development.",
            "I'm a final-year engineering student applying for this internship.",
        ),
        (
            "I built a mobile app and a web dashboard for a class team project.",
            "I developed a Python tool and led the backend work in a group project.",
            "Last semester I created a full-stack application using React and SQL.",
        ),
        (
            "What would my main responsibilities be on the team and who mentors interns?",
            "What does a typical week look like for an intern in this role?",
            "What skills or outcomes define success during this internship?",
        ),
    ),
    'doctor-visit': (
        (
            "I have a bad headache, sore throat, fever, and cough.",
            "I've been feeling sick, dizzy, and tired with a stomachache.",
            "I'm sneezing with a runny nose and my back hurts.",
        ),
        (
            "It started yesterday morning and has lasted for three days.",
            "I've felt like this since last night.",
            "It's been going on for about a week now.",
        ),
        (
            "What treatment or medicine do you recommend and should I rest?",
            "What should I do next to recover and do I need a follow-up?",
            "How long will it take to get better and should I take anything?",
        ),
    ),
    'train-delay': (
        (
            "My train was delayed and I missed my connecting train.",
            "The service was cancelled and I couldn't make my transfer.",
            "My earlier train arrived late so I missed the connection.",
        ),
        (
            "When does the next train leave or is there a replacement bus?",
            "What alternative route or departure can I take instead?",
            "Is there another train I can board today?",
        ),
        (
            "Can I use my current ticket on the next train or get a refund?",
            "Is this ticket still valid or do I have to pay extra?",
            "Will you exchange my ticket without an additional fee?",
        ),
    ),
    'hotel-desk': (
        (
            "Yes, I have a reservation under the name Taylor Jones.",
            "Hi, I'm Sarah Martin, I booked a room for tonight.",
            "My booking is under my surname, Alex Chen.",
        ),
        (
            "When and where is breakfast served in the morning?",
            "What are the breakfast hours and is it included?",
            "Could you tell me what time breakfast starts?",
        ),
        (
            "What time is check-out tomorrow and can I leave my key here?",
            "When do I need to check out of the room?",
            "Is late check-out possible before I depart?",
        ),
    ),
    'phone-appointment': (
        (
            "I'd like to schedule an appointment to see the doctor.",
            "I'm calling to book or reschedule a visit.",
            "Can I make an appointment for this week?",
        ),
        (
            "Tuesday morning or Wednesday afternoon at three works for me.",
            "How about Thursday at ten o'clock?",
            "Is Friday morning available?",
        ),
        (
            "Yes, that time works great, please confirm my booking.",
            "Sounds good, see you then, thank you.",
            "Perfect, please hold that slot for me.",
        ),
    ),
}


class SemanticEngine:
    def __init__(self):
        self._lock = threading.Lock()
        self._model = None
        self._room_vecs: dict[str, list] = {}
        self._loading = False
        self._load_error: str | None = None
        self._load_ms: float = 0.0
        self._calls = 0

    def enabled(self) -> bool:
        return os.getenv('HF_SEMANTIC', '0') == '1'

    def is_ready(self) -> bool:
        return self._model is not None and bool(self._room_vecs)

    def status(self) -> dict:
        if not self.enabled():
            state = 'disabled'
        elif self.is_ready():
            state = 'ready'
        elif self._loading:
            state = 'warming'
        elif self._load_error:
            state = f'error ({self._load_error})'
        else:
            state = 'cold'
        return {
            'state': state,
            'loaded': self.is_ready(),
            'load_ms': round(self._load_ms),
            'calls': self._calls,
        }

    def warm(self) -> bool:
        """Load all-MiniLM-L6-v2 from local cache and pre-encode room objective exemplars."""
        if not self.enabled():
            return False
        with self._lock:
            if self._model is not None and self._room_vecs:
                return True
            if self._loading:
                return False
            self._loading = True
        started = time.perf_counter()
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', local_files_only=True)
            all_texts = []
            index_map = []
            for rid, goals in OBJECTIVE_EXEMPLARS.items():
                for g_idx, exemplars in enumerate(goals):
                    start_pos = len(all_texts)
                    all_texts.extend(exemplars)
                    index_map.append((rid, g_idx, start_pos, len(all_texts)))
            vectors = model.encode(all_texts, normalize_embeddings=True, show_progress_bar=False)
            room_vecs: dict[str, list] = {}
            for rid, g_idx, s_pos, e_pos in index_map:
                room_vecs.setdefault(rid, []).append(vectors[s_pos:e_pos])
            with self._lock:
                self._model = model
                self._room_vecs = room_vecs
                self._load_ms = (time.perf_counter() - started) * 1000.0
                self._load_error = None
            return True
        except Exception as exc:
            with self._lock:
                self._load_error = type(exc).__name__
            return False
        finally:
            with self._lock:
                self._loading = False

    def encode_one(self, text: str):
        if not self.is_ready() or not text or not text.strip():
            return None
        try:
            self._calls += 1
            return self._model.encode([text.strip()], normalize_embeddings=True, show_progress_bar=False)[0]
        except Exception:
            return None

    def encode_many(self, texts: list[str]):
        if not self.is_ready() or not texts:
            return None
        try:
            self._calls += 1
            return self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        except Exception:
            return None

    def objective_similarity(self, room_id: str, objective_idx: int, text_vec) -> float:
        """Max cosine similarity between user text vector and target objective exemplars."""
        if text_vec is None or room_id not in self._room_vecs:
            return 0.0
        goals = self._room_vecs[room_id]
        if not 0 <= objective_idx < len(goals):
            return 0.0
        sims = goals[objective_idx] @ text_vec
        return float(sims.max())

    def all_objective_similarities(self, room_id: str, text_vec) -> list[float]:
        if text_vec is None or room_id not in self._room_vecs:
            return []
        return [float((mat @ text_vec).max()) for mat in self._room_vecs[room_id]]

    def is_semantically_repetitive(self, candidate: str, recent_texts: list[str], threshold: float = 0.72) -> bool:
        """Check whether candidate NPC reply semantically repeats a recent NPC prompt."""
        if not self.is_ready() or not candidate or not recent_texts:
            return False
        items = [candidate] + [t for t in recent_texts[-4:] if t]
        if len(items) < 2:
            return False
        vecs = self.encode_many(items)
        if vecs is None:
            return False
        cand_vec = vecs[0]
        for other_vec in vecs[1:]:
            if float(cand_vec @ other_vec) >= threshold:
                return True
        return False


SEMANTIC_ENGINE = SemanticEngine()
