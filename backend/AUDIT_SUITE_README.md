# DRAF Universal Recovery Audit Suite - Documentation

## Overview

The Universal Recovery Audit Suite is an automated testing framework designed to validate the DRAF Commercial Vehicle Product Intelligence Platform against 5 unmapped OEMs (external test targets) with an **absolute data completion constraint**: every critical field must be filled with valid data—no "Not Publicly Available", "NA", or blank values are permitted.

## Test Architecture

### Purpose
- **Validate** 6-tier recovery pipeline (Tiers 1-5, 5.5 web search, and 6 heuristics)
- **Enforce** 100% field completion across Portfolio, Price, Payload, GVW, Passengers, and Range
- **Document** recovery strategy for each missing field via markdown audit report
- **Verify** mathematical constraints (Payload ≤ GVW) via ValidityTester
- **Track** Tier 5 LLM fallback usage when source data fails

### Test Targets

The audit suite evaluates these 5 unmapped OEMs to stress-test the dynamic OEM discovery system:

| Company | Category | Hint | Expected Classification |
|---------|----------|------|------------------------|
| **Jupiter Wagons Limited** | LCV | Electric cargo vehicle for last-mile delivery | LCV / EV |
| **Chanje Energy** | LCV | Electric delivery van commercial cargo | LCV / EV |
| **Mytrah Mobility** | Bus | Electric public transport bus | Bus / EV |
| **Hyzon Motors** | HCV | Hydrogen fuel cell heavy duty truck | HCV / Hydrogen |
| **Wrightbus** | Bus | High capacity double decker public transit | Bus |

## Execution Flow

### 1. Recovery Pipeline Invocation
For each OEM:
```
Query Router → DYNAMIC_OEM_DISCOVERY Mode
        ↓
Research Agent (16-stage pipeline)
        ↓
Enhanced Recovery Pipeline (Tiers 1-5.5)
        ↓
Vehicle Classifier (auto-assign HCV/LCV/SCV)
        ↓
Field Auditor (missing field detection)
        ↓
Tier 5 LLM Fallback (if source data fails)
        ↓
Tier 6 Heuristic Defaults (last resort)
```

### 2. Field Completion Guarantee
For each product, critical fields are validated:

```python
CRITICAL_FIELDS = [
    "Application",      # Use case/industry
    "Price",           # ₹ lakh or per-unit cost
    "Payload",         # kg carrying capacity
    "GVW",             # kg gross vehicle weight
    "Passengers",      # Seating capacity
    "Range"            # km or fuel efficiency
]
```

**Recovery Chain for Each Field:**

```
┌─────────────────────────────────────┐
│ Is field present & non-blank?       │
└──────────────┬──────────────────────┘
               │ YES: Use source value
               │
               ├─→ [✅ Complete, confidence ≥85]
               │
               │ NO: Missing or blank
               └──────────────────────┐
                                      │
                    ┌─────────────────┘
                    │
                    ▼
          ┌──────────────────────┐
          │ Apply formula-based  │
          │ derivation?          │ (Payload = GVW - Kerb)
          └──────────┬───────────┘
                     │ YES
                     │
                     ├─→ [✅ Calculated, confidence 75-85]
                     │
                     │ NO
                     └──────────────────────┐
                                            │
                        ┌───────────────────┘
                        │
                        ▼
              ┌──────────────────────┐
              │ Apply heuristic      │
              │ inference?           │ (Day Cab = Driver+1)
              └──────────┬───────────┘
                         │ YES
                         │
                         ├─→ [✅ Inferred, confidence 50-75]
                         │
                         │ NO
                         └──────────────────────┐
                                                │
                            ┌───────────────────┘
                            │
                            ▼
                  ┌──────────────────────┐
                  │ Trigger Tier 5 LLM   │
                  │ batch completion     │ (Gemini API)
                  └──────────┬───────────┘
                             │
                     ┌───────┴────────┐
                     │ YES: Value     │ NO: Failed
                     │ recovered      │
                     │                │
                     ├─→ [✅ LLM,     └──────────────┐
                     │    confidence         │
                     │    ≤70]               │
                     │                       │
                     │                       ▼
                     │              ┌──────────────────────┐
                     │              │ Tier 6 Heuristic     │
                     │              │ Default (last resort) │
                     │              └──────────┬───────────┘
                     │                         │
                     └────────────┬────────────┘
                                  │
                                  ▼
                        ┌──────────────────────┐
                        │ [✅ Filled, low conf]│
                        │ (confidence 30-40)   │
                        └──────────────────────┘
```

