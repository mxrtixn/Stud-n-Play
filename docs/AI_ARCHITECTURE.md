# Stud’n Play 5.1 — AI Architecture

## 1. Hybrid Dual-Layer Conversational Architecture

Stud’n Play 5.1 separates **conversational intelligence**, **scenario state & scoring authority**, **English assessment**, and **local speech processing** into independent, testable layers:

```
Student Input (Text / Whisper-Verified Speech)
   │
   ├─► 1. Security & Sanity Gate (dialogue.py)
   │      Blocks empty input, prompt injection, keyword-dump spam, gibberish
   │
   ├─► 2. Independent English Coach (english_coach.py)
   │      UK/US-safe spelling repair (incl. 4-letter domain typos), grammar & usage analysis
   │
   ├─► 3. Optional Local Semantic Encoder (semantic.py — all-MiniLM-L6-v2)
   │      Non-blocking (~27–35 ms when warmed): paraphrase scoring & repetition check
   │
   ├─► 4. Trusted Backend Evaluator & Scenario Memory (dialogue.py)
   │      Extracts facts, resolves anaphora/corrections, tracks branch & partial goals,
   │      computes trusted objective transitions & deterministic offline reply
   │
   ├─► 5. Multi-Provider Structured JSON LLM (ai_provider.py)
   │      Gemini → Optional OpenAI-Compatible → Optional Ollama → Offline Fallback
   │      Returns {reply, student_intent, extracted_facts, objectives_addressed, english_tip}
   │
   └─► 6. Zero-Trust Fusion & Guardrails (conversation.py + dialogue.py)
          Cross-verifies creative paraphrases, strips meta-leaks & teacher mode,
          blocks re-asked known facts & exact/lexical/semantic (0.72) repetitions,
          merges sanitized English coaching separately from character dialogue.
          Server SQLite transaction alone awards ranked XP.
```

---

## 2. Persistent Structured Scenario Memory (`sessions.dialogue_state`)

Each active session persists compact provider-agnostic JSON state in SQLite alongside `history`:
- `facts`: structured student-supplied facts (`color`, `shape`, `contents`, `reference`, `report_status`, `missing_tag`, `guest_name`, `appointment`, `symptoms`, `duration`, `tried_restart`, `compromise`, etc.).
- `branch`: active conversation path (`main`, `file_report`, `track_bag`, `draft_report`, etc.).
- `early_objectives`: objectives already satisfied out-of-order.
- `clarifications_answered`: side-question topics already explained.
- `recent_npc_questions`: normalized keys of recent character questions (anti-repetition memory).
- `attempts` and `misunderstandings`: drive progressive recovery assistance.

Because this memory lives in SQLite in a provider-neutral format, browser refreshes, network interruptions, and mid-conversation provider switches (e.g., Gemini → Offline → Gemini) never lose context. Each session is strictly isolated by `owned_session(session_id, user_id)` and locked via collision-free `SessionLockRegistry`.

---

## 3. Cloud & Local Provider Failover Hierarchy

Configured in private `.env` (never exposed to browsers or Admin Center responses):

1. **Google Gemini API (`AI_PROVIDER=auto` or `gemini`)**:
   - Uses `x-goog-api-key` header, strict JSON schema (`responseMimeType: application/json`, `responseJsonSchema`), `thinkingConfig: {thinkingLevel: 'MINIMAL'}` on Gemini 3 models, and PII-redacted 6-turn history.
   - `GEMINI_MODEL=auto` prefers the live-benchmarked roster:
     `gemini-3-flash-preview` → `gemini-flash-lite-latest` → `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite-preview` → `gemma-4-26b-a4b-it`, plus dynamic model discovery (`GET /v1beta/models`) filtering out TTS/image/audio/transcribe/retired models.
   - Adaptive per-attempt timeouts inside an 8.5 s turn budget (well inside the browser's 13 s fetch timeout).
   - Model-specific exponential circuit breakers: 3,600 s cooldown on HTTP 404 (retired), `Retry-After`-aware cooldown on HTTP 429 (per-model; trips account circuit only after 2+ distinct models rate-limit or on 401/403), 20–25 s on HTTP 500/503.
   - Tracks `usageMetadata` tokens (`tokens_in`, `tokens_out`) and latency percentiles (`average_ms`, `p50_ms`, `p95_ms`).
2. **Optional OpenAI-Compatible Provider (`OPENAI_COMPAT_*`)**:
   - Zero-dependency stdlib client supporting free/low-cost providers such as Groq or OpenRouter when explicitly configured (`OPENAI_COMPAT_API_KEY`, `OPENAI_COMPAT_BASE_URL`, `OPENAI_COMPAT_MODEL`).
3. **Optional Local Ollama (`OLLAMA_URL`, `OLLAMA_MODEL`)**:
   - Bounded single worker (`LOCAL`), 250 ms TCP reachability probe before HTTP request, 180 s cooldown when unreachable (eliminating 2 s Windows loopback stall), `think: False`, compact JSON schema (`num_ctx: 1536`, `num_predict: 140`). Recommended laptop model: `qwen3:1.7b`.
4. **Offline Stateful Learning Engine (`AI_PROVIDER=demo` or automatic fallback)**:
   - Full scenario memory, typo tolerance, morphological matching, anaphora & correction handling, side-question knowledge across all 12 rooms, English coaching, and optional warmed MiniLM semantic scoring (~62 ms loopback HTTP turnaround).

---

## 4. Local Speech & Semantic Models

Sequential background prewarming in `launch.py` warms enabled local models after the socket binds without slowing server startup: **Faster Whisper → Kokoro-82M → all-MiniLM-L6-v2**.

| Model | Role & 5.1 Optimizations |
| --- | --- |
| **Faster Whisper `small.en`** | CPU INT8 (`cpu_threads=min(4, cores)`), `beam_size=1, best_of=1` (~35% faster with identical transcripts), Silero VAD + short-utterance `vad_filter=False` safety retry for brief non-silent replies, RMS silence gate (`< 0.001` → HTTP 422), 45 s decode cap, single-use server-bound ranked voice receipts. Transcription only — does not score pronunciation. |
| **Kokoro-82M** | CPU PyTorch with `torch.inference_mode()`, bounded thread count, 24 kHz PCM WAV, and a thread-safe **32-entry LRU WAV cache** (~4,563 ms uncached → ~20 ms cached). Browser `speechSynthesis` acts as immediate fallback if still warming. |
| **all-MiniLM-L6-v2** | Pre-encodes all 12 rooms' objective exemplars on background warmup (`SEMANTIC_ENGINE.warm()`), never blocks requests while cold (`is_ready()` check), provides ~27–35 ms paraphrase scoring and calibrated semantic repetition detection (0.72 cosine threshold). |
