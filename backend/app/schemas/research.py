from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.enums import QueryType, SourceType, TrustLevel, VerificationStatus


class QueryRequest(BaseModel):
    query: str = Field(min_length=2, max_length=500)


class QueryPlan(BaseModel):
    query: str
    query_type: QueryType
    manufacturers: list[str] = Field(default_factory=list)
    requestedOems: list[str] = Field(default_factory=list)
    oemCoverage: list["OemCoverage"] = Field(default_factory=list)
    products: list[str] = Field(default_factory=list)
    filters: list[str] = Field(default_factory=list)
    workflow_steps: list[str] = Field(default_factory=list)


class SourceRef(BaseModel):
    title: str
    url: str
    official: bool = True
    snippet: str | None = None
    accessedAt: str | None = None
    confidence: int | None = None
    type: SourceType = SourceType.WEB
    evidenceCount: int = 0


class DiscoveredSource(BaseModel):
    source_url: str
    source_type: SourceType
    trust_level: TrustLevel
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
    confidence: int = Field(ge=0, le=100)
    evidence_text: str = ""
    verification_status: VerificationStatus = VerificationStatus.VERIFIED


class ExtractedProduct(BaseModel):
    manufacturer: str
    product_name: str
    category: str
    vehicle_type: str
    attributes: dict[str, FactValue] = Field(default_factory=dict)
    use_cases: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    source_url: str
    extraction_timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    extraction_confidence: int = Field(default=80, ge=0, le=100)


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


class TrustData(BaseModel):
    score: int = Field(ge=0, le=100)
    evidenceCount: int
    officialSources: int
    crossVerification: Literal["Passed", "Partial", "Failed"]
    level: TrustLevel
    missingInformation: int = 0
    conflictingInformation: int = 0
    status: str = ""
    badge: Literal["GREEN", "ORANGE", "RED"] = "RED"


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
    trust: TrustData
    oemCoverage: list[OemCoverage] = Field(default_factory=list)
    retrievalDiagnostics: RetrievalDiagnostics = Field(default_factory=RetrievalDiagnostics)
    researchId: str = Field(default_factory=lambda: str(uuid4()))


class StreamEvent(BaseModel):
    type: Literal["log", "step", "report", "error"]
    payload: dict[str, Any]
