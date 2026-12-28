from __future__ import annotations

from types import SimpleNamespace

import app.safety as safety
from app.safety import RateLimiter

NOW = 10_000.0  # fake monotonic clock: far past 0 so first-call behaviour is deterministic


def _freeze_clock(monkeypatch):
    monkeypatch.setattr(safety, "time", SimpleNamespace(monotonic=lambda: NOW))


def test_rate_limiter_prunes_stale_entries(monkeypatch):
    _freeze_clock(monkeypatch)
    limiter = RateLimiter(min_interval_sec=2.5)
    limiter.last["stale-viewer"] = NOW - 3600  # long past the rate window
    limiter.last["active-viewer"] = NOW - 1  # inside the rate window

    assert limiter.allow("new-viewer")

    assert "stale-viewer" not in limiter.last
    assert "active-viewer" in limiter.last
    assert "new-viewer" in limiter.last


def test_rate_limiter_still_enforces_interval(monkeypatch):
    _freeze_clock(monkeypatch)
    limiter = RateLimiter(min_interval_sec=60)
    assert limiter.allow("viewer")
    assert not limiter.allow("viewer")  # second call inside the window
    assert limiter.allow("other-viewer")
