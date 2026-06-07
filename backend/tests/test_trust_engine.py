from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.validation import FactValidator
from app.schemas.research import OemCoverage, RawDocument
from app.services.catalog import VOLVO_FM_URL
from app.services.trust_engine import TrustEngine
import asyncio


def test_trust_score_uses_verified_evidence() -> None:
    trust = asyncio.run(_calculate_trust())
    assert trust.score >= 60
    assert trust.evidenceCount > 0


def test_trust_caps_when_requested_oem_coverage_is_incomplete() -> None:
    products = asyncio.run(_verified_volvo_products())
    coverage = [
        OemCoverage(
            oem="Volvo Trucks",
            evidenceStatus="Verified evidence available",
            productsEvaluated=["Volvo FM Electric"],
            sourcesFound=1,
            procurementUse="Can be evaluated",
        ),
        OemCoverage(
            oem="ASHOK LEYLAND LIMITED",
            evidenceStatus="Configured OEM, but no verified product evidence ingested yet.",
            productsEvaluated=[],
            sourcesFound=0,
            procurementUse="Cannot fairly evaluate yet",
        ),
    ]
    trust = TrustEngine().assess(products, official_source_count=1, oem_coverage=coverage)
    assert trust.score <= 70
    assert trust.status == "SOMEHOW_TRUSTED"
    assert trust.crossVerification == "Partial"
    assert trust.missingInformation >= 1


async def _calculate_trust():
    products = await _verified_volvo_products()
    return TrustEngine().assess(products, official_source_count=1)


async def _verified_volvo_products():
    plan = QueryRouter().classify("What are the key specifications of Volvo FM Electric?")
    products = await ExtractionAgent().extract(
        plan,
        [RawDocument(source_url=VOLVO_FM_URL, raw_text="Volvo official electric truck data")],
    )
    return FactValidator().validate(products)
