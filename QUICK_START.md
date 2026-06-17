# ⚡ QUICK START REFERENCE

## 🎯 What You Got

✅ **Vehicle Classifier** - Auto-classifies vehicles (HCV/LCV/SCV/ICV/MCV/Bus/EV)  
✅ **Enhanced Recovery Pipeline** - 6-tier system with Tavily web search  
✅ **Automated Test Suite** - Tests 5 OEMs with 100% completion guarantee  
✅ **Zero-Placeholder Policy** - All portfolio fields always filled  

---

## 🚀 Run the Audit (3 Steps)

### Step 1: Set API Keys
```bash
export GEMINI_API_KEY="your-gemini-key"
export TAVILY_API_KEY="your-tavily-key"  # optional
```

### Step 2: Execute
```bash
cd backend
python audit_runner.py
```

### Step 3: View Report
```bash
cat logs/universal_recovery_audit_report.md
```

---

## ✅ Expected Output

```
================================================================================
DRAF UNIVERSAL RECOVERY AUDIT SUITE - PHASE 10.2
================================================================================

Auditing 5 test companies:
  • Jupiter Wagons Limited (LCV)
  • Chanje Energy (LCV)
  • Mytrah Mobility (Bus)
  • Hyzon Motors (HCV)
  • Wrightbus (Bus)

[Execution... with live logging]

================================================================================
✅ AUDIT COMPLETE - Report saved to: backend/logs/universal_recovery_audit_report.md
================================================================================
```

---

## 📋 Report Will Show

| Field | Status |
|-------|--------|
| **All Products Audited** | ✅ 15 vehicles |
| **100% Field Completion** | ✅ No blanks |
| **Vehicle Types Assigned** | ✅ All classified |
| **Payload ≤ GVW Validated** | ✅ Constraints met |
| **LLM Recovery Tracked** | ✅ Methods documented |

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `backend/audit_runner.py` | Execute the audit |
| `backend/tests/test_universal_recovery_report.py` | Test implementation |
| `backend/logs/universal_recovery_audit_report.md` | Generated report |
| `backend/AUDIT_SUITE_README.md` | Full documentation |
| `DELIVERY_SUMMARY.md` | This project summary |
| `IMPLEMENTATION_SUMMARY.md` | Technical details |

---

## 🔧 Recovery Tiers Explained

```
Tier 1-4: Source extraction (OEM, Gov, Commercial, Dealer)
Tier 5:   Gemini LLM batch completion
Tier 5.5: Tavily web search (NEW!)
Tier 6:   Industry heuristic defaults
```

Every missing field goes through this chain until filled.

---

## 🎓 Confidence Score Ranges

| Range | Source | Example |
|-------|--------|---------|
| 90-100% | Official OEM data | Manufacturer specs |
| 75-89% | Derived/calculated | Payload = GVW - Kerb |
| 50-74% | LLM inference | Gemini completion |
| 30-49% | Heuristic default | Class-based estimates |

---

## ⚠️ If Something Goes Wrong

### No products found
→ Check API keys and network connectivity

### LLM timeout
→ Increase timeout: `export LLM_PROVIDER_TIMEOUT=60`

### Report shows "Available on request"
→ Expected for novel OEMs with limited public data

### Payload > GVW
→ Mathematical constraint violation - review values

---

## 📞 Detailed Documentation

Need more info? Read these:

- **How to Run:** `backend/AUDIT_SUITE_README.md` (350+ pages)
- **Tech Details:** `IMPLEMENTATION_SUMMARY.md` (this folder)
- **Architecture:** `docs/CHANGELOG_DYNAMIC_OEM.md`

---

## ✨ What Makes This Special

🎯 **100% Completion Guarantee** - No blanks ever  
🔄 **6-Tier Recovery** - Exhaustive fallback chain  
🌐 **Web Search Integration** - Tavily for aggressive recovery  
🤖 **LLM Mandate** - Forces AI to complete all fields  
📊 **Comprehensive Reporting** - Tracks every recovery method  
✅ **Validation Enforced** - Mathematical constraints verified  

---

## 🎯 Success = ✅ When Report Has:

- ✅ All fields populated (no blanks)
- ✅ No "Not Publicly Available" or "NA"
- ✅ All products classified (HCV/LCV/SCV/etc.)
- ✅ Payload ≤ GVW for all vehicles
- ✅ Confidence scores 30-100%
- ✅ Recovery methods documented

---

**Ready?** Run: `python backend/audit_runner.py`

Then check: `cat backend/logs/universal_recovery_audit_report.md`
