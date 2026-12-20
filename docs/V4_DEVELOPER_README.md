# FluentQuest V4 — Real life. Real English.

**Start with [V4 release notes](docs/V4_RELEASE.md)** for new features, scoring rules and upgrade instructions. Older version sections below describe the base architecture and may not reflect every V4 feature.

**A runnable full-stack English-learning prototype for university students.** Students select one of three learning categories in the room library; each of the 18 situations has one preselected game type. Includes server-checked sentence-building Word Quests, natural-conversation adventures, spoken challenges, hints, penalty-adjusted XP, three leaderboards, and the Hamza-only administration area.

> **Security:** No Gemini API key is included in this archive. If you shared a key in a conversation, rotate it and use the *new* key only in your local `.env` file. Do not commit `.env` to GitHub.

## Private administrator — Hamza

This version keeps **all infrastructure settings in the private Admin center**. Student accounts see only their own profile and learning features. The server enforces a `role=admin` check on every `/api/admin/*` endpoint; hiding the navigation item alone is not used as security. `GET /api/ai/status` from earlier versions no longer exists. Non-admin accounts receive **HTTP 403** from administrator endpoints, including direct requests.

**First-time setup (Windows):** Run `START_WINDOWS.bat`. A separate admin account named **Hamza** is created automatically with a random **36-character password**. Your password is generated locally (never embedded in the ZIP) and saved temporarily to `data/ADMIN_FIRST_LOGIN.txt`. The launcher pauses so you can open this file and save the password in a password manager. Sign in by selecting **Sign in** and using username `Hamza` plus that password. The credentials file is removed upon successful Hamza login. Do not share or back up the temporary credentials file.

**Already installed?** Replace the program source files with this update while keeping your existing `data/` and `.env` directory, then run the launcher again. The automatic database migration preserves existing student accounts and adds mistake/speech counters to sessions. **Do not overwrite `data/fluentquest.sqlite` with an empty file.**

**Lost admin password?** Close your server and run `RESET_ADMIN_WINDOWS.bat` (macOS/Linux: `RESET_ADMIN_LINUX_MAC.sh`). This invalidates existing Hamza sessions and writes a newly generated local temporary password. You can also change your admin password from the Admin center (minimum 20 characters with uppercase, lowercase, digits, and symbols); this signs out admin sessions.

**Secret handling:** API keys, password hashes, full `.env` values and session tokens are NEVER returned to any browser, **including Hamza**. The Admin center shows only masked provider status and aggregate platform statistics. Config changes still require local access to the server `.env` file. The first-login file is on the local filesystem and should not be shared. Windows users should ensure the computer account and project folder are private. This local MVP is **not a substitute for a production security audit**, TLS, CSRF mitigations, device/session management or deployment hardening.

## Windows: easiest start

1. Install **Python 3.11+** from https://python.org (select **Add Python to PATH** during setup).
2. Install **Node.js 22+** from https://nodejs.org.
3. Extract the ZIP completely, preferably somewhere like `Documents\FluentQuest_project` (not inside the ZIP).
4. Double-click **`START_WINDOWS.bat`**. It creates the Python environment, installs backend/frontend packages on the first launch, opens two server windows and opens the browser.
5. Visit **http://127.0.0.1:3000** if the browser does not open automatically. Sign up using a *new* test account and start a room.

**Important:** Leave the API and web terminal windows open. The first launch needs internet to install packages. Later launches reuse installed packages. No SQLite application is required: the database is created automatically in `data/fluentquest.sqlite`.

**If the launcher closes early:** open PowerShell in the extracted folder and run `cmd /c .\START_WINDOWS.bat`, then inspect the error. You can also launch the two scripts `run_backend.bat` and `run_web.bat` after dependencies are installed.

## macOS / Linux

Install Python 3.11+ and Node.js 22+, then run `bash START_LINUX_MAC.sh`. Open http://127.0.0.1:3000. A Linux setup using Python 3.13 may also work, but 3.11/3.12 are better-supported for optional speech packages.

## Enable Gemini (optional)

1. The launcher copies `.env.example` to `.env` the first time.
2. Open `.env` in VS Code or Notepad.
3. Set `AI_PROVIDER=gemini`, enter your **newly generated** key in `GEMINI_API_KEY=`, and use a model available on your account (default `auto`, which discovers a stable available Flash model).
4. Restart the API window (close it and launch again).

The API key is passed **server-side** as the `x-goog-api-key` header. It never appears in the frontend. If your key or model is unavailable, the room visibly switches to guided demo dialogue instead of crashing. **API usage may have charges and quotas.** Check https://ai.google.dev/gemini-api/docs/models and https://ai.google.dev/gemini-api/docs/pricing.

