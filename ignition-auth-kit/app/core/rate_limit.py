"""
Basic in-memory rate limiter for login attempts.
Prevents brute-force password guessing. For multi-server production
deployments, swap this for a Redis-backed limiter — the interface stays
the same.
"""
import time
from collections import defaultdict

from fastapi import HTTPException, Request, status

_attempts: dict[str, list[float]] = defaultdict(list)

MAX_ATTEMPTS = 5
WINDOW_SECONDS = 60


def check_rate_limit(request: Request, key_suffix: str = "login") -> None:
    client_ip = request.client.host if request.client else "unknown"
    key = f"{client_ip}:{key_suffix}"
    now = time.time()

    _attempts[key] = [t for t in _attempts[key] if now - t < WINDOW_SECONDS]

    if len(_attempts[key]) >= MAX_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many attempts. Try again in {WINDOW_SECONDS} seconds.",
        )

    _attempts[key].append(now)
