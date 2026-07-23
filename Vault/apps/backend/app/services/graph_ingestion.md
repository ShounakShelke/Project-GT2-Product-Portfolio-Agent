# graph_ingestion.py

**Path:** `apps\backend\app\services\graph_ingestion.py`

## Imports
- `csv`
- `hashlib`
- `json`
- `re`
- `dataclasses`
- `pathlib`
- `typing`
- `app.services.graph_repository`

## Classes
- `IngestionResult`
- `GraphIngestionService`

## Functions
- `__init__`
- `build_payload`
- `payload_from_rows`
- `render_cypher`
- `write_cypher`
- `_source_nodes`
- `_features_from_row`
- `_segments`
- `_fuel_from_text`
- `_category_from_row`
- `_id`
- `_clean`
- `_is_non_product`

## Source Code
```python
import csv
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.services.graph_repository import GraphRepository

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TATA_PATH = ROOT / "data" / "sources" / "companies" / "TATA_MOTORS_CV.json"
DEFAULT_COMPANY_PATH = ROOT / "data" / "sources" / "company_product_details.json"


@dataclass(frozen=True)
class IngestionResult:
    products: int
    sources: int
    cypher_path: str | None = None


class GraphIngestionService:
    def __init__(self, repository: GraphRepository | None = None) -> None:
        self.repository = repository or GraphRepository()

    async def ingest_json(
        self, path: str | Path, *, oem: str = "Tata Motors", brand: str = "Tata Motors CV"
    ) -> IngestionResult:
        payload = self.build_payload(path, oem=oem, brand=brand)
        await self.repository.upsert_portfolio(payload)
        return IngestionResult(
            products=len(payload["products"]),
            sources=sum(len(p["sources"]) for p in payload["products"]),
        )

    async def ingest_csv(self, path: str | Path, *, oem: str, brand: str) -> IngestionResult:
        with Path(path).open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        payload = self.payload_from_rows(rows, oem=oem, brand=brand)
        await self.repository.upsert_portfolio(payload)
        return IngestionResult(
            products=len(payload["products"]),
            sources=sum(len(p["sources"]) for p in payload["products"]),
        )

    async def ingest_api(
        self, rows: list[dict[str, Any]], *, oem: str, brand: str
    ) -> IngestionResult:
        payload = self.payload_from_rows(rows, oem=oem, brand=brand)
        await self.repository.upsert_portfolio(payload)
        return IngestionResult(
            products=len(payload["products"]),
            sources=sum(len(p["sources"]) for p in payload["products"]),
        )

    async def ingest_manual_upload(
        self, content: bytes, filename: str, *, oem: str, brand: str
    ) -> IngestionResult:
        suffix = Path(filename).suffix.lower()
        if suffix == ".json":
            rows = json.loads(content.decode("utf-8-sig"))
            payload = self.payload_from_rows(rows, oem=oem, brand=brand)
        elif suffix == ".csv":
            text = content.decode("utf-8-sig").splitlines()
            payload = self.payload_from_rows(list(csv.DictReader(text)), oem=oem, brand=brand)
        else:
            raise ValueError(f"Unsupported upload type: {suffix}")
        await self.repository.upsert_portfolio(payload)
        return IngestionResult(
            products=len(payload["products"]),
            sources=sum(len(p["sources"]) for p in payload["products"]),
        )

    def build_payload(
        self,
        path: str | Path = DEFAULT_TATA_PATH,
        *,
        oem: str = "Tata Motors",
        brand: str = "Tata Motors CV",
    ) -> dict[str, Any]:
        rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        return self.payload_from_rows(rows, oem=oem, brand=brand)

    def payload_from_rows(
        self, rows: list[dict[str, Any]], *, oem: str, brand: str
    ) -> dict[str, Any]:
        products = []
        for row in rows:
            name = self._clean(row.get("name") or row.get("product_name") or row.get("Product"))
            if not name or self._is_non_product(name):
                continue
            application = self._clean(
                row.get("application") or row.get("Application") or row.get("category")
            )
            fuel = self._fuel_from_text(
                " ".join(str(row.get(key, "")) for key in ("range", "fuel", "powertrain", "name"))
            )
            category_name = self._category_from_row(row)
            sources = self._source_nodes(row.get("sources") or row.get("urls") or {})
            brochure_sources = [source for source in sources if source.get("type") == "brochure"]
            product_id = self._id("product", name)
            features = self._features_from_row(row)
            products.append(
                {
                    "product": {
                        "id": product_id,
                        "name": name,
                        "application": application,
                        "category": category_name,
                        "price": self._clean(row.get("price") or row.get("Price")),
                        "payload": self._clean(row.get("payload") or row.get("Payload")),
                        "gvw": self._clean(row.get("gvw") or row.get("GVW")),
                        "passengers": self._clean(row.get("passengers") or row.get("Passengers")),
                        "range": self._clean(row.get("range") or row.get("Range")),
                        "image": self._clean(row.get("image")),
                    },
                    "category": {"id": self._id("category", category_name), "name": category_name}
                    if category_name
                    else None,
                    "fuel_types": [{"id": self._id("fuel", item), "name": item} for item in fuel],
                    "variants": [
                        {
                            "id": self._id("variant", name),
                            "name": name,
                            "price": self._clean(row.get("price")),
                            "payload": self._clean(row.get("payload")),
                            "gvw": self._clean(row.get("gvw")),
                        }
                    ],
                    "features": features,
                    "technologies": [
                        {"id": self._id("technology", item), "name": item} for item in fuel
                    ],
                    "segments": [
                        {"id": self._id("segment", item), "name": item}
                        for item in self._segments(application)
                    ],
                    "regions": [{"id": "region:india", "name": "India"}],
                    "competitors": [],
                    "brochures": [
                        {
                            "id": self._id("brochure", source["url"]),
                            "name": f"{name} brochure",
                            "url": source["url"],
                        }
                        for source in brochure_sources
                    ],
                    "sources": sources,
                }
            )
        return {
            "oem": {"id": self._id("oem", oem), "name": oem},
            "brand": {"id": self._id("brand", brand), "name": brand},
            "products": products,
        }

    def render_cypher(self, payload: dict[str, Any]) -> str:
        return (
            """// Generated Product Portfolio Agent import. Safe to re-run.\n:param portfolio => %s;\n\n%s\n"""
            % (
                json.dumps(payload, ensure_ascii=False, indent=2),
                "CALL {\n  WITH $portfolio AS portfolio\n  MERGE (oem:OEM {id: portfolio.oem.id})\n  SET oem += portfolio.oem, oem.updated_at = datetime()\n  MERGE (brand:Brand {id: portfolio.brand.id})\n  SET brand += portfolio.brand, brand.updated_at = datetime()\n  MERGE (oem)-[:OEM_OWNS_BRAND]->(brand)\n  WITH brand, portfolio\n  UNWIND portfolio.products AS item\n  MERGE (product:Product {id: item.product.id})\n  SET product += item.product, product.updated_at = datetime()\n  MERGE (brand)-[:BRAND_HAS_PRODUCT]->(product)\n  FOREACH (_ IN CASE WHEN item.category IS NULL THEN [] ELSE [1] END | MERGE (category:VehicleCategory {id: item.category.id}) SET category += item.category MERGE (product)-[:PRODUCT_BELONGS_TO_CATEGORY]->(category))\n  FOREACH (variant IN item.variants | MERGE (variantNode:ProductVariant {id: variant.id}) SET variantNode += variant MERGE (product)-[:PRODUCT_HAS_VARIANT]->(variantNode))\n  FOREACH (feature IN item.features | MERGE (featureNode:Feature {id: feature.id}) SET featureNode += feature MERGE (product)-[:PRODUCT_HAS_FEATURE]->(featureNode))\n  FOREACH (technology IN item.technologies | MERGE (technologyNode:Technology {id: technology.id}) SET technologyNode += technology MERGE (product)-[:PRODUCT_USES_TECHNOLOGY]->(technologyNode))\n  FOREACH (fuel IN item.fuel_types | MERGE (fuelNode:FuelType {id: fuel.id}) SET fuelNode += fuel MERGE (product)-[:PRODUCT_USES_TECHNOLOGY {kind: 'fuel_type'}]->(fuelNode))\n  FOREACH (segment IN item.segments | MERGE (segmentNode:MarketSegment {id: segment.id}) SET segmentNode += segment MERGE (product)-[:PRODUCT_TARGETS_SEGMENT]->(segmentNode))\n  FOREACH (region IN item.regions | MERGE (regionNode:Region {id: region.id}) SET regionNode += region MERGE (product)-[:PRODUCT_AVAILABLE_IN]->(regionNode))\n  FOREACH (competitor IN item.competitors | MERGE (competitorNode:Competitor {id: competitor.id}) SET competitorNode += competitor MERGE (product)-[:PRODUCT_COMPETES_WITH]->(competitorNode))\n  FOREACH (brochure IN item.brochures | MERGE (brochureNode:Brochure {id: brochure.id}) SET brochureNode += brochure MERGE (product)-[:PRODUCT_HAS_BROCHURE]->(brochureNode))\n  FOREACH (source IN item.sources | MERGE (sourceNode:Source {id: source.id}) SET sourceNode += source MERGE (sourceNode)-[:SOURCE_VERIFIES_PRODUCT]->(product))\n}\n",
            )
        )

    def write_cypher(
        self, output_path: str | Path, source_path: str | Path = DEFAULT_TATA_PATH
    ) -> IngestionResult:
        payload = self.build_payload(source_path)
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(self.render_cypher(payload), encoding="utf-8")
        return IngestionResult(
            products=len(payload["products"]),
            sources=sum(len(p["sources"]) for p in payload["products"]),
            cypher_path=str(output),
        )

    def _source_nodes(self, raw: Any) -> list[dict[str, str]]:
        sources: list[dict[str, str]] = []
        if isinstance(raw, dict):
            items = raw.items()
        elif isinstance(raw, list):
            items = [("source", item) for item in raw]
        else:
            items = []
        for label, value in items:
            url = self._clean(value)
            if not url:
                continue
            source_type = (
                "brochure"
                if "brochure" in str(label).lower() or url.lower().endswith(".pdf")
                else "official"
            )
            sources.append(
                {"id": self._id("source", url), "name": str(label), "url": url, "type": source_type}
            )
        return sources

    def _features_from_row(self, row: dict[str, Any]) -> list[dict[str, str]]:
        fields = ("payload", "gvw", "passengers", "range", "price")
        features = []
        for field in fields:
            value = self._clean(row.get(field))
            if value:
                features.append(
                    {
                        "id": self._id("feature", f"{field}:{value}"),
                        "name": field.title(),
                        "value": value,
                    }
                )
        return features

    def _segments(self, application: str) -> list[str]:
        if not application:
            return ["Commercial Vehicles"]
        return [part.strip().title() for part in re.split(r",|/|&", application) if part.strip()][
            :4
        ]

    def _fuel_from_text(self, text: str) -> list[str]:
        matches = []
        for fuel in ("Electric", "Diesel", "CNG", "Petrol", "Hydrogen", "LNG"):
            if fuel.lower() in text.lower():
                matches.append(fuel)
        return matches or ["Unspecified"]

    def _category_from_row(self, row: dict[str, Any]) -> str:
        text = " ".join(
            str(row.get(key, "")) for key in ("name", "category", "application")
        ).lower()
        if "bus" in text:
            return "BUS"
        if "ace" in text or "intra" in text:
            return "SCV"
        if "yodha" in text or "pickup" in text:
            return "LCV"
        if "prima" in text or "signa" in text:
            return "HCV"
        if "winger" in text or "van" in text:
            return "VAN"
        return self._clean(row.get("category")) or "OTHER"

    def _id(self, label: str, value: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:80]
        digest = hashlib.sha1(value.encode("utf-8")).hexdigest()[:8]
        return f"{label}:{slug or digest}"

    def _clean(self, value: Any) -> str:
        return str(value or "").strip()

    def _is_non_product(self, name: str) -> bool:
        lowered = name.lower()
        return any(
            token in lowered
            for token in ("official technology/blogs", "trucksdekho:", "dealership locator")
        )

```
