# source_loader.py

**Path:** `apps\backend\app\extractors\source_loader.py`

## Imports
- `json`
- `os`
- `typing`
- `pydantic`

## Classes
- `VehicleSource`
- `CompanySource`
- `CompanySourceLoader`

## Functions
- `__init__`
- `load_all`
- `get_source`
- `get_all_sources`

## Source Code
```python
import json
import os
from typing import List, Dict, Optional
from pydantic import BaseModel, Field


class VehicleSource(BaseModel):
    name: str
    category: Optional[str] = None
    urls: List[str] = Field(default_factory=list)


class CompanySource(BaseModel):
    company: str
    official: List[str] = Field(default_factory=list)
    product_pages: List[str] = Field(default_factory=list)
    dealer_pages: List[str] = Field(default_factory=list)
    brochures: List[str] = Field(default_factory=list)
    press_releases: List[str] = Field(default_factory=list)
    trusted_sources: List[str] = Field(default_factory=list)
    vehicles: List[VehicleSource] = Field(default_factory=list)


class CompanySourceLoader:
    def __init__(self, source_file: str = "data/sources/company_product_details.json"):
        self.source_file = source_file
        self.sources: Dict[str, CompanySource] = {}
        self.load_all()

    def load_all(self):
        """Loads all company sources from the single JSON file."""
        if not os.path.exists(self.source_file):
            return

        try:
            with open(self.source_file, "r", encoding="utf-8") as f:
                data = json.load(f)

                for company_name, company_data in data.items():
                    # Ensure company name is set in the data
                    company_data["company"] = company_name
                    source = CompanySource(**company_data)
                    self.sources[company_name.lower()] = source
        except Exception as e:
            print(f"Error loading {self.source_file}: {e}")

    def get_source(self, company_name: str) -> Optional[CompanySource]:
        """Gets the source configuration for a specific company."""
        return self.sources.get(company_name.lower())

    def get_all_sources(self) -> List[CompanySource]:
        """Returns all loaded company sources."""
        return list(self.sources.values())

```
