# Stud'n Play — Windows start guide

This is the full Stud'n Play 5.1 app. The app and its new database run on this laptop. Internet is needed for the one-time downloads.

## 1. Download and prepare

**Download the app.** On GitHub, click **Code**, then **Download ZIP**. In Downloads, right-click the ZIP, choose **Extract All**, and open the extracted folder.

**Install Python.** Open https://www.python.org/downloads/release/python-3119/ and download the Windows installer (64-bit). Run it, tick **Add python.exe to PATH**, and click **Install Now**. Then reopen File Explorer.

## 2. Start the app

In the extracted folder, double-click `START_WINDOWS.bat`. Keep the black window open while the app runs. The first start installs dependencies and creates a fresh database and `.env` settings file. The browser opens automatically; if not, use the READY address in the black window.

Register a student account, or open `data/DEMO_LOGINS.txt` for the generated demo logins. To stop the app, click the black window and press Ctrl+C.

The normal launcher also allows access on a trusted private network. For this laptop only, open Command Prompt in the app folder and run `START_WINDOWS.bat --local`.

## 3. Install local AI (one time)

Stop the app first. These downloads need internet and free disk space. Whisper, MiniLM and Kokoro default weights need about 1 GB, plus space for their libraries and the Ollama model.

**Speech and semantic models.** Double-click `INSTALL_OPTIONAL_AI_WINDOWS.bat` in the app folder. Wait for "Installation finished". This installs the libraries and downloads Whisper, MiniLM and Kokoro.

### If the batch file does not work or is blocked

These steps install the same speech and semantic models without running the batch file. If Windows Security reports a threat, stop and ask your IT support to check the warning.

**1. Open Command Prompt.** Stop the app. Open the extracted app folder in File Explorer. Click its address bar, type `cmd`, and press Enter.

**2. Install and prepare the models.** In Command Prompt, paste each line below in order, pressing Enter and waiting for it to finish before the next one. If any command reports an error, stop and do not continue. The first line creates a Python 3.11 environment only if one is missing. The second checks that it uses Python 3.11 or 3.12; if it fails, stop and ask for help rather than changing the existing environment.

```cmd
if not exist ".venv\Scripts\python.exe" py -3.11 -m venv .venv
".venv\Scripts\python.exe" -c "import sys; assert (3,10) < sys.version_info[:2] < (3,13)"
".venv\Scripts\python.exe" -m pip install -r server\requirements-ai-optional.txt
".venv\Scripts\python.exe" server\prepare_models.py
```

### Finish AI setup (both methods)

"**Conversation model.** Install Ollama from https://ollama.com/download and keep it running. Open Command Prompt, paste the command below, and press Enter. Wait for the download to finish:

```cmd
ollama pull qwen3:1.7b
```

**Enable the models.** In the app folder, right-click `.env`, choose Open with, then Notepad. Find the three lines below and change each `0` to `1`; leave the other lines as they are:

```env
HF_WHISPER=1
HF_SEMANTIC=1
HF_KOKORO=1
```

Save and close Notepad. Keep `AI_PROVIDER=auto` and cloud API keys empty. Start the app again as in step 2. Models may take time to warm up; if Ollama is unavailable, the built-in offline conversation engine is used instead.

Back up the `data` folder to keep your work. Do not upload `data` or `.env` to GitHub. Further technical details: `docs/MODELS.md`.

---
# Stud’n Play 5.1 — Advanced Intelligence Edition

**Existing installation:** read `UPDATE_README.txt` first. This release preserves your local `.env`, `data/`, `.venv`, accounts, XP, leaderboards, Hamza administrator permissions, LAN/HTTPS access, and dark UI identity. See [CHANGELOG.md](CHANGELOG.md), [BACKEND_AUDIT_REPORT.md](BACKEND_AUDIT_REPORT.md), [AI_BENCHMARK_REPORT.md](AI_BENCHMARK_REPORT.md), [CONVERSATION_QUALITY_REPORT.md](CONVERSATION_QUALITY_REPORT.md), and [TEST_REPORT.md](TEST_REPORT.md).

