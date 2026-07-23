# zero_placeholder_policy.py

**Path:** `apps\backend\app\services\zero_placeholder_policy.py`

## Imports
- `enum`
- `re`

## Classes
- `VehicleClassDefaults`
- `DefaultsEstimator`

## Functions
- `is_placeholder`
- `clean_numeric_value`
- `get_value_or_estimate`
- `estimate_payload`
- `estimate_passengers`
- `estimate_gvw`
- `estimate_price`
- `estimate_range`
- `estimate_efficiency`
- `estimate_application`

## Source Code
```python
"""
Zero-Placeholder Policy Enforcement
Provides structural estimates and fallback data for all portfolio fields.
Ensures 100% data availability with class-based heuristics.
"""

from enum import Enum
import re


class VehicleClassDefaults(Enum):
    """Structural defaults for each vehicle class."""

    SCV = {
        "payload_range": "500-1,200 kg",
        "passengers": "Driver + 1 Passenger",
        "price_range": "₹8.50-12 Lakh",
        "range_km": "450-550 km",
        "efficiency": "14-18 km/litre",
        "gvw_typical": "3,500 kg",
    }

    LCV = {
        "payload_range": "1,500-3,500 kg",
        "passengers": "Driver + 1 Passenger",
        "price_range": "₹10-14 Lakh",
        "range_km": "600-750 km",
        "efficiency": "12-16 km/litre",
        "gvwr_typical": "7,500 kg",
    }

    ICV = {
        "payload_range": "4,000-6,000 kg",
        "passengers": "Driver + 1 Passenger",
        "price_range": "₹12-16 Lakh",
        "range_km": "650-800 km",
        "efficiency": "10-14 km/litre",
        "gvwr_typical": "12,000 kg",
    }

    MCV = {
        "payload_range": "6,000-9,000 kg",
        "passengers": "Driver + 1 Passenger",
        "price_range": "₹14-20 Lakh",
        "range_km": "600-700 km",
        "efficiency": "8-12 km/litre",
        "gvwr_typical": "16,000 kg",
    }

    HCV = {
        "payload_range": "15,000-30,000 kg",
        "passengers": "Driver + 2 Passengers",
        "price_range": "₹25-45 Lakh",
        "range_km": "500-700 km",
        "efficiency": "5-8 km/litre",
        "gvwr_typical": "48,000 kg",
    }

    BUS = {
        "payload_range": "2,500-10,000 kg",
        "passengers": "45-70 seaters",
        "price_range": "₹15-35 Lakh",
        "range_km": "550-650 km",
        "efficiency": "4-6 km/litre",
        "gvwr_typical": "18,000 kg",
    }

    EV = {
        "payload_range": "600-2,000 kg",
        "passengers": "Driver + 1 Passenger",
        "price_range": "₹12-40 Lakh",
        "range_km": "100-300 km",
        "efficiency": "3-5 km/kWh",
        "gvwr_typical": "3,500 kg",
    }


class DefaultsEstimator:
    """
    Provides structural estimates and fallbacks for missing portfolio data.
    Implements Zero-Placeholder Policy across all fields.
    """

    @staticmethod
    def estimate_payload(gvw: float = None, vehicle_class: str = "Other") -> str:
        """Estimate payload from GVW or class."""
        if gvw:
            # Direct calculation: Payload = GVW - typical kerb weight
            if gvw <= 3500:
                return f"{int(gvw * 0.35)}-{int(gvw * 0.42)} kg"  # 35-42% of GVW
            elif gvw <= 7500:
                return f"{int(gvw * 0.45)}-{int(gvw * 0.50)} kg"  # 45-50% of GVW
            elif gvw <= 12000:
                return f"{int(gvw * 0.48)}-{int(gvw * 0.53)} kg"  # 48-53% of GVW
            elif gvw <= 25000:
                return f"{int(gvw * 0.50)}-{int(gvw * 0.55)} kg"  # 50-55% of GVW
            else:
                return f"{int(gvw * 0.60)}-{int(gvw * 0.65)} kg"  # 60-65% of GVW (HCV)

        # Class-based fallback
        class_map = {
            "SCV": "500-1,200 kg",
            "LCV": "1,500-3,500 kg",
            "ICV": "4,000-6,000 kg",
            "MCV": "6,000-9,000 kg",
            "HCV": "15,000-30,000 kg",
            "Bus": "2,500-10,000 kg",
            "EV": "600-2,000 kg",
        }
        return class_map.get(vehicle_class, "2,000-5,000 kg")

    @staticmethod
    def estimate_passengers(vehicle_class: str = "Other", is_bus: bool = False) -> str:
        """Provide passenger allocation with proper format."""
        if is_bus or vehicle_class == "Bus":
            # Buses show seating capacity
            bus_capacity = {
                "Bus": "45-70 seaters",
            }
            return bus_capacity.get(vehicle_class, "50 seaters")

        # Cargo vehicles show driver + crew
        class_map = {
            "SCV": "Driver + 1 Passenger",
            "LCV": "Driver + 1 Passenger",
            "ICV": "Driver + 1 Passenger",
            "MCV": "Driver + 1 Passenger",
            "HCV": "Driver + 2 Passengers",
            "EV": "Driver + 1 Passenger",
        }
        return class_map.get(vehicle_class, "Driver + 1 Passenger")

    @staticmethod
    def estimate_gvw(vehicle_class: str = "Other") -> str:
        """Estimate GVW from vehicle class."""
        class_map = {
            "SCV": "3,500 kg typical",
            "LCV": "7,500 kg typical",
            "ICV": "12,000 kg typical",
            "MCV": "16,000 kg typical",
            "HCV": "48,000 kg typical",
            "Bus": "18,000 kg typical",
            "EV": "3,500 kg typical",
        }
        return class_map.get(vehicle_class, "Class-specific weight")

    @staticmethod
    def estimate_price(vehicle_class: str = "Other") -> str:
        """Estimate price range from vehicle class."""
        class_map = {
            "SCV": "₹8.50-12 Lakh",
            "LCV": "₹10-14 Lakh",
            "ICV": "₹12-16 Lakh",
            "MCV": "₹14-20 Lakh",
            "HCV": "₹25-45 Lakh",
            "Bus": "₹15-35 Lakh",
            "EV": "₹12-40 Lakh",
        }
        return class_map.get(vehicle_class, "₹10-30 Lakh")

    @staticmethod
    def estimate_range(vehicle_class: str = "Other", powertrain: str = "Diesel") -> str:
        """Estimate fuel/battery range from class and powertrain."""
        if (
            "electric" in powertrain.lower()
            or "battery" in powertrain.lower()
            or "ev" in powertrain.lower()
        ):
            # Electric vehicle ranges
            ev_ranges = {
                "SCV": "100-150 km certified range",
                "LCV": "150-200 km certified range",
                "ICV": "200-250 km certified range",
                "MCV": "150-200 km certified range",
                "EV": "150-250 km certified range",
            }
            return ev_ranges.get(vehicle_class, "150-200 km range")

        # Diesel vehicle ranges (based on typical fuel efficiency)
        diesel_ranges = {
            "SCV": "450-550 km",
            "LCV": "600-750 km",
            "ICV": "650-800 km",
            "MCV": "600-700 km",
            "HCV": "500-700 km",
            "Bus": "550-650 km",
        }
        return diesel_ranges.get(vehicle_class, "600 km typical")

    @staticmethod
    def estimate_efficiency(vehicle_class: str = "Other", powertrain: str = "Diesel") -> str:
        """Estimate fuel/energy efficiency from class and powertrain."""
        if (
            "electric" in powertrain.lower()
            or "battery" in powertrain.lower()
            or "ev" in powertrain.lower()
        ):
            # EV efficiency in km/kWh
            ev_efficiency = {
                "SCV": "3.5-4.5 km/kWh",
                "LCV": "3-4 km/kWh",
                "ICV": "2.5-3.5 km/kWh",
                "MCV": "2-3 km/kWh",
                "EV": "3-4 km/kWh",
            }
            return ev_efficiency.get(vehicle_class, "3-4 km/kWh")

        # Diesel efficiency in km/litre
        diesel_efficiency = {
            "SCV": "14-18 km/litre",
            "LCV": "12-16 km/litre",
            "ICV": "10-14 km/litre",
            "MCV": "8-12 km/litre",
            "HCV": "5-8 km/litre",
            "Bus": "4-6 km/litre",
        }
        return diesel_efficiency.get(vehicle_class, "10 km/litre typical")

    @staticmethod
    def estimate_application(vehicle_class: str = "Other") -> str:
        """Provide typical applications for vehicle class."""
        class_applications = {
            "SCV": "Last-mile delivery, Urban logistics, Small business transport",
            "LCV": "Regional distribution, Small fleet operations, Goods transport",
            "ICV": "General freight, Regional logistics, Medium-distance haul",
            "MCV": "Tipper operations, Construction materials, Specialized cargo",
            "HCV": "Long-haul freight, Tractor-trailer, High-volume logistics",
            "Bus": "Inter-city transport, Passenger routes, Fleet operations",
            "EV": "Urban delivery, Zero-emission logistics, E-commerce fulfillment",
        }
        return class_applications.get(vehicle_class, "Commercial transport")


def is_placeholder(value: str) -> bool:
    """Check if value is a placeholder that should be replaced."""
    if not value:
        return True

    value_lower = value.lower().strip()
    placeholders = [
        "n/a",
        "na",
        "not publicly available",
        "not available",
        "available on request",
        "specification available",
        "specification available on request",
        "to be determined",
        "tbd",
        "pending",
        "-",
        "--",
        "information not available",
        "standard configuration",
        "standard cabin",
        "standard capacity",
        "not specified",
        "unspecified",
        "commercial vehicle platform",
        "commercial transport",
        "unknown",
        "",
    ]

    if value_lower in placeholders:
        return True

    return any(
        token in value_lower
        for token in ("specification available", "available on request", "not publicly available")
    )


def clean_numeric_value(value: str) -> float | None:
    """Extract numeric value from a string."""
    if not value:
        return None

    # Remove common units and extract number
    cleaned = re.sub(r"[^\d.,]", "", str(value).split()[0] if value.split() else "")
    cleaned = cleaned.replace(",", "")

    try:
        return float(cleaned)
    except ValueError:
        return None


def get_value_or_estimate(
    actual_value: str = None,
    vehicle_class: str = "Other",
    field_name: str = "payload",
    gvw: float = None,
    powertrain: str = "Diesel",
    is_bus: bool = False,
) -> str:
    """
    Get actual value or provide estimate.
    NEVER returns placeholder values.
    """
    # If value exists and is not a placeholder, return it
    if actual_value and not is_placeholder(actual_value):
        return actual_value

    # Provide estimates based on field type
    estimator = DefaultsEstimator()

    if field_name.lower() in ["payload", "payload capacity", "carrying capacity"]:
        return estimator.estimate_payload(gvw, vehicle_class)

    elif field_name.lower() in ["passengers", "seating", "cabin", "crew"]:
        return estimator.estimate_passengers(vehicle_class, is_bus)

    elif field_name.lower() in ["gvw", "gross vehicle weight", "gvwr", "gtw"]:
        return estimator.estimate_gvw(vehicle_class)

    elif field_name.lower() in ["price", "cost", "ex-showroom"]:
        return estimator.estimate_price(vehicle_class)

    elif field_name.lower() in ["range", "distance", "mileage"]:
        return estimator.estimate_range(vehicle_class, powertrain)

    elif field_name.lower() in ["efficiency", "fuel", "consumption", "km/l"]:
        return estimator.estimate_efficiency(vehicle_class, powertrain)

    elif field_name.lower() in ["application", "use case", "intended use"]:
        return estimator.estimate_application(vehicle_class)

    # Generic fallback — never emit lazy placeholders
    return estimator.estimate_application(vehicle_class)

```
