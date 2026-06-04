import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import Manufacturer, Product, ResearchSession, SourcePage, TrustAssessment
from app.schemas.research import AgentReport, DiscoveredSource, ExtractedProduct


class KnowledgeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save_research(
        self,
        report: AgentReport,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
    ) -> None:
        manufacturers: dict[str, Manufacturer] = {}
        for product in products:
            maker = manufacturers.get(product.manufacturer)
            if maker is None:
                maker = await self._get_or_create_manufacturer(product.manufacturer)
                manufacturers[product.manufacturer] = maker
            existing_product = await self._get_or_create_product(product, maker.id)
            for source in sources:
                self.session.add(
                    SourcePage(
                        product_id=existing_product.id,
                        source_url=source.source_url,
                        source_type=source.source_type.value,
                        title=source.title,
                        official=True,
                    )
                )

        research = ResearchSession(
            id=report.researchId,
            query=report.query,
            status="completed",
            report_json=json.dumps(report.model_dump(mode="json")),
        )
        self.session.add(research)
        self.session.add(
            TrustAssessment(
                research_session_id=report.researchId,
                score=report.trust.score,
                evidence_count=report.trust.evidenceCount,
                official_sources=report.trust.officialSources,
                cross_verification=report.trust.crossVerification,
                level=report.trust.level.value,
            )
        )
        await self.session.commit()

    async def list_manufacturers(self) -> list[Manufacturer]:
        result = await self.session.execute(select(Manufacturer).order_by(Manufacturer.name))
        return list(result.scalars().all())

    async def list_products(self) -> list[Product]:
        result = await self.session.execute(select(Product).order_by(Product.name))
        return list(result.scalars().all())

    async def get_research(self, research_id: str) -> ResearchSession | None:
        return await self.session.get(ResearchSession, research_id)

    async def _get_or_create_manufacturer(self, name: str) -> Manufacturer:
        result = await self.session.execute(select(Manufacturer).where(Manufacturer.name == name))
        maker = result.scalar_one_or_none()
        if maker:
            return maker
        maker = Manufacturer(name=name, official_domain=self._domain_for(name))
        self.session.add(maker)
        await self.session.flush()
        return maker

    async def _get_or_create_product(self, product: ExtractedProduct, manufacturer_id: str) -> Product:
        result = await self.session.execute(select(Product).where(Product.name == product.product_name))
        existing = result.scalar_one_or_none()
        if existing:
            return existing
        new_product = Product(
            manufacturer_id=manufacturer_id,
            name=product.product_name,
            category=product.category,
            vehicle_type=product.vehicle_type,
            powertrain=product.attributes.get("Powertrain").value if product.attributes.get("Powertrain") else "",
        )
        self.session.add(new_product)
        await self.session.flush()
        return new_product

    def _domain_for(self, name: str) -> str:
        if "Volvo" in name:
            return "volvotrucks.com"
        if "Scania" in name:
            return "scania.com"
        return "tatamotors.com"
