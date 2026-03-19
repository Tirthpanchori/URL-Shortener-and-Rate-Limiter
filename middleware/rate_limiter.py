"""
Sliding Window Rate Limiter — Redis Sorted Sets

How it works:
  - Each IP gets a Redis sorted set keyed by  rl:<endpoint_group>:<ip>
  - Every request adds the current timestamp as both score and member.
  - On each request we first remove all entries older than `window` seconds,
    then count what's left. If the count exceeds the limit, we reject with 429.
  - Using a sorted set (vs a simple counter) gives us a true sliding window:
    the window moves with real time, not in fixed 60-second buckets.
  - The Retry-After header tells the client exactly how long to wait before
    the oldest entry in the window expires and a slot frees up.

Endpoint groups and their limits (configurable via .env):
  - "shorten"  → POST /api/urls/          (default: 10 req / 60 s)
  - "redirect" → GET  /<short_code>/      (default: 60 req / 60 s)
  - "general"  → everything else          (default: 60 req / 60 s)
"""

import time
import redis
from django.http import JsonResponse
from django.conf import settings


def _get_redis_client():
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        password=settings.REDIS_PASSWORD,
        decode_responses=True,
        socket_connect_timeout=1,
    )


# Module-level singleton so we reuse the connection pool.
_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = _get_redis_client()
    return _redis_client


def _get_client_ip(request) -> str:
    """
    Respect X-Forwarded-For so this works correctly behind a reverse proxy
    (nginx, Cloudflare, etc.).  In production you'd also want to validate
    that the proxy is trusted, but for this project this is fine.
    """
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "0.0.0.0")


def _endpoint_group(path: str) -> str:
    """Map a URL path to a named rate-limit bucket."""
    if path.startswith("/api/urls") and "shorten" not in path:
        # POST /api/urls/ is the create endpoint
        return "shorten"
    if path.startswith("/api/"):
        return "api"
    # anything that doesn't start with /api/ is a redirect
    return "redirect"


def _get_limits(group: str) -> tuple[int, int]:
    """Return (max_requests, window_seconds) for a given group."""
    if group == "shorten":
        return settings.SHORTEN_RATE_LIMIT, settings.SHORTEN_RATE_WINDOW
    return settings.REDIRECT_RATE_LIMIT, settings.REDIRECT_RATE_WINDOW


def is_rate_limited(ip: str, group: str) -> tuple[bool, int]:
    """
    Returns (limited: bool, retry_after_seconds: int).

    All Redis operations are wrapped in a pipeline so we pay only one
    round-trip regardless of how many commands we issue.
    """
    limit, window = _get_limits(group)
    key = f"rl:{group}:{ip}"
    now = time.time()
    window_start = now - window

    try:
        r = get_redis()
        pipe = r.pipeline()

        # 1. Evict timestamps that have fallen outside the window
        pipe.zremrangebyscore(key, 0, window_start)

        # 2. Record this request. Use str(now) as the member so two
        #    requests within the same millisecond both get stored.
        pipe.zadd(key, {str(now): now})

        # 3. Count how many requests remain in the window
        pipe.zcard(key)

        # 4. Auto-expire the whole key slightly after the window
        #    so Redis garbage-collects idle keys automatically.
        pipe.expire(key, window + 1)

        results = pipe.execute()
        count = results[2]  # result of ZCARD

        if count > limit:
            # Find out when the oldest request in the window will expire
            # so we can give the client a precise Retry-After value.
            oldest = r.zrange(key, 0, 0, withscores=True)
            if oldest:
                retry_after = int(window - (now - oldest[0][1])) + 1
            else:
                retry_after = window
            return True, max(retry_after, 1)

        return False, 0

    except redis.RedisError:
        # If Redis is unavailable, fail open (don't block the user).
        # In production you might want to fail closed instead — your call.
        return False, 0


class SlidingWindowRateLimiter:
    """Django middleware that enforces per-IP sliding window rate limits."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = _get_client_ip(request)
        group = _endpoint_group(request.path)

        limited, retry_after = is_rate_limited(ip, group)
        if limited:
            response = JsonResponse(
                {
                    "error": "Too many requests.",
                    "retry_after_seconds": retry_after,
                    "detail": (
                        f"You have exceeded the rate limit for '{group}' requests. "
                        f"Please wait {retry_after} second(s) before retrying."
                    ),
                },
                status=429,
            )
            response["Retry-After"] = str(retry_after)
            response["X-RateLimit-Group"] = group
            return response

        return self.get_response(request)