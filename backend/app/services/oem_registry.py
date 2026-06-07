import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class OemProfile:
    name: str
    aliases: tuple[str, ...]
    domains: tuple[str, ...]


REGISTRY_PATH = Path(__file__).resolve().parents[1] / "config" / "oem_registry.json"
SEED_CANONICAL_OVERRIDES = {
    "volvo": "Volvo Trucks",
    "volvo trucks": "Volvo Trucks",
    "volvo buses": "Volvo Trucks",
    "volvo buses india": "Volvo Trucks",
    "scania": "Scania",
    "scania india": "Scania",
    "tata": "Tata Motors Commercial Vehicles",
    "tata motors": "Tata Motors Commercial Vehicles",
    "tata motors cv": "Tata Motors Commercial Vehicles",
    "tata motors limited cv": "Tata Motors Commercial Vehicles",
}


@lru_cache
def load_oem_registry() -> tuple[OemProfile, ...]:
    rows = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    return tuple(
        OemProfile(
            name=row["name"],
            aliases=tuple(alias.lower() for alias in row.get("aliases", [])),
            domains=tuple(row.get("domains", [])),
        )
        for row in rows
    )


def all_oems() -> list[dict]:
    return [
        {"name": profile.name, "official_domain": profile.domains[0] if profile.domains else "", "domains": list(profile.domains)}
        for profile in load_oem_registry()
    ]


def alias_map() -> dict[str, str]:
    aliases: dict[str, str] = {}
    for profile in load_oem_registry():
        aliases[profile.name.lower()] = profile.name
        for alias in profile.aliases:
            aliases[alias] = SEED_CANONICAL_OVERRIDES.get(alias, profile.name)
        if profile.name.lower() in SEED_CANONICAL_OVERRIDES:
            aliases[profile.name.lower()] = SEED_CANONICAL_OVERRIDES[profile.name.lower()]
    return aliases


def configured_oem_names() -> set[str]:
    names = {profile.name for profile in load_oem_registry()}
    names.update(SEED_CANONICAL_OVERRIDES.values())
    return names
