# source_cache.py

**Path:** `apps\backend\app\services\source_cache.py`

## Imports
- `json`
- `pathlib`
- `typing`
- `pydantic`

## Classes
- `CachedSource`
- `SourceCacheService`

## Functions
- `__init__`
- `_load_cache`
- `_save_cache`
- `get_sources`
- `add_official_source`
- `add_source`

## Source Code
```python
import json
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel


class CachedSource(BaseModel):
    official: Optional[str] = None
    sources: List[str] = []


class SourceCacheService:
    def __init__(self, cache_file: str = "source_cache.json") -> None:
        base_dir = Path(__file__).parent.parent / "storage"
        base_dir.mkdir(parents=True, exist_ok=True)
        self.cache_file = base_dir / cache_file
        self._cache: Dict[str, CachedSource] = self._load_cache()

    def _load_cache(self) -> Dict[str, CachedSource]:
        if not self.cache_file.exists():
            return {}
        try:
            with open(self.cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {k: CachedSource(**v) for k, v in data.items()}
        except Exception as e:
            print(f"Failed to load source cache: {e}")
            return {}

    def _save_cache(self) -> None:
        try:
            with open(self.cache_file, "w", encoding="utf-8") as f:
                data = {k: v.model_dump() for k, v in self._cache.items()}
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Failed to save source cache: {e}")

    def get_sources(self, manufacturer: str) -> Optional[CachedSource]:
        """Get cached sources for a given manufacturer."""
        return self._cache.get(manufacturer)

    def add_official_source(self, manufacturer: str, url: str) -> None:
        """Add or update the official source URL for a manufacturer."""
        if manufacturer not in self._cache:
            self._cache[manufacturer] = CachedSource(official=url, sources=[url])
        else:
            self._cache[manufacturer].official = url
            if url not in self._cache[manufacturer].sources:
                self._cache[manufacturer].sources.insert(0, url)
        self._save_cache()

    def add_source(self, manufacturer: str, url: str) -> None:
        """Add a discovered source URL to the manufacturer's cache."""
        if manufacturer not in self._cache:
            self._cache[manufacturer] = CachedSource(sources=[url])
        elif url not in self._cache[manufacturer].sources:
            self._cache[manufacturer].sources.append(url)
        self._save_cache()

```
