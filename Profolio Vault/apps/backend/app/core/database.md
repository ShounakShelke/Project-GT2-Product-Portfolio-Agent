# database.py

**Path:** `apps\backend\app\core\database.py`

## Imports
- `collections.abc`
- `sqlalchemy.ext.asyncio`
- `sqlalchemy`
- `sqlalchemy.orm`
- `app.core.config`
- `app.models.knowledge`

## Classes
- `Base`

## Functions

## Source Code
```python
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


settings = get_settings()
engine = create_async_engine(settings.effective_database_url, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    from app.models.knowledge import (  # noqa: F401
        Comparison,
        ChangeRecord,
        AdminReview,
        ExtractedFact,
        IngestionJob,
        Manufacturer,
        Oem,
        Product,
        ProductAttribute,
        ProductCategory,
        ProductFact,
        ProductCompetitor,
        ProductImage,
        ProductPriceRecord,
        ProductRecommendation,
        ProductRecommendationScore,
        ProductSource,
        ProductVariant,
        QueryHistory,
        ResearchSession,
        SourcePage,
        SourceConflict,
        UpcomingModelRecord,
        IngestionSource,
        KnowledgeEntity,
        KnowledgeRelationship,
        PortfolioReportRecord,
        ParsedContentBlock,
        RetrievalUnit,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        if settings.effective_database_url.startswith("sqlite"):
            await _ensure_sqlite_column(
                conn, "product_images", "image_local_path", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(conn, "product_images", "source_tier", "INTEGER DEFAULT 0")
            await _ensure_sqlite_column(
                conn, "product_images", "validation_result", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(conn, "products", "canonical_name", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "products", "primary_application", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(
                conn, "products", "secondary_application", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(conn, "products", "target_industry", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(
                conn, "product_variants", "body_configuration", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(
                conn, "product_variants", "ex_showroom_price", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(conn, "product_variants", "market_price", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(
                conn, "product_sources", "source_class", "TEXT DEFAULT 'official'"
            )
            await _ensure_sqlite_column(conn, "product_sources", "source_owner", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "product_sources", "freshness_timestamp", "DATETIME")
            await _ensure_sqlite_column(conn, "product_facts", "field_key", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "product_facts", "unit", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "product_facts", "value_type", "TEXT DEFAULT 'text'")
            await _ensure_sqlite_column(conn, "product_facts", "is_winning", "BOOLEAN DEFAULT 1")
            await _ensure_sqlite_column(
                conn, "product_facts", "is_alternative", "BOOLEAN DEFAULT 0"
            )
            await _ensure_sqlite_column(
                conn, "product_images", "image_type", "TEXT DEFAULT 'product'"
            )
            await _ensure_sqlite_column(
                conn, "product_images", "validation_class", "TEXT DEFAULT 'candidate'"
            )
            await _ensure_sqlite_column(
                conn, "product_images", "rejected_reason", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(conn, "product_images", "is_primary", "BOOLEAN DEFAULT 1")
            await _ensure_sqlite_column(
                conn, "source_conflicts", "selected_source", "TEXT DEFAULT ''"
            )
            await _ensure_sqlite_column(
                conn, "source_conflicts", "selected_confidence", "INTEGER DEFAULT 0"
            )
            await _ensure_sqlite_column(
                conn, "source_conflicts", "alternatives_json", "TEXT DEFAULT '[]'"
            )
            await _ensure_sqlite_column(
                conn, "ingestion_jobs", "field_coverage_delta", "FLOAT DEFAULT 0"
            )
            await _ensure_sqlite_column(conn, "ingestion_jobs", "failure_reason", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "extracted_facts", "field_key", "TEXT DEFAULT ''")


async def _ensure_sqlite_column(conn, table: str, column: str, definition: str) -> None:
    result = await conn.execute(text(f"PRAGMA table_info({table})"))
    columns = {row[1] for row in result.fetchall()}
    if column not in columns:
        await conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))

```
