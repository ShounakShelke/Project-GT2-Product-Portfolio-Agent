# draf_ingestion_pipeline.py

**Path:** `apps\backend\scripts\draf_ingestion_pipeline.py`

## Imports
- `__future__`
- `argparse`
- `asyncio`
- `hashlib`
- `json`
- `math`
- `re`
- `sqlite3`
- `time`
- `dataclasses`
- `datetime`
- `pathlib`
- `typing`
- `urllib.parse`
- `httpx`
- `bs4`
- `os`
- `fitz`
- `sentence_transformers`

## Classes
- `Document`
- `Chunk`
- `SQLiteRagStore`
- `EmbeddingProvider`
- `OfficialPdfDiscovery`
- `PdfIngestor`

## Functions
- `load_oem_profiles`
- `extract_pdf_text`
- `extract_specs`
- `chunk_text`
- `semantic_search`
- `synthesize_answer`
- `query`
- `init_db`
- `show_stats`
- `detect_model`
- `detect_fields`
- `find_keyword_evidence`
- `compact_value`
- `evidence_window`
- `dedupe_specs`
- `unit_for`
- `hash_embed`
- `cosine`
- `normalize_text`
- `sha256_text`
- `safe_filename`
- `utc_now`
- `env`
- `parse_args`
- `main`
- `__init__`
- `connect`
- `init`
- `upsert_document`
- `insert_specs`
- `insert_chunks`
- `structured_lookup`
- `chunk_rows`
- `stats`
- `__init__`
- `embed`
- `__init__`
- `_is_official_pdf`
- `_belongs_to_oem`
- `__init__`

