# entity_extractor.py

**Path:** `apps\backend\Chatbot_v2\services\entity_extractor.py`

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
        else:
            self.aliases = {}

    def extract_entities(self, query: str) -> dict:
        query_lower = query.lower()
        extracted = {"OEM": [], "Category": [], "Vehicle": [], "Specification": [], "Market": []}

        # Match OEMs using alias registry
        oem_aliases = self.aliases.get("OEM", {})
        for canonical, alias_list in oem_aliases.items():
            if re.search(rf"\b{re.escape(canonical.lower())}\b", query_lower):
                if canonical not in extracted["OEM"]:
                    extracted["OEM"].append(canonical)
            else:
                for alias in alias_list:
                    if re.search(rf"\b{re.escape(alias.lower())}\b", query_lower):
                        if canonical not in extracted["OEM"]:
                            extracted["OEM"].append(canonical)
                        break

        # Match Categories using alias registry
        cat_aliases = self.aliases.get("Category", {})
        for canonical, alias_list in cat_aliases.items():
            if re.search(rf"\b{re.escape(canonical.lower())}\b", query_lower):
                if canonical not in extracted["Category"]:
                    extracted["Category"].append(canonical)
            else:
                for alias in alias_list:
                    if re.search(rf"\b{re.escape(alias.lower())}\b", query_lower):
                        if canonical not in extracted["Category"]:
                            extracted["Category"].append(canonical)
                        break

        # Match Vehicles using alias registry
        veh_aliases = self.aliases.get("Vehicle", {})
        for canonical, alias_list in veh_aliases.items():
            if re.search(rf"\b{re.escape(canonical.lower())}\b", query_lower):
                if canonical not in extracted["Vehicle"]:
                    extracted["Vehicle"].append(canonical)
            else:
                for alias in alias_list:
                    if re.search(rf"\b{re.escape(alias.lower())}\b", query_lower):
                        if canonical not in extracted["Vehicle"]:
                            extracted["Vehicle"].append(canonical)
                        break

        # Match Market (Basic implementation)
        markets = ["india", "global", "europe", "usa", "china"]
        for m in markets:
            if re.search(rf"\b{m}\b", query_lower):
                extracted["Market"].append(m.title())

        return extracted

```
