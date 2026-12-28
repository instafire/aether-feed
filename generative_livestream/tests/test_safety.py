from __future__ import annotations

import time

from app.safety import RateLimiter


def test_rate_limiter_prunes_stale_entries():
    limiter = RateLimiter(min_interval_sec=2.5)
    now = time.monotonic()
    limiter.last["stale-viewer"] = now - 3600  # long past the rate window
    limiter.last["active-viewer"] = now  # inside the rate window

    assert limiter.allow("new-viewer")

    assert "stale-viewer" not in limiter.last
    assert "active-viewer" in limiter.last
    assert "new-viewer" in limiter.last


def test_rate_limiter_still_enforces_interval():
    limiter = RateLimiter(min_interval_sec=60)
    assert limiter.allow("viewer")
    assert not limiter.allow("viewer")  # second call inside the window
    assert limiter.allow("other-viewer")
