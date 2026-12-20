> Historical V2 release notes. **V3 supersedes the display-only demo profiles** described here. Read `DEMO_TEST_USERS.md` for current login-enabled demo accounts and ranking logic.

# FluentQuest V2 — Three learning paths

## The new behavior

- The **Rooms** screen now has 3 big, separate categories, **Word Quest**, **Free Adventure**, and **Voice Challenge**. Rooms are categorized by what is most useful for their real-life scenario. There is **no mode chooser inside a room**.
- Word Quest creates shuffled word banks with 3 distractors per sentence. Assemble a clear sentence by tapping tiles in sequence. A wrong selection is rejected and costs some XP; correct choices unlock the next step with a short grammar explanation. The expandable word-help list explains each word's meaning or role.
- Free Adventure keeps generative AI and roleplay if Gemini or Ollama is configured. Short, irrelevant, repetitive, obviously incorrect answers do not advance objectives. AI (when available) also judges relevant paraphrases. Without AI the game uses an offline rules-based fallback.
- Voice Challenge uses the microphone and speech-to-text; typed answers cannot complete a speaking room. This prototype cannot authenticate whether the audio actually came from a microphone when only a browser-reported transcript is used, and it does **not** grade pronunciation.
- Server XP now uses a base of **70 / 110 / 155** points respectively, with difficulty scaling and penalties for hints and mistakes. Correct answers pay XP once per completed session.
- Six user-requested names populate the three rankings as **DEMO**-labeled virtual profiles. They have no login or private personal data, and cannot interfere with the real database scores. Set `DEMO_LEADERBOARD=0` in `.env` to disable the placeholders.
- The restricted **Hamza** Admin center and server-only `.env` protections remain intact.

## Update an older installation

1. Back up `FluentQuest_project/data/fluentquest.sqlite` and your `.env` locally.
2. Replace source folders `web`, `server` and `docs` and startup scripts with V2 equivalents.
3. Preserve your existing `data` folder and `.env`, then start normally with `START_WINDOWS.bat`.
4. The API performs a non-destructive migration of existing databases (new `mistakes` and `speech_turns` session columns). Already completed rooms and students remain stored.
5. Very old in-progress attempts may no longer match the new assigned category; start a new attempt if one behaves unexpectedly.

## Tests

From the project root run `python -m unittest discover -s server/tests -v` (in the Python environment with server requirements installed). This covers sentence ordering, XP deductions, fixed room categories, natural conversation guards, speaking-source restrictions and existing admin permissions.

Frontend source has been parsed with TypeScript. A complete Next.js browser build was **not** run during ZIP creation because npm dependencies were not available in the packaging environment. The first launch on your Windows machine will install them.
