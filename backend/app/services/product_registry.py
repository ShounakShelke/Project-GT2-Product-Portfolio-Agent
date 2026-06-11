from collections import defaultdict

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import (
    ExtractedFact,
    Manufacturer,
    Product,
    ProductAttribute,
    ProductCategory,
    ProductImage,
    ProductRecommendationScore,
    SourcePage,
)
from app.schemas.enums import SourceLevel
from app.schemas.research import DiscoveredSource, ExtractedProduct, FactValue
from app.services.oem_registry import alias_map, load_oem_registry


class ProductRegistryService:
    """Shared product projection used by chatbot, portfolio preview, and DOCX."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.aliases = alias_map()

    async def upsert_products(
        self,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource] | None = None,
        commit: bool = True,
    ) -> None:
        sources_by_url = {source.source_url: source for source in sources or []}
        for product in products:
            maker = await self._get_or_create_manufacturer(self._canonical_oem(product.manufacturer))
            row = await self._get_or_create_product(product, maker.id)
            row.category = product.category
            row.vehicle_type = product.vehicle_type
            row.powertrain = self._powertrain(product)
            await self._replace_attributes(row.id, product)
            await self._replace_facts(row.id, product)
            await self._replace_category(row.id, product)
            await self._replace_images(row.id, product)
            await self._replace_recommendation_scores(row.id, product)
            await self._upsert_sources(row.id, product, sources_by_url)
        if commit:
            await self.session.commit()
        else:
            await self.session.flush()

    async def list_products_for_oem(self, oem: str) -> list[ExtractedProduct]:
        canonical = self._canonical_oem(oem)
        accepted_names = self._accepted_oem_names(canonical)
        result = await self.session.execute(
            select(Product, Manufacturer)
            .join(Manufacturer, Product.manufacturer_id == Manufacturer.id)
            .where(func.lower(Manufacturer.name).in_([name.lower() for name in accepted_names]))
            .order_by(Product.name)
        )
        rows = result.all()
        if not rows:
            return []

        product_ids = [product.id for product, _ in rows]
        attrs = await self._attributes_by_product(product_ids)
        source_pages = await self._source_pages_by_product(product_ids)

        products: list[ExtractedProduct] = []
        seen_names: set[str] = set()
        for product, maker in rows:
            display_name = self._display_name(product.name)
            if display_name.lower() in seen_names:
                continue
            seen_names.add(display_name.lower())
            attributes = attrs.get(product.id, {})
            if product.powertrain and "Powertrain" not in attributes:
                attributes["Powertrain"] = FactValue(
                    value=product.powertrain,
                    source=self._source_url(product.id, attributes, source_pages),
                    evidence_weight=75,
                    evidence_text=f"Registry product powertrain: {product.powertrain}",
                )
            source_url = self._source_url(product.id, attributes, source_pages)
            use_cases = self._use_cases(attributes)
            products.append(
                ExtractedProduct(
                    manufacturer=maker.name,
                    product_name=display_name,
                    category=product.category,
                    vehicle_type=product.vehicle_type,
                    attributes=attributes,
                    use_cases=use_cases,
                    features=["Registry-backed product evidence"],
                    source_url=source_url,
                    extraction_evidence_weight=max((fact.evidence_weight for fact in attributes.values()), default=75),
                )
            )
        return products

    async def _get_or_create_manufacturer(self, name: str) -> Manufacturer:
        result = await self.session.execute(select(Manufacturer).where(Manufacturer.name == name))
        maker = result.scalars().first()
        if maker:
            return maker
        maker = Manufacturer(name=name, official_domain=self._domain_for(name))
        self.session.add(maker)
        await self.session.flush()
        return maker

    async def _get_or_create_product(self, product: ExtractedProduct, manufacturer_id: str) -> Product:
        display_name = self._display_name(product.product_name)
        result = await self.session.execute(
            select(Product).where(Product.manufacturer_id == manufacturer_id, Product.name == display_name)
        )
        existing = result.scalars().first()
        if existing:
            return existing
        new_product = Product(
            manufacturer_id=manufacturer_id,
            name=display_name,
            category=product.category,
            vehicle_type=product.vehicle_type,
            powertrain=self._powertrain(product),
        )
        self.session.add(new_product)
        await self.session.flush()
        return new_product

    async def _replace_attributes(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(delete(ProductAttribute).where(ProductAttribute.product_id == product_id))
        for label, fact in product.attributes.items():
            if fact.value == "REJECT":
                continue
            self.session.add(
                ProductAttribute(
                    product_id=product_id,
                    label=label,
                    value=fact.value,
                    evidence_weight=fact.evidence_weight,
                    source_url=fact.source or product.source_url,
                )
            )
        if product.use_cases and "Use Cases" not in product.attributes:
            self.session.add(
                ProductAttribute(
                    product_id=product_id,
                    label="Use Cases",
                    value=", ".join(product.use_cases),
                    evidence_weight=product.extraction_evidence_weight,
                    source_url=product.source_url,
                )
            )

    async def _replace_facts(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(delete(ExtractedFact).where(ExtractedFact.product_id == product_id))
        for label, fact in product.attributes.items():
            if fact.value == "REJECT":
                continue
            self.session.add(
                ExtractedFact(
                    product_id=product_id,
                    field_name=label,
                    value=fact.value,
                    source_url=fact.source or product.source_url,
                    evidence_weight=fact.evidence_weight,
                    evidence_text=fact.evidence_text,
                    verification_status=fact.verification_status.value,
                )
            )

    async def _replace_category(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(delete(ProductCategory).where(ProductCategory.product_id == product_id))
        self.session.add(
            ProductCategory(
                product_id=product_id,
                category=product.category,
                sub_category=product.vehicle_type,
                confidence=product.extraction_evidence_weight,
                source_url=product.source_url,
            )
        )

    async def _replace_images(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(delete(ProductImage).where(ProductImage.product_id == product_id))
        fact = product.attributes.get("Image") or product.attributes.get("Image URL")
        if not fact or fact.value == "REJECT":
            return
        self.session.add(
            ProductImage(
                product_id=product_id,
                image_url=fact.value,
                source_url=fact.source or product.source_url,
                confidence=fact.confidence,
                verification_status=fact.verification_status.value,
            )
        )

    async def _replace_recommendation_scores(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(
            delete(ProductRecommendationScore).where(ProductRecommendationScore.product_id == product_id)
        )
        for use_case in product.use_cases or ["General commercial mobility"]:
            score = self._recommendation_score(product, use_case)
            self.session.add(
                ProductRecommendationScore(
                    product_id=product_id,
                    use_case=use_case,
                    score=score,
                    reason=f"Registry baseline score for {use_case} based on product facts and use-case match.",
                )
            )

    async def _upsert_sources(
        self,
        product_id: str,
        product: ExtractedProduct,
        sources_by_url: dict[str, DiscoveredSource],
    ) -> None:
        urls = {product.source_url, *(fact.source for fact in product.attributes.values() if fact.source)}
        for url in urls:
            if not url:
                continue
            existing = await self.session.execute(
                select(SourcePage).where(SourcePage.product_id == product_id, SourcePage.source_url == url)
            )
            if existing.scalars().first():
                continue
            source = sources_by_url.get(url)
            self.session.add(
                SourcePage(
                    product_id=product_id,
                    source_url=url,
                    source_type=source.source_type.value if source else "web",
                    title=source.title if source else product.product_name,
                    official=source.source_level == SourceLevel.OFFICIAL if source else True,
                )
            )

    async def _attributes_by_product(self, product_ids: list[str]) -> dict[str, dict[str, FactValue]]:
        result = await self.session.execute(select(ProductAttribute).where(ProductAttribute.product_id.in_(product_ids)))
        grouped: dict[str, dict[str, FactValue]] = defaultdict(dict)
        for row in result.scalars().all():
            grouped[row.product_id][row.label] = FactValue(
                value=row.value,
                source=row.source_url,
                evidence_weight=int(row.evidence_weight),
                evidence_text=f"Registry fact: {row.label} = {row.value}",
            )
        return dict(grouped)

    async def _source_pages_by_product(self, product_ids: list[str]) -> dict[str, list[SourcePage]]:
        result = await self.session.execute(select(SourcePage).where(SourcePage.product_id.in_(product_ids)))
        grouped: dict[str, list[SourcePage]] = defaultdict(list)
        for row in result.scalars().all():
            grouped[row.product_id].append(row)
        return dict(grouped)

    def _source_url(
        self,
        product_id: str,
        attributes: dict[str, FactValue],
        source_pages: dict[str, list[SourcePage]],
    ) -> str:
        if source_pages.get(product_id):
            return source_pages[product_id][0].source_url
        for fact in attributes.values():
            if fact.source:
                return fact.source
        return ""

    def _use_cases(self, attributes: dict[str, FactValue]) -> list[str]:
        value = attributes.get("Use Cases")
        if not value:
            return []
        return [part.strip() for part in value.value.split(",") if part.strip()]

    def _canonical_oem(self, name: str) -> str:
        key = name.strip().lower()
        return self.aliases.get(key, name.strip())

    def _accepted_oem_names(self, canonical: str) -> set[str]:
        names = {canonical}
        for alias, target in self.aliases.items():
            if target == canonical:
                names.add(alias)
        return names

    def _display_name(self, name: str) -> str:
        if name.strip().lower() == "bharatbenz bus portfolio":
            return "BharatBenz Bus Chassis Family"
        return name.strip()

    def _powertrain(self, product: ExtractedProduct) -> str:
        fact = product.attributes.get("Powertrain") or product.attributes.get("Fuel Type")
        if fact and fact.value != "REJECT":
            return fact.value
        return ""

    def _recommendation_score(self, product: ExtractedProduct, use_case: str) -> int:
        score = 40
        text = f"{product.product_name} {product.category} {product.vehicle_type} {' '.join(product.use_cases)}".lower()
        if use_case.lower() in text:
            score += 15
        for label in ("Payload", "GVW/GTW", "GVW", "Range", "Charging", "Powertrain"):
            fact = product.attributes.get(label)
            if fact and fact.value != "REJECT":
                score += 5
        return min(score, 100)

    def _domain_for(self, name: str) -> str:
        for profile in load_oem_registry():
            if self.aliases.get(profile.name.lower(), profile.name) == name:
                return profile.domains[0] if profile.domains else ""
        return ""