## Use local Qwen without Gemini fees (optional)

1. Install [Ollama](https://ollama.com/download).
2. In a terminal, run `ollama pull qwen3:4b`.
3. In `.env`, set `AI_PROVIDER=ollama` and `OLLAMA_MODEL=qwen3:4b`.
4. Restart the backend. Ollama must be running locally on `http://127.0.0.1:11434`.

This model requires several gigabytes of RAM and may be slow without a GPU. No model weights are bundled in the ZIP; Ollama downloads them separately. The AI can give natural scenario-specific responses, but *game completion remains governed by backend rules*, not the model's self-reported grade.

With `AI_PROVIDER=auto`, the server attempts Gemini if a key exists; otherwise it attempts Ollama. If neither works, a clearly labeled **guided demo** runs without any AI service. The guided demo is not generative AI; it follows built-in scenario goals and prompts.

## Optional Hugging Face models

These are **optional** to avoid forcing multi-gigabyte installs on every user.

```powershell
# From the extracted project root; run after initial setup:
.\.venv\Scripts\python.exe -m pip install -r server\requirements-ai-optional.txt
```

Then edit `.env` and restart the API:

- `HF_WHISPER=1`: `faster-whisper` with `small.en` (automatically downloads a Hugging Face model on first use), used to transcribe recorded voice answers. The browser records audio, uploads it to the local backend, and displays a read-only transcript. The first call can take time on a CPU.
- `HF_SEMANTIC=1`: `sentence-transformers/all-MiniLM-L6-v2` (downloaded on first use) supplements the deterministic objective keyword matcher with semantic similarity. Its threshold is a heuristic, **not a validated English proficiency score**.
- `HF_KOKORO=1`: Kokoro-82M text-to-speech generates a natural voice for NPC replies. This may require extra system audio dependencies (e.g. `espeak-ng`) and may not work on every Windows environment. If it fails, browser text-to-speech is the fallback.

On Chromium-based browsers, voice rooms can use built-in speech recognition and speech synthesis without installing Hugging Face dependencies. **Browser speech recognition may rely on the browser vendor's online service**; it is not guaranteed fully offline. Voice rooms accept microphone-derived transcripts, not typed replies. For students unable to use a microphone, the separate Free Adventure category is available.

**Not a pronunciation assessment:** Whisper transcribes speech but does not measure accent or phoneme accuracy. Browser recognition is practice-only. Ranked voice requires a one-use, session-bound server transcription receipt. This does not prove that a recording came from a live human; it is still unsuitable for prize-bearing competitions without further anti-abuse measures. Add dedicated pronunciation assessment if required.

## How to play — three fixed categories (V2)

Choose a category **before** choosing a room. You will **not** be asked to choose a mode inside any room.

| Category | Included scenarios | Learning rule | Base XP (before difficulty and penalties) |
|---|---|---|---|
| **Word Quest** | Coffee Shop, First Day on Campus, Dinner Reservation, Return a Purchase | The server generates a shuffled **word bank** from three reviewed sentences with distractor tiles. Tap words in correct order. Wrong or incomplete sentences never advance the mission. | 70 |
| **Free Adventure** | Lost Luggage, Roommate Problem, Apartment Viewing, Team Meeting, Networking | Write anything relevant to the character and situation. Short replies, keyword repetition, obvious grammar problems, or irrelevant answers are rejected. An available AI model helps assess natural paraphrases. | 110 |
| **Voice Challenge** | Job Interview, Doctor Visit, Missed Train Connection | Record a spoken response; recognized text must be a complete relevant sentence. Typed answers are disallowed in speaking rooms. | 155 |

All rooms still require **three objectives**. Correct Word Quest sentences provide an explanation of word order and grammar, while the expandable **Understand these words** section explains the role or meaning of each word in the bank (including distractors). You can remove/reorder words, reset, or request a hint. Incorrect attempts and hints reduce the XP reward; easier tasks have lower difficulty multipliers. Completed rooms pay XP **only once per session**.

**Validation limits:** Word Quest accepts one carefully authored correct tile order per step, not every possible English paraphrase. Dialogue rooms use basic offline language-quality checks plus goal signals and optional Gemini/Ollama evaluation; these checks are useful prototypes, not perfect automated grammar examinations. AI fallback becomes guided non-generative practice without a working provider.

## Real demo accounts for leaderboard testing (V3)

The app now uses five local login-enabled test students (not six global, display-only rows).

Use `START_WINDOWS.bat` to generate the accounts and their random passwords in
`data/DEMO_LOGINS.txt`. Each demo student has a real school, major, class, simulated XP
and can enter rooms. Leaderboards filter them using the same SQL as other students.

The old `Hamza EL MANOUZI` placeholder is removed so you can create your own account.

See `docs/DEMO_TEST_USERS.md` for the exact test groups and security instructions.

## Project structure

```text
FluentQuest_project/
├── START_WINDOWS.bat, run_backend.bat, run_web.bat
├── START_LINUX_MAC.sh
├── .env.example                # local server AI configuration
├── server/
│   ├── main.py                 # FastAPI: auth, DB, rooms, scoring, AI, speech
│   ├── scenarios.py            # 12 editable scenario definitions
│   ├── learning.py             # fixed categories, word banks and learning checks
│   ├── requirements.txt
│   └── requirements-ai-optional.txt
├── web/
│   ├── app/page.tsx             # complete interactive React application
│   ├── app/globals.css          # full responsive dark interface
│   ├── lib/api.ts               # API types and fetch helper
│   ├── package.json
│   └── next.config.mjs          # same-origin proxy to Python API
├── docs/
│   ├── ARCHITECTURE.md
│   └── NEXT_STEPS.md
└── data/                        # auto-created and ignored by Git
    └── fluentquest.sqlite
```

## Important limitations

This is a **working local MVP, not a production-grade public platform**. School and class affiliation is self-reported. No password-reset email, email verification, public domain deployment, parental controls, legal privacy text, fraud detection, accessibility audit, AI safety review, nor live worldwide institution catalog is included. There are **12 authored scenarios**, not limitless scenario generation. The built-in guided fallback produces goal-based responses, while Gemini/Ollama enables generative conversations.

The cookie is HTTP-only with `SameSite=Lax`. For production, serve over HTTPS and set `COOKIE_SECURE=1`, add CSRF protection for all state-changing endpoints, rate-limit authentication and AI endpoints, enforce fair-use limits, protect API keys and database backups, and move to hosted Postgres for multi-instance scale.

All names of schools, majors and classes are user-entered; there is no claim of officially verified student membership. The school leaderboard groups exact school names case-insensitively within a country; typo variations create separate entries. Set up a canonical university directory for public launch.

## API documentation

The backend health endpoint is **http://127.0.0.1:8000/api/health**. Public API documentation is disabled. Useful endpoints include `/api/health`, `/api/auth/signup`, `/api/rooms`, `/api/sessions/start`, `/api/sessions/{id}/message`, `/api/leaderboards`, `/api/voice/transcribe`.

## Troubleshooting

- **Website shows an API error:** Is the `FluentQuest API` terminal running on port 8000?
- **Frontend port already used:** Close another app using port 3000, or modify the frontend and server CORS settings together.
- **`npm` not found:** Install Node.js, close PowerShell, reopen it.
- **Python `py` not found:** Install Python and enable the PATH option.
- **Gemini returns HTTP 401/404/429:** Check your replacement key, your account's available models, billing eligibility and rate limits. The fallback remains playable. Try changing `GEMINI_MODEL` in `.env`.
- **Ollama returns HTTP 404:** Run `ollama pull qwen3:4b` and confirm Ollama is running.
- **Voice doesn't work:** Allow microphone access, test Chrome, or install/enable optional Whisper.
- **Web install fails:** Ensure internet access; run `cd web` then `npm install` to see detailed errors.

See `docs/ARCHITECTURE.md` for data flow and security notes.


## V3 — Real login-enabled test students and accurate leaderboards

The original six display-only leaderboard names have been replaced with **five actual local demo accounts**.
The previously included display-only `Hamza EL MANOUZI` has been removed; register your own account under that name.
Only the administrator is named `Hamza` and is managed separately.

Run `START_WINDOWS.bat` (or `START_LINUX_MAC.sh`). During first launch,
`server/demo_bootstrap.py` creates the five accounts and **unique random passwords**.
The private file `data/DEMO_LOGINS.txt` contains the complete login details, **not the frontend or the ZIP**.
If you lose the passwords, run `RESET_DEMO_WINDOWS.bat` (or the shell equivalent).
See `docs/DEMO_TEST_USERS.md` for the groups and testing steps.

**Before production:** set `DEMO_USERS_ENABLED=0` and `DEMO_LEADERBOARD=0` in `.env`.
Passwords in the demo file are local development credentials only; do not share it or deploy it.
Existing user accounts and the `Hamza` admin are preserved on upgrade.
