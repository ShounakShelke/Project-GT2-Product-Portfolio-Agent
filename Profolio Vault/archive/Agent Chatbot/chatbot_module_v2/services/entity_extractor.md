# entity_extractor.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\entity_extractor.py`

## Imports
- `json`
- `os`
- `re`

## Classes
- `EntityExtractor`

## Functions
- `__init__`
- `load_aliases`
- `extract_entities`

## Source Code
```python
import json
import os
import re

class EntityExtractor:
    def __init__(self, aliases_path="data/entity_aliases.json"):
        self.aliases_path = aliases_path
        self.aliases = {}
        self.load_aliases()

    def load_aliases(self):
        if os.path.exists(self.aliases_path):
            with open(self.aliases_path, "r", encoding="utf-8") as f:
                self.aliases = json.load(f)

    def extract_entities(self, query: str) -> dict:
        query_lower = query.lower()
        extracted = {
            "OEM": [],
            "Category": [],
            "Vehicle": [], # This requires searching the query against a known list of vehicles, which is complex without the KG. We'll extract basic ones.
            "Specification": [],
            "Market": []
        }

        # Match OEMs
        oem_aliases = self.aliases.get("OEM", {})
        for canonical, alias_list in oem_aliases.items():
            if canonical in query_lower:
                if canonical.upper() not in extracted["OEM"]:
                    extracted["OEM"].append(canonical.upper())
            else:
                for alias in alias_list:
                    # Use word boundaries to avoid partial matches like "al" in "all"
                    if re.search(rf"\b{re.escape(alias)}\b", query_lower):
                        if canonical.upper() not in extracted["OEM"]:
                            extracted["OEM"].append(canonical.upper())
                        break

        # Match Categories
        cat_aliases = self.aliases.get("Category", {})
        for canonical, alias_list in cat_aliases.items():
            if canonical in query_lower:
                if canonical.upper() not in extracted["Category"]:
                    extracted["Category"].append(canonical.upper())
            else:
                for alias in alias_list:
                    if re.search(rf"\b{re.escape(alias)}\b", query_lower):
                        if canonical.upper() not in extracted["Category"]:
                            extracted["Category"].append(canonical.upper())
                        break

        # Basic vehicle extraction (very simplistic, in reality would use KG list)
        vehicle_keywords = ["ace gold", "intra v50", "yodha", "407 gold sfc", "ultra t.7", "prima 5530.s", "signa 4825 tk", "starbus ev", "dost+"]
        for v in vehicle_keywords:
            if v in query_lower:
                extracted["Vehicle"].append(v.title())

        return extracted

```
