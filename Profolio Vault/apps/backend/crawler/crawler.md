# crawler.py

**Path:** `apps\backend\crawler\crawler.py`

## Imports
- `requests`
- `bs4`
- `kg_manager`
- `config`
- `json`
- `google.generativeai`

## Classes
- `CVCrawler`

## Functions
- `__init__`
- `fetch_page`
- `determine_missing_fields`
- `llm_extract_fields`
- `crawl_vehicle`
- `run_incremental_crawl`

## Source Code
```python
import requests
from bs4 import BeautifulSoup
from kg_manager import KGManager
import config
import json

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class CVCrawler:
    def __init__(self, kg_manager: KGManager):
        self.kg = kg_manager
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CV_KG_Bot/2.0"}
        )

        if config.LLM_PROVIDER == "gemini" and config.GEMINI_API_KEY and genai:
            genai.configure(api_key=config.GEMINI_API_KEY)
            self.llm_model = genai.GenerativeModel("gemini-1.5-flash")
        else:
            self.llm_model = None

    def fetch_page(self, url):
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def determine_missing_fields(self, vehicle_data):
        missing = []
        # Check deep nested structure
        ts = vehicle_data.get("technical_specifications", {})
        wt = ts.get("weight", {})
        eng = ts.get("engine", {})

        if not wt.get("payload"):
            missing.append("payload")
        if not wt.get("gvw"):
            missing.append("gvw")
        if not eng.get("horsepower"):
            missing.append("horsepower")

        return missing

    def llm_extract_fields(self, html_text, missing_fields):
        if not self.llm_model:
            return {}

        soup = BeautifulSoup(html_text, "html.parser")
        text_content = soup.get_text(separator=" ", strip=True)
        # truncate for token limits if needed
        text_content = text_content[:15000]

        prompt = f"""
        Extract the following vehicle specifications from the text below. 
        Fields to extract: {", ".join(missing_fields)}
        
        Return the result STRICTLY as a JSON object with the field names as keys and the extracted strings as values. If a field is not found, set its value to null.
        
        Text:
        {text_content}
        """

        try:
            response = self.llm_model.generate_content(prompt)
            # basic json cleanup
            res_text = response.text.strip()
            if res_text.startswith("```json"):
                res_text = res_text[7:-3]
            elif res_text.startswith("```"):
                res_text = res_text[3:-3]

            return json.loads(res_text)
        except Exception as e:
            print(f"LLM Extraction failed: {e}")
            return {}

    def crawl_vehicle(self, oem_name, vehicle_data):
        url = vehicle_data.get("official_product_url") or vehicle_data.get("website")
        if not url:
            return False

        missing = self.determine_missing_fields(vehicle_data)
        if not missing:
            return False

        html = self.fetch_page(url)
        if not html:
            return False

        print(f"Crawling {vehicle_data['model_name']} from {url} to find {missing}...")

        # Use LLM to extract fields
        extracted_specs = self.llm_extract_fields(html, missing)

        updated = False

        # Apply extracted data back to the deeply nested JSON structure
        if "technical_specifications" not in vehicle_data:
            vehicle_data["technical_specifications"] = {}
        ts = vehicle_data["technical_specifications"]

        if "weight" not in ts:
            ts["weight"] = {}
        if "engine" not in ts:
            ts["engine"] = {}
        if "sources" not in vehicle_data:
            vehicle_data["sources"] = {}

        for field in missing:
            val = extracted_specs.get(field)
            if val:
                # Map to correct nested dict
                if field in ["payload", "gvw"]:
                    ts["weight"][field] = val
                elif field in ["horsepower"]:
                    ts["engine"][field] = val

                if field not in vehicle_data["sources"]:
                    vehicle_data["sources"][field] = []
                vehicle_data["sources"][field].append(url)
                updated = True

        return updated

    def run_incremental_crawl(self):
        data = self.kg.load_json()
        changes_made = False

        for oem in data.get("oems", []):
            for vehicle in oem.get("products", []):
                if self.crawl_vehicle(oem["name"], vehicle):
                    changes_made = True

        if changes_made:
            self.kg.save_json(data)
            self.kg.sync_to_sqlite(data)
            self.kg.sync_to_neo4j(data)
            print("Incremental sync completed.")
        else:
            print("No new updates found.")

```
