# Agent Architecture

See the full inventory in `agent.md`.

## Main Pipeline

```text
QueryRouter
PlannerAgent
SourceDiscoveryService
WebReader / PDFReader
ExtractionAgent
FactValidator
ProductRegistryService
KnowledgeGraphService
HybridRetrievalService
ReportAgent
```

## Portfolio Pipeline

```text
PortfolioIntelligenceService
  -> ProductRegistryService first
  -> shared bootstrap only if registry is empty
  -> missing-field recovery
  -> trust scoring
  -> UpcomingModelAgent
  -> grouped PortfolioReport
  -> PortfolioDocxBuilder
```

## Phase-3 Agents Added Or Formalized

- `ProductRegistryService`: persistent product, fact, source, image, conflict, review, job, and report registry.
- `NavigationDetectorAgent`: detects source/menu/navigation pollution.
- `MenuCleanerAgent`: cleans or rejects polluted field values.
- `ProductValidatorAgent`: rejects non-product rows before storage.
- `ConflictResolutionAgent`: selects accepted facts and records rejected values.
- `UpcomingModelAgent`: extracts only future product candidates from trusted future-product sources.
- `SourceAdapterRegistry`: source-specific extraction framework for OEM, government, commercial, and dealer sources.

## Recommendation Behavior

The report agent now penalizes SCV, LCV, and last-mile products for long-haul fleet operations. Product recommendations should consider use-case fit, payload/GVW, range, charging, powertrain, source confidence, and unresolved procurement risk.

## Current Limits

The agent list is operational plus scaffolded. Several Phase-3 agents are implemented as framework components and need deeper source-specific extraction logic before production coverage targets can be claimed.
