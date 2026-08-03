# crawler.py

**Path:** `archive\crawler.py`

## Imports
- `requests`
- `bs4`
- `kg_manager`
- `config`
- `time`

## Classes
- `CVCrawler`

## Functions
- `__init__`
- `fetch_page`
- `determine_missing_fields`
- `parse_tata_ace_specs`
- `crawl_vehicle`
- `run_incremental_crawl`

## Source Code
```python
import requests
from bs4 import BeautifulSoup
from kg_manager import KGManager
import config
import time

class CVCrawler:
    def __init__(self, kg_manager: KGManager):
        self.kg = kg_manager
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) CV_KG_Bot/1.0'
        })

    def fetch_page(self, url):
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def determine_missing_fields(self, vehicle_data):
        missing = []
        specs = vehicle_data.get('specifications', {})
        if not specs.get('payload'): missing.append('payload')
        if not specs.get('gvw'): missing.append('gvw')
        if not vehicle_data.get('brochure_url'): missing.append('brochure_url')
        return missing

    def parse_tata_ace_specs(self, html):
        """Deterministic extractor for Tata Ace format"""
        soup = BeautifulSoup(html, 'html.parser')
        specs = {}
        # Example dummy extraction logic, would be tailored to actual DOM
        payload_div = soup.find('div', class_='payload-spec')
        if payload_div:
            specs['payload'] = payload_div.text.strip()
            
        gvw_div = soup.find('div', class_='gvw-spec')
        if gvw_div:
            specs['gvw'] = gvw_div.text.strip()
            
        return specs

    def crawl_vehicle(self, oem_name, vehicle_data):
        url = vehicle_data.get('product_url')
        if not url: return False
        
        missing = self.determine_missing_fields(vehicle_data)
        if not missing:
            print(f"No missing fields for {vehicle_data['model_name']}. Skipping crawl.")
            return False

        html = self.fetch_page(url)
        if not html: return False

        new_hash = self.kg.compute_hash(html)
        
        # In a real scenario, compare with old hash from DB
        # old_hash = self.kg.get_page_hash(url)
        # if old_hash == new_hash: return False

        print(f"Crawling {vehicle_data['model_name']} from {url}...")
        
        # Example extraction based on OEM
        extracted_specs = {}
        if oem_name == "Tata Motors":
            extracted_specs = self.parse_tata_ace_specs(html)
        
        updated = False
        if 'specifications' not in vehicle_data:
            vehicle_data['specifications'] = {}
            
        for field in missing:
            if field in extracted_specs:
                vehicle_data['specifications'][field] = extracted_specs[field]
                if 'sources' not in vehicle_data: vehicle_data['sources'] = {}
                if field not in vehicle_data['sources']: vehicle_data['sources'][field] = []
                vehicle_data['sources'][field].append(url)
                updated = True
                
        # self.kg.update_page_hash(url, new_hash, tier=1)
        return updated

    def run_incremental_crawl(self):
        data = self.kg.load_json()
        changes_made = False
        
        for oem in data.get('oems', []):
            for vehicle in oem.get('vehicles', []):
                if self.crawl_vehicle(oem['name'], vehicle):
                    changes_made = True
                    
        if changes_made:
            self.kg.save_json(data)
            self.kg.sync_to_sqlite(data)
            self.kg.sync_to_neo4j(data)
            print("Incremental sync completed.")
        else:
            print("No new updates found.")

```
