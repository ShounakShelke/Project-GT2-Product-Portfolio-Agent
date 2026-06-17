"""
Vehicle Classification Service for DRAF Commercial Vehicle Intelligence Platform.

Automatically classifies vehicles into standard Indian commercial vehicle categories
based on GVW thresholds and keyword detection. Supports SCV, LCV, ICV, MCV, HCV,
Bus, EV, and Other categories per Indian vehicle classification standards.
"""

from __future__ import annotations

import re
from enum import Enum
from typing import Optional

from app.schemas.research import ExtractedProduct, FactValue


class VehicleClass(str, Enum):
    """Indian commercial vehicle classification standards."""
    SCV = "SCV"      # Small Commercial Vehicle: < 3.5 tonnes
    LCV = "LCV"      # Light Commercial Vehicle: 3.5 - 7.5 tonnes
    ICV = "ICV"      # Intermediate Commercial Vehicle: 7.5 - 12 tonnes
    MCV = "MCV"      # Medium Commercial Vehicle: 12 - 16 tonnes
    HCV = "HCV"      # Heavy Commercial Vehicle: >= 16 tonnes
    BUS = "Bus"      # Passenger vehicle (any GVW)
    EV = "EV"        # Electric vehicle (any GVW)
    OTHER = "Other"  # Unclassifiable


class VehicleClassifier:
    """Classifies commercial vehicles based on GVW and keyword detection."""

    # GVW thresholds in tonnes
    GVW_THRESHOLDS = {
        VehicleClass.SCV: (0, 3.5),
        VehicleClass.LCV: (3.5, 7.5),
        VehicleClass.ICV: (7.5, 12.0),
        VehicleClass.MCV: (12.0, 16.0),
        VehicleClass.HCV: (16.0, float('inf')),
    }

    # Keywords for bus/coach classification
    BUS_KEYWORDS = r'\b(bus|coach|minibus|school\s+bus|inter-?city|transit)\b'
    EV_KEYWORDS = r'\b(electric|ev|e-?truck|battery|bev|battery-?electric|hydrogen|fcev)\b'

    @classmethod
    def classify(
        cls,
        product: ExtractedProduct,
        gvwr_value: Optional[float] = None,
        product_name: Optional[str] = None,
        application: Optional[str] = None,
    ) -> tuple[str, int]:
        """
        Classify a vehicle into standard categories.

        Args:
            product: Extracted product to classify
            gvwr_value: GVW in tonnes (uses product.attributes if not provided)
            product_name: Product name (uses product.name if not provided)
            application: Application field (uses product attributes if not provided)

        Returns:
            Tuple of (vehicle_class, confidence_score)
            - vehicle_class: One of VehicleClass enum values
            - confidence_score: 0-100, higher is more confident
        """
        product_name = product_name or product.product_name or ""
        application = application or ""

        # Step 1: Check for bus/coach keywords (highest priority)
        if cls._check_bus_keywords(product_name, application):
            return VehicleClass.BUS, 95

        # Step 2: Check for EV keywords
        if cls._check_ev_keywords(product_name, application, product.attributes):
            return VehicleClass.EV, 92

        # Step 3: Classify by GVW (most reliable for cargo vehicles)
        if gvwr_value is None:
            gvwr_value = cls._extract_gvw(product)

        if gvwr_value is not None and gvwr_value > 0:
            vehicle_class = cls._classify_by_gvw(gvwr_value)
            # High confidence if we have direct GVW
            confidence = 90
            return vehicle_class, confidence

        # Step 4: Fallback to keyword-based classification
        vehicle_class = cls._classify_by_keywords(product_name, application)
        confidence = 65 if vehicle_class != VehicleClass.OTHER else 40

        return vehicle_class, confidence

    @classmethod
    def _check_bus_keywords(cls, product_name: str, application: str) -> bool:
        """Check if product is a bus/coach."""
        text = f"{product_name} {application}".lower()
        return bool(re.search(cls.BUS_KEYWORDS, text))

    @classmethod
    def _check_ev_keywords(cls, product_name: str, application: str, attributes: dict) -> bool:
        """Check if product is electric vehicle."""
        text = f"{product_name} {application}".lower()
        if re.search(cls.EV_KEYWORDS, text):
            return True

        # Check powertrain attribute for EV
        if 'Powertrain' in attributes or 'powertrain' in attributes:
            powertrain = attributes.get('Powertrain') or attributes.get('powertrain')
            if powertrain and isinstance(powertrain, FactValue):
                if 'electric' in str(powertrain.value).lower():
                    return True

        return False

    @classmethod
    def _extract_gvw(cls, product: ExtractedProduct) -> Optional[float]:
        """Extract GVW from product attributes in tonnes."""
        for key in ('GVW', 'gross vehicle weight', 'gvwr'):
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
    def _classify_by_gvw(cls, gvwr_tonnes: float) -> str:
        """Classify vehicle based on GVW threshold."""
        for vehicle_class, (min_gvw, max_gvw) in cls.GVW_THRESHOLDS.items():
            if min_gvw <= gvwr_tonnes < max_gvw:
                return vehicle_class

        return VehicleClass.OTHER

    @classmethod
    def _classify_by_keywords(cls, product_name: str, application: str) -> str:
        """Classify vehicle based on keyword patterns."""
        text = f"{product_name} {application}".lower()

        # HCV indicators
        hcv_keywords = r'\b(tractor|truck|articulated|prime mover|traction unit)\b'
        if re.search(hcv_keywords, text):
            return VehicleClass.HCV

        # MCV indicators
        mcv_keywords = r'\b(tipper|trailer|multi-axle|rigid|dump|mixer)\b'
        if re.search(mcv_keywords, text):
            return VehicleClass.MCV

        # ICV indicators
        icv_keywords = r'\b(cargo|flatbed|container|pantech)\b'
        if re.search(icv_keywords, text):
            return VehicleClass.ICV

        # LCV indicators
        lcv_keywords = r'\b(delivery|light|van|lorry|tempo|pickup)\b'
        if re.search(lcv_keywords, text):
            return VehicleClass.LCV

        return VehicleClass.OTHER

    @classmethod
    def update_product_classification(
        cls,
        product: ExtractedProduct,
    ) -> ExtractedProduct:
        """
        Update product's vehicle_type field with classification.

        Args:
            product: Product to classify

        Returns:
            Updated product with vehicle_type assigned
        """
        vehicle_class, confidence = cls.classify(product)

        # Update vehicle_type
        if vehicle_class != VehicleClass.OTHER:
            product.vehicle_type = vehicle_class
            product.classification_confidence = confidence

        return product
