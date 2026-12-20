# Stud’n Play changelog

## 5.1 — Advanced Intelligence Edition

### AI architecture & provider routing
- Replaced the 5.0 single-sentence acknowledgment wrapper with a **hybrid dual-layer conversational architecture** across all 12 Free Adventure and Voice Challenge rooms (including `doctor-visit`, clarifications, partial answers, corrections, and realistic room closings), while preserving strict server-side ownership of objective state and ranked XP.
- Upgraded `server/ai_provider.py` with structured JSON turn generation (`reply`, `student_intent`, `extracted_facts`, `objectives_addressed`, `english_tip`, `english_category`), expanded dynamic Gemini model discovery (surfacing fast Flash, Flash-Lite, and Gemma 4 models while excluding TTS/image/audio/retired variants), benchmark-ordered defaults (`gemini-3-flash-preview`, `gemini-flash-lite-latest`, `gemini-3.1-flash-lite`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite-preview`, `gemma-4-26b-a4b-it`), per-model cooldowns (including 1-hour cooldowns on HTTP 404 retired models and `Retry-After`-aware 429 handling), token usage tracking (`usageMetadata`), and latency percentiles (`average_ms`, `p50_ms`, `p95_ms`).
- Added an optional zero-dependency OpenAI-compatible provider fallback (`OPENAI_COMPAT_API_KEY`, `OPENAI_COMPAT_BASE_URL`, `OPENAI_COMPAT_MODEL` for services such as Groq or OpenRouter) and a 250 ms TCP reachability check + 180 s cooldown for local Ollama to eliminate 2-second Windows loopback connection-refused stalls.

### Conversational intelligence, memory & English coaching
- Overhauled `server/conversation.py` and `server/dialogue.py` with distinct character personas, ground-truth scenario knowledge, persistent provider-agnostic scenario memory (`facts`, `branch`, `early_objectives`, `clarifications_answered`, `recent_npc_questions`, `attempts`, `misunderstandings`), anaphora resolution (`the first one`, `the second option`), mid-conversation corrections across rooms (`actually`, `wait`, `make it... instead`), broader morphological matching, and exact + lexical + MiniLM semantic anti-repetition guards.
- Added dedicated `server/english_coach.py` separating English feedback from roleplay and scoring: fixes 4-letter domain typos (such as `gren` → `green`) safely while protecting valid English words, supports both British and American English with zero false corrections, checks high-precision agreement/tense/article/modal/preposition/uncountable-noun rules, skips spelling penalties in Voice mode, and strips LLM praise/meta-commentary.
- Upgraded `server/semantic.py` so `all-MiniLM-L6-v2` warms cleanly in the background without cold-start request timeouts, pre-caches normalized objective exemplars for all 12 open/voice rooms, and drives calibrated semantic paraphrase matching and semantic repetition detection (0.72 cosine threshold).

### Learning content, voice & backend reliability
- Fixed the duplicate `'is'` distractor bug in Word Quest `restaurant-reservation` Step 2 (replaced with `'are'`), populated all 28 missing `WORD_TIPS` entries across rooms and variants, expanded accepted natural tile orders, and added `learning.validate_all_puzzles()`. Expanded Memory Gym `REVIEW_WORDS` with 13 additional scenario terms.
- Optimized local speech in `server/main.py`: Faster Whisper `small.en` INT8 now uses `beam_size=1, best_of=1` (~35% faster on CPU with identical transcripts) plus a short-utterance `vad_filter=False` retry fallback; Kokoro-82M uses `torch.inference_mode()`, bounded thread count, and a 32-entry LRU WAV cache (cutting repeat synthesis from ~4,563 ms to ~20 ms).
- Improved backend concurrency and security: replaced the hash-bucketed 257-lock array with collision-free `SessionLockRegistry`, enabled `PRAGMA synchronous=NORMAL` and `PRAGMA temp_store=MEMORY`, reduced per-request SQLite opens in `/api/me` and `/api/sessions/{id}/message`, added malformed-cookie resilience and `HEAD` support in `server/portable.py`, added `Permissions-Policy: microphone=(self)`, and added the `STUD_PLAY_PUBLIC=1` safeguard blocking weak demo logins on exposed deployments.
- Enriched administrator-only diagnostics in `/api/admin/config` and the Admin Center UI (preserving the exact dark theme, layout, CSS, HTML, and logo) with p50/p95 latency, token counters, fallback rate, AI vs. offline turns, repetitions prevented, active worker pool queues, local model initialization states, voice latency/cache hits, process RAM, disk space, and DB size.

## 5.0 — Intelligence Edition

- Authored clarification paths, progressive recovery prompts and in-character replies for the spoken and open rooms.
- Added a pending airport report, a fictional reference step and a draft path. Earlier answers can satisfy the bag description or an out-of-order scenario question.
- Separated language coaching from room progress and replaced the percentage in learning reports with objective counts and coaching topics.
- Accepted more grammatical tile sequences and prioritized due Memory Gym words answered incorrectly on their last review.
- Added a filter for conflicting or overly long AI acknowledgments and diagnostics for stalled turns. The offline engine supplies all game progress.
- Warmed speech models in sequence and tuned speech detection for short conversational answers.

## 4.2 engineering update

- In Lost at the Airport, Alex explains the difference between opening and tracking a report. Direct requests such as “open a report please” complete the room.
- Fix the Wi-Fi recognizes “I turned it off and back on” as a restart, then advances to the resolution step.
- Replaced the minimum-word gate with scenario-specific rules for all 12 conversation and voice rooms.
- Added persistent partial details, kept character dialogue and educational feedback separate, and expanded accepted Word Quest sequences.
- Added Gemini provider management, bounded Ollama inference, explicit Hugging Face preparation, Kokoro prewarming, and administrator diagnostics.
- Added same-tab recovery after refresh, transactional XP/voice-proof updates, and exclusive Windows socket binding.
