from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.validation import FactValidator
from app.schemas.research import RawDocument
from app.services.catalog import VOLVO_FM_URL
from app.services.trust_engine import TrustEngine
import asyncio


def test_trust_score_uses_verified_evidence() -> None:
    trust = asyncio.run(_calculate_trust())
    assert trust.score >= 60
    assert trust.evidenceCount > 0


async def _calculate_trust():
    plan = QueryRouter().classify("What are the key specifications of Volvo FM Electric?")
    products = await ExtractionAgent().extract(
        plan,
        [RawDocument(source_url=VOLVO_FM_URL, raw_text="Volvo official electric truck data")],
    )
    products = FactValidator().validate(products)
    return TrustEngine().assess(products, official_source_count=1)
