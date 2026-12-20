STUD'N PLAY 5.1 — ADVANCED INTELLIGENCE EDITION
===============================================
This is the complete replacement SOURCE and browser-ready application, not a
copy of your private installation. All paths are relative to Stud_n_Play_project.

UPDATE IN PLACE (Windows)
1. Stop all running Stud'n Play server windows.
2. Back up your existing data/ folder and private .env file.
3. Open this ZIP, select all its contents, and extract/copy them directly into
   your existing Stud_n_Play_project directory. Merge server/, web/, and docs/
   directories; choose Replace files in destination. Do NOT delete your old folder.
4. Keep your existing .env, data/, .venv/, .venv-py314/ (if present), and certs/
   unchanged. Tip: set GEMINI_MODEL=auto in .env for the fastest verified model
   selection (gemini-3-flash-preview / gemini-flash-lite-latest / gemini-3.1-flash-lite).
5. Double-click START_WINDOWS.bat. Refresh the browser with Ctrl+F5.
   No new dependencies or pip installs are required.
6. Sign in as Hamza to view the expanded 5.1 Admin Center diagnostics (latency
   percentiles, token usage, fallback rates, worker queues, and local model status).

See CHANGELOG.md, BACKEND_AUDIT_REPORT.md, AI_BENCHMARK_REPORT.md,
CONVERSATION_QUALITY_REPORT.md, and TEST_REPORT.md for full details.
For remote voice rooms use trusted HTTPS as described in LAN_SETUP.txt.

SECURITY NOTICE
This sanitized archive excludes all real API keys, private .env files, databases,
generated password files, private certificates, virtual environments, and logs.
Rotate any previously exposed Gemini API key and demo/admin passwords before
using the application outside a private test network.
