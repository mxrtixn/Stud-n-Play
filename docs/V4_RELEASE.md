# FluentQuest V4 — Explorer update

## Launch / upgrade

1. Stop both V3 server terminals. Back up the complete V3 `data/` folder and `.env` file. Do not share either.
2. Extract this ZIP into a fresh directory. Copy your backed-up `data/` and `.env` into the extracted `FluentQuest_project` folder. The database is migrated automatically. Start fresh attempts if an old active room has stale word tiles or a browser-only voice session.
3. Double-click `START_WINDOWS.bat`. Python 3.11+ and Node 22+ are required. First launch installs dependencies and provisions the Hamza administrator and five test students if missing. The launcher does not overwrite existing passwords.
4. Open http://127.0.0.1:3000. Existing demo logins are in your private `data/DEMO_LOGINS.txt` or regenerate using `RESET_DEMO_WINDOWS.bat`.

No real API key, generated credentials, database, signing secret or downloaded model weights are bundled. Rotate any previously shared API key. The backend listens locally. Do not distribute `.env` or `data/`.

## New learning experience

- 18 curated rooms: 6 Word Quests, 7 Free Adventures, 5 Voice Challenges. New settings include library registration, bus ticket, office hours, Wi-Fi support, hotel check-in and telephone appointment.
- Fixed learning category per room. Practice vs ranked is a competition choice, not a learning-mode selector.
- Word tiles are server generated from curated sentence templates with controlled substitutions and several accepted polite word orders. Opaque keyed tile IDs do not reveal the sequence. Correctness is checked server-side. Not an unrestricted grammar parser; only reviewed variants are supported.
- Several conversation rooms include contextual variations. Some guided replies change according to these situations; live AI dialogue is given the context. Objectives remain curated and sequential; this is not a fully branching story engine.
- Gemini or Qwen is called separately for objective evaluation and character dialogue. Independent calls can still make errors; the same model family may be used for both. Minor grammar errors are not always accepted by the offline rules. The guided offline evaluator uses heuristics. Fallback is visibly labeled without exposing configuration.
- Learning reports display objective success per turn, retries, hints and saved per-answer feedback. These are not certified grammar, fluency or CEFR scores.
- Voice rooms use optional server Whisper with one-use, user/session-bound transcript receipts for ranked play. Without it, the browser's recognition is practice only. Kokoro is optional character speech. This is not pronunciation grading or liveness detection.

## Progress and competitive points

- Learning XP increases player level (300 XP per level). It is separate from ranked XP. Ranked rewards are awarded once per room per student, across all time. Later successful attempts can earn 25% learning XP once per room per UTC day; further practice is free but gives no XP. Historical V3 ranked XP is preserved. Demo XP remains simulated.
- Ranked attempts allow two hints. Practice attempts have unrestricted hints within the 16-turn attempt limit. Difficulty, incorrect answers and hints affect XP.
- Daily goals: two completed adventures and three correct vocabulary reviews. Streaks count consecutive UTC days with completed rooms. Five dashboard achievements reflect actual progress. Some achievement conditions (streak, word review level) can change as progress changes.
- Memory Gym quizzes use curated definitions from words encountered in completed rooms. Correct answers schedule review after 1, 3, 7, 14 or 30 days, depending on level; mistakes schedule another review after ten minutes. Review questions are single-use and graded by the server. Not all encountered words have curated definitions.
- Leaderboards still show class, school and national ranks, with weekly and lifetime views. The actual rank is calculated before the top-100 display limit. School membership remains self-reported, and demo users are labeled.

## AI setup

Existing Gemini, Ollama/Qwen, optional MiniLM, faster-whisper and Kokoro integrations are retained. `.env.example` uses `GEMINI_MODEL=auto` to discover a compatible stable Flash model from the account; a precise supported model can also be specified. The outdated placeholder `gemini-3.8-flash` is treated as auto. Live provider requests may incur costs. Set `AI_PROVIDER=demo` for immediate offline guided testing, or configure a new private Gemini key. Optional models require separate installations and downloads (see README and MODELS.md). No external AI is needed for the word-tile and review games. Specialized CoEdit, DeBERTa and pronunciation models are not added because they have not been validated for this product.

## Verification and known limits

Run `python -m unittest discover -s server/tests -v` from the project folder after installing backend requirements. The V4 tests exercise ranked replays, practice XP, hint limits, alternative word orders, review scheduling, voice receipt forgery and reuse, plus the V3 authentication and demo leaderboard tests. The frontend TypeScript syntax was checked; npm registry access was unavailable during development, so a complete Next.js build/browser test and live model inference were not performed. The Windows scripts were not executed on Windows here.

This is a local development prototype. Production still requires verified schools/classes, public account recovery, robust moderation, database scaling, privacy/retention controls, stronger anti-abuse, real pronunciation validation, and additional accessibility/browser tests. The full admin room editor, placement assessment, connected campaigns, tournaments and major-specific curricula are future work.
