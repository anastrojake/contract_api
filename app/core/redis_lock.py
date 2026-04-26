import uuid

from app.core.exceptions import ContractLockConflict
from app.core.logger import logger
from app.core.redis import redis_client

LUA_RELEASE_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


class RedisLock:

    def __init__(self, key: str, ttl: int = 10, request_id: str | None = None):
        self.key = key
        self.ttl = ttl
        self.value = str(uuid.uuid4())
        self.request_id = request_id

    async def acquire(self) -> bool:
        acquired = await redis_client.set(
            self.key,
            self.value,
            nx=True,
            ex=self.ttl,
        )

        if acquired:
            logger.info(
                "lock.acquired",
                extra={
                    "request_id": self.request_id,
                    "key": self.key,
                },
            )
        else:
            logger.warning(
                "lock.not_acquired",
                extra={
                    "request_id": self.request_id,
                    "key": self.key,
                },
            )

        return acquired

    async def release(self):
        await redis_client.eval(
            LUA_RELEASE_SCRIPT,
            1,
            self.key,
            self.value,
        )

        logger.info(
            "lock.released",
            extra={
                "request_id": self.request_id,
                "key": self.key,
            },
        )

    async def __aenter__(self):
        acquired = await self.acquire()

        if not acquired:
            raise ContractLockConflict()

        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.release()
