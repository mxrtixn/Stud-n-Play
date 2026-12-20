"""Resilient multi-provider AI router for Stud'n Play 5.1.

Supports:
- Google Gemini API (structured JSON, dynamic model discovery, per-model cooldowns,
  adaptive timeouts, bounded retries, exponential backoff, token/latency telemetry).
- Optional local Ollama inference (bounded single worker, non-thinking mode).
- Optional OpenAI-compatible inference API (e.g. Groq / OpenRouter) when explicitly
  configured via OPENAI_COMPAT_API_KEY + OPENAI_COMPAT_BASE_URL + OPENAI_COMPAT_MODEL.
- Clean fallback to the offline learning engine within a single predictable turn budget.

Competitive XP and objective integrity remain owned by the trusted backend.
"""
from __future__ import annotations

import json
import os
import random
import re
import socket
import threading
import time
from collections import deque
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from resilience import Busy, CIRCUIT, NETWORK, WorkerPool

GEMINI = 'https://generativelanguage.googleapis.com/v1beta/models'

# Ordered by live benchmarked speed, structured-JSON quality, and availability.
PREFERRED = (
    'gemini-3-flash-preview',
    'gemini-flash-lite-latest',
    'gemini-3.1-flash-lite',
    'gemini-3.5-flash-lite',
    'gemini-3.1-flash-lite-preview',
    'gemma-4-26b-a4b-it',
)

MODEL_ID = re.compile(r'(?:gemini|gemma)-[a-z0-9][a-z0-9.-]{1,90}')
DISCOVERY_EXCLUDE = re.compile(
    r'(?:tts|image|audio|transcribe|robotics|computer-use|live|embedding|vision|nano-banana|pro-preview|2\.5|2\.0)',
    re.I,
)
LOCAL = WorkerPool('ollama', 1)

# Legacy acknowledgment schema (kept for backward compatibility)
SCHEMA = {
    'type': 'object',
    'properties': {'reply': {'type': 'string'}},
    'required': ['reply'],
}

# Rich conversational turn schema for 5.1 hybrid intelligence
VALID_INTENTS = (
    'answer', 'partial_answer', 'clarification_question', 'side_question',
    'correction', 'change_mind', 'rephrase_request', 'decline',
    'confirmation', 'off_topic',
)
VALID_COACHING_CATEGORIES = ('none', 'spelling', 'grammar', 'word_choice', 'clarity')

TURN_SCHEMA = {
    'type': 'object',
    'properties': {
        'reply': {'type': 'string'},
        'student_intent': {'type': 'string', 'enum': list(VALID_INTENTS)},
        'extracted_facts': {
            'type': 'array',
            'items': {
                'type': 'object',
                'properties': {
                    'key': {'type': 'string'},
                    'value': {'type': 'string'},
                },
                'required': ['key', 'value'],
            },
        },
        'objectives_addressed': {
            'type': 'array',
            'items': {'type': 'integer'},
        },
        'english_tip': {'type': 'string'},
        'english_category': {'type': 'string', 'enum': list(VALID_COACHING_CATEGORIES)},
    },
    'required': ['reply', 'student_intent', 'english_tip', 'english_category'],
}

# Lightweight Ollama schema (smaller models follow compact schemas much more reliably)
OLLAMA_TURN_SCHEMA = {
    'type': 'object',
    'properties': {
        'reply': {'type': 'string'},
        'student_intent': {'type': 'string'},
        'english_tip': {'type': 'string'},
    },
    'required': ['reply', 'student_intent', 'english_tip'],
}


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _scrub_secret(text: str) -> str:
    result = str(text or '')
    for env_name in ('GEMINI_API_KEY', 'OPENAI_COMPAT_API_KEY'):
        val = os.getenv(env_name, '').strip()
        if val and val in result:
            result = result.replace(val, '[REDACTED]')
    return result[:220]


