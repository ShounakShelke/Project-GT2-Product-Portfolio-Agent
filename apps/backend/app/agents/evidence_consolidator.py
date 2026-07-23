"""
Evidence Consolidator — merges duplicate facts and deduplicates repeated product data
before passing structured context to the LLM.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Any


def consolidate_attributes(attributes: dict[str, Any]) -> dict[str, str]:
    """
    Takes the raw product attributes dict and returns a clean {label: value} dict.
    - Removes duplicates where the same fact appears under multiple keys.
    - Skips missing/empty values.
    """
    seen_values: set[str] = set()
    result: dict[str, str] = {}

    for label, fact in attributes.items():
        value = getattr(fact, "value", None) or fact if isinstance(fact, str) else None
        if not value:
            continue
        value_clean = str(value).strip()
        # Skip if already seen under a different label (dedup repeated facts)
        if value_clean.lower() in seen_values:
            continue
        # Skip obvious placeholder values
        if value_clean.lower() in {"n/a", "unavailable", "none", "null", "-", ""}:
            continue
        seen_values.add(value_clean.lower())
        result[label] = value_clean

    return result


def consolidate_products(products: list) -> list[dict]:
    """
    Converts a list of ExtractedProduct objects into a clean list of dicts
    with consolidated, deduplicated attributes — ready for LLM prompt injection.
    """
    output = []
    for product in products:
        clean_attrs = consolidate_attributes(getattr(product, "attributes", {}))
        output.append({
            "name": product.product_name,
            "manufacturer": getattr(product, "manufacturer", "Unknown"),
            "category": getattr(product, "category", ""),
            "vehicle_type": getattr(product, "vehicle_type", ""),
            "use_cases": getattr(product, "use_cases", []),
            "specs": clean_attrs,
        })
    return output


def build_spec_table_md(product_dict: dict) -> str:
    """Converts a consolidated product dict into a Markdown spec table."""
    if not product_dict.get("specs"):
        return ""
    rows = [f"| {label} | {value} |" for label, value in product_dict["specs"].items()]
    return "\n".join([
        f"## {product_dict['name']} — Specifications",
        "",
        "| Specification | Value |",
        "|---|---|",
        *rows,
    ])


def build_comparison_table_md(products: list[dict]) -> str:
    """
    Builds a side-by-side comparison Markdown table for 2 products.
    Never produces a one-sided comparison.
    """
    if len(products) < 2:
        return (
            "> **Incomplete Data:** Only one vehicle was found in the evidence set. "
            "A full side-by-side comparison is not possible. "
            "Showing available data for the retrieved vehicle only."
        )

    left, right = products[0], products[1]
    # Union of all spec keys from both products
    all_labels = list(dict.fromkeys(
        list(left["specs"].keys()) + list(right["specs"].keys())
    ))

    header = f"| Specification | {left['name']} | {right['name']} | Winner |"
    separator = "|---|---|---|---|"
    rows = []
    for label in all_labels:
        lv = left["specs"].get(label, "—")
        rv = right["specs"].get(label, "—")
        winner = ""
        rows.append(f"| {label} | {lv} | {rv} | {winner} |")

    return "\n".join([header, separator, *rows])
