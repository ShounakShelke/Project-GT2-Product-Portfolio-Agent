# product_registry.py

**Path:** `apps\backend\app\services\product_registry.py`

## Imports
- `collections`
- `json`
- `datetime`
- `sqlalchemy`
- `sqlalchemy.ext.asyncio`
- `app.models.knowledge`
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.oem_registry`

## Classes
- `ProductRegistryService`

## Functions
- `__init__`
- `portfolio_confidence_summary`
- `_source_url`
- `_use_cases`
- `_canonical_oem`
- `_accepted_oem_names`
- `_display_name`
- `_powertrain`
- `_recommendation_score`
- `_source_tier`
- `_domain_for`

## Source Code
```python
from collections import defaultdict
import json
from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.knowledge import (
    AdminReview,
    ExtractedFact,
    IngestionJob,
    Manufacturer,
    Oem,
    PortfolioReportRecord,
    Product,
    ProductAttribute,
    ProductCategory,
    ProductFact,
    ProductImage,
    ProductRecommendationScore,
    ProductSource,
    ProductVariant,
    SourcePage,
    SourceConflict,
    UpcomingModelRecord,
)
from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import (
    DiscoveredSource,
    ExtractedProduct,
    FactValue,
    PortfolioReport,
    UpcomingModel,
)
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
            maker = await self._get_or_create_manufacturer(
                self._canonical_oem(product.manufacturer)
            )
            await self._upsert_oem(maker.name)
            row = await self._get_or_create_product(product, maker.id)
            row.category = product.category
            row.original_category = product.original_category
            row.normalized_category = product.normalized_category
            row.parent_category = product.parent_category
            row.category_code = product.category_code
            row.vehicle_type = product.vehicle_type
            row.powertrain = self._powertrain(product)
            await self._replace_attributes(row.id, product)
            await self._replace_facts(row.id, product)
            await self._replace_category(row.id, product)
            await self._replace_images(row.id, product)
            await self._replace_recommendation_scores(row.id, product)
            await self._upsert_sources(row.id, product, sources_by_url)
            await self._record_conflicts(row.id, product)
            await self._append_fact_history(row.id, product, sources_by_url)
            await self._append_source_history(row.id, product, sources_by_url)
            await self._upsert_variant(row.id, product)
            await self._queue_reviews(row.id, product)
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
                    original_category=product.original_category,
                    normalized_category=product.normalized_category,
                    parent_category=product.parent_category,
                    category_code=product.category_code,
                    vehicle_type=product.vehicle_type,
                    attributes=attributes,
                    use_cases=use_cases,
                    features=["Registry-backed product evidence"],
                    source_url=source_url,
                    extraction_evidence_weight=max(
                        (fact.evidence_weight for fact in attributes.values()), default=75
                    ),
                )
            )
        return products

    async def save_upcoming_models(self, oem: str, models: list[UpcomingModel]) -> None:
        for model in models:
            existing = await self.session.execute(
                select(UpcomingModelRecord).where(
                    UpcomingModelRecord.oem == oem,
                    UpcomingModelRecord.model_name == model.name,
                    UpcomingModelRecord.source_url == model.source_url,
                )
            )
            if existing.scalars().first():
                continue
            self.session.add(
                UpcomingModelRecord(
                    oem=oem,
                    model_name=model.name,
                    vehicle_type=model.vehicle_type,
                    expected_launch=model.expected_launch,
                    description=model.description,
                    source_url=model.source_url,
                    confidence=model.confidence,
                    validation_status="VERIFIED" if model.confidence >= 80 else "PARTIAL",
                )
            )
        await self.session.flush()

    async def save_source_conflict(
        self,
        product_id: str,
        field_name: str,
        accepted_value: str,
        rejected_values: list[str],
        reason: str,
        source_url: str = "",
    ) -> SourceConflict:
        row = SourceConflict(
            product_id=product_id,
            field_name=field_name,
            accepted_value=accepted_value,
            rejected_values_json=json.dumps(rejected_values),
            reason=reason,
            source_url=source_url,
        )
        self.session.add(row)
        await self.session.flush()
        return row

    async def save_portfolio_report(self, report: PortfolioReport, docx_path: str = "") -> None:
        vehicles = [vehicle for group in report.categories for vehicle in group.vehicles]
        summary = self.portfolio_confidence_summary(report)
        self.session.add(
            PortfolioReportRecord(
                oem=report.oem,
                report_json=json.dumps(report.model_dump(mode="json")),
                docx_path=docx_path,
                product_count=len(vehicles),
                field_completion_percent=summary["fieldCompletionPercent"],
            )
        )
        await self.session.commit()

    async def list_review_queue(self) -> list[AdminReview]:
        result = await self.session.execute(
            select(AdminReview).order_by(AdminReview.created_at.desc())
        )
        return list(result.scalars().all())

    async def decide_review(
        self, review_id: str, status: str, decision_value: str = ""
    ) -> AdminReview | None:
        row = await self.session.get(AdminReview, review_id)
        if not row:
            return None
        row.status = status
        row.decision_value = decision_value
        await self.session.commit()
        return row

    async def list_ingestion_jobs(self) -> list[IngestionJob]:
        result = await self.session.execute(
            select(IngestionJob).order_by(IngestionJob.created_at.desc())
        )
        return list(result.scalars().all())

    async def record_ingestion_job(
        self,
        oem: str,
        cadence: str,
        status: str,
        sources_discovered: int = 0,
        sources_processed: int = 0,
        products_extracted: int = 0,
        failed_extractions: int = 0,
    ) -> IngestionJob:
        job = IngestionJob(
            oem=oem,
            cadence=cadence,
            status=status,
            sources_discovered=sources_discovered,
            sources_processed=sources_processed,
            products_extracted=products_extracted,
            failed_extractions=failed_extractions,
            started_at=datetime.now() if status in {"running", "completed"} else None,
            completed_at=datetime.now() if status == "completed" else None,
        )
        self.session.add(job)
        await self.session.commit()
        return job

    async def observability(self) -> dict:
        counts = {}
        for label, model in (
            ("products", Product),
            ("productFacts", ProductFact),
            ("productSources", ProductSource),
            ("productImages", ProductImage),
            ("sourceConflicts", SourceConflict),
            ("adminReviews", AdminReview),
            ("ingestionJobs", IngestionJob),
            ("portfolioReports", PortfolioReportRecord),
        ):
            result = await self.session.execute(select(func.count()).select_from(model))
            counts[label] = int(result.scalar_one())
        missing_payload = await self._missing_fact_count("Payload")
        missing_gvw = await self._missing_fact_count("GVW/GTW")
        image_coverage = (
            round((counts["productImages"] / counts["products"]) * 100, 2)
            if counts["products"]
            else 0
        )
        return {
            **counts,
            "missingPayloadCount": missing_payload,
            "missingGvwCount": missing_gvw,
            "imageCoveragePercent": image_coverage,
            "payloadRecoverySuccessRate": 0,
            "averageConfidence": await self._average_fact_confidence(),
            "failedOcrJobs": 0,
            "failedPdfJobs": 0,
            "failedImageJobs": 0,
            "failedLlmJobs": 0,
            "averageResponseTimeMs": 0,
        }

    def portfolio_confidence_summary(self, report: PortfolioReport) -> dict:
        vehicles = [vehicle for group in report.categories for vehicle in group.vehicles]
        tracked_fields = ("application", "price", "payload", "gvw", "passengers", "range")
        total_fields = len(vehicles) * len(tracked_fields)
        completed = sum(
            1
            for vehicle in vehicles
            for field in tracked_fields
            if getattr(vehicle, field) not in {"", "N/A", "Not Publicly Available"}
        )
        payload_count = sum(
            1 for vehicle in vehicles if vehicle.payload not in {"", "Not Publicly Available"}
        )
        image_count = sum(1 for vehicle in vehicles if vehicle.image.status == "available")
        tier1_sources = sum(1 for source in report.sources if source.official)
        return {
            "totalProducts": len(vehicles),
            "fieldCompletionPercent": round((completed / total_fields) * 100, 2)
            if total_fields
            else 0,
            "payloadCoveragePercent": round((payload_count / len(vehicles)) * 100, 2)
            if vehicles
            else 0,
            "imageCoveragePercent": round((image_count / len(vehicles)) * 100, 2)
            if vehicles
            else 0,
            "tier1EvidenceCount": tier1_sources,
            "missingPayloadCount": sum(
                1 for vehicle in vehicles if vehicle.payload == "Not Publicly Available"
            ),
            "missingGvwCount": sum(
                1 for vehicle in vehicles if vehicle.gvw == "Not Publicly Available"
            ),
        }

    async def _get_or_create_manufacturer(self, name: str) -> Manufacturer:
        result = await self.session.execute(select(Manufacturer).where(Manufacturer.name == name))
        maker = result.scalars().first()
        if maker:
            return maker
        maker = Manufacturer(name=name, official_domain=self._domain_for(name))
        self.session.add(maker)
        await self.session.flush()
        return maker

    async def _upsert_oem(self, name: str) -> None:
        profile = next(
            (
                row
                for row in load_oem_registry()
                if self.aliases.get(row.name.lower(), row.name) == name
            ),
            None,
        )
        result = await self.session.execute(select(Oem).where(Oem.name == name))
        row = result.scalars().first()
        if row is None:
            row = Oem(name=name)
            self.session.add(row)
        row.aliases_json = json.dumps(list(profile.aliases) if profile else [])
        row.domains_json = json.dumps(list(profile.domains) if profile else [])

    async def _get_or_create_product(
        self, product: ExtractedProduct, manufacturer_id: str
    ) -> Product:
        display_name = self._display_name(product.product_name)
        result = await self.session.execute(
            select(Product).where(
                Product.manufacturer_id == manufacturer_id, Product.name == display_name
            )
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
        await self.session.execute(
            delete(ProductAttribute).where(ProductAttribute.product_id == product_id)
        )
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
        await self.session.execute(
            delete(ExtractedFact).where(ExtractedFact.product_id == product_id)
        )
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

    async def _append_fact_history(
        self,
        product_id: str,
        product: ExtractedProduct,
        sources_by_url: dict[str, DiscoveredSource],
    ) -> None:
        for label, fact in product.attributes.items():
            if fact.value == "REJECT":
                continue
            source = sources_by_url.get(fact.source or product.source_url)
            self.session.add(
                ProductFact(
                    product_id=product_id,
                    field_name=label,
                    value=fact.value,
                    source_url=fact.source or product.source_url,
                    source_tier=fact.source_tier
                    or self._source_tier(fact.source or product.source_url),
                    confidence=fact.confidence or fact.evidence_weight,
                    source_type=source.source_type.value if source else SourceType.WEB.value,
                    validation_status=fact.verification_status.value,
                )
            )

    async def _record_conflicts(self, product_id: str, product: ExtractedProduct) -> None:
        for label, fact in product.attributes.items():
            if fact.value == "REJECT":
                continue
            previous = await self.session.execute(
                select(ProductFact).where(
                    ProductFact.product_id == product_id,
                    ProductFact.field_name == label,
                    ProductFact.value != fact.value,
                )
            )
            rejected_values = sorted({row.value for row in previous.scalars().all() if row.value})
            if not rejected_values:
                continue
            existing = await self.session.execute(
                select(SourceConflict).where(
                    SourceConflict.product_id == product_id,
                    SourceConflict.field_name == label,
                    SourceConflict.accepted_value == fact.value,
                )
            )
            if existing.scalars().first():
                continue
            self.session.add(
                SourceConflict(
                    product_id=product_id,
                    field_name=label,
                    accepted_value=fact.value,
                    rejected_values_json=json.dumps(rejected_values),
                    reason=f"Accepted latest validated {label} for {product.product_name}; retained conflicting historical evidence.",
                    source_url=fact.source or product.source_url,
                )
            )

    async def _append_source_history(
        self,
        product_id: str,
        product: ExtractedProduct,
        sources_by_url: dict[str, DiscoveredSource],
    ) -> None:
        urls = {
            product.source_url,
            *(fact.source for fact in product.attributes.values() if fact.source),
        }
        for url in urls:
            if not url:
                continue
            source = sources_by_url.get(url)
            self.session.add(
                ProductSource(
                    product_id=product_id,
                    source_url=url,
                    source_tier=self._source_tier(url),
                    source_type=source.source_type.value if source else SourceType.WEB.value,
                    title=source.title if source else product.product_name,
                    confidence=90 if self._source_tier(url) == 1 else 75,
                    validation_status="VERIFIED" if self._source_tier(url) <= 2 else "PARTIAL",
                )
            )

    async def _replace_category(self, product_id: str, product: ExtractedProduct) -> None:
        await self.session.execute(
            delete(ProductCategory).where(ProductCategory.product_id == product_id)
        )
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
        await self.session.execute(
            delete(ProductImage).where(ProductImage.product_id == product_id)
        )
        fact = product.attributes.get("Image") or product.attributes.get("Image URL")
        if not fact or fact.value == "REJECT":
            return
        self.session.add(
            ProductImage(
                product_id=product_id,
                image_url=fact.value,
                image_local_path="",
                source_url=fact.source or product.source_url,
                source_tier=fact.source_tier
                or self._source_tier(fact.source or product.source_url),
                confidence=fact.confidence,
                verification_status=fact.verification_status.value,
                validation_result=fact.evidence_text,
            )
        )

    async def _upsert_variant(self, product_id: str, product: ExtractedProduct) -> None:
        if product.product_name.lower().endswith(("family", "portfolio")):
            return
        existing = await self.session.execute(
            select(ProductVariant).where(
                ProductVariant.product_id == product_id,
                ProductVariant.variant_name == product.product_name,
            )
        )
        if existing.scalars().first():
            return
        self.session.add(
            ProductVariant(
                product_id=product_id,
                variant_name=product.product_name,
                source_url=product.source_url,
                confidence=product.extraction_evidence_weight,
                verification_status="VERIFIED"
                if product.extraction_evidence_weight >= 80
                else "PARTIAL",
            )
        )

    async def _queue_reviews(self, product_id: str, product: ExtractedProduct) -> None:
        for label, fact in product.attributes.items():
            review_type = ""
            if fact.confidence < 70:
                review_type = "low_confidence_fact"
            if fact.recovery_method == "llm_inferred":
                review_type = "inferred_value"
            if label.lower() in {"image", "image url"} and fact.confidence < 80:
                review_type = "low_confidence_image"
            if not review_type:
                continue
            self.session.add(
                AdminReview(
                    product_id=product_id,
                    review_type=review_type,
                    field_name=label,
                    proposed_value=fact.value,
                    reason=f"{label} requires review for {product.product_name}.",
                )
            )

    async def _replace_recommendation_scores(
        self, product_id: str, product: ExtractedProduct
    ) -> None:
        await self.session.execute(
            delete(ProductRecommendationScore).where(
                ProductRecommendationScore.product_id == product_id
            )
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
        urls = {
            product.source_url,
            *(fact.source for fact in product.attributes.values() if fact.source),
        }
        for url in urls:
            if not url:
                continue
            existing = await self.session.execute(
                select(SourcePage).where(
                    SourcePage.product_id == product_id, SourcePage.source_url == url
                )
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

    async def _attributes_by_product(
        self, product_ids: list[str]
    ) -> dict[str, dict[str, FactValue]]:
        result = await self.session.execute(
            select(ProductAttribute).where(ProductAttribute.product_id.in_(product_ids))
        )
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
        result = await self.session.execute(
            select(SourcePage).where(SourcePage.product_id.in_(product_ids))
        )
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

    async def _missing_fact_count(self, field_name: str) -> int:
        products_result = await self.session.execute(select(Product.id))
        product_ids = [row[0] for row in products_result.all()]
        if not product_ids:
            return 0
        facts_result = await self.session.execute(
            select(ProductFact.product_id).where(
                ProductFact.field_name == field_name, ProductFact.product_id.in_(product_ids)
            )
        )
        with_fact = {row[0] for row in facts_result.all()}
        return len(set(product_ids) - with_fact)

    async def _average_fact_confidence(self) -> float:
        result = await self.session.execute(select(func.avg(ProductFact.confidence)))
        value = result.scalar_one_or_none()
        return round(float(value or 0), 2)

    def _source_tier(self, url: str) -> int:
        lowered = url.lower()
        if any(term in lowered for term in ("vahan", "morth", "icat", "arai", ".gov")):
            return 2
        if any(
            term in lowered
            for term in (
                "cardekho",
                "truckjunction",
                "truck-junction",
                "91trucks",
                "trucksbuses",
                "commercialvehicle",
                "mobilityoutlook",
            )
        ):
            return 3
        if "dealer" in lowered or "distributor" in lowered:
            return 4
        if lowered:
            return 1
        return 0

    def _domain_for(self, name: str) -> str:
        for profile in load_oem_registry():
            if self.aliases.get(profile.name.lower(), profile.name) == name:
                return profile.domains[0] if profile.domains else ""
        return ""

```
