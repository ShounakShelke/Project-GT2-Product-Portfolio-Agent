# graph_service.py

**Path:** `apps\backend\app\services\graph_service.py`

## Imports
- `asyncio`
- `logging`
- `time`
- `collections`
- `collections.abc`
- `dataclasses`
- `typing`
- `app.core.config`
- `neo4j`
- `neo4j.exceptions`

## Classes
- `GraphConfigurationError`
- `CachedResult`
- `TTLQueryCache`
- `GraphService`

## Functions
- `__init__`
- `get`
- `set`
- `clear`
- `__init__`
- `configured`
- `_cache_key`

## Source Code
```python
import asyncio
import logging
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.core.config import get_settings

try:
    from neo4j import AsyncDriver, AsyncGraphDatabase
    from neo4j.exceptions import Neo4jError, ServiceUnavailable, SessionExpired, TransientError
except ImportError:
    AsyncDriver = Any
    AsyncGraphDatabase = None
    Neo4jError = RuntimeError
    ServiceUnavailable = RuntimeError
    SessionExpired = RuntimeError
    TransientError = RuntimeError

logger = logging.getLogger(__name__)


class GraphConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class CachedResult:
    expires_at: float
    rows: list[dict[str, Any]]


class TTLQueryCache:
    def __init__(self, ttl_seconds: int = 300, max_size: int = 256) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self._items: OrderedDict[str, CachedResult] = OrderedDict()

    def get(self, key: str) -> list[dict[str, Any]] | None:
        item = self._items.get(key)
        if not item:
            return None
        if item.expires_at < time.time():
            self._items.pop(key, None)
            return None
        self._items.move_to_end(key)
        return item.rows

    def set(self, key: str, rows: list[dict[str, Any]]) -> None:
        if self.ttl_seconds <= 0:
            return
        self._items[key] = CachedResult(time.time() + self.ttl_seconds, rows)
        self._items.move_to_end(key)
        while len(self._items) > self.max_size:
            self._items.popitem(last=False)

    def clear(self) -> None:
        self._items.clear()


class GraphService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.database = self.settings.neo4j_database
        self._driver: AsyncDriver | None = None
        self._cache = TTLQueryCache(self.settings.graph_query_cache_ttl_seconds)

    @property
    def configured(self) -> bool:
        return bool(
            self.settings.neo4j_uri
            and self.settings.neo4j_username
            and self.settings.neo4j_password
        )

    async def connect(self) -> None:
        if self._driver:
            return
        if not self.configured:
            raise GraphConfigurationError("Neo4j credentials are not configured")
        if AsyncGraphDatabase is None:
            raise GraphConfigurationError("Install neo4j>=5.25.0 to enable graph access")
        self._driver = AsyncGraphDatabase.driver(
            self.settings.neo4j_uri,
            auth=(self.settings.neo4j_username, self.settings.neo4j_password),
            max_connection_pool_size=self.settings.neo4j_max_connection_pool_size,
            connection_timeout=self.settings.neo4j_connection_timeout,
        )
        await self._driver.verify_connectivity()

    async def close(self) -> None:
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def execute_read(
        self, cypher: str, parameters: dict[str, Any] | None = None, *, cache: bool = True
    ) -> list[dict[str, Any]]:
        parameters = parameters or {}
        cache_key = self._cache_key(cypher, parameters)
        if cache:
            cached = self._cache.get(cache_key)
            if cached is not None:
                return cached
        rows = await self._run_with_retry(lambda tx: tx.run(cypher, parameters), readonly=True)
        if cache:
            self._cache.set(cache_key, rows)
        return rows

    async def execute_cypher(
        self, cypher: str, parameters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        """Run an arbitrary Cypher query (auto-detects read/write) and return raw rows."""
        cypher_upper = cypher.upper()
        is_write = any(
            kw in cypher_upper
            for kw in ("CREATE ", "MERGE ", "SET ", "DELETE ", "REMOVE ", "DROP ")
        )
        if is_write:
            self._cache.clear()

        return await self._run_with_retry(
            lambda tx: tx.run(cypher, parameters or {}),
            readonly=not is_write,
        )

    async def execute_write(
        self, cypher: str, parameters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        self._cache.clear()
        return await self._run_with_retry(
            lambda tx: tx.run(cypher, parameters or {}), readonly=False
        )

    async def execute_in_transaction(
        self, statements: list[tuple[str, dict[str, Any]]]
    ) -> list[list[dict[str, Any]]]:
        self._cache.clear()
        await self.connect()
        assert self._driver is not None
        for attempt in range(1, self.settings.graph_retry_attempts + 1):
            try:
                async with self._driver.session(database=self.database) as session:
                    async with await session.begin_transaction() as tx:
                        results: list[list[dict[str, Any]]] = []
                        for cypher, params in statements:
                            result = await tx.run(cypher, params)
                            results.append([dict(record) async for record in result])
                        await tx.commit()
                        return results
            except (ServiceUnavailable, SessionExpired, TransientError) as exc:
                await self._sleep_or_raise(exc, attempt)
            except Neo4jError:
                logger.exception("Neo4j transaction failed")
                raise
        return []

    async def _run_with_retry(
        self, runner: Callable[[Any], Any], *, readonly: bool
    ) -> list[dict[str, Any]]:
        await self.connect()
        assert self._driver is not None
        for attempt in range(1, self.settings.graph_retry_attempts + 1):
            try:
                async with self._driver.session(database=self.database) as session:
                    method = session.execute_read if readonly else session.execute_write

                    async def work(tx: Any) -> list[dict[str, Any]]:
                        result = await runner(tx)
                        return [dict(record) async for record in result]

                    return await method(work)
            except (ServiceUnavailable, SessionExpired, TransientError) as exc:
                await self._sleep_or_raise(exc, attempt)
            except Neo4jError:
                logger.exception("Neo4j query failed")
                raise
        return []

    async def _sleep_or_raise(self, exc: Exception, attempt: int) -> None:
        if attempt >= self.settings.graph_retry_attempts:
            logger.exception("Neo4j retry limit reached")
            raise exc
        await asyncio.sleep(self.settings.graph_retry_backoff_seconds * attempt)

    def _cache_key(self, cypher: str, parameters: dict[str, Any]) -> str:
        return f"{cypher}|{sorted(parameters.items(), key=lambda item: item[0])}"

```