def request_json(url: str, timeout: float, payload=None, headers=None):
    headers = dict(headers or {})
    body = None
    if payload is not None:
        headers['Content-Type'] = 'application/json'
        body = json.dumps(payload).encode('utf-8')
    request = Request(url, body, headers)
    with build_opener(RejectRedirects()).open(request, timeout=timeout) as response:
        return json.loads(response.read(1_000_000))


def validated_reply(answer: str) -> str:
    """Validate legacy single-statement acknowledgment JSON."""
    reply = json.loads(answer)['reply']
    if not isinstance(reply, str) or not 2 <= len(reply.strip()) <= 280 or '?' in reply:
        raise ValueError('Invalid roleplay response')
    return reply.strip()


def _extract_json_object(raw: str) -> dict:
    text = (raw or '').strip()
    if text.startswith('```'):
        text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.S).strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start = text.find('{')
        end = text.rfind('}')
        if start == -1 or end <= start:
            raise ValueError('No JSON object in model output')
        data = json.loads(text[start:end + 1])
    if not isinstance(data, dict):
        raise ValueError('Model JSON root must be an object')
    return data


def validated_turn(answer: str) -> dict:
    """Parse and strictly validate a structured conversational turn JSON response."""
    data = _extract_json_object(answer)
    reply = data.get('reply')
    if not isinstance(reply, str):
        raise ValueError('Missing reply string')
    reply = ' '.join(reply.split()).strip()
    if not 2 <= len(reply) <= 440:
        raise ValueError('Reply length out of bounds')
    intent = str(data.get('student_intent', 'answer')).strip().lower()
    if intent not in VALID_INTENTS:
        intent = 'answer'
    facts: dict[str, str] = {}
    raw_facts = data.get('extracted_facts')
    if isinstance(raw_facts, list):
        for item in raw_facts[:8]:
            if isinstance(item, dict):
                k = re.sub(r'[^a-z0-9_]', '', str(item.get('key', '')).lower())[:32]
                v = ' '.join(str(item.get('value', '')).split()).strip()[:100]
                if k and v:
                    facts[k] = v
    elif isinstance(raw_facts, dict):
        for k_raw, v_raw in list(raw_facts.items())[:8]:
            k = re.sub(r'[^a-z0-9_]', '', str(k_raw).lower())[:32]
            v = ' '.join(str(v_raw).split()).strip()[:100]
            if k and v:
                facts[k] = v
    addressed: list[int] = []
    raw_obj = data.get('objectives_addressed')
    if isinstance(raw_obj, list):
        for item in raw_obj[:5]:
            if isinstance(item, int) and not isinstance(item, bool) and 0 <= item <= 5:
                if item not in addressed:
                    addressed.append(item)
    tip = str(data.get('english_tip') or '').strip()
    tip = ' '.join(tip.split())[:220]
    category = str(data.get('english_category') or 'none').strip().lower()
    if category not in VALID_COACHING_CATEGORIES:
        category = 'none' if not tip else 'clarity'
    if not tip:
        category = 'none'
    return {
        'reply': reply,
        'student_intent': intent,
        'extracted_facts': facts,
        'objectives_addressed': addressed,
        'english_tip': tip,
        'english_category': category,
    }


