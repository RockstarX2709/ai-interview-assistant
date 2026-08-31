import logging
import redis
from typing import Optional
from settings import settings

logger = logging.getLogger("app.redis_client")

class MockRedis:
    """Mock Redis client for local development fallback when Redis is offline."""
    def __init__(self):
        self.store = {}
        logger.info("Initializing in-memory mock Redis client fallback.")

    def setex(self, name: str, time: int, value: str):
        self.store[name] = value
        # In a real mock we would set a timer, but for simple blocklist/caching,
        # keys are removed on restart or manually checked if we want.
        return True

    def get(self, name: str) -> Optional[bytes]:
        val = self.store.get(name)
        if val is not None:
            return val.encode('utf-8') if isinstance(val, str) else val
        return None

    def exists(self, name: str) -> int:
        return 1 if name in self.store else 0

    def delete(self, name: str) -> int:
        if name in self.store:
            del self.store[name]
            return 1
        return 0

    def ping(self) -> bool:
        return True

redis_client = None

def get_redis_client():
    global redis_client
    if redis_client is not None:
        return redis_client

    try:
        # Create connection pool
        pool = redis.ConnectionPool(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            socket_timeout=2.0,      # Small timeout to fail fast if Redis is down
            decode_responses=True
        )
        client = redis.Redis(connection_pool=pool)
        client.ping()                # Test connection
        redis_client = client
        logger.info("Connected to Redis successfully.")
    except Exception as e:
        logger.warning(f"Could not connect to Redis: {e}. Falling back to in-memory MockRedis.")
        redis_client = MockRedis()

    return redis_client

def blocklist_token(jti: str, expires_in_seconds: int) -> bool:
    """Store token ID (jti) in Redis to revoke it."""
    try:
        client = get_redis_client()
        client.setex(f"blocklist:{jti}", expires_in_seconds, "true")
        return True
    except Exception as e:
        logger.error(f"Error blocklisting token: {e}")
        return False

def is_token_blocklisted(jti: str) -> bool:
    """Check if token ID (jti) is blocklisted."""
    try:
        client = get_redis_client()
        return client.exists(f"blocklist:{jti}") == 1
    except Exception as e:
        logger.error(f"Error checking token blocklist: {e}")
        return False
