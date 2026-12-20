# Stud’n Play — Test & Verification Report

## 5.1 Advanced Intelligence Edition — 10 December 2026

All automated, live-AI, local-speech, browser, and launcher tests ran on **isolated temporary databases and separate test ports**. The working database (`data/fluentquest.sqlite`), private `.env`, CSS, HTML shell, and logo were verified **100% unchanged byte-for-byte** against the pre-upgrade baseline snapshot.

### Summary Matrix

| Category | Verification Performed | Result |
| --- | --- | --- |
| **Automated Regression & Adversarial Suite** | 45 unit tests across 7 test modules (`test_admin_security`, `test_demo_accounts`, `test_engineering_regressions`, `test_learning_modes`, `test_smoke`, `test_v4_progress`, and new `test_v51_comprehensive`) | **45 / 45 PASSED** |
| **Portable HTTP Concurrency & Stability** | `server/tests/portable_stability_check.py`: 4 simultaneous students, stale-turn 409 rejection, hung AI timeout recovery, bounded worker pool | **3 / 3 PASSED** |
| **Concurrent Multi-Student Load** | 2, 4, and 8 simultaneous students on isolated portable HTTP server | **14 / 14 succeeded** (4-student median **50.0 ms** / max **89.7 ms**; 8-student median **85.3 ms** / max **180.1 ms**) |
| **Word Quest Integrity** | `learning.validate_all_puzzles()` across all 6 rooms and all random variants | **0 issues** (fixed duplicate `'is'` distractor in `restaurant-reservation[1]` and added all 28 missing `WORD_TIPS`) |
| **English Coaching (UK & US)** | Typo repair (`gren`, `suitecase`), agreement, double past, modal+`to`, articles, prepositions, uncountable nouns, voice-mode spelling suppression, UK English false-positive check | **PASSED** (0 false corrections on UK English; LLM praise/meta-commentary stripped) |
| **Live Gemini Discovery & Benchmarks** | Live `GET /v1beta/models` (42 models found) + head-to-head 12-turn benchmark across `gemini-3-flash-preview`, `gemini-flash-lite-latest`, `gemini-3.1-flash-lite`, `gemma-4-26b-a4b-it`, and `offline-5.1` | **PASSED** (`gemini-3-flash-preview`: p50 1.84 s / p95 2.87 s, 12/12 AI, 0% fallback, 0 repeats, 3/3 rooms completed) |
| **Real Local Speech & Semantic Pipeline** | Sequential prewarm (Whisper → Kokoro → MiniLM: 79.6 s); Kokoro 24 kHz WAV + LRU cache (**4,563 ms → 19.7 ms**); Faster Whisper `small.en` INT8 `beam_size=1` (**−34.9% latency**, 1-word `"Green"`, silence HTTP 422, corrupt HTTP 422, full 3-turn ranked voice completion +178 XP); MiniLM calibration (paraphrase 0.50–0.76 vs off-topic 0.015; duplicate question 0.72–0.78 vs distinct 0.28) | **PASSED** |
| **Live Browser End-to-End QA** | Automated Chromium session on isolated `http://127.0.0.1:3425` with live Gemini: student signup, Dashboard, **Lost at the Airport** exact problematic transcript + `gren` typo + mid-conversation page reload recovery + learning report (`3/3`, `0` retries, +143 ranked XP), **Dinner Reservation** Word Quest (verified single `'is'` tile + `'are'` distractor, +80 ranked XP), all 3 Leaderboard tabs, **Hamza Admin Center** diagnostics | **5 / 5 PASSED · 0 console errors** (live failover `gemini-3-flash-preview` 429 + `gemini-flash-lite-latest` 503 → `gemini-3.1-flash-lite` verified in real time with 0% offline fallback!) |
| **Windows Launcher & Network** | Isolated `launch.py --lan --port 3410` with port 3410 occupied: automatic fallback to `3411`, `HEAD /api/health`, malformed Cookie resilience, standalone JS served, `launcher.lock` duplicate rejection, private LAN reachability (`192.168.192.7:3411`), isolated Hamza/demo bootstrap | **7 / 7 PASSED** |
| **Security & Isolation** | Student → Admin endpoints (403), unauthenticated → Admin (401), cross-student session isolation (404 + zero memory leakage), prompt injection & gibberish rejection, `STUD_PLAY_PUBLIC=1` demo block, zero API key exposure in UI/API/errors | **PASSED** |
| **Database & UI Preservation** | SHA-256 verification of all 10 live SQLite tables, `.env`, `index.html`, `style.css`, `globals.css`, and `stud-logo.png`; `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []` | **100% exact match** |
| **Sanitized Release ZIP** | Built `Stud_n_Play_5.1_Advanced_Intelligence_Edition.zip`, verified zero private files/keys/DBs/venvs/certs, extracted to clean temp folder, and booted `launch.py` cleanly | **PASSED** |

### Remaining Verification Limits (Honest Disclosures)
- **Ollama local chat**: Not installed on this host (and C: drive has only ~2.16 GB free disk space), so live Ollama token generation was not benchmarked locally; Ollama routing, 250 ms TCP reachability check, and 180 s cooldown were verified cleanly.
- **Physical remote device & microphone**: Server-side Whisper verification was tested end-to-end with synthesized speech WAV streams through `/api/voice/transcribe`, and LAN HTTP reachability was verified on the host's private LAN IP; physical microphone hardware and trusted HTTPS certificate installation on a second LAN device still require on-device checks.
- **Pronunciation scoring**: Whisper verifies transcribed words only; phoneme-level pronunciation scoring is intentionally not fabricated.

---

## Historical Verification Summary

- **5.0 Intelligence Edition (6 December 2026)**: 30 unit tests + 3 portable HTTP tests passed; all 18 rooms verified in Edge with synthesized speech clips; HTTPS port fallback and Secure cookie verified.
- **4.2 Engineering Update (3 December 2026)**: 21 FastAPI tests + 3 portable HTTP tests passed; initial Gemini provider manager, Whisper/MiniLM/Kokoro integration, and same-tab reload recovery verified.
