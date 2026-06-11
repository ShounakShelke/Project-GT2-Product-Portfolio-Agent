from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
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
        ExtractedFact,
        Manufacturer,
        Product,
        ProductAttribute,
        ProductCategory,
        ProductConflict,
        ProductImage,
        ProductRecommendationScore,
        QueryHistory,
        ResearchSession,
        SourcePage,
        IngestionSource,
        KnowledgeEntity,
        KnowledgeRelationship,
        ParsedContentBlock,
        RetrievalUnit,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
