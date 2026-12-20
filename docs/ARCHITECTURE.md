# FluentQuest system architecture

## Requests

Browser → Next.js frontend (`http://127.0.0.1:3000`) → same-origin `/api/*` rewrite → FastAPI (`http://127.0.0.1:8000`) → SQLite and/or Gemini/Ollama/Hugging Face.

A user's session token is generated using secure random bytes and stored only as a SHA-256 hash in SQLite. Cookies are HTTP-only, `SameSite=Lax`, and can be configured `Secure`. Passwords use `hashlib.scrypt` with a per-password salt. API routes requiring an account validate the session cookie.

## Room lifecycle

1. Frontend loads `server/scenarios.py`'s catalog via `GET /api/rooms` (no hidden scoring keywords are sent).
2. Student selects scenario and play mode. `POST /api/sessions/start` creates a server-owned session.
3. Each message is sent to `POST /api/sessions/{id}/message`. The server first checks that the session is owned and active.
4. It compares the message with the **next** unfinished objective's relevant signals. Optional Hugging Face MiniLM can also compare the sentence against the hint semantically.
5. Server constructs a role-specific prompt and sends conversation history to the configured Gemini or Ollama API, or provides guided demo replies.
6. Rooms have a fixed category assigned on the server. In Word Quest, the student assembles reviewed sentences from shuffled word tiles; other modes are natural dialogue or microphone transcripts. The room finishes after its three objectives, and the server inserts a unique `xp_events.session_id` to prevent double payout.
7. Leaderboards group `xp_events` by a player's class, school or country, depending on the requested scope. Weekly calculations use UTC Monday through the current time.

## Known caveats and production improvements

- Ordered keyword checks are an **MVP shortcut**: they do not verify intent or grammar, and can be fooled by keyword dumping. Use a second independent scoring model, rubric-based assessment and human-reviewed calibration data before competitive launch.
- Class and university affiliation is unverified. Add a real ROR/institution registry, campus email verification, program IDs, admin tools and class invitation policies.
- Voice mode can be completed with typed answers; therefore voice XP is **not speech-verified**.
- The local SQLite file is a convenient single-instance database. For multi-instance deployment migrate to Postgres, add Redis caching and dedicated AI workers.
- Add per-IP/signup throttling, CSRF defenses, abuse prevention, privacy controls, content moderation, model output filtering and tests.
- Secure privacy: do not indefinitely store raw transcripts by default in production. Introduce deletion/export controls and minimization policies.
- AI keys remain on the backend; never expose Gemini keys in browser JavaScript or commit `.env`.

## Extending rooms

Each room in `server/scenarios.py` has `id,title,category,difficulty,minutes,icon,color,npc,setting,description,intro,vocabulary,objectives`. Each objective has a `label`, `hint`, and `signals` list used for heuristic completion. Add an entry and restart the backend to publish a new room. The frontend renders rooms dynamically.


## Admin access and sensitive configuration

The `users` table has a server-owned `role` column (migrated on startup for older databases).
Public registration always creates `role=student`; the only supported method for provisioning the
`Hamza` admin is the local `server/admin_bootstrap.py` CLI. It creates a cryptographically random
36-character password and stores only an `scrypt` salted hash in SQLite. The initial credential
file is generated on the owner's computer inside the ignored `data/` folder, and removed on login.

Admin-only routes (`/api/admin/config`, `/api/admin/overview`, `/api/admin/password`) use
`Depends(require_admin)` and reject unauthenticated users (401) and signed-in students (403).
Students receive only the minimal non-sensitive speech-capability flags used for operating
voice rooms (`/api/features`). The previous `/api/ai/status` endpoint has been removed.
AI keys and `.env` values are never serialized to the browser, even for administrators.
Admin password updates revoke all active sessions for that account, and the CLI reset also
revokes sessions. Failed sign-in attempts are limited per username/email hash.

This does not constitute a full production security audit; production requires HTTPS, abuse
controls, CSRF protection, robust administrative provisioning, and secure infrastructure.


## Fixed learning categories, Word Quest and demo profiles (V2)

See `server/learning.py`: `ROOM_MODES` fixes the mode of each of 12 rooms (cannot be overridden by the client). `WORD_PUZZLES` provides 12 carefully reviewed sentences (three per Word Quest room). `puzzle_for()` shuffles tile IDs using the session ID, so reloads retain word order but separate attempts are different. The backend never exposes the canonical correct order. Incorrect tile order does not advance goals; hints and mistakes reduce XP.

Free Conversation and Voice use the `language_quality()` offline gate, scenario objectives, and optional Gemini/Ollama structured evaluation. Voice requires a speech transcript flag in the API, but browser-provided flags are forgeable; do not treat this as verified audio evidence for public rankings.

`server/demo_bootstrap.py` seeds five login-enabled development-only accounts with mock XP transactions, matching real-school abbreviations. The SQL leaderboard scoping applies equally to them, and `users.is_demo` marks them visibly. Set `DEMO_USERS_ENABLED=0` and `DEMO_LEADERBOARD=0` before public launch. Admin endpoints still use `require_admin` and never return secret key material. Generated demo passwords are stored only in the local `data/DEMO_LOGINS.txt` file.