def _percentile(values: list[float], pct: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(ordered[idx])


class ProviderManager:
    def __init__(self, circuit=CIRCUIT):
        self.circuit = circuit
        self.lock = threading.Lock()
        self.selected = ''
        self.catalog: tuple[str, ...] = ()
        self.discovered_until = 0.0
        self.discovering = False
        self.verified: set[str] = set()
        self.recent: deque[dict] = deque(maxlen=15)
        self.latencies: deque[float] = deque(maxlen=100)
        self.fallbacks = 0
        self.successes = 0
        self.requests_total = 0
        self.latency_sum = 0.0
        self.tokens_in = 0
        self.tokens_out = 0
        self.last_success: str | None = None
        self.last_provider = 'guided'
        self.last_model: str | None = None
        self.model_stats: dict[str, dict] = {}
        self.ollama_last_ok: str | None = None

    def snapshot(self) -> dict:
        with self.lock:
            lats = list(self.latencies)
            total = max(1, self.successes + self.fallbacks)
            model_health = {}
            for name, st in self.model_stats.items():
                key = ('ollama:' if st.get('provider') == 'Ollama' else
                       'openai_compat:' if st.get('provider') == 'OpenAI-Compatible' else 'gemini:') + name
                rem = self.circuit.cooldown_remaining(key)
                model_health[name] = {
                    'provider': st.get('provider', 'Gemini'),
                    'status': 'cooldown' if rem > 0 else ('verified' if name in self.verified else 'available'),
                    'cooldown_s': rem,
                    'successes': st['ok'],
                    'errors': st['err'],
                    'avg_ms': round(st['ms_sum'] / max(1, st['ok'])) if st['ok'] else 0,
                }
            return {
                'active_provider': self.last_provider,
                'active_model': self.last_model,
                'configured_model': os.getenv('GEMINI_MODEL', 'auto').strip(),
                'last_success': self.last_success,
                'average_ms': round(self.latency_sum / max(1, self.successes)) if self.successes else 0,
                'p50_ms': _percentile(lats, 50),
                'p95_ms': _percentile(lats, 95),
                'listed_models': list(self.catalog),
                'verified_models': sorted(self.verified),
                'model_health': model_health,
                'fallbacks': self.fallbacks,
                'successes': self.successes,
                'requests_total': self.requests_total,
                'fallback_rate_pct': round((self.fallbacks / total) * 100.0, 1) if (self.successes + self.fallbacks) else 0.0,
                'tokens_in': self.tokens_in,
                'tokens_out': self.tokens_out,
                'recent_errors': list(self.recent),
                'circuits': self.circuit.snapshot(),
                'openai_compat_configured': bool(
                    os.getenv('OPENAI_COMPAT_API_KEY', '').strip()
                    and os.getenv('OPENAI_COMPAT_BASE_URL', '').strip()
                    and os.getenv('OPENAI_COMPAT_MODEL', '').strip()
                ),
                'ollama_last_ok': self.ollama_last_ok,
            }

    def success(self, provider: str, model: str, started: float, usage: dict | None = None) -> None:
        elapsed_ms = (time.monotonic() - started) * 1000.0
        with self.lock:
            if provider == 'Gemini':
                self.selected = model
            elif provider == 'Ollama':
                self.ollama_last_ok = datetime.now(timezone.utc).isoformat(timespec='seconds')
            self.verified.add(model)
            self.last_provider, self.last_model = provider, model
            self.last_success = datetime.now(timezone.utc).isoformat(timespec='seconds')
            self.successes += 1
            self.latency_sum += elapsed_ms
            self.latencies.append(elapsed_ms)
            if usage:
                self.tokens_in += int(usage.get('in') or 0)
                self.tokens_out += int(usage.get('out') or 0)
            st = self.model_stats.setdefault(model, {'provider': provider, 'ok': 0, 'err': 0, 'ms_sum': 0.0})
            st['ok'] += 1
            st['ms_sum'] += elapsed_ms

    def error(self, model: str, exc: BaseException, network_key: str, provider: str = 'Gemini'):
        status = exc.code if isinstance(exc, HTTPError) else None
        label = f'HTTP {status}' if status else type(exc).__name__
        ts = datetime.now(timezone.utc).isoformat(timespec='seconds')
        with self.lock:
            self.recent.append({'model': model, 'error': label, 'at': ts})
            if model != 'model catalog':
                st = self.model_stats.setdefault(model, {'provider': provider, 'ok': 0, 'err': 0, 'ms_sum': 0.0})
                st['err'] += 1
        # Retired/missing models (404) get a long cooldown so we stop probing dead models.
        # Unreachable local Ollama gets a 180s cooldown so Windows loopback doesn't stall every turn.
        if isinstance(exc, ConnectionRefusedError) and provider == 'Ollama':
            seconds = 180
        else:
            seconds = {400: 90, 401: 180, 403: 180, 404: 3600, 429: 75, 500: 20, 503: 25}.get(status, 18)
        if status == 429 and isinstance(exc, HTTPError) and exc.headers:
            retry_after = exc.headers.get('Retry-After', '')
            if retry_after.isascii() and retry_after.isdecimal() and len(retry_after) <= 6:
                seconds = min(3600, max(seconds, int(retry_after)))
        self.circuit.fail(network_key, seconds + random.uniform(0, 2), cap=3600)
        return status

    async def discover(self, key: str, deadline: float):
        with self.lock:
            if self.discovering or time.monotonic() < self.discovered_until:
                return self.catalog
            self.discovering = True
            self.discovered_until = time.monotonic() + 60
        models = []
        try:
            page = ''
            for _ in range(3):
                remaining = deadline - time.monotonic()
                if remaining < 0.35:
                    break
                params = {'pageSize': 100}
                if page:
                    params['pageToken'] = page
                url = GEMINI + '?' + urlencode(params)
                result = await NETWORK.run(
                    lambda: request_json(url, min(1.5, remaining), headers={'x-goog-api-key': key}),
                    min(1.6, remaining),
                )
                for item in result.get('models', []):
                    name = item.get('name', '').removeprefix('models/')
                    methods = item.get('supportedGenerationMethods', [])
                    if 'generateContent' not in methods:
                        continue
                    if not MODEL_ID.fullmatch(name) or DISCOVERY_EXCLUDE.search(name):
                        continue
                    if 'flash' in name or name.startswith('gemma-4-'):
                        models.append(name)
                page = result.get('nextPageToken')
                if not page:
                    break
            if models:
                # Prioritize flash-preview and flash-lite variants before heavier/older ones
                def rank(m: str):
                    if m in PREFERRED:
                        return (0, PREFERRED.index(m))
                    if 'flash-lite' in m:
                        return (1, m)
                    if 'flash' in m:
                        return (2, m)
                    return (3, m)
                ordered = tuple(sorted(dict.fromkeys(models), key=rank))
                with self.lock:
                    self.catalog = ordered
                    self.discovered_until = time.monotonic() + 3600
        except Busy:
            pass
        except Exception as exc:
            self.error('model catalog', exc, 'gemini:catalog')
        finally:
            with self.lock:
                self.discovering = False
        return self.catalog

    @staticmethod
    def _gemini_request(key: str, model: str, system: str, messages: list[dict],
                        timeout: float, schema: dict, max_tokens: int = 240, temperature: float = 0.45):
        config = {
            'maxOutputTokens': max_tokens,
            'temperature': temperature,
            'responseMimeType': 'application/json',
            'responseJsonSchema': schema,
        }
        if model.startswith('gemini-3'):
            config['thinkingConfig'] = {'thinkingLevel': 'MINIMAL'}
        payload = {
            'systemInstruction': {'parts': [{'text': system}]},
            'contents': [
                {'role': 'model' if m['role'] == 'assistant' else 'user', 'parts': [{'text': m['text']}]}
                for m in messages
            ],
            'generationConfig': config,
        }
        data = request_json(f'{GEMINI}/{model}:generateContent', timeout, payload, {'x-goog-api-key': key})
        candidates = data.get('candidates') or []
        if not candidates:
            raise ValueError('No candidate returned')
        candidate = candidates[0]
        if candidate.get('finishReason') not in ('STOP', None):
            raise ValueError(f"Incomplete model response ({candidate.get('finishReason')})")
        parts = candidate.get('content', {}).get('parts', [])
        answer = ''.join(p.get('text', '') for p in parts if not p.get('thought'))
        usage_raw = data.get('usageMetadata') or {}
        usage = {
            'in': usage_raw.get('promptTokenCount', 0),
            'out': usage_raw.get('candidatesTokenCount', 0),
        }
        return answer, usage

    @staticmethod
    def gemini(key: str, model: str, system: str, messages: list[dict], timeout: float) -> str:
        """Legacy single-statement Gemini generation (kept for backward compatibility)."""
        answer, _ = ProviderManager._gemini_request(key, model, system, messages, timeout, SCHEMA, max_tokens=180, temperature=0.4)
        return validated_reply(answer)

    @staticmethod
    def gemini_turn(key: str, model: str, system: str, messages: list[dict], timeout: float) -> tuple[dict, dict]:
        """Structured conversational turn generation with token telemetry."""
        answer, usage = ProviderManager._gemini_request(
            key, model, system, messages, timeout, TURN_SCHEMA, max_tokens=280, temperature=0.45
        )
        return validated_turn(answer), usage

    @staticmethod
    def _ollama_reachable(base_url: str, timeout: float = 0.25) -> bool:
        try:
            parsed = urlsplit(base_url)
            host = parsed.hostname or '127.0.0.1'
            port = parsed.port or (443 if parsed.scheme == 'https' else 80)
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except OSError:
            return False

    @staticmethod
    def ollama(model: str, system: str, messages: list[dict], timeout: float) -> str:
        """Legacy single-statement Ollama generation."""
        base = os.getenv('OLLAMA_URL', 'http://127.0.0.1:11434').rstrip('/')
        if not ProviderManager._ollama_reachable(base):
            raise ConnectionRefusedError('Ollama local server is not listening')
        payload = {
            'model': model, 'stream': False, 'format': SCHEMA, 'think': False,
            'keep_alive': '3m', 'options': {'num_ctx': 1024, 'num_predict': 65, 'temperature': 0.4},
            'messages': [{'role': 'system', 'content': system}] +
                        [{'role': m['role'], 'content': m['text']} for m in messages],
        }
        data = request_json(base + '/api/chat', timeout, payload)
        if not data.get('done') or data.get('done_reason') == 'length':
            raise ValueError('Incomplete model response')
        return validated_reply(data['message']['content'])

    @staticmethod
    def ollama_turn(model: str, system: str, messages: list[dict], timeout: float) -> tuple[dict, dict]:
        """Structured conversational turn generation via local Ollama."""
        base = os.getenv('OLLAMA_URL', 'http://127.0.0.1:11434').rstrip('/')
        if not ProviderManager._ollama_reachable(base):
            raise ConnectionRefusedError('Ollama local server is not listening')
        payload = {
            'model': model, 'stream': False, 'format': OLLAMA_TURN_SCHEMA, 'think': False,
            'keep_alive': '3m', 'options': {'num_ctx': 1536, 'num_predict': 140, 'temperature': 0.4},
            'messages': [{'role': 'system', 'content': system}] +
                        [{'role': m['role'], 'content': m['text']} for m in messages],
        }
        data = request_json(base + '/api/chat', timeout, payload)
        if not data.get('done') or data.get('done_reason') == 'length':
            raise ValueError('Incomplete model response')
        usage = {
            'in': data.get('prompt_eval_count', 0),
            'out': data.get('eval_count', 0),
        }
        return validated_turn(data['message']['content']), usage

    @staticmethod
    def openai_compat_turn(base_url: str, key: str, model: str, system: str,
                           messages: list[dict], timeout: float) -> tuple[dict, dict]:
        """Optional OpenAI-compatible JSON chat endpoint (e.g. Groq / OpenRouter)."""
        url = base_url.rstrip('/') + '/chat/completions'
        payload = {
            'model': model,
            'temperature': 0.45,
            'max_tokens': 260,
            'response_format': {'type': 'json_object'},
            'messages': [{'role': 'system', 'content': system}] +
                        [{'role': m['role'], 'content': m['text']} for m in messages],
        }
        headers = {'Authorization': f'Bearer {key}'}
        data = request_json(url, timeout, payload, headers)
        choice = (data.get('choices') or [{}])[0]
        content = choice.get('message', {}).get('content', '')
        usage_raw = data.get('usage') or {}
        usage = {
            'in': usage_raw.get('prompt_tokens', 0),
            'out': usage_raw.get('completion_tokens', 0),
        }
        return validated_turn(content), usage

    def _gemini_candidates(self) -> tuple[str, ...]:
        configured = os.getenv('GEMINI_MODEL', 'auto').strip().removeprefix('models/')
        with self.lock:
            selected, catalog = self.selected, self.catalog
        if configured in ('', 'auto'):
            raw = (selected, *PREFERRED, *catalog)
        else:
            # Prefer an already-verified working model if configured previously failed;
            # otherwise try configured first and immediately fail over to fast verified models.
            raw = (selected, configured, *PREFERRED, *catalog)
        return tuple(dict.fromkeys(m for m in raw if m and MODEL_ID.fullmatch(m)))

    async def generate_turn(self, provider: str, system: str, history: list[dict], budget: float = 8.5):
        """Generate a full structured conversational turn with automatic failover.

        Returns: (parsed_turn_dict | None, provider_name, model_name | None)
        """
        with self.lock:
            self.requests_total += 1
        if provider == 'demo':
            with self.lock:
                self.last_provider, self.last_model = 'guided', None
            return None, 'guided', None

        deadline = time.monotonic() + budget
        messages = [{'role': m['role'], 'text': m['text'][:360]} for m in history[-6:]]

        # 1. Google Gemini
        key = os.getenv('GEMINI_API_KEY', '').strip()
        if provider in ('auto', 'gemini') and key and self.circuit.ready('gemini:account'):
            candidates = self._gemini_candidates()
            attempted: set[str] = set()
            rate_limits = 0
            for pass_index in range(2):
                if pass_index:
                    if self.circuit.ready('gemini:catalog') and (deadline - time.monotonic()) > 1.8:
                        catalog = await self.discover(key, min(deadline, time.monotonic() + 1.5))
                        candidates = catalog
                    else:
                        break
                for idx, model in enumerate(candidates):
                    remaining = deadline - time.monotonic()
                    model_key = 'gemini:' + model
                    if remaining < 0.7 or len(attempted) >= 3:
                        break
                    if model in attempted or not MODEL_ID.fullmatch(model) or not self.circuit.ready(model_key):
                        continue
                    attempted.add(model)
                    started = time.monotonic()
                    # Leave enough budget for at least one fast fallback (~1.5-2s) if the first model stalls.
                    has_more = any(
                        m not in attempted and self.circuit.ready('gemini:' + m)
                        for m in candidates[idx + 1:]
                    )
                    per_try_cap = 5.4 if (len(attempted) == 1 and has_more) else 6.8
                    timeout = max(0.8, min(per_try_cap, remaining - 0.25))
                    try:
                        parsed, usage = await NETWORK.run(
                            lambda m=model, t=timeout: self.gemini_turn(key, m, system, messages, t),
                            timeout,
                        )
                    except Busy:
                        break
                    except Exception as exc:
                        status = self.error(model, exc, model_key, provider='Gemini')
                        rate_limits += int(status == 429)
                        if status in (401, 403) or rate_limits >= 2:
                            self.circuit.fail('gemini:account', 120, cap=3600)
                            break
                    else:
                        self.circuit.success(model_key)
                        self.success('Gemini', model, started, usage)
                        return parsed, 'Gemini', model
                if not self.circuit.ready('gemini:account'):
                    break

        # 2. Optional OpenAI-compatible provider (Groq / OpenRouter / etc.) if configured
        oa_key = os.getenv('OPENAI_COMPAT_API_KEY', '').strip()
        oa_url = os.getenv('OPENAI_COMPAT_BASE_URL', '').strip()
        oa_model = os.getenv('OPENAI_COMPAT_MODEL', '').strip()
        remaining = deadline - time.monotonic()
        if (provider in ('auto', 'openai_compat') and oa_key and oa_url and oa_model
                and remaining >= 0.8 and self.circuit.ready('openai_compat:' + oa_model)):
            started = time.monotonic()
            timeout = min(4.5, remaining - 0.2)
            try:
                parsed, usage = await NETWORK.run(
                    lambda: self.openai_compat_turn(oa_url, oa_key, oa_model, system, messages, timeout),
                    timeout,
                )
            except Busy:
                pass
            except Exception as exc:
                self.error(oa_model, exc, 'openai_compat:' + oa_model, provider='OpenAI-Compatible')
            else:
                self.circuit.success('openai_compat:' + oa_model)
                self.success('OpenAI-Compatible', oa_model, started, usage)
                return parsed, 'OpenAI-Compatible', oa_model

        # 3. Local Ollama (when reachable and enabled)
        remaining = deadline - time.monotonic()
        ollama_model = os.getenv('OLLAMA_MODEL', 'qwen3:4b').strip()
        ollama_key = 'ollama:' + ollama_model
        if provider in ('auto', 'gemini', 'ollama') and remaining >= 0.6 and self.circuit.ready(ollama_key):
            started = time.monotonic()
            try:
                parsed, usage = await LOCAL.run(
                    lambda: self.ollama_turn(ollama_model, system, messages, remaining),
                    remaining,
                )
            except Busy:
                pass
            except Exception as exc:
                self.error('Ollama', exc, ollama_key, provider='Ollama')
            else:
                self.circuit.success(ollama_key)
                self.success('Ollama', ollama_model, started, usage)
                return parsed, 'Ollama', ollama_model

        with self.lock:
            self.fallbacks += 1
            self.last_provider, self.last_model = 'guided', None
        return None, 'guided', None

    async def reply(self, provider: str, system: str, history: list[dict], budget: float = 6.5):
        """Legacy single-statement acknowledgment interface (preserved for compatibility)."""
        deadline = time.monotonic() + budget
        messages = [{'role': m['role'], 'text': m['text'][:320]} for m in history[-4:]]
        key = os.getenv('GEMINI_API_KEY', '').strip()
        if provider in ('auto', 'gemini') and key and self.circuit.ready('gemini:account'):
            candidates = self._gemini_candidates()
            attempted: set[str] = set()
            rate_limits = 0
            for pass_index in range(2):
                if pass_index:
                    if self.circuit.ready('gemini:catalog'):
                        catalog = await self.discover(key, min(deadline, time.monotonic() + 1.3))
                    candidates = catalog
                for model in candidates:
                    remaining = deadline - time.monotonic()
                    model_key = 'gemini:' + model
                    if remaining < 0.6 or len(attempted) >= 3:
                        break
                    if model in attempted or not MODEL_ID.fullmatch(model) or not self.circuit.ready(model_key):
                        continue
                    attempted.add(model)
                    started = time.monotonic()
                    try:
                        timeout = min(4.2, remaining - 0.3)
                        reply = await NETWORK.run(
                            lambda m=model, t=timeout: self.gemini(key, m, system, messages, t),
                            timeout,
                        )
                    except Busy:
                        break
                    except Exception as exc:
                        status = self.error(model, exc, model_key)
                        rate_limits += int(status == 429)
                        if status == 401 or rate_limits >= 2:
                            self.circuit.fail('gemini:account', 90, cap=3600)
                            break
                    else:
                        self.circuit.success(model_key)
                        self.success('Gemini', model, started)
                        return reply, 'Gemini'
                if not self.circuit.ready('gemini:account'):
                    break
        remaining = deadline - time.monotonic()
        model = os.getenv('OLLAMA_MODEL', 'qwen3:4b').strip()
        model_key = 'ollama:' + model
        if provider in ('auto', 'gemini', 'ollama') and remaining >= 0.5 and self.circuit.ready(model_key):
            started = time.monotonic()
            try:
                reply = await LOCAL.run(lambda: self.ollama(model, system, messages, remaining), remaining)
            except Busy:
                pass
            except Exception as exc:
                self.error('Ollama', exc, model_key, provider='Ollama')
            else:
                self.circuit.success(model_key)
                self.success('Ollama', model, started)
                return reply, 'Ollama'
        with self.lock:
            self.fallbacks += 1
            self.last_provider, self.last_model = 'guided', None
        return None, 'guided'


PROVIDERS = ProviderManager()