## Quick start (Windows)

**Extract the ZIP and double-click `START_WINDOWS.bat`.** Keep the launcher window open. Your browser opens automatically at the `READY` address (default `http://127.0.0.1:3000`, automatically advancing to the next free port on conflict).

- Prefers the local Python 3.11 `.venv` (falls back cleanly to installed Python 3.11+).
- Performs **no** `npm` build or `pip install` on launch.
- Automatically backs up the SQLite database (with integrity verification) before serving.
- Detects private IPv4 LAN addresses for same-network access; run `START_HTTPS_WINDOWS.bat` with your trusted certificate in `certs/` (`lan.pem` + `lan-key.pem`) for remote microphone access (see [LAN_SETUP.txt](LAN_SETUP.txt)).
- Press `Ctrl+C` in the launcher window to stop safely.

## First launch & accounts

- On a clean install, `.env` and `data/fluentquest.sqlite` are created automatically.
- Register a student account (for class leaderboard testing, use `Morocco` / `ESTBM` / `IDIA` / `IDIA-2`).
- Five fictional `DEMO` student accounts are created with private random passwords in `data/DEMO_LOGINS.txt`.
- The dedicated administrator username is **Hamza**. On a clean install, the one-time password is written to `data/ADMIN_FIRST_LOGIN.txt` and automatically removed on first successful sign-in.
- The sanitized release ZIP contains **no** API keys, private `.env`, database files, passwords, certificates, or virtual environments.

## Configuring AI providers (private `.env` only)

Edit your local `.env` (never share or commit it) and restart the server:

- **Recommended live AI (automatic fastest model + failover):**
  ```env
  AI_PROVIDER=auto
  GEMINI_API_KEY=your_private_google_ai_studio_key
  GEMINI_MODEL=auto
  ```
  `GEMINI_MODEL=auto` automatically prioritizes the fastest verified models (`gemini-3-flash-preview` → `gemini-flash-lite-latest` → `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite` → `gemma-4-26b-a4b-it`) with per-model circuit breakers and failover. Note: Google AI Pro subscriptions do not automatically grant free Gemini API quota; API usage follows your Google AI Studio key limits.
- **100% offline mode (zero cloud calls):**
  ```env
  AI_PROVIDER=demo
  ```
  Runs the upgraded 5.1 stateful offline conversational engine with typo tolerance, scenario memory, English coaching (UK & US), and zero external requests.
- **Optional OpenAI-compatible backup (e.g., Groq or OpenRouter):**
  Set `OPENAI_COMPAT_API_KEY`, `OPENAI_COMPAT_BASE_URL`, and `OPENAI_COMPAT_MODEL` in `.env`.
- **Optional local Ollama LLM:**
  Install Ollama on a machine with sufficient disk/RAM, run `ollama pull qwen3:1.7b`, and set `OLLAMA_MODEL=qwen3:1.7b`.
- **Optional local speech & semantic models:**
  Run `INSTALL_OPTIONAL_AI_WINDOWS.bat` once, then set `HF_WHISPER=1`, `HF_KOKORO=1`, and/or `HF_SEMANTIC=1` in `.env`. Models warm sequentially in the background after startup so the server opens immediately.

## Security notes

- API keys never leave the backend (including for administrators).
- If you previously shared a Google AI Studio key or used simple local demonstration passwords, rotate them before any non-private use.
- Set `DEMO_USERS_ENABLED=0`, `DEMO_LEADERBOARD=0`, and `STUD_PLAY_PUBLIC=1` before any non-local deployment. Do not expose the portable development server directly to the public internet.

## Running automated tests

From the project folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s server\tests -v
.\.venv\Scripts\python.exe server\tests\portable_stability_check.py
```

See [docs/AI_ARCHITECTURE.md](docs/AI_ARCHITECTURE.md) for the complete technical architecture.
