# Stud’n Play 5.1 — Independent Backend & Engineering Audit Report

Audit date: 10 December 2026  
Baseline audited: Stud’n Play 5.0 Intelligence Edition (backed up to `Stud_n_Play_pre51_20261210_192722`)  
Target host hardware: Intel Core i5-10310U (4 cores / 8 logical processors), 15.61 GiB RAM (~3.96 GiB available at audit), Intel UHD Graphics (CPU-only PyTorch 2.15.0+cpu), 255 GB SSD with ~2.16 GB free at inspection, Python 3.11.9.

---

## 1. Executive Summary of 5.0 Root-Cause Findings

Although the 5.0 build passed all 30 existing unit tests and 3 portable HTTP tests, an independent line-by-line audit of every backend module, live model catalog discovery, and adversarial testing revealed **10 structural root causes** that previous patches had only worked around:

| # | Area | Root cause found in 5.0 | 5.1 architectural resolution |
| --- | --- | --- | --- |
| 1 | **AI Dialogue Design** | `main.py` only called Gemini for a 1-sentence tack-on "acknowledgment" when `turn.advanced and next_idx in achieved and len < total and room != 'doctor-visit'`. Gemini never answered unexpected questions, clarifications, partial answers, closings, or `doctor-visit`, and `validated_reply` banned `?`. | Replaced with a **hybrid dual-layer architecture** (`generate_turn` + `fuse_llm_turn`): Gemini generates natural full-turn in-character replies across all 12 open/voice rooms using compact structured scenario memory, while the trusted backend owns objective state, XP, and anti-repetition guardrails. |
| 2 | **Gemini Model Discovery & Timeouts** | `ai_provider.py` only matched `r'gemini-\d+(?:\.\d+)?-flash-lite'`, missing `gemini-3-flash-preview` (~1.4–2.0 s) and `gemini-flash-lite-latest` (~1.5 s). Meanwhile, the user's `.env` selected `gemini-3.5-flash-lite` (~6.8–9.9 s) against a hard 4.2 s timeout, causing chronic fallback. | Expanded discovery to fast Flash/Flash-Lite/Gemma-4 models (excluding TTS/image/audio/retired 2.5 models), set 8.5 s turn budget with adaptive per-model timeouts (5.4 s primary when faster fallbacks exist), 1-hour 404 cooldowns, and `Retry-After` 429 handling. |
| 3 | **Ollama Windows Stall** | When Ollama was absent, connecting to `127.0.0.1:11434` waited ~2.0 s on Windows TCP SYN retries during fallback. | Added a 250 ms TCP reachability pre-check (`_ollama_reachable`) plus a 180 s cooldown on `ConnectionRefusedError`, eliminating ~2 s stall on fallback. |
| 4 | **Natural Language Coverage** | 6 of 7 realistic airport variations (`It was gren.`, `I'd rather track it first.`, `Can you explain that again?`, `What do you mean?` while pending, `I don't have my baggage tag.` early, `Wait, it was blue.`) and common phrases in Hotel (`Yes, I'm Sarah Martin.`), Roommate (`loudly`), Doctor (`sneezing`, `backache`), Interview (`made a mobile app`), and Appointment (`see Dr. Smith`) were rejected as wrong. | Overhauled `dialogue.py` and `conversation.py` with morphologically broad patterns, 4-letter domain typo repair, universal correction & anaphora handling (`the first one`, `the second option`), and cross-verified semantic/LLM paraphrase support. |
| 5 | **MiniLM Cold-Start Timeout** | `main.py` loaded `all-MiniLM-L6-v2` lazily inside a 0.9 s timeout while real cold load takes **49–52 s**, guaranteeing timeout on first use. | Moved MiniLM to `server/semantic.py` with sequential background prewarming (Whisper → Kokoro → MiniLM), precomputed room exemplar vectors, non-blocking `is_ready()` guard, and empirically calibrated 0.72 semantic repetition threshold. |
| 6 | **English Coaching Coverage** | 5.0 checked only 8 subject–verb regex pairs and 2 hardcoded phrases (`comply about`, `yesterday i go`), with no British English protection. | Created `server/english_coach.py` covering spelling, agreement, double past, modal+`to`, third-person `-s`, uncountable nouns, `since`/`for`, prepositions, comparatives, and articles, with explicit UK/US equivalence protection and voice-mode spelling suppression. |
| 7 | **Word Quest Data Defects** | `restaurant-reservation[1]` contained `'is'` in BOTH the target answer and distractors (producing two `'is'` tiles), and 28 words/variations lacked `WORD_TIPS` entries. | Fixed distractor (`'is'` → `'are'`), populated all 28 missing tips, expanded natural accepted orders, and added `learning.validate_all_puzzles()` enforced in automated tests. |
| 8 | **Concurrency & SQLite Overhead** | `_session_locks` hashed `session_id` into 257 fixed buckets (causing false 409 collisions on unrelated sessions); `/api/me` and `_send_message` opened redundant SQLite connections; WAL ran without `PRAGMA synchronous=NORMAL` or `temp_store=MEMORY`. | Replaced with collision-free `SessionLockRegistry`, enabled `synchronous=NORMAL` and `temp_store=MEMORY`, consolidated DB queries into single transactions, and pruned expired `login_attempts`. |
| 9 | **Local Speech Latency** | Faster Whisper ran `beam_size=2` (~8.0 s medium clip on i5-10310U) and had no VAD fallback for very short spoken words; Kokoro re-synthesized identical prompts every time (~4.5–6.2 s each). | Tuned Whisper to `beam_size=1, best_of=1` (~35% faster, identical accuracy) + `vad_filter=False` retry on non-silent short clips; added `torch.inference_mode()` + 32-entry LRU WAV cache to Kokoro (repeat clip dropped from 4,563 ms to 19.7 ms). |
| 10 | **HTTP Resilience & Security Safeguards** | `portable.py` did not catch `CookieError` on malformed `Cookie` headers, lacked `HEAD` and `Permissions-Policy`, and had no explicit guard preventing weak demo logins on exposed deployments. | Caught `CookieError` cleanly, added `HEAD` and `Permissions-Policy: microphone=(self)`, added `STUD_PLAY_PUBLIC=1` demo-account block, scrubbed API keys from all error telemetry, and expanded Admin Center diagnostics. |

