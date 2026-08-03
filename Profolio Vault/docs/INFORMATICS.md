# INFORMATICS.md

**Path:** `docs\INFORMATICS.md`

# DRAF Product Informatics, Graph & Score Formula Specifications

DRAF processes commercial vehicle (CV) specifications through structured informatics rules, graph schema mappings, and multi-axis procurement fit formulas. This document serves as the implementation reference.

## 1. Source Confidence Tiers & Weights

DRAF uses a strictly defined source taxonomy to assign confidence scores and resolve data conflicts.

| Tier | Source Class | Example Domains / URL Patterns | Default Weight |
|---|---|---|---|
| **Tier 1** | Official OEM | press-releases, brochures, tatamotors.com, ashokleyland.com | 95 - 100 |
| **Tier 2** | Government | Vahan Dashboard, MoRTH, ICAT, ARAI, `.gov.in` | 90 |
| **Tier 3** | Commercial CV | Cardekho Trucks, Truck Junction, 91Trucks, TrucksBuses | 73 - 80 |
| **Tier 4** | Dealer | Authorized dealer pages, local dealer price sheets | 65 |
| **Tier 5** | LLM Inference | Gemini/Groq internally generated estimations | 50 - 55 |

## 2. Knowledge Graph Schema

The Knowledge Graph represents the relationships between vehicles, segments, powertrains, and operating contexts.

### Node Types (`VALID_NODE_TYPES`)
* `OEM`: Manufacturer entity (e.g. Tata Motors, Volvo Trucks)
* `Vehicle`: Main commercial vehicle model (e.g. Tata Signa 5530.S)
* `Variant`: Sub-configurations or variants
* `Category`: Vehicle segment (e.g. SCV, LCV, ICV, HCV, Bus, EV)
* `Application`: Intended operational use case (e.g. Last-mile, Tipper)
* `Industry`: Target sector (e.g. E-commerce, Mining, Infrastructure)
* `Powertrain`: Power unit specs (e.g. Battery Electric, Diesel Engine)
* `Competitor`: Directly competing vehicle model names
* `Source`: Provenance node linking to source files and URLs

### Canonical Relationships
```mermaid
graph LR
    OEM -- manufactures / owns --> Vehicle
    Vehicle -- has_variant --> Variant
    Vehicle -- belongs_to --> Category
    Vehicle -- competes_with --> Competitor
    Vehicle -- used_for / supports --> Application
    Vehicle -- serves --> Industry
    Vehicle -- powered_by --> Powertrain
    Vehicle -- has_source --> Source
```

## 3. Conflict Resolution Algorithm

When contradictory values exist for the same field, the `ConflictResolutionAgent` runs a deterministic scoring workflow:

1. **Composite Score:** Each fact receives a score based on `max(source_class_weight, evidence_weight, confidence)`.
2. **Freshness Weighting:** Facts with an `effective_date` receive a timestamp priority.
3. **Validation Status Bonus:** Non-LLM sources receive a `+10` bonus to encourage primary-source data usage.
4. **Stale-Winner Alert:** If the highest-scoring source is stale, and a newer official source lost, DRAF flags a staleness warning.

## 4. Fit & Risk Score Formulas

### Operational Fit Score
$$OperationalFit = 40 \text{ (base)} + 10 \times \text{ResolvedFields} \quad [\text{cap at } 100]$$
* Resolved fields evaluated: `Primary Application`, `Payload`, `GVW/GCW/GTW`, and `Powertrain`.

### Commercial Fit Score
$$CommercialFit = 40 \text{ (base)} + 10 \times \text{ResolvedFields} \quad [\text{cap at } 100]$$
* Resolved fields evaluated: `Price`, `Powertrain`, and `Service Network`.

### Scalability Score
$$Scalability = 40 \text{ (base)} + 15 \text{ (if Range resolved)} + 15 \text{ (if Charging resolved)} + 15 \text{ (if EV/BEV)} + 5 \times \text{UseCases} \quad [\text{cap at } 100]$$
* Use case bonus is capped at `20` (maximum of 4 use cases).

### Risk Score
$$Risk = 20 \text{ (base)} + 15 \times \text{MissingCriticalFields} + 10 \times \text{InferredFields} \quad [\text{cap at } 95]$$
* Critical fields: `Primary Application`, `Payload`, `GVW`, and `Price`.
* Low risk: `< 40` | Medium risk: `[40, 70)` | High risk: `\ge 70`.

### Composite Decision Score
$$DecisionScore = Mean(Operational, Commercial, Scalability, 100 - Risk) - Penalty_{unresolved} - Penalty_{inferred} - Penalty_{blocker}$$
* $Penalty_{unresolved}$: $min(20, \text{len}(unresolved) \times 4)$
* $Penalty_{inferred}$: $min(10, \text{len}(inferred) \times 2)$
* $Penalty_{blocker}$: $15$ penalty applied if any blocker (`Primary Application`, `Payload`, or `GVW`) is unresolved.
* Clamped to $[0, 100]$.

### Trust Score
$$TrustScore = 100 - Penalty_{risk} - \text{len}(inferred) \times 4 - \text{len}(unresolved) \times 6 \quad [\text{min } 10]$$
* $Penalty_{risk}$: $10$ (Low risk), $25$ (Medium risk), or $40$ (High risk).
