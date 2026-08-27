"""Runtime tests: fake clock, stampede, breaker."""

from __future__ import annotations

import threading

import pytest

from liftline.clock import FakeClock
from liftline.runtime.circuit import CircuitBreaker, CircuitOpenError, CircuitState
from liftline.runtime.locks import InflightDedupe, LedgerAppendLock
from liftline.runtime.pool import WorkerPool
from liftline.runtime.ratelimit import RateLimitExceeded, SlidingWindowLimiter
from liftline.runtime.retry import RetryableError, RetryPolicy, TerminalError, run_with_retry


def test_retry_policy_delay_grows_and_caps():
    policy = RetryPolicy(base_delay=0.1, max_delay=1.0, jitter_ratio=0.0, multiplier=2.0)
    rng = __import__("random").Random(0)
    d0 = policy.delay_for(0, rng=rng)
    d3 = policy.delay_for(3, rng=rng)
    assert d0 == pytest.approx(0.1)
    assert d3 == pytest.approx(0.8)
    assert policy.delay_for(10, rng=rng) == pytest.approx(1.0)


def test_retry_skips_terminal_and_retries_retryable():
    clock = FakeClock()
    policy = RetryPolicy(max_attempts=4, base_delay=1.0, jitter_ratio=0.0)
    hits = {"n": 0}

    def boom():
        hits["n"] += 1
        raise TerminalError("no")

    with pytest.raises(TerminalError):
        run_with_retry(boom, policy=policy, clock=clock)
    assert hits["n"] == 1

    hits["n"] = 0

    def flaky():
        hits["n"] += 1
        if hits["n"] < 3:
            raise RetryableError("wait")
        return "ok"

    assert run_with_retry(flaky, policy=policy, clock=clock) == "ok"
    assert hits["n"] == 3
    assert clock.now() > 1_000_000.0


def test_sliding_window_blocks_then_releases():
    clock = FakeClock()
    limiter = SlidingWindowLimiter(max_calls=2, window_seconds=10.0, clock=clock)
    assert limiter.try_acquire()
    assert limiter.try_acquire()
    assert not limiter.try_acquire()
    with pytest.raises(RateLimitExceeded):
        limiter.acquire()
    clock.advance(10.1)
    assert limiter.try_acquire()


def test_circuit_opens_after_n_failures_and_half_opens():
    clock = FakeClock()
    br = CircuitBreaker(failure_threshold=3, recovery_timeout=5.0, clock=clock)

    def fail():
        raise RuntimeError("down")

    for _ in range(3):
        with pytest.raises(RuntimeError):
            br.call(fail)
    assert br.state is CircuitState.OPEN
    with pytest.raises(CircuitOpenError):
        br.call(lambda: 1)
    clock.advance(5.0)
    assert br.state is CircuitState.HALF_OPEN
    assert br.call(lambda: 42) == 42
    assert br.state is CircuitState.CLOSED


def test_stampede_does_not_double_append():
    lock = LedgerAppendLock()
    chain: list[int] = []
    errors: list[BaseException] = []

    def append_once(n: int) -> None:
        try:
            with lock.hold():
                if chain:
                    # second writer would fork if the lock were missing
                    chain.append(chain[-1] + 1)
                else:
                    chain.append(n)
        except BaseException as exc:
            errors.append(exc)

    threads = [threading.Thread(target=append_once, args=(1,)) for _ in range(40)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not errors
    assert chain[0] == 1
    assert chain[-1] == 40
    assert len(chain) == 40


def test_inflight_dedupe_rejects_second_begin():
    d = InflightDedupe()
    assert d.begin("order:1")
    assert not d.begin("order:1")
    d.complete("order:1")
    assert not d.begin("order:1")
    d.fail("order:2")
    assert d.begin("order:2")


def test_worker_pool_maps_and_captures_errors():
    pool = WorkerPool(max_workers=3)
    assert pool.map(lambda x: x * 2, [1, 2, 3]) == [2, 4, 6]
    gathered = pool.gather(lambda x: 1 / x, [1, 0, 2])
    assert len(gathered.ok) == 2
    assert len(gathered.errors) == 1
    assert not gathered.all_ok
