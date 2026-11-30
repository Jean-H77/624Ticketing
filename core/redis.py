import os

from redis import Redis as SyncRedis
from redis.asyncio import Redis as AsyncRedis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Async client — auth sessions, cache reads/writes in async routes
redis = AsyncRedis.from_url(REDIS_URL, decode_responses=True)

# Sync client — invalidate cache from sync purchase transaction code
redis_sync = SyncRedis.from_url(REDIS_URL, decode_responses=True)
