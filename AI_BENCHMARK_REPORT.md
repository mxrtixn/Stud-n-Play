# Stud’n Play 5.1 — AI Benchmark & Model Selection Report

Measured on **10 December 2026** on the local host:
- **CPU**: Intel Core i5-10310U @ 1.70 GHz (4 physical cores / 8 logical threads)
- **RAM**: 15.61 GiB total (~3.96 GiB available during testing)
- **GPU**: Intel UHD Graphics (CPU-only `torch 2.15.0+cpu`, CUDA unavailable)
- **Storage**: 255 GB drive with ~2.16 GB free at inspection

---

## 1. Live Google Gemini Account Discovery (42 Models Found)

Querying `GET https://generativelanguage.googleapis.com/v1beta/models` (HTTP 200 in 797 ms) returned **42 `generateContent`-capable models**. Direct structured-JSON generation probes separated actually usable models from unavailable/quota-limited ones:

| Model | Live Probe Status | Observed Latency | Structured JSON | Decision for 5.1 |
| --- | --- | ---: | --- | --- |
| `gemini-3-flash-preview` | **OK (3/3)** | **1,424 – 2,018 ms** | Strict JSON OK | **Primary (`auto` #1)** — fastest & highest persona fidelity |
| `gemini-flash-lite-latest` | **OK** | **1,484 ms** | Strict JSON OK | **Fallback #1 (`auto` #2)** — fast & concise |
| `gemini-3.1-flash-lite` | **OK (3/3)** | **3,622 – 4,552 ms** | Strict JSON OK | **Fallback #2 (`auto` #3)** — rock-solid reliability |
| `gemini-3.5-flash-lite` | **OK (3/3)** | **6,806 – 9,872 ms** | Strict JSON OK | **Fallback #3 (`auto` #4)** — slower currently; supported within 8.5 s budget |
| `gemini-3.1-flash-lite-preview` | **OK** | **4,315 ms** | Strict JSON OK | **Fallback #4 (`auto` #5)** |
| `gemma-4-26b-a4b-it` | **OK** | **2,488 ms** | Strict JSON OK | **Fallback #5 (`auto` #6)** — open-weight MoE fallback on same API key |
| `gemini-3.8-flash` | HTTP 429 | 791 ms | Quota 0 / exceeded | Excluded from default roster (cooldown on 429) |
| `gemini-flash-latest` | HTTP 429 | 536 ms | Quota exceeded | Excluded from default roster |
| `gemini-3.5-flash`, `3.6-flash`, `3.7-flash` | Timeout (>12 s) | >12,250 ms | Timed out | Too slow for interactive turn budget |
| `gemma-4-31b-it` | Timeout (>12 s) | >12,400 ms | Timed out | Too slow for interactive turn budget |
| `gemini-2.5-flash`, `2.5-flash-lite`, `gemini-4-argon` | HTTP 404 | 462 – 749 ms | Retired for account | Excluded (3,600 s cooldown if ever requested) |

---

## 2. Head-to-Head Multi-Turn Conversational Benchmark

All candidate configurations ran the **exact same 12-turn, 3-scenario test suite** through the full Stud’n Play 5.1 HTTP + SQLite pipeline on isolated temp databases:
1. **Lost at the Airport (6 turns)**: `"hey, i would love to comply about a missing suitecase"` → `"it was gren"` → `"it's a small one containing some important reports"` → `"what's the difference?"` → `"open a report please"` → `"AT204"`
2. **Fix the Wi-Fi (3 turns)**: `"My laptop Wi-Fi keeps disconnecting every few minutes."` → `"I turned it off and back on, still nothing."` → `"Could you check my network settings or open a ticket?"`
3. **Check In at a Hotel (3 turns)**: `"When is breakfast?"` → `"Yes, I'm Sarah Martin."` → `"What time do I have to check out tomorrow?"`

| Configuration | Median (p50) | p95 Latency | Rooms Completed | Exact Repeats | Airport Clarification | AI Turns / Fallbacks | Fallback Rate | Input / Output Tokens | Qualitative Assessment |
| --- | ---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | --- |
| **`gemini-3-flash-preview`** | **1,839.8 ms** | **2,868.0 ms** | **3 / 3** | **0** | **Pass** | **12 / 0** | **0.0%** | **6,099 / 993** (~508 / 83 per turn) | Most natural, empathetic, context-aware human roleplay across all 3 scenes. |
| **`gemini-flash-lite-latest`** | **2,764.6 ms** | **5,193.6 ms** | **3 / 3** | **0** | **Pass** | **11 / 1** | **8.3%** | **5,384 / 1,107** | Crisp and natural; live automatic failover to `gemini-3.5-flash-lite` verified during transient timeout/429 burst. |
| **`gemini-3.1-flash-lite`** | **2,993.8 ms** | **4,338.7 ms** | **3 / 3** | **0** | **Pass** | **12 / 0** | **0.0%** | **6,087 / 1,382** | Highly reliable, polite, consistent; also proved itself as live failover in browser QA (2.29 s avg, 0% fallback). |
| **`gemma-4-26b-a4b-it`** | **2,122.3 ms** | **7,310.7 ms** | **3 / 3** | **0** | **Pass** | **11 / 1** | **8.3%** | **5,584 / 1,038** | Strong open-weight fallback; slightly weaker adherence to private scene briefing (addressed via prompt update). |
| **`offline-5.1` (No Cloud)** | **61.7 ms** | **84.1 ms** | **3 / 3** | **0** | **Pass** | **0 / 0** | **0.0%** | **0 / 0** | Instant, deterministic, typo-tolerant, answers clarifications cleanly, zero API dependency. |

### Why 5.1 Selection Beats 5.0
- In 5.0, `GEMINI_MODEL=gemini-3.5-flash-lite` timed out against the 4.2 s per-model deadline (observed 6.8–9.9 s live), and even when Gemini responded, 5.0 discarded most replies or only used them as 1-sentence tack-ons on 40% of turns.
- In 5.1, `GEMINI_MODEL=auto` prioritizes `gemini-3-flash-preview` (1.84 s median), fails over automatically to `gemini-flash-lite-latest` and `gemini-3.1-flash-lite` (as verified live during browser QA when 429/503 hit!), and drives genuinely human multi-turn dialogue with zero-trust backend guardrails.

---

## 3. Local AI Models Benchmarked on This Hardware

| Model / Engine | Cold Load | Warm Latency | RAM Working Set | Verification & Optimization |
| --- | ---: | ---: | ---: | --- |
| **Faster Whisper `small.en` (CTranslate2 INT8, 4 threads)** | 9,844 ms | **5,208 ms** (`beam_size=1`) vs 7,997 ms (`beam_size=2`) | +366 MB (1,729 MB combined) | **34.9% faster** with identical transcription accuracy (`"I study software engineering, and I built a dashboard for a class project."`). Verified 1-word clip `"Green"`, silence HTTP 422, corrupt HTTP 422, and full 3-turn ranked voice completion (+178 XP). |
| **Kokoro-82M (CPU PyTorch)** | 18,875 ms | **4,563 ms** uncached / **19.7 ms** LRU cached | +772 MB (1,363 MB w/ MiniLM) | Added `torch.inference_mode()` + 32-entry LRU WAV cache (**231× faster** on repeated prompts/intros). 24 kHz PCM WAV verified. |
| **all-MiniLM-L6-v2 (Sentence Transformers)** | 49,404 ms | **27.3 – 35.6 ms** per encode | 591 MB | Fixed 5.0's broken 0.9 s cold-load timeout by warming sequentially after Whisper & Kokoro. Calibrated cosine similarity: on-topic paraphrases **0.501–0.762** vs off-topic **0.015**; duplicate questions **0.722–0.777** vs distinct **0.277** → calibrated semantic repetition threshold to **0.72**. |
| **spaCy `en_core_web_sm`** (evaluated & rejected for request path) | 101,262 ms | 79.1 ms/sentence | 312 MB | **Deliberately NOT used in request path**: pulls heavy `torch`/`spacy-curated-transformers` overhead. Pure-Python `english_coach.py` achieves **< 0.5 ms** latency and **0 MB** extra RAM. |
| **Offline Evaluator (5.1)** | < 1 ms | **1.54 ms** median / **2.87 ms** p95 (6-turn airport sequence) | Negligible | In-process across 200 runs; full loopback HTTP concurrent batch (4 students): **50.0 ms median / 89.7 ms max** (vs 91 / 204 ms in 5.0). |

---

## 4. Alternative Cloud & Local AI Services Evaluation

| Service / Option | Free Tier / Cost | Suitability for Stud'n Play | Integration Status in 5.1 |
| --- | --- | --- | --- |
| **Google Gemini API** (Flash / Flash-Lite / Gemma 4) | Existing user key; generous per-model free-tier RPM/RPD (not tied to Google AI Pro) | **Best primary**: native JSON schema, fast ~1.5–3.0 s latency, 6 verified working fallback models on one key. | **Primary integrated** (`AI_PROVIDER=auto` / `gemini`). |
| **Groq** (OpenAI-compatible) | Free tier (no credit card, ~30 RPM / 1,000 RPD, tight TPM) | Very fast LPU inference for open-weight models (`llama-3.3-70b`, `qwen`); strong optional backup. | **Optional zero-dependency support** via `OPENAI_COMPAT_*` env vars. |
| **OpenRouter** (OpenAI-compatible) | Free `:free` pool (20 RPM, 50 RPD without credit); occasional upstream congestion | Useful optional fallback router when user supplies a key. | **Optional zero-dependency support** via `OPENAI_COMPAT_*` env vars. |
| **Ollama (Local LLM: `qwen3:1.7b` / `qwen3:4b` / `gemma3:1b`)** | Free, local, offline | **Not installed on this host**: only **2.16 GB free disk** on C: and CPU-only Intel UHD Graphics (~4 GB free RAM), making a 2–3 GB download unsafe and slow. | **Hardened optional support** (250 ms TCP probe, 180 s cooldown, compact schema, default `qwen3:1.7b` in `.env.example`). |
| **Local Pronunciation Assessment (Wav2Vec2 GOP)** | Open weights (~360 MB+ plus forced aligner) | Requires dedicated L2-calibrated acoustic model + torchaudio forced alignment; unsafe given 2.16 GB free disk and ~1.73 GB existing speech RAM footprint. | **Honestly omitted**: Whisper remains transcription-only; no fabricated pronunciation percentages. |
