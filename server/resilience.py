"""Bounded worker isolation, collision-free session locking, and circuit breakers.

No unbounded task queues and no asyncio default-executor shutdown waits.
Timed-out native calls cannot be killed safely; their slot stays occupied until exit.
"""
from __future__ import annotations

import asyncio
import concurrent.futures
import threading
import time


class Busy(RuntimeError):
    """Raised when a bounded worker pool has no available slot."""


class WorkerPool:
    def __init__(self, name: str, capacity: int):
        self.name = name
        self.capacity = capacity
        self.slots = threading.BoundedSemaphore(capacity)
        self._lock = threading.Lock()
        self._active = 0
        self._total = 0
        self._busy = 0
        self._timeouts = 0
        self._latency_ms_sum = 0.0

    def stats(self) -> dict:
        with self._lock:
            return {
                'name': self.name,
                'active': self._active,
                'capacity': self.capacity,
                'total': self._total,
                'busy_rejections': self._busy,
                'timeouts': self._timeouts,
                'avg_ms': round(self._latency_ms_sum / max(1, self._total), 1),
            }

    async def run(self, fn, timeout: float):
        if not self.slots.acquire(blocking=False):
            with self._lock:
                self._busy += 1
            raise Busy(self.name + ' is busy')
        with self._lock:
            self._active += 1
            self._total += 1
        future = concurrent.futures.Future()
        started = time.monotonic()

        def work():
            try:
                result = fn()
                if not future.done():
                    future.set_result(result)
            except BaseException as exc:
                if not future.done():
                    future.set_exception(exc)
            finally:
                elapsed_ms = (time.monotonic() - started) * 1000.0
                with self._lock:
                    self._active = max(0, self._active - 1)
                    self._latency_ms_sum += elapsed_ms
                self.slots.release()

        try:
            threading.Thread(target=work, name=self.name, daemon=True).start()
        except BaseException:
            with self._lock:
                self._active = max(0, self._active - 1)
            self.slots.release()
            raise

        # Shield the worker future; cancelling the HTTP awaiter must not free its slot.
        wrapped = asyncio.wrap_future(future)

        def observe(done_future):
            if not done_future.cancelled():
                try:
                    done_future.exception()
                except Exception:
                    pass

        wrapped.add_done_callback(observe)
        try:
            return await asyncio.wait_for(asyncio.shield(wrapped), timeout)
        except TimeoutError:
            with self._lock:
                self._timeouts += 1
            raise


class SessionLockRegistry:
    """Collision-free, non-blocking per-session locks with automatic cleanup."""

    def __init__(self):
        self._guard = threading.Lock()
        self._held: set[str] = set()

    def try_acquire(self, key: str) -> bool:
        with self._guard:
            if key in self._held:
                return False
            self._held.add(key)
            return True

    def release(self, key: str) -> None:
        with self._guard:
            self._held.discard(key)

    def active_count(self) -> int:
        with self._guard:
            return len(self._held)


NETWORK = WorkerPool('ai-network', 4)
SEMANTIC = WorkerPool('semantic', 1)
SPEECH = WorkerPool('whisper', 1)
TTS = WorkerPool('kokoro', 1)
SESSION_LOCKS = SessionLockRegistry()


class Circuit:
    def __init__(self):
        self.lock = threading.Lock()
        self.until: dict[str, float] = {}
        self.failures: dict[str, int] = {}

    def ready(self, key: str) -> bool:
        with self.lock:
            return time.monotonic() >= self.until.get(key, 0.0)

    def cooldown_remaining(self, key: str) -> float:
        with self.lock:
            return max(0.0, round(self.until.get(key, 0.0) - time.monotonic(), 1))

    def fail(self, key: str, seconds: float = 12, cap: float = 180) -> None:
        with self.lock:
            n = min(5, self.failures.get(key, 0) + 1)
            self.failures[key] = n
            self.until[key] = time.monotonic() + min(cap, seconds * (2 ** (n - 1)))

    def success(self, key: str) -> None:
        with self.lock:
            self.until.pop(key, None)
            self.failures.pop(key, None)

    def snapshot(self) -> dict[str, dict]:
        now = time.monotonic()
        with self.lock:
            result = {}
            for key, until in self.until.items():
                rem = round(until - now, 1)
                if rem > 0:
                    result[key] = {
                        'cooldown_s': rem,
                        'failures': self.failures.get(key, 0),
                    }
            return result


CIRCUIT = Circuit()


def pool_snapshots() -> dict[str, dict]:
    return {
        pool.name: pool.stats()
        for pool in (NETWORK, SEMANTIC, SPEECH, TTS)
    }
