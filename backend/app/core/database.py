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
        ProductImage,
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
            await _ensure_sqlite_column(conn, "product_images", "image_local_path", "TEXT DEFAULT ''")
            await _ensure_sqlite_column(conn, "product_images", "source_tier", "INTEGER DEFAULT 0")
            await _ensure_sqlite_column(conn, "product_images", "validation_result", "TEXT DEFAULT ''")


async def _ensure_sqlite_column(conn, table: str, column: str, definition: str) -> None:
    result = await conn.execute(text(f"PRAGMA table_info({table})"))
    columns = {row[1] for row in result.fetchall()}
    if column not in columns:
        await conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