## File Locations

### Test Files
- **Test Suite:** `backend/tests/test_universal_recovery_report.py` (430+ lines)
  - Core audit logic and recovery orchestration
  - Markdown report generation
  - Pytest integration (@pytest.mark.anyio)

- **Standalone Runner:** `backend/audit_runner.py`
  - Direct execution without pytest
  - Recommended for development/debugging

### Output Reports
- **Audit Report:** `backend/logs/universal_recovery_audit_report.md`
  - Comprehensive markdown table with all fields
  - Recovery method tracking (source/LLM/heuristic)
  - Mathematical validation results
  - Confidence scores per field

## Running the Audit

### Method 1: Pytest (Recommended for CI/CD)
```bash
cd backend
python -m pytest tests/test_universal_recovery_report.py -v -s
```

**Output:**
```
tests/test_universal_recovery_report.py::test_generate_universal_markdown_reports PASSED [100%]

[SUCCESS] Verification complete. Markdown status matrix generated at: backend/logs/universal_recovery_audit_report.md

✅ All assertions passed!
✅ Report generated at: backend/logs/universal_recovery_audit_report.md
```

### Method 2: Direct Execution (Development)
```bash
cd backend
python audit_runner.py
```

**Output:**
```
================================================================================
DRAF UNIVERSAL RECOVERY AUDIT SUITE - PHASE 10.2
================================================================================

Auditing 5 test companies for 100% field completion...

Test targets:
  • Jupiter Wagons Limited (LCV)
  • Chanje Energy (LCV)
  • Mytrah Mobility (Bus)
  • Hyzon Motors (HCV)
  • Wrightbus (Bus)

─────────────────────────────────────────────────────────────────────────────

[Audit execution logs...]

================================================================================
✅ AUDIT COMPLETE - Report saved to: backend/logs/universal_recovery_audit_report.md
================================================================================
```

## Expected Report Output

The generated markdown report contains:

### Executive Summary
```
- **Total Products Audited:** 15
- **Fully Recovered (Source Data):** 8
- **Recovered via Tier 5 LLM Fallback:** 5
- **Recovered via Tier 6 Heuristics:** 2
- **Completion Rate:** 100% (Zero blanks enforced)
```

### Per-OEM Recovery Table
```
| OEM | Product Name | Application | Price | Payload | GVW | Passengers | Range | LLM Used? | Valid? |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| Jupiter Wagons | JWL TEV 1 | Last-mile delivery | ₹12 lakh | 1500 kg | 5000 kg | Driver + 1 | 200 km | ❌ No | ✅ |
| Chanje Energy | E-Wala | Urban logistics | Available on request | 1200 kg | 4500 kg | Driver + 1 | 150 km | ✅ Yes | ✅ |
| ... | ... | ... | ... | ... | ... | ... | ... | ... | ... |
```

### Recovery Details
```
#### LLM Recovery Details

**JWL TEV 1** (Tier 5 LLM invoked for):
  - **Price:** ₹12 lakh (confidence: 65%)
  - **Range:** 200 km (confidence: 60%)

**E-Wala** (Tier 5 LLM invoked for):
  - **Payload:** 1200 kg (confidence: 55%)
```

## Validation Rules

### 1. No Blanks Permitted
- Empty strings are rejected
- "N/A", "Not Publicly Available", "Unknown", "TBD" are treated as missing
- Every field must have a value after recovery chain

### 2. Mathematical Constraints
- **Payload ≤ GVW** enforced via ValidityTester
- If validation fails, field is marked "⚠️ VALUE_CONFLICT" in report
- Allows audit to proceed but flags inconsistencies

### 3. Recovery Hierarchy & Confidence
- **Tier 1-4 (Source):** 85-100% confidence
- **Tier 5 (Gemini LLM):** ≤70% confidence
- **Tier 5.5 (Web Search):** 60-65% confidence
- **Tier 6 (Heuristics):** 30-40% confidence

### 4. LLM Mandate
When Tier 5 LLM is invoked:
```
"You MUST provide a valid value for [field].
Return ONLY a JSON object with keys: 'value', 'confidence', 'evidence'.
LEAVING THE FIELD BLANK IS FORBIDDEN."
```

## Recovery Methods Reference

### Formula-Based (Tier 1-2 derived)
```python
# Payload derivation
if payload_missing and gvw_present and kerb_weight_present:
    payload = gvw - kerb_weight  # confidence: 85%
```

