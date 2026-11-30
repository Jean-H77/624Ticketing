import json
from typing import Any

from core.redis import redis, redis_sync

# Short TTL so ticket inventory does not stay stale for long.
# Good talking point for the report: caching vs freshness.
EVENT_CACHE_TTL_SECONDS = 60


def event_cache_key(event_id: int) -> str:
    return f"event:{event_id}"


async def get_cached_event(event_id: int) -> dict[str, Any] | None:
    raw = await redis.get(event_cache_key(event_id))
    if raw is None:
        return None
    return json.loads(raw)


async def set_cached_event(event_id: int, payload: dict[str, Any]) -> None:
    await redis.set(
        event_cache_key(event_id),
        json.dumps(payload),
        ex=EVENT_CACHE_TTL_SECONDS,
    )


def invalidate_event_cache(event_id: int) -> None:
    """Sync invalidation for use after purchases."""
    redis_sync.delete(event_cache_key(event_id))


async def clear_event_cache(event_id: int) -> None:
    await redis.delete(event_cache_key(event_id))
