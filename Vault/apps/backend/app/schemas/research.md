# research.py

**Path:** `apps\backend\app\schemas\research.py`

## Imports
- `datetime`
- `typing`
- `uuid`
- `pydantic`
- `app.schemas.enums`

## Classes
- `ResponseStyle`
- `QueryRequest`
- `PortfolioRequest`
- `QueryPlan`
- `SourceRef`
- `DiscoveredSource`
- `RawDocument`
- `FactValue`
- `ExtractedProduct`
- `OemCoverage`
- `RetrievalDiagnostics`
- `ProductPrice`
- `ApplicationProfile`
- `CompetitiveBenchmark`
- `ProcurementAssessment`
- `RiskAssessment`
- `ConflictRecord`
- `DecisionSummary`
- `AgentReport`
- `FieldProvenance`
- `TrustScore`
- `ImageEvidence`
- `PortfolioVehicle`
- `SegmentComparison`
- `MarketSentiment`
- `PortfolioCategoryGroup`
- `UpcomingModel`
- `PortfolioReport`
- `StreamEvent`
- `TestingDocxRequest`

## Functions

## Source Code
```python
from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field

from app.schemas.enums import (
    QueryType,
    ResponseStyleType,
    SourceLevel,
    SourceType,
    VerificationStatus,
)


class ResponseStyle(BaseModel):
    style_type: ResponseStyleType
    sections: list[str] = Field(default_factory=list)
    tone: str = "conversational"
    use_tables: bool = False
    use_narrative: bool = True
    avoid_sections: list[str] = Field(default_factory=list)
    system_instruction: str = ""
    conclusion_label: str = "Conclusion:"


class QueryRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)


class PortfolioRequest(BaseModel):
    oem: str = Field(min_length=2, max_length=120)
    columns: list[str] = Field(
        default_factory=lambda: [
            "Image",
            "Name",
            "Application",
            "Price",
            "Payload",
            "GVW",
            "Passengers",
            "Range",
        ]
    )


class QueryPlan(BaseModel):
    query: str
    query_type: QueryType
    manufacturers: list[str] = Field(default_factory=list)
    requestedOems: list[str] = Field(default_factory=list)
    oemCoverage: list["OemCoverage"] = Field(default_factory=list)
    products: list[str] = Field(default_factory=list)
    filters: list[str] = Field(default_factory=list)
    workflow_steps: list[str] = Field(default_factory=list)
    intent_facets: list[str] = Field(default_factory=list)
    required_sections: list[str] = Field(default_factory=list)
    required_fields: list[str] = Field(default_factory=list)
    execution_stages: list[str] = Field(default_factory=list)
    decision_mode: str = "advisory"
    response_style_type: str = "general_qa"


class SourceRef(BaseModel):
    title: str
    url: str
    official: bool = True
    snippet: str | None = None
    publishedAt: str | None = None
    lastUpdatedAt: str | None = None
    accessedAt: str | None = None
    type: SourceType = SourceType.WEB
    evidenceCount: int = 0


class DiscoveredSource(BaseModel):
    source_url: str
    source_type: SourceType
    source_level: SourceLevel
    manufacturer: str
    product_hint: str | None = None
    title: str
    seed_text: str | None = None


class RawDocument(BaseModel):
    source_url: str
    raw_text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class FactValue(BaseModel):
    value: str
    source: str
    evidence_weight: int = Field(ge=0, le=100)
    evidence_text: str = ""
    verification_status: VerificationStatus = VerificationStatus.VERIFIED
    source_tier: int = Field(default=1, ge=0, le=5)
    confidence: int = Field(default=100, ge=0, le=100)
    recovery_method: str = "source"
    field_key: str = ""
    value_type: str = "text"
    unit: str | None = None
    effective_date: str | None = None


class ExtractedProduct(BaseModel):
    manufacturer: str
    product_name: str
    category: str
    original_category: str = ""
    normalized_category: str = ""
    parent_category: str = ""
    category_code: str = ""
    vehicle_type: str
    attributes: dict[str, FactValue] = Field(default_factory=dict)
    use_cases: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    source_url: str
    extraction_timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    extraction_evidence_weight: int = Field(default=80, ge=0, le=100)
    classification_confidence: int = Field(default=0, ge=0, le=100)


class OemCoverage(BaseModel):
    oem: str
    requested: bool = True
    configured: bool = True
    evidenceStatus: str
    productsEvaluated: list[str] = Field(default_factory=list)
    sourcesFound: int = 0
    procurementUse: str
    notes: str = ""


class RetrievalDiagnostics(BaseModel):
    structuredResultsFound: int = 0
    exactResultsFound: int = 0
    vectorResultsFound: int = 0
    graphResultsFound: int = 0
    sourceCount: int = 0
    productCount: int = 0


class ProductPrice(BaseModel):
    kind: str
    value: str
    source_url: str = ""
    source_tier: int = Field(default=0, ge=0, le=5)
    confidence: int = Field(default=0, ge=0, le=100)
    effective_date: str | None = None


class ApplicationProfile(BaseModel):
    primaryApplication: str = ""
    secondaryApplication: str = ""
    targetIndustry: str = ""
    confidence: int = Field(default=0, ge=0, le=100)
    source_url: str = ""


class CompetitiveBenchmark(BaseModel):
    product: str
    competitors: list[str] = Field(default_factory=list)
    marketPosition: str = ""
    advantages: list[str] = Field(default_factory=list)
    disadvantages: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)


class ProcurementAssessment(BaseModel):
    entity: str
    operationalFitScore: int = Field(default=0, ge=0, le=100)
    commercialFitScore: int = Field(default=0, ge=0, le=100)
    scalabilityScore: int = Field(default=0, ge=0, le=100)
    riskScore: int = Field(default=0, ge=0, le=100)
    notes: list[str] = Field(default_factory=list)


class RiskAssessment(BaseModel):
    entity: str
    overallRisk: str = "Medium"
    unresolvedFields: list[str] = Field(default_factory=list)
    inferredFields: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class ConflictRecord(BaseModel):
    field: str
    selectedValue: str
    alternativeValues: list[str] = Field(default_factory=list)
    winningSource: str = ""
    confidence: int = Field(default=0, ge=0, le=100)
    rationale: str = ""


class DecisionSummary(BaseModel):
    entity: str
    recommendation: str
    decisionScore: int = Field(default=0, ge=0, le=100)
    trustScore: int = Field(default=0, ge=0, le=100)
    rationale: str = ""
    blockers: list[str] = Field(default_factory=list)


class AgentReport(BaseModel):
    query: str
    answer: str
    executiveSummary: str
    keyFindings: list[dict[str, str]]
    specs: list[dict[str, str]]
    comparisonHeaders: tuple[str, str] | None = None
    advantages: list[dict[str, Any]]
    disadvantages: list[dict[str, Any]]
    recommendation: str
    sources: list[SourceRef]
    oemCoverage: list[OemCoverage] = Field(default_factory=list)
    retrievalDiagnostics: RetrievalDiagnostics = Field(default_factory=RetrievalDiagnostics)
    researchId: str = Field(default_factory=lambda: str(uuid4()))
    researchInsights: list[str] = Field(default_factory=list)
    competitiveBenchmark: list[CompetitiveBenchmark] = Field(default_factory=list)
    procurementAnalysis: list[ProcurementAssessment] = Field(default_factory=list)
    riskAnalysis: list[RiskAssessment] = Field(default_factory=list)
    trustScore: int = Field(default=0, ge=0, le=100)
    decisionSummary: list[DecisionSummary] = Field(default_factory=list)
    conflictRecords: list[ConflictRecord] = Field(default_factory=list)


class FieldProvenance(BaseModel):
    field: str
    value: str
    source_url: str = ""
    source_tier: int = Field(default=0, ge=0, le=5)
    source_label: str = "No evidence"
    confidence: int = Field(default=0, ge=0, le=100)
    recovery_method: str = "unavailable"
    extraction_method: str = ""
    evidence: str = ""
    crawl_timestamp: str | None = None


class TrustScore(BaseModel):
    score: int = Field(ge=0, le=100)
    label: str
    tiers: list[int] = Field(default_factory=list)
    reason: str = ""


class ImageEvidence(BaseModel):
    url: str = ""
    status: str = "unavailable"
    source_tier: int = Field(default=0, ge=0, le=5)
    source_label: str = "No image evidence"
    confidence: int = Field(default=0, ge=0, le=100)
    reason: str = ""


class PortfolioVehicle(BaseModel):
    manufacturer: str
    name: str
    category: str
    original_category: str = ""
    normalized_category: str = ""
    parent_category: str = ""
    category_code: str = ""
    application: str
    price: str
    payload: str
    gvw: str
    passengers: str
    range: str
    image: ImageEvidence = Field(default_factory=ImageEvidence)
    fields: dict[str, FieldProvenance] = Field(default_factory=dict)
    trust: TrustScore
    source_url: str = ""
    engine: str = ""
    power: str = ""
    torque: str = ""
    transmission: str = ""
    fuel_tank: str = ""
    battery: str = ""
    battery_capacity: str = ""
    charging: str = ""
    wheelbase: str = ""
    dimensions: str = ""
    cabin: str = ""
    direct_competitors: list[str] = Field(default_factory=list)
    advantages: list[str] = Field(default_factory=list)
    disadvantages: list[str] = Field(default_factory=list)
    key_specifications: list[str] = Field(default_factory=list)
    confidence_score: int = Field(default=0, ge=0, le=100)
    last_updated_timestamp: str = ""


class SegmentComparison(BaseModel):
    segment: str
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    matched_tata_products: list[str] = Field(default_factory=list)
    matched_company_products: list[str] = Field(default_factory=list)
    market_position: str = ""
    recommendation: str = ""
    segment_competitiveness_score: int = Field(default=0, ge=0, le=100)


class MarketSentiment(BaseModel):
    overall_score: str = ""
    positive_themes: list[str] = Field(default_factory=list)
    negative_themes: list[str] = Field(default_factory=list)
    advantages: list[str] = Field(default_factory=list)
    concerns: list[str] = Field(default_factory=list)
    competitive_positioning: str = ""
    key_risks: list[str] = Field(default_factory=list)
    market_opportunities: list[str] = Field(default_factory=list)


class PortfolioCategoryGroup(BaseModel):
    category: str
    vehicles: list[PortfolioVehicle] = Field(default_factory=list)


class UpcomingModel(BaseModel):
    name: str
    vehicle_type: str = "Commercial vehicle roadmap"
    powertrain: str = ""
    expected_launch: str = "Not publicly confirmed"
    description: str = ""
    source_url: str = ""
    confidence: int = Field(default=0, ge=0, le=100)


class PortfolioReport(BaseModel):
    oem: str
    generatedAt: str
    categories: list[PortfolioCategoryGroup] = Field(default_factory=list)
    upcomingModels: list[UpcomingModel] = Field(default_factory=list)
    sources: list[SourceRef] = Field(default_factory=list)
    fleetImplications: str = ""
    procurementImplications: str = ""
    operationalImplications: str = ""
    businessImpact: str = ""
    diagnostics: dict[str, Any] = Field(default_factory=dict)
    competitiveBenchmarks: list[CompetitiveBenchmark] = Field(default_factory=list)
    procurementAssessments: list[ProcurementAssessment] = Field(default_factory=list)
    sourceShortfall: int = 0
    lastSourceUpdate: str | None = None
    segmentComparisons: list[SegmentComparison] = Field(default_factory=list)
    marketSentiment: MarketSentiment | None = None
    competitiveInsights: dict[str, Any] = Field(default_factory=dict)
    portfolioBreadthScore: int = Field(default=0, ge=0, le=100)


class StreamEvent(BaseModel):
    type: Literal["log", "step", "report", "error"]
    payload: dict[str, Any]


class TestingDocxRequest(BaseModel):
    conversation: list[dict[str, Any]] = Field(default_factory=list)
    reports: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamps: dict[str, str] = Field(default_factory=dict)

```