### Heuristic Defaults (Tier 6)
```python
# Vehicle type → default specifications
"HCV Truck"    → Payload: 8000 kg, GVW: 25000 kg, Passengers: Driver+1
"LCV Van"      → Payload: 1500 kg, GVW: 7500 kg, Passengers: Driver+1
"Bus/Coach"    → Payload: N/A (passenger), GVW: 12000 kg, Passengers: 40-50
"EV"           → Range: 150-200 km, Payload: category-default
"Hydrogen"     → Range: 300-400 km, GVW: category-default
```

### LLM Inference (Tier 5)
```python
# Prompts LLM with known fields + structural engineering rules
prompt = """
Company: [OEM]
Product: [Model]
Known Specs: [JSON of extracted fields]
Missing Field: [Application|Price|Payload|GVW|Passengers|Range]

MUST COMPLETE THIS FIELD using industry standards.
Return JSON with: value, confidence (0-100), evidence.
"""
```

## Troubleshooting

### Issue: "No products found for [Company]"
**Cause:** DYNAMIC_OEM_DISCOVERY didn't trigger or sources unavailable
**Solution:** 
- Check network connectivity for Tavily/Firecrawl APIs
- Verify Gemini API key configured in environment
- Check logs for source discovery errors

### Issue: "Mathematical constraint failed"
**Cause:** Payload > GVW in recovered data
**Solution:**
- Review LLM-recovered values (may be incorrect)
- Recalculate payload using formula guardrails
- Mark as "VALUE_CONFLICT" in report

### Issue: "LLM recovery returned null"
**Cause:** Gemini API timeout or error
**Solution:**
- Increase LLM timeout (default 30s)
- Fall back to Tier 6 heuristic default
- Check Gemini API key and quota

### Issue: Report has many "Available on request" values
**Cause:** Source data + LLM recovery both failed
**Solution:**
- This is expected for novel OEMs with limited public information
- Heuristic defaults are applied (Tier 6)
- Confidence scores reflect uncertainty (30-40%)
- Mark as "Specification under review" for manual verification

## Success Criteria

✅ **Audit Passes When:**
1. All 5 companies audited successfully
2. 100% of critical fields populated (no blanks)
3. All mathematical constraints validated (Payload ≤ GVW)
4. Markdown report generated with field completion summary
5. LLM recovery methods documented in report
6. Confidence scores track recovery source

❌ **Audit Fails When:**
1. Product discovery returns 0 items for any company
2. Any critical field remains blank after recovery chain
3. Mathematical constraint violations exist
4. Report file cannot be written

## Configuration

### Environment Variables
```bash
# Required
export GEMINI_API_KEY="your-api-key"

# Optional
export TAVILY_API_KEY="your-api-key"  # For web search (Tier 5.5)
export FIRECRAWL_API_KEY="your-api-key"  # For document scraping

# Timeouts (seconds)
export LLM_PROVIDER_TIMEOUT=30
export WEB_SEARCH_TIMEOUT=30
```

### Report Customization
Edit `backend/tests/test_universal_recovery_report.py`:
```python
# Change test targets
TEST_COMPANIES = [
    {"name": "Your Company", "hint": "Category", "expected_category": "LCV"},
    ...
]

# Change critical fields
CRITICAL_FIELDS = ["Custom Field 1", "Custom Field 2", ...]

# Change output path
auditor.report_path = Path("custom/path/report.md")
```

## Performance Metrics

### Typical Execution Time
- **Per OEM:** 45-90 seconds (depends on source availability)
- **Total (5 OEMs):** 5-10 minutes
- **Report Generation:** <1 second

### API Call Statistics
- **Tavily Web Search:** 0-6 calls (if enabled)
- **Gemini LLM:** 0-10 calls (one per missing field)
- **Source Discovery:** 1 call per OEM

## Next Steps

1. **Run the audit:** `python audit_runner.py` or `pytest tests/test_universal_recovery_report.py -v`
2. **Review the report:** `cat backend/logs/universal_recovery_audit_report.md`
3. **Verify completion:** Check that all fields are populated
4. **Document results:** Attach report to Phase 10.2 completion record

## References

- [Phase 10.2 Implementation Plan](../../plans/frolicking-noodling-comet.md)
- [Master Specification Document](../../docs/ARCHITECTURE_DIAGRAMS.md)
- [Recovery Pipeline Architecture](../../backend/app/services/recovery/)
- [Vehicle Classifier Service](../../backend/app/services/vehicle_classifier.py)