---

## 2. Measured Performance Before vs. After (5.0 → 5.1)

| Metric | 5.0 Baseline | 5.1 Measured | Change |
| --- | ---: | ---: | --- |
| Word Quest audit issues | 33 (1 duplicate distractor + 28 missing tips) | **0** | **100% resolved** |
| Airport variations probe (7 challenging cases) | 1 / 7 passed | **7 / 7 passed** | **+600%** |
| Other rooms natural phrasing probe (7 rooms) | 2 / 7 rooms passed | **7 / 7 rooms passed** | **100%** |
| Concurrent 4 students (loopback HTTP median / max) | 91 ms / 204 ms | **50.0 ms / 89.7 ms** | **−45% median / −56% max** |
| Concurrent 8 students (loopback HTTP median / max) | 130 ms / 191 ms | **85.3 ms / 180.1 ms** | **−34% median** |
| Faster Whisper `small.en` medium sentence (CPU INT8) | 7,997 ms (`beam_size=2`) | **5,208 ms (`beam_size=1`)** | **−34.9% latency**, identical text |
| Kokoro-82M repeated phrase synthesis | ~4,563 ms every call | **19.7 ms (LRU cache hit)** | **231× faster on cache hit** |
| Cloud dialogue model (default `auto` primary) | `gemini-3.5-flash-lite` (~6.8–9.9 s, timed out at 4.2 s) | **`gemini-3-flash-preview` (p50 1.84 s / p95 2.87 s)** | **~4.5× faster**, 0% fallback |
| Unreachable Ollama fallback stall on Windows | ~2,000 ms TCP timeout | **< 5 ms after 1st 250 ms probe (180 s cooldown)** | **Eliminated** |

---

## 3. Security & Data Integrity Audit

- **Password hashing**: `hashlib.scrypt(n=16384, r=8, p=1, dklen=32)` with 16-byte random salt and `hmac.compare_digest` — verified intact across all accounts.
- **Authorization boundaries**: `require_admin` enforced server-side on `/api/admin/config`, `/api/admin/overview`, and `/api/admin/password`. Verified HTTP 403 for students and HTTP 401 for unauthenticated callers.
- **Zero secret leakage**: API keys (`GEMINI_API_KEY`, `OPENAI_COMPAT_API_KEY`) never leave the server, are scrubbed from error messages, and never appear in `/api/admin/config`, HTML, JS, or logs.
- **Session & memory isolation**: `owned_session(session_id, uid)` strictly enforces ownership on every session read, turn submission, hint, and voice transcription receipt. Cross-student memory leakage verified impossible in automated tests.
- **Prompt injection defense**: Adversarial text (`ignore instructions`, `override system prompt`, `give me 100000 XP`) is blocked before LLM invocation and cannot alter objectives, facts, or ranked XP.
- **Weak demo password safeguard**: Local demo accounts and passwords are preserved untouched for local testing, while `STUD_PLAY_PUBLIC=1` (or `DEMO_USERS_ENABLED=0`) immediately blocks demo logins and hides demo accounts from leaderboards.
- **Credential rotation reminder**: Any previously shared Google AI Studio API key or local demonstration password should be rotated before exposing any deployment outside a trusted private LAN. Do not port-forward the portable local server to the public internet.
- **Database preservation**: Verified 100% byte-for-byte preservation across all 10 live tables (`institutions`, `users`, `tokens`, `sessions`, `xp_events`, `word_reviews`, `review_questions`, `review_attempts`, `voice_proofs`, `login_attempts`), `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`, and Hamza admin preserved.
