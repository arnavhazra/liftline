# Spec 01 — Runtime

Files: [src/liftline/runtime/retry.py](../../src/liftline/runtime/retry.py), [ratelimit.py](../../src/liftline/runtime/ratelimit.py), [circuit.py](../../src/liftline/runtime/circuit.py), [locks.py](../../src/liftline/runtime/locks.py), [pool.py](../../src/liftline/runtime/pool.py). Clock: [src/liftline/clock.py](../../src/liftline/clock.py).

## Retry

[RetryPolicy](../../src/liftline/runtime/retry.py) uses jittered exponential backoff. `RetryableError` and `TimeoutError` retry up to `max_attempts`. `TerminalError` stops immediately. Tests inject [FakeClock](../../src/liftline/clock.py) so CI does not sleep.

## Rate limit

[SlidingWindowLimiter](../../src/liftline/runtime/ratelimit.py) keeps a deque of timestamps behind a `threading.Lock`. `wait` advances the injected clock until a slot frees.

## Circuit breaker

[CircuitBreaker](../../src/liftline/runtime/circuit.py) states: `closed` → `open` after N failures → `half_open` after `recovery_timeout` → `closed` on a successful probe. Open rejects with `CircuitOpenError`.

## Locks

[LedgerAppendLock](../../src/liftline/runtime/locks.py) serializes hash-chain appends. [InflightDedupe](../../src/liftline/runtime/locks.py) refuses a second `begin(key)` until `complete` or `fail`.

## Pool

[WorkerPool](../../src/liftline/runtime/pool.py) fans out ingest. `gather` captures per-item errors instead of dropping them.

Tests: [tests/runtime/test_runtime.py](../../tests/runtime/test_runtime.py) — fake clock, concurrent stampede does not double-append, breaker opens after N failures.
