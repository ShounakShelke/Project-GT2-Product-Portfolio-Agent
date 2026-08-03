# pipeline_runner.py

**Path:** `apps\backend\app\ingestion\pipeline_runner.py`

## Imports
- `dataclasses`
- `app.agents.discovery`
- `app.agents.extraction`
- `app.agents.reader`
- `app.agents.validation`
- `app.ingestion.framework`
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.knowledge_graph`
- `app.services.oem_registry`
- `app.services.product_registry`
- `app.services.storage_service`
- `sqlalchemy.ext.asyncio`
- `app.vector.vector_service`

## Classes
- `IngestionRunResult`
- `IngestionPipelineRunner`

## Functions
- `__init__`
- `_targets`

## Source Code
```python
from dataclasses import dataclass

from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.reader import PDFReader, WebReader
from app.agents.validation import FactValidator
from app.ingestion.framework import IngestionFramework
from app.schemas.enums import QueryType, SourceType
from app.schemas.research import QueryPlan
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.oem_registry import alias_map, all_oems
from app.services.product_registry import ProductRegistryService
from app.services.storage_service import StorageService
from sqlalchemy.ext.asyncio import AsyncSession
from app.vector.vector_service import VectorService


@dataclass(frozen=True)
class IngestionRunResult:
    oem: str
    sourcesDiscovered: int
    pagesRead: int
    pdfsRead: int
    productsExtracted: int
    factsExtracted: int
    embeddingsGenerated: int
    graphEntities: int
    graphRelationships: int
    status: str


class IngestionPipelineRunner:
    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session
        self.discovery = SourceDiscoveryService()
        self.web_reader = WebReader()
        self.pdf_reader = PDFReader()
        self.extractor = ExtractionAgent()
        self.validator = FactValidator()
        self.ingestion = IngestionFramework()
        self.storage = StorageService()
        self.vector = VectorService()
        self.graph = KnowledgeGraphService()

    async def run(self, oem: str | None = None) -> list[IngestionRunResult]:
        targets = self._targets(oem)
        results: list[IngestionRunResult] = []
        for target in targets:
            results.append(await self._run_one(target))
        return results

    async def _run_one(self, manufacturer: str) -> IngestionRunResult:
        plan = QueryPlan(
            query=f"Analyze {manufacturer} commercial vehicle portfolio",
            query_type=QueryType.MANUFACTURER_QUERY,
            manufacturers=[manufacturer],
            requestedOems=[manufacturer],
            filters=["configured_oem", "portfolio_analysis"],
        )
        sources = self.discovery.discover(plan)
        documents = []
        for source in sources:
            reader = self.pdf_reader if source.source_type == SourceType.PDF else self.web_reader
            documents.append(await reader.read(source))
        records = self.ingestion.from_documents(documents)
        self.storage.store_documents(documents)
        for record in records:
            self.storage.store_ingestion_record(record)
        products = await self.extractor.extract(plan, documents)
        products = self.validator.validate(products)
        if self.session and products:
            await ProductRegistryService(self.session).upsert_products(products, sources)
        self.storage.store_extractions(products)
        embeddings = 0
        for doc in documents:
            await self.vector.index(doc.source_url, doc.raw_text)
            embeddings += 1 if doc.raw_text.strip() else 0
        entities, relationships = self.graph.build(products)
        status = "extracted" if products else "discovered"
        return IngestionRunResult(
            oem=manufacturer,
            sourcesDiscovered=len(sources),
            pagesRead=sum(1 for source in sources if source.source_type != SourceType.PDF),
            pdfsRead=sum(1 for source in sources if source.source_type == SourceType.PDF),
            productsExtracted=len(products),
            factsExtracted=sum(len(product.attributes) for product in products),
            embeddingsGenerated=embeddings,
            graphEntities=len(entities),
            graphRelationships=len(relationships),
            status=status,
        )

    def _targets(self, oem: str | None) -> list[str]:
        aliases = alias_map()
        if oem:
            key = oem.lower()
            return [aliases.get(key, oem)]
        targets = [aliases.get(row["name"].lower(), row["name"]) for row in all_oems()]
        return list(dict.fromkeys(targets))

```
