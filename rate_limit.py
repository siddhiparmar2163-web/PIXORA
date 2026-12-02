"""Sliding-window rate limiting and daily AI usage quota helpers."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.config import settings
from backend.models import User


class InMemoryRateLimiter:
    """Thread-safe sliding window rate limiter keyed by scope + identifier."""

    def __init__(self) -> None:
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window_seconds: int = 60) -> None:
        now = time.time()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                retry_after = max(1, int(bucket[0] + window_seconds - now))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Please wait {retry_after}s and try again.",
                    headers={"Retry-After": str(retry_after)},
                )
            bucket.append(now)

    def clear(self) -> None:
        with self._lock:
            self._buckets.clear()


rate_limiter = InMemoryRateLimiter()


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def enforce_ai_limits(request: Request, user: User, db: Session) -> None:
    """Enforce both per-minute rate limit and per-user daily AI quota."""
    ip = get_client_ip(request)
    rate_limiter.check(f"ai:user:{user.id}", settings.AI_RATE_LIMIT_PER_MINUTE, 60)
    rate_limiter.check(f"ai:ip:{ip}", settings.AI_RATE_LIMIT_PER_MINUTE * 2, 60)

    now = datetime.now(timezone.utc)
    reset_at = user.ai_quota_reset_at
    if reset_at.tzinfo is None:
        reset_at = reset_at.replace(tzinfo=timezone.utc)

    if now - reset_at >= timedelta(hours=24):
        user.ai_requests_today = 0
        user.ai_quota_reset_at = now

    if user.ai_requests_today >= settings.AI_DAILY_QUOTA_PER_USER:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily AI studio limit ({settings.AI_DAILY_QUOTA_PER_USER} generations/day) reached. Resets in 24 hours.",
        )

    user.ai_requests_today += 1
    db.commit()