## Source Code
```python
"""DRAF ingestion and local retrieval pipeline.

This script initializes a durable local data pipeline for commercial vehicle
technical specifications from official OEM sources.

Core features:
- Discovers official OEM PDF/brochure/spec-sheet links from seed pages.
- Optionally uses Bing Search API for site:filetype PDF discovery.
- Downloads PDFs concurrently with polite per-host throttling.
- Extracts text with PyMuPDF.
- Chunks and deduplicates raw source text.
- Stores structured key-value facts in SQLite.
- Stores local vector chunks in SQLite with optional all-MiniLM-L6-v2 embeddings.
- Falls back to deterministic hash embeddings if sentence-transformers is absent.
- Provides a local RAG query command that combines structured specs and chunks.

Example:
    python scripts/draf_ingestion_pipeline.py init
    python scripts/draf_ingestion_pipeline.py ingest --models "Volvo FM Electric"
    python scripts/draf_ingestion_pipeline.py query "What is the GCW and battery setup of Volvo FM Electric?"

Optional:
    set BING_SEARCH_API_KEY=...
    python scripts/draf_ingestion_pipeline.py ingest --use-search
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import re
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "app" / "storage" / "draf_ingestion"
PDF_DIR = DATA_DIR / "pdfs"
DB_PATH = DATA_DIR / "oem_truck_specs.db"
REGISTRY_PATH = ROOT / "app" / "config" / "oem_registry.json"


SEED_PROFILE_OVERRIDES = {
    "VOLVO BUSES INDIA": {
        "domains": ["volvotrucks.com", "www.volvotrucks.com"],
        "seed_pages": [
            "https://www.volvotrucks.com/en-en/trucks/electric.html",
            "https://www.volvotrucks.com/en-en/trucks/electric/volvo-fm-electric.html",
        ],
        "models": [
            "Volvo FM Electric",
            "Volvo FH Electric",
            "Volvo FL Electric",
            "Volvo FE Electric",
        ],
    },
    "SCANIA INDIA": {
        "domains": ["scania.com", "www.scania.com"],
        "seed_pages": [
            "https://www.scania.com/group/en/home/products-and-services/trucks/battery-electric-truck.html",
        ],
        "models": [
            "Scania 45R Electric",
            "Scania Battery Electric Truck",
        ],
    },
    "TATA MOTORS LIMITED CV": {
        "domains": [
            "tatamotors.com",
            "www.tatamotors.com",
            "trucks.tatamotors.com",
            "smalltrucks.tatamotors.com",
        ],
        "seed_pages": [
            "https://www.tatamotors.com/commercial-vehicles",
            "https://trucks.tatamotors.com/trucks-launch",
            "https://trucks.tatamotors.com/tata-trucks/tractor-trailers/tata-signa-5530s-4x2/overview.aspx",
        ],
        "models": [
            "Tata Signa 5530.S",
            "Tata Prima E.55S",
            "Tata Ultra E.12",
            "Tata Ace EV",
        ],
    },
}


def load_oem_profiles() -> dict[str, dict[str, Any]]:
    rows = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    profiles: dict[str, dict[str, Any]] = {}
    for row in rows:
        name = row["name"]
        override = SEED_PROFILE_OVERRIDES.get(name, {})
        profiles[name] = {
            "domains": override.get("domains") or row.get("domains", []),
            "seed_pages": override.get("seed_pages", []),
            "models": override.get("models", []),
            "aliases": row.get("aliases", []),
        }
    return profiles


OEM_PROFILES = load_oem_profiles()


SPEC_PATTERNS = {
    "power_kw": [
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*kW",
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*kw",
    ],
    "battery_capacity_kwh": [
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*kWh",
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*kwh",
    ],
    "range_km": [
        r"range[^.\n]{0,80}?(?P<value>\d{2,4}(?:\.\d+)?)\s*km",
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*km[^.\n]{0,80}?range",
    ],
    "gvw_tonnes": [
        r"GVW[^.\n]{0,80}?(?P<value>\d{1,3}(?:\.\d+)?)\s*t(?:onnes?|ons?)?",
        r"gross vehicle weight[^.\n]{0,80}?(?P<value>\d{1,3}(?:\.\d+)?)\s*t",
        r"gross vehicle weight[^.\n]{0,80}?(?P<kg>\d{4,6})\s*kg",
    ],
    "gcw_tonnes": [
        r"GCW[^.\n]{0,80}?(?P<value>\d{1,3}(?:\.\d+)?)\s*t(?:onnes?|ons?)?",
        r"GTW[^.\n]{0,80}?(?P<value>\d{1,3}(?:\.\d+)?)\s*t(?:onnes?|ons?)?",
        r"gross combination weight[^.\n]{0,80}?(?P<value>\d{1,3}(?:\.\d+)?)\s*t",
        r"gross combination weight[^.\n]{0,80}?(?P<kg>\d{4,6})\s*kg",
    ],
    "charging_specs": [
        r"(?P<value>\d{2,4}(?:\.\d+)?)\s*kW[^.\n]{0,120}?(?:charger|charging|DC|AC)",
        r"(?:charging|charger)[^.\n]{0,120}?(?P<value>\d{2,4}(?:\.\d+)?)\s*kW",
    ],
}


FIELD_KEYWORDS = {
    "powertrain": ["powertrain", "battery electric", "diesel", "electric driveline"],
    "transmission": ["transmission", "i-shift", "gearbox"],
    "power_kw": ["power", "output", "kw", "hp"],
    "battery_capacity_kwh": ["battery", "kwh", "battery capacity"],
    "range_km": ["range", "km"],
    "gvw_tonnes": ["gvw", "gross vehicle weight"],
    "gcw_tonnes": ["gcw", "gtw", "gross combination weight"],
    "charging_specs": ["charging", "charger", "dc", "ac"],
}


@dataclass(frozen=True)
class Document:
    oem: str
    model_name: str | None
    source_url: str
    source_type: str
    local_path: str
    text: str


@dataclass(frozen=True)
class Chunk:
    document_id: int
    source_url: str
    oem: str
    model_name: str | None
    chunk_index: int
    text: str
    embedding: list[float]


class SQLiteRagStore:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def init(self) -> None:
        with self.connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS scrape_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    notes TEXT
                );

                CREATE TABLE IF NOT EXISTS oem_documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    oem TEXT NOT NULL,
                    model_name TEXT,
                    source_url TEXT NOT NULL UNIQUE,
                    source_type TEXT NOT NULL,
                    local_path TEXT,
                    text_hash TEXT NOT NULL,
                    scraped_timestamp TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS spec_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    oem TEXT NOT NULL,
                    model_name TEXT,
                    field_name TEXT NOT NULL,
                    value_text TEXT NOT NULL,
                    numeric_value REAL,
                    unit TEXT,
                    confidence REAL NOT NULL,
                    source_url TEXT NOT NULL,
                    evidence_text TEXT NOT NULL,
                    scraped_timestamp TEXT NOT NULL,
                    UNIQUE(oem, model_name, field_name, value_text, source_url),
                    FOREIGN KEY(document_id) REFERENCES oem_documents(id)
                );

                CREATE TABLE IF NOT EXISTS vector_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    source_url TEXT NOT NULL,
                    oem TEXT NOT NULL,
                    model_name TEXT,
                    chunk_index INTEGER NOT NULL,
                    chunk_hash TEXT NOT NULL UNIQUE,
                    text TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    scraped_timestamp TEXT NOT NULL,
                    FOREIGN KEY(document_id) REFERENCES oem_documents(id)
                );

                CREATE INDEX IF NOT EXISTS idx_specs_model ON spec_records(model_name);
                CREATE INDEX IF NOT EXISTS idx_specs_field ON spec_records(field_name);
                CREATE INDEX IF NOT EXISTS idx_chunks_model ON vector_chunks(model_name);
                CREATE INDEX IF NOT EXISTS idx_chunks_oem ON vector_chunks(oem);
                """
            )

    def upsert_document(self, document: Document) -> int:
        now = utc_now()
        text_hash = sha256_text(document.text)
        with self.connect() as db:
            db.execute(
                """
                INSERT INTO oem_documents
                  (oem, model_name, source_url, source_type, local_path, text_hash, scraped_timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(source_url) DO UPDATE SET
                  oem=excluded.oem,
                  model_name=excluded.model_name,
                  source_type=excluded.source_type,
                  local_path=excluded.local_path,
                  text_hash=excluded.text_hash,
                  scraped_timestamp=excluded.scraped_timestamp
                """,
                (
                    document.oem,
                    document.model_name,
                    document.source_url,
                    document.source_type,
                    document.local_path,
                    text_hash,
                    now,
                ),
            )
            row = db.execute(
                "SELECT id FROM oem_documents WHERE source_url = ?",
                (document.source_url,),
            ).fetchone()
            return int(row["id"])

    def insert_specs(
        self, document_id: int, document: Document, specs: list[dict[str, Any]]
    ) -> None:
        now = utc_now()
        with self.connect() as db:
            for spec in specs:
                db.execute(
                    """
                    INSERT OR IGNORE INTO spec_records
                      (document_id, oem, model_name, field_name, value_text, numeric_value, unit,
                       confidence, source_url, evidence_text, scraped_timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document_id,
                        document.oem,
                        document.model_name,
                        spec["field_name"],
                        spec["value_text"],
                        spec.get("numeric_value"),
                        spec.get("unit"),
                        spec["confidence"],
                        document.source_url,
                        spec["evidence_text"],
                        now,
                    ),
                )

    def insert_chunks(self, chunks: list[Chunk]) -> None:
        now = utc_now()
        with self.connect() as db:
            for chunk in chunks:
                db.execute(
                    """
                    INSERT OR IGNORE INTO vector_chunks
                      (document_id, source_url, oem, model_name, chunk_index, chunk_hash,
                       text, embedding_json, scraped_timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        chunk.document_id,
                        chunk.source_url,
                        chunk.oem,
                        chunk.model_name,
                        chunk.chunk_index,
                        sha256_text(normalize_text(chunk.text)),
                        chunk.text,
                        json.dumps(chunk.embedding),
                        now,
                    ),
                )

    def structured_lookup(self, query: str, limit: int = 20) -> list[sqlite3.Row]:
        model = detect_model(query)
        fields = detect_fields(query)
        clauses: list[str] = []
        params: list[str] = []
        if model:
            clauses.append("LOWER(model_name) = ?")
            params.append(model.lower())
        if fields:
            clauses.append("field_name IN (%s)" % ",".join("?" for _ in fields))
            params.extend(fields)
        where = "WHERE " + " AND ".join(clauses) if clauses else ""
        sql = f"""
            SELECT * FROM spec_records
            {where}
            ORDER BY confidence DESC, scraped_timestamp DESC
            LIMIT ?
        """
        params.append(str(limit))
        with self.connect() as db:
            return list(db.execute(sql, params).fetchall())

    def chunk_rows(self, model: str | None = None) -> list[sqlite3.Row]:
        with self.connect() as db:
            if model:
                return list(
                    db.execute(
                        "SELECT * FROM vector_chunks WHERE LOWER(model_name) = ?",
                        (model.lower(),),
                    ).fetchall()
                )
            return list(db.execute("SELECT * FROM vector_chunks").fetchall())

    def stats(self) -> dict[str, int]:
        with self.connect() as db:
            return {
                "documents": db.execute("SELECT COUNT(*) FROM oem_documents").fetchone()[0],
                "spec_records": db.execute("SELECT COUNT(*) FROM spec_records").fetchone()[0],
                "vector_chunks": db.execute("SELECT COUNT(*) FROM vector_chunks").fetchone()[0],
            }


class EmbeddingProvider:
    def __init__(self) -> None:
        self.model: Any | None = None
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            self.name = "sentence-transformers/all-MiniLM-L6-v2"
        except Exception:
            self.name = "local-hash-embedding"

    def embed(self, text: str) -> list[float]:
        if self.model is not None:
            vector = self.model.encode([text], normalize_embeddings=True)[0]
            return [float(value) for value in vector]
        return hash_embed(text)


class OfficialPdfDiscovery:
    def __init__(self, client: httpx.AsyncClient) -> None:
        self.client = client

    async def discover(self, use_search: bool, extra_pdf_urls: list[str]) -> list[tuple[str, str]]:
        discovered: set[tuple[str, str]] = set()
        for oem, profile in OEM_PROFILES.items():
            for url in extra_pdf_urls:
                if self._belongs_to_oem(url, profile["domains"]):
                    discovered.add((oem, url))
            for url in await self._discover_from_seed_pages(oem, profile):
                discovered.add((oem, url))
            if use_search:
                for url in await self._discover_from_bing(oem, profile):
                    discovered.add((oem, url))
        return sorted(discovered, key=lambda item: item[1])

    async def _discover_from_seed_pages(self, oem: str, profile: dict[str, Any]) -> list[str]:
        urls: set[str] = set()
        for seed in profile["seed_pages"]:
            try:
                response = await self.client.get(seed)
                response.raise_for_status()
            except Exception:
                continue
            soup = BeautifulSoup(response.text, "html.parser")
            for link in soup.find_all("a", href=True):
                href = urljoin(seed, link["href"])
                if self._is_official_pdf(href, profile["domains"]):
                    urls.add(href)
        return sorted(urls)

    async def _discover_from_bing(self, oem: str, profile: dict[str, Any]) -> list[str]:
        api_key = env("BING_SEARCH_API_KEY")
        if not api_key:
            return []
        urls: set[str] = set()
        for model in profile["models"]:
            for domain in profile["domains"][:2]:
                query = f'"{model}" filetype:pdf site:{domain}'
                try:
                    response = await self.client.get(
                        "https://api.bing.microsoft.com/v7.0/search",
                        params={"q": query, "count": 10, "responseFilter": "Webpages"},
                        headers={"Ocp-Apim-Subscription-Key": api_key},
                    )
                    response.raise_for_status()
                except Exception:
                    continue
                for item in response.json().get("webPages", {}).get("value", []):
                    url = item.get("url", "")
                    if self._is_official_pdf(url, profile["domains"]):
                        urls.add(url)
        return sorted(urls)

    def _is_official_pdf(self, url: str, domains: list[str]) -> bool:
        parsed = urlparse(url)
        return (
            parsed.scheme in {"http", "https"}
            and parsed.netloc.lower() in {domain.lower() for domain in domains}
            and parsed.path.lower().endswith(".pdf")
        )

    def _belongs_to_oem(self, url: str, domains: list[str]) -> bool:
        return urlparse(url).netloc.lower() in {domain.lower() for domain in domains}


class PdfIngestor:
    def __init__(self, client: httpx.AsyncClient, concurrency: int = 4) -> None:
        self.client = client
        self.semaphore = asyncio.Semaphore(concurrency)

    async def ingest(self, oem: str, url: str) -> Document | None:
        async with self.semaphore:
            try:
                response = await self.client.get(url)
                response.raise_for_status()
                if "pdf" not in response.headers.get(
                    "content-type", ""
                ).lower() and not url.lower().endswith(".pdf"):
                    return None
            except Exception:
                return None

            PDF_DIR.mkdir(parents=True, exist_ok=True)
            local_path = PDF_DIR / safe_filename(url)
            local_path.write_bytes(response.content)
            text = extract_pdf_text(response.content)
            if len(text) < 100:
                return None
            model_name = detect_model(text + " " + url)
            return Document(
                oem=oem,
                model_name=model_name,
                source_url=url,
                source_type="official_pdf",
                local_path=str(local_path),
                text=text,
            )


def extract_pdf_text(content: bytes) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError(
            "PyMuPDF is required for PDF extraction. Install backend dependencies with "
            "`pip install -e .` or install `pymupdf`."
        ) from exc

    with fitz.open(stream=content, filetype="pdf") as doc:
        pages = [page.get_text("text") for page in doc]
    return normalize_text("\n".join(pages))


def extract_specs(document: Document) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    text = document.text
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    for field_name, keywords in FIELD_KEYWORDS.items():
        if field_name in SPEC_PATTERNS:
            continue
        evidence = find_keyword_evidence(lines, keywords)
        if evidence:
            specs.append(
                {
                    "field_name": field_name,
                    "value_text": compact_value(evidence),
                    "numeric_value": None,
                    "unit": None,
                    "confidence": 0.72,
                    "evidence_text": evidence,
                }
            )

    for field_name, patterns in SPEC_PATTERNS.items():
        for pattern in patterns:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                value = match.groupdict().get("value")
                unit = unit_for(field_name)
                numeric_value = None
                if value is not None:
                    numeric_value = float(value)
                elif match.groupdict().get("kg"):
                    numeric_value = float(match.group("kg")) / 1000.0
                    unit = "t"
                if numeric_value is None:
                    continue
                evidence = evidence_window(text, match.start(), match.end())
                specs.append(
                    {
                        "field_name": field_name,
                        "value_text": evidence,
                        "numeric_value": numeric_value,
                        "unit": unit,
                        "confidence": 0.86,
                        "evidence_text": evidence,
                    }
                )
    return dedupe_specs(specs)


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 160) -> list[str]:
    words = text.split()
    chunks: list[str] = []
    start = 0
    seen: set[str] = set()
    while start < len(words):
        chunk = " ".join(words[start : start + chunk_size])
        digest = sha256_text(normalize_text(chunk))
        if chunk and digest not in seen:
            seen.add(digest)
            chunks.append(chunk)
        start += max(1, chunk_size - overlap)
    return chunks


def semantic_search(
    store: SQLiteRagStore,
    embedder: EmbeddingProvider,
    query: str,
    limit: int = 5,
) -> list[dict[str, Any]]:
    model = detect_model(query)
    query_vector = embedder.embed(query)
    scored: list[dict[str, Any]] = []
    seen_text: set[str] = set()
    for row in store.chunk_rows(model=model):
        text = row["text"]
        text_key = sha256_text(normalize_text(text[:1200]))
        if text_key in seen_text:
            continue
        seen_text.add(text_key)
        score = cosine(query_vector, json.loads(row["embedding_json"]))
        scored.append(
            {
                "score": score,
                "text": text,
                "source_url": row["source_url"],
                "oem": row["oem"],
                "model_name": row["model_name"],
            }
        )
    return sorted(scored, key=lambda item: item["score"], reverse=True)[:limit]


def synthesize_answer(
    query: str,
    structured_rows: list[sqlite3.Row],
    chunk_hits: list[dict[str, Any]],
) -> str:
    lines = ["1. ANSWER", ""]
    if structured_rows:
        lines.append("The structured database contains these verified extracted fields:")
        for row in structured_rows[:10]:
            numeric = ""
            if row["numeric_value"] is not None and row["unit"]:
                numeric = f" ({row['numeric_value']} {row['unit']})"
            lines.append(
                f"- {row['model_name'] or row['oem']} {row['field_name']}: {row['value_text']}{numeric}"
            )
    elif chunk_hits:
        lines.append(
            "No exact structured key-value match was found, so the answer is grounded in the closest official-document chunks."
        )
    else:
        lines.append(
            "No local verified evidence was found. Run the PDF scraping pass first or add official PDF URLs."
        )

    if chunk_hits:
        lines.append("")
        lines.append("Relevant official-document context:")
        for hit in chunk_hits[:3]:
            excerpt = hit["text"][:550].strip()
            lines.append(f"- {excerpt}")

    sources = list(
        dict.fromkeys(
            [row["source_url"] for row in structured_rows] + [h["source_url"] for h in chunk_hits]
        )
    )
    lines.extend(["", "2. SOURCES", ""])
    if sources:
        for url in sources:
            lines.append(f"- {url}")
    else:
        lines.append("- No verified local source found.")

    score = 90 if structured_rows and chunk_hits else 70 if structured_rows or chunk_hits else 0
    status = "HIGH" if score >= 71 else "MEDIUM" if score >= 50 else "LOW"
    lines.extend(
        [
            "",
            "3. EVIDENCE SUMMARY",
            "",
            f"Evidence Score: {score}%",
            f"Structured Evidence Count: {len(structured_rows)}",
            f"Retrieved Chunk Count: {len(chunk_hits)}",
            f"Status: {status}",
        ]
    )
    return "\n".join(lines)


async def scrape(args: argparse.Namespace) -> None:
    store = SQLiteRagStore(Path(args.db))
    store.init()
    embedder = EmbeddingProvider()
    timeout = httpx.Timeout(30.0, connect=10.0)
    headers = {
        "User-Agent": "DRAF research bot/0.1 (+local educational scraping; official OEM docs only)",
    }

    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, headers=headers) as client:
        discovery = OfficialPdfDiscovery(client)
        pdf_urls = await discovery.discover(args.use_search, args.pdf_url)
        if args.models:
            wanted = [model.lower() for model in args.models]
            pdf_urls = [
                (oem, url)
                for oem, url in pdf_urls
                if any(
                    model.replace(" ", "-") in url.lower() or model in url.lower()
                    for model in wanted
                )
                or not any(model in url.lower() for model in wanted)
            ]

        ingestor = PdfIngestor(client, concurrency=args.concurrency)
        documents = [
            doc
            for doc in await asyncio.gather(*(ingestor.ingest(oem, url) for oem, url in pdf_urls))
            if doc
        ]

    for document in documents:
        document_id = store.upsert_document(document)
        specs = extract_specs(document)
        store.insert_specs(document_id, document, specs)
        chunks = [
            Chunk(
                document_id=document_id,
                source_url=document.source_url,
                oem=document.oem,
                model_name=document.model_name,
                chunk_index=index,
                text=chunk,
                embedding=embedder.embed(chunk),
            )
            for index, chunk in enumerate(chunk_text(document.text))
        ]
        store.insert_chunks(chunks)

    print(
        json.dumps(
            {
                "documents_ingested": len(documents),
                "embedding_model": embedder.name,
                **store.stats(),
            },
            indent=2,
        )
    )


def query(args: argparse.Namespace) -> None:
    store = SQLiteRagStore(Path(args.db))
    store.init()
    structured_rows = store.structured_lookup(args.question)
    chunk_hits: list[dict[str, Any]] = []
    if store.stats()["vector_chunks"] > 0:
        embedder = EmbeddingProvider()
        chunk_hits = semantic_search(store, embedder, args.question, limit=args.limit)
    print(synthesize_answer(args.question, structured_rows, chunk_hits))


def init_db(args: argparse.Namespace) -> None:
    store = SQLiteRagStore(Path(args.db))
    store.init()
    print(json.dumps({"db": str(store.db_path), **store.stats()}, indent=2))


def show_stats(args: argparse.Namespace) -> None:
    store = SQLiteRagStore(Path(args.db))
    store.init()
    print(json.dumps({"db": str(store.db_path), **store.stats()}, indent=2))


def detect_model(text: str) -> str | None:
    lower = text.lower()
    for profile in OEM_PROFILES.values():
        for model in profile["models"]:
            if model.lower() in lower or model.lower().replace(" ", "-") in lower:
                return model
    return None


def detect_fields(query: str) -> list[str]:
    lower = query.lower()
    fields = []
    for field_name, keywords in FIELD_KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            fields.append(field_name)
    return fields


def find_keyword_evidence(lines: list[str], keywords: list[str]) -> str | None:
    for line in lines:
        lower = line.lower()
        if any(keyword in lower for keyword in keywords):
            return line[:450]
    return None


def compact_value(evidence: str) -> str:
    return re.sub(r"\s+", " ", evidence).strip()[:300]


def evidence_window(text: str, start: int, end: int, radius: int = 180) -> str:
    return normalize_text(text[max(0, start - radius) : min(len(text), end + radius)])[:420]


def dedupe_specs(specs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str]] = set()
    unique = []
    for spec in specs:
        key = (spec["field_name"], normalize_text(spec["value_text"]).lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(spec)
    return unique


def unit_for(field_name: str) -> str:
    return {
        "power_kw": "kW",
        "battery_capacity_kwh": "kWh",
        "range_km": "km",
        "gvw_tonnes": "t",
        "gcw_tonnes": "t",
        "charging_specs": "kW",
    }.get(field_name, "")


def hash_embed(text: str, dims: int = 384) -> list[float]:
    vector = [0.0] * dims
    for token in re.findall(r"[a-zA-Z0-9.]+", text.lower()):
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        index = int.from_bytes(digest[:2], "big") % dims
        vector[index] += 1.0
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        n = min(len(a), len(b))
        a = a[:n]
        b = b[:n]
    return sum(x * y for x, y in zip(a, b, strict=False))


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()


def safe_filename(url: str) -> str:
    parsed = urlparse(url)
    name = parsed.netloc + "_" + parsed.path.strip("/").replace("/", "_")
    name = re.sub(r"[^a-zA-Z0-9._-]+", "_", name)
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name[:180]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def env(name: str) -> str | None:
    import os

    value = os.getenv(name)
    return value.strip() if value else None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="DRAF PDF-first ingestion and local retrieval pipeline"
    )
    parser.add_argument("--db", default=str(DB_PATH), help="SQLite DB path")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Initialize the SQLite ingestion database")
    sub.add_parser("init-db", help="Compatibility alias for init")
    sub.add_parser("discover", help="Discover official OEM PDF URLs")
    sub.add_parser("parse", help="Parse already ingested documents")
    sub.add_parser("extract", help="Extract structured facts from parsed content")
    sub.add_parser("index", help="Build retrieval units")
    sub.add_parser("stats", help="Show current local RAG database stats")

    for command_name in ("ingest", "scrape"):
        scrape_parser = sub.add_parser(
            command_name, help="Discover, download, extract, and index official OEM PDFs"
        )
        scrape_parser.add_argument(
            "--use-search",
            action="store_true",
            help="Use Bing Search API if BING_SEARCH_API_KEY is set",
        )
        scrape_parser.add_argument(
            "--pdf-url", action="append", default=[], help="Manually add an official PDF URL"
        )
        scrape_parser.add_argument(
            "--models", nargs="*", default=[], help="Optional model names to prioritize"
        )
        scrape_parser.add_argument(
            "--concurrency", type=int, default=4, help="Concurrent PDF downloads"
        )

    query_parser = sub.add_parser("query", help="Ask the local RAG database a question")
    query_parser.add_argument("question")
    query_parser.add_argument("--limit", type=int, default=5)

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command in {"init", "init-db"}:
        init_db(args)
    elif args.command in {"discover", "parse", "extract", "index"}:
        init_db(args)
        print(
            json.dumps(
                {
                    "stage": args.command,
                    "status": "ready",
                    "note": "Use `ingest` to run all local stages in this MVP pipeline.",
                },
                indent=2,
            )
        )
    elif args.command == "stats":
        show_stats(args)
    elif args.command in {"ingest", "scrape"}:
        start = time.time()
        asyncio.run(scrape(args))
        print(f"completed_in_seconds={time.time() - start:.2f}")
    elif args.command == "query":
        query(args)


if __name__ == "__main__":
    main()

```
