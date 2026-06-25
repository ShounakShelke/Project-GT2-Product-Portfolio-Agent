import re
import urllib.parse

class ValidationAgent:
    """
    Validates the structure, integrity, and plausibility of data extracted for the portfolio.
    """
    
    PLACEHOLDER_WORDS = {"N/A", "TBA", "COMING SOON", "-", "UNKNOWN", "NULL", "REJECT"}

    def __init__(self):
        pass

    def is_placeholder(self, text: str) -> bool:
        if not text:
            return True
        if text.strip().upper() in self.PLACEHOLDER_WORDS:
            return True
        return False

    def validate_image_url(self, url: str) -> bool:
        if not url or self.is_placeholder(url):
            return False
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ["http", "https"]:
            return False
        if any(term in url.lower() for term in ["logo", "banner", "homepage", "generic", "placeholder"]):
            return False
        return True

    def validate_payload(self, value: str) -> bool:
        """Validates if a payload/GVW field contains sensible numbers."""
        if self.is_placeholder(value):
            return False
        matches = re.findall(r"\d[\d,]*(?:\.\d+)?", value)
        if not matches:
            return False
        return True

    def validate_category(self, category: str) -> bool:
        valid_categories = {"SCV", "LCV", "ICV", "MCV", "HCV", "BUS", "EV", "VAN"}
        if not category or category.upper() not in valid_categories:
            return False
        return True

    def validate_product(self, product: dict) -> dict:
        """
        Validates an entire product dict. Adds a 'valid' boolean and 'errors' list.
        """
        errors = []
        
        if not product.get("name") or self.is_placeholder(product.get("name")):
            errors.append("Missing or invalid product name.")
            
        if "payload" in product and not self.validate_payload(product["payload"]):
            errors.append(f"Invalid payload format: {product['payload']}")
            
        if "GVW" in product and not self.validate_payload(product["GVW"]):
            errors.append(f"Invalid GVW format: {product['GVW']}")

        product["valid"] = len(errors) == 0
        product["validation_errors"] = errors
        return product
