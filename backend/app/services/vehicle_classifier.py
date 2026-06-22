"""
Vehicle Classification Service for DRAF Commercial Vehicle Intelligence Platform.

Automatically classifies vehicles into standard Indian commercial vehicle categories
based on taxonomy configuration.
"""

from __future__ import annotations

import json
import os
import re
from enum import Enum
from typing import Optional, Any

from app.schemas.research import ExtractedProduct, FactValue


class VehicleClassifier:
    """Classifies commercial vehicles based on taxonomy, aliases and GVW."""

    _taxonomy: dict[str, Any] = {}
    
    @classmethod
    def _load_taxonomy(cls):
        if not cls._taxonomy:
            taxonomy_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                "data", "taxonomy", "product_categories.json"
            )
            if os.path.exists(taxonomy_path):
                with open(taxonomy_path, "r", encoding="utf-8") as f:
                    cls._taxonomy = json.load(f)

    @classmethod
    def classify(
        cls,
        product: ExtractedProduct,
        gvwr_value: Optional[float] = None,
        product_name: Optional[str] = None,
        application: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Classify a vehicle into standard categories.

        Returns:
            dict containing: original_category, normalized_category, parent_category, category_code, confidence
        """
        cls._load_taxonomy()
        
        product_name = product_name or product.product_name or ""
        application = application or ""
        original_cat = product.category or ""
        
        text_to_search = f"{original_cat} {product_name} {application} {' '.join(product.use_cases)}".lower()

        best_match = None
        confidence = 0
        
        # 1. Alias Matching (Highest Priority)
        for cat in cls._taxonomy.get("categories", []):
            aliases = [a.lower() for a in cat.get("aliases", [])]
            # Exact word match for aliases
            for alias in aliases:
                pattern = r'\b' + re.escape(alias) + r'\b'
                if re.search(pattern, text_to_search):
                    best_match = cat
                    confidence = 90
                    break
            if best_match:
                break
                
        # 2. Electric / Fuel check
        is_ev = False
        if re.search(r'\b(electric|ev|e-?truck|battery|bev|battery-?electric)\b', text_to_search):
            is_ev = True
        if 'Powertrain' in product.attributes:
            pt = product.attributes['Powertrain']
            if isinstance(pt, FactValue) and 'electric' in str(pt.value).lower():
                is_ev = True
                
        if is_ev and best_match:
            # If it's a bus, convert to electric bus
            if best_match["code"].startswith("BUS"):
                ev_bus = next((c for c in cls._taxonomy["categories"] if c["code"] == "BUS_ELECTRIC"), None)
                if ev_bus:
                    best_match = ev_bus
                    confidence = 95
        elif is_ev and not best_match:
            # Maybe electric truck, fallback to LCV/SCV based on GVW if we can
            pass

        # 3. GVW Fallback
        if not best_match:
            if gvwr_value is None:
                gvwr_value = cls._extract_gvw(product)
            
            if gvwr_value is not None and gvwr_value > 0:
                # convert to kg for taxonomy rules if needed. 
                # wait, old _extract_gvw returned tonnes. Let's convert to kg
                gvw_kg = gvwr_value * 1000
                for cat in cls._taxonomy.get("categories", []):
                    gvw_range = cat.get("gvw_range")
                    if gvw_range and len(gvw_range) == 2:
                        if gvw_range[0] <= gvw_kg < gvw_range[1]:
                            best_match = cat
                            confidence = 80
                            break

        if not best_match:
            # default to something
            return {
                "original_category": original_cat,
                "normalized_category": "Special Purpose Vehicle",
                "parent_category": "Commercial Vehicle",
                "category_code": "SPECIAL_PURPOSE",
                "confidence": 40
            }

        return {
            "original_category": original_cat or best_match["name"],
            "normalized_category": best_match["name"],
            "parent_category": best_match.get("parent", "Commercial Vehicle"),
            "category_code": best_match["code"],
            "confidence": confidence
        }

    @classmethod
    def _extract_gvw(cls, product: ExtractedProduct) -> Optional[float]:
        """Extract GVW from product attributes in tonnes."""
        for key in ('GVW', 'gross vehicle weight', 'gvwr', 'GVW/GTW'):
            if key in product.attributes:
                fact = product.attributes[key]
                if isinstance(fact, FactValue):
                    value = fact.value
                else:
                    value = fact

                if isinstance(value, (int, float)):
                    return float(value)

                # Try parsing string values
                if isinstance(value, str):
                    match = re.search(r'(\d+(?:\.\d+)?)\s*(?:tonnes?|t|kg)', value, re.I)
                    if match:
                        weight = float(match.group(1))
                        # Convert kg to tonnes if needed
                        if 'kg' in value.lower() and weight > 100:
                            weight = weight / 1000
                        return weight

        return None

    @classmethod
    def update_product_classification(
        cls,
        product: ExtractedProduct,
    ) -> ExtractedProduct:
        """
        Update product's category fields with classification.
        """
        classification = cls.classify(product)

        product.original_category = classification["original_category"]
        product.normalized_category = classification["normalized_category"]
        product.parent_category = classification["parent_category"]
        product.category_code = classification["category_code"]
        product.category = classification["category_code"] # Fallback for old code
        product.classification_confidence = classification["confidence"]
        
        # update vehicle type for backward compatibility
        product.vehicle_type = classification["category_code"]

        return product
