# knowledge.py

**Path:** `apps\backend\app\models\knowledge.py`

## Imports
- `datetime`
- `uuid`
- `sqlalchemy`
- `sqlalchemy.orm`
- `app.core.database`

## Classes
- `Manufacturer`
- `Product`
- `Oem`
- `ProductVariant`
- `SourcePage`
- `ProductSource`
- `ProductAttribute`
- `ProductFact`
- `ProductImage`
- `ProductCategory`
- `SourceConflict`
- `ProductRecommendationScore`
- `UpcomingModelRecord`
- `AdminReview`
- `IngestionJob`
- `PortfolioReportRecord`
- `ExtractedFact`
- `Comparison`
- `QueryHistory`
- `ResearchSession`
- `IngestionSource`
- `ParsedContentBlock`
- `RetrievalUnit`
- `ChangeRecord`
- `KnowledgeEntity`
- `KnowledgeRelationship`
- `ProductCompetitor`
- `ProductRecommendation`
- `ProductPriceRecord`

## Functions

## Source Code
```python
from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Manufacturer(Base):
    __tablename__ = "manufacturers"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    official_domain: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    products: Mapped[list["Product"]] = relationship(back_populates="manufacturer")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    manufacturer_id: Mapped[str] = mapped_column(ForeignKey("manufacturers.id"))
    name: Mapped[str] = mapped_column(String(255), index=True)
    canonical_name: Mapped[str] = mapped_column(String(255), default="", index=True)
    category: Mapped[str] = mapped_column(String(255))
    original_category: Mapped[str] = mapped_column(String(255), default="")
    normalized_category: Mapped[str] = mapped_column(String(255), default="")
    parent_category: Mapped[str] = mapped_column(String(255), default="")
    category_code: Mapped[str] = mapped_column(String(255), default="")
    vehicle_type: Mapped[str] = mapped_column(String(255))
    powertrain: Mapped[str] = mapped_column(String(255), default="")
    primary_application: Mapped[str] = mapped_column(String(255), default="")
    secondary_application: Mapped[str] = mapped_column(String(255), default="")
    target_industry: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    manufacturer: Mapped[Manufacturer] = relationship(back_populates="products")


class Oem(Base):
    __tablename__ = "oems"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    aliases_json: Mapped[str] = mapped_column(Text, default="[]")
    domains_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    variant_name: Mapped[str] = mapped_column(String(255), index=True)
    body_configuration: Mapped[str] = mapped_column(String(255), default="")
    ex_showroom_price: Mapped[str] = mapped_column(String(255), default="")
    market_price: Mapped[str] = mapped_column(String(255), default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    confidence: Mapped[int] = mapped_column(Integer, default=80)
    verification_status: Mapped[str] = mapped_column(String(64), default="PARTIAL")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class SourcePage(Base):
    __tablename__ = "source_pages"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(String(32))
    title: Mapped[str] = mapped_column(String(500))
    official: Mapped[bool] = mapped_column(Boolean, default=True)
    raw_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    accessed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductSource(Base):
    __tablename__ = "product_sources"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    source_tier: Mapped[int] = mapped_column(Integer, default=0)
    source_type: Mapped[str] = mapped_column(String(64), default="Web")
    source_class: Mapped[str] = mapped_column(String(64), default="official")
    source_owner: Mapped[str] = mapped_column(String(255), default="")
    title: Mapped[str] = mapped_column(String(500), default="")
    confidence: Mapped[int] = mapped_column(Integer, default=80)
    validation_status: Mapped[str] = mapped_column(String(64), default="PARTIAL")
    extraction_timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    freshness_timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ProductAttribute(Base):
    __tablename__ = "product_attributes"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    label: Mapped[str] = mapped_column(String(255))
    value: Mapped[str] = mapped_column(Text)
    evidence_weight: Mapped[float] = mapped_column("confidence", Float)
    source_url: Mapped[str] = mapped_column(Text)


class ProductFact(Base):
    __tablename__ = "product_facts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    field_name: Mapped[str] = mapped_column(String(255), index=True)
    field_key: Mapped[str] = mapped_column(String(255), default="", index=True)
    value: Mapped[str] = mapped_column(Text)
    unit: Mapped[str] = mapped_column(String(64), default="")
    value_type: Mapped[str] = mapped_column(String(64), default="text")
    source_url: Mapped[str] = mapped_column(Text)
    source_tier: Mapped[int] = mapped_column(Integer, default=0)
    confidence: Mapped[int] = mapped_column(Integer, default=80)
    source_type: Mapped[str] = mapped_column(String(64), default="Web")
    validation_status: Mapped[str] = mapped_column(String(64), default="PARTIAL")
    is_winning: Mapped[bool] = mapped_column(Boolean, default=True)
    is_alternative: Mapped[bool] = mapped_column(Boolean, default=False)
    extraction_timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductImage(Base):
    __tablename__ = "product_images"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    image_url: Mapped[str] = mapped_column(Text)
    image_local_path: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    source_tier: Mapped[int] = mapped_column(Integer, default=0)
    image_type: Mapped[str] = mapped_column(String(64), default="product")
    validation_class: Mapped[str] = mapped_column(String(64), default="candidate")
    rejected_reason: Mapped[str] = mapped_column(Text, default="")
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True)
    confidence: Mapped[int] = mapped_column(Integer, default=0)
    verification_status: Mapped[str] = mapped_column(String(64), default="PARTIAL")
    validation_result: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductCategory(Base):
    __tablename__ = "product_categories"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    category: Mapped[str] = mapped_column(String(255))
    sub_category: Mapped[str] = mapped_column(String(255), default="")
    confidence: Mapped[int] = mapped_column(Integer, default=80)
    source_url: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class SourceConflict(Base):
    __tablename__ = "source_conflicts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    field_name: Mapped[str] = mapped_column(String(255))
    accepted_value: Mapped[str] = mapped_column(Text)
    rejected_values_json: Mapped[str] = mapped_column(Text, default="[]")
    selected_source: Mapped[str] = mapped_column(Text, default="")
    selected_confidence: Mapped[int] = mapped_column(Integer, default=0)
    alternatives_json: Mapped[str] = mapped_column(Text, default="[]")
    reason: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    resolution_timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


ProductConflict = SourceConflict


class ProductRecommendationScore(Base):
    __tablename__ = "product_recommendation_scores"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    use_case: Mapped[str] = mapped_column(String(255))
    score: Mapped[int] = mapped_column(Integer, default=0)
    reason: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class UpcomingModelRecord(Base):
    __tablename__ = "upcoming_models"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    oem: Mapped[str] = mapped_column(String(255), index=True)
    model_name: Mapped[str] = mapped_column(String(255), index=True)
    vehicle_type: Mapped[str] = mapped_column(String(255), default="")
    expected_launch: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    confidence: Mapped[int] = mapped_column(Integer, default=0)
    validation_status: Mapped[str] = mapped_column(String(64), default="PARTIAL")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AdminReview(Base):
    __tablename__ = "admin_reviews"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    review_type: Mapped[str] = mapped_column(String(64), index=True)
    field_name: Mapped[str] = mapped_column(String(255), default="")
    proposed_value: Mapped[str] = mapped_column(Text, default="")
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(64), default="pending", index=True)
    decision_value: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    oem: Mapped[str] = mapped_column(String(255), index=True)
    cadence: Mapped[str] = mapped_column(String(64), default="manual")
    status: Mapped[str] = mapped_column(String(64), default="scheduled", index=True)
    sources_discovered: Mapped[int] = mapped_column(Integer, default=0)
    sources_processed: Mapped[int] = mapped_column(Integer, default=0)
    products_extracted: Mapped[int] = mapped_column(Integer, default=0)
    failed_extractions: Mapped[int] = mapped_column(Integer, default=0)
    field_coverage_delta: Mapped[float] = mapped_column(Float, default=0)
    failure_reason: Mapped[str] = mapped_column(Text, default="")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class PortfolioReportRecord(Base):
    __tablename__ = "portfolio_reports"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    oem: Mapped[str] = mapped_column(String(255), index=True)
    report_json: Mapped[str] = mapped_column(Text)
    docx_path: Mapped[str] = mapped_column(Text, default="")
    product_count: Mapped[int] = mapped_column(Integer, default=0)
    field_completion_percent: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ExtractedFact(Base):
    __tablename__ = "extracted_facts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    field_name: Mapped[str] = mapped_column(String(255))
    field_key: Mapped[str] = mapped_column(String(255), default="")
    value: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(Text)
    evidence_weight: Mapped[int] = mapped_column("confidence", Integer)
    evidence_text: Mapped[str] = mapped_column(Text, default="")
    verification_status: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Comparison(Base):
    __tablename__ = "comparisons"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    query: Mapped[str] = mapped_column(Text)
    left_product: Mapped[str] = mapped_column(String(255))
    right_product: Mapped[str] = mapped_column(String(255))
    report_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class QueryHistory(Base):
    __tablename__ = "query_history"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    query: Mapped[str] = mapped_column(Text)
    query_type: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ResearchSession(Base):
    __tablename__ = "research_sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    query: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(64), default="completed")
    report_json: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class IngestionSource(Base):
    __tablename__ = "ingestion_sources"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    oem: Mapped[str] = mapped_column(String(255), index=True)
    source_url: Mapped[str] = mapped_column(Text)
    source_type: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(500), default="")
    raw_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(128), default="")
    version: Mapped[int] = mapped_column(Integer, default=1)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ParsedContentBlock(Base):
    __tablename__ = "parsed_content_blocks"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("ingestion_sources.id"), nullable=True)
    source_url: Mapped[str] = mapped_column(Text)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    block_type: Mapped[str] = mapped_column(String(64), default="text")
    text: Mapped[str] = mapped_column(Text)
    table_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class RetrievalUnit(Base):
    __tablename__ = "retrieval_units"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    source_url: Mapped[str] = mapped_column(Text)
    oem: Mapped[str] = mapped_column(String(255), index=True)
    entity_name: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    retrieval_text: Mapped[str] = mapped_column(Text)
    sparse_terms: Mapped[str] = mapped_column(Text, default="")
    embedding_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ChangeRecord(Base):
    __tablename__ = "change_records"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    source_url: Mapped[str] = mapped_column(Text, index=True)
    previous_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    current_hash: Mapped[str] = mapped_column(String(128))
    change_type: Mapped[str] = mapped_column(String(64), index=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class KnowledgeEntity(Base):
    __tablename__ = "knowledge_entities"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    entity_type: Mapped[str] = mapped_column(String(64), index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    canonical_key: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class KnowledgeRelationship(Base):
    __tablename__ = "knowledge_relationships"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    subject_key: Mapped[str] = mapped_column(String(255), index=True)
    relationship: Mapped[str] = mapped_column(String(64), index=True)
    object_key: Mapped[str] = mapped_column(String(255), index=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_weight: Mapped[int] = mapped_column(Integer, default=80)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductCompetitor(Base):
    __tablename__ = "product_competitors"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    competitor_name: Mapped[str] = mapped_column(String(255), index=True)
    rationale: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    confidence: Mapped[int] = mapped_column(Integer, default=75)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductRecommendation(Base):
    __tablename__ = "product_recommendations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    recommendation_text: Mapped[str] = mapped_column(Text, default="")
    operational_fit_score: Mapped[int] = mapped_column(Integer, default=0)
    commercial_fit_score: Mapped[int] = mapped_column(Integer, default=0)
    scalability_score: Mapped[int] = mapped_column(Integer, default=0)
    risk_score: Mapped[int] = mapped_column(Integer, default=0)
    decision_score: Mapped[int] = mapped_column(Integer, default=0)
    trust_score: Mapped[int] = mapped_column(Integer, default=0)
    rationale: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ProductPriceRecord(Base):
    __tablename__ = "product_prices"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"))
    price_type: Mapped[str] = mapped_column(String(64), index=True)
    value: Mapped[str] = mapped_column(String(255), default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    source_tier: Mapped[int] = mapped_column(Integer, default=0)
    confidence: Mapped[int] = mapped_column(Integer, default=0)
    effective_date: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

```
