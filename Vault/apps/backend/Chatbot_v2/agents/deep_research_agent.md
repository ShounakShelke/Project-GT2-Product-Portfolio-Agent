# deep_research_agent.py

**Path:** `apps\backend\Chatbot_v2\agents\deep_research_agent.py`

## Imports
- `json`
- `os`
- `app.logger`
- `services.llm_manager`
- `services.crawler_service`

## Classes
- `DeepResearchAgent`

## Functions
- `__init__`
- `_load_schema`
- `research_company`
- `_research_module`
- `_research_vehicle_details`

## Source Code
```python
import json
import os
from app.logger import get_logger
from services.llm_manager import LLMManager
from services.crawler_service import CrawlerService

logger = get_logger(__name__)


class DeepResearchAgent:
    def __init__(self, schema_path="config/kg_schema.json"):
        self.llm_manager = LLMManager()
        self.crawler = CrawlerService()
        self.schema_path = schema_path
        self.schema = self._load_schema()

    def _load_schema(self):
        if os.path.exists(self.schema_path):
            with open(self.schema_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def research_company(self, company_name: str):
        logger.info(f"Starting deep research for company: {company_name}")

        company_data = {"OEM": {}, "Vehicles": [], "Market": {}, "GeneralInfo": {}}

        # 1. Research OEM Properties
        oem_props = self.schema.get("OEM", {}).get("properties", [])
        oem_data = self._research_module(company_name, "Company Profile", oem_props)
        company_data["OEM"] = oem_data

        # 2. Research Market Properties
        market_props = self.schema.get("Market", {}).get("properties", [])
        market_data = self._research_module(company_name, "Market Presence", market_props)
        company_data["Market"] = market_data

        # 3. Research Vehicles and their detailed attributes
        # First, find the list of vehicles
        vehicle_list_query = (
            f"List all commercial vehicle models and variants for {company_name} in India"
        )
        web_results = self.crawler.crawl_web(vehicle_list_query)

        # Extract vehicle list using LLM
        vehicle_extraction_prompt = (
            f"Based on the following web data, list all commercial vehicle models and variants for {company_name}. "
            f"Return ONLY a JSON list of strings. Data:\n{json.dumps(web_results)}"
        )
        try:
            vehicles_json = self.llm_manager.generate_response(vehicle_extraction_prompt)
            # Clean JSON if LLM adds markdown
            vehicles_json = vehicles_json.replace("```json", "").replace("```", "").strip()
            vehicles = json.loads(vehicles_json)
        except Exception as e:
            logger.error(f"Failed to extract vehicle list for {company_name}: {e}")
            vehicles = []

        # For each vehicle, research detailed attributes
        for vehicle in vehicles[:10]:  # Limit to top 10 to avoid API exhaustion during population
            logger.info(f"Researching detailed specs for {vehicle}...")
            vehicle_data = self._research_vehicle_details(company_name, vehicle)
            company_data["Vehicles"].append(vehicle_data)

        return company_data

    def _research_module(self, company_name, module_name, properties):
        if not properties:
            return {}

        query = f"{company_name} {module_name} details: {', '.join(properties)}"
        web_data = self.crawler.crawl_web(query)

        prompt = (
            f"Extract the following properties for {company_name} from the provided web data: {', '.join(properties)}.\n"
            f"Return the result as a JSON object where keys are the property names. "
            f"If a property is not found, set it to 'Not Available'.\n\n"
            f"Web Data:\n{json.dumps(web_data)}"
        )

        try:
            response = self.llm_manager.generate_response(prompt)
            response = response.replace("```json", "").replace("```", "").strip()
            return json.loads(response)
        except Exception as e:
            logger.error(f"Error extracting {module_name} for {company_name}: {e}")
            return {prop: "Not Available" for prop in properties}

    def _research_vehicle_details(self, company_name, vehicle_name):
        vehicle_info = {"model_name": vehicle_name}

        # Research Basic and Technical Specs
        tech_specs = self.schema.get("ProductAttributes", {}).get("TechnicalSpecifications", {})
        for section, props in tech_specs.items():
            query = f"{company_name} {vehicle_name} {section} specifications"
            web_data = self.crawler.crawl_web(query)

            prompt = (
                f"Extract the following {section} specifications for {company_name} {vehicle_name} from the web data: {', '.join(props)}.\n"
                f"Return as a JSON object. If not found, use 'Not Available'.\n\n"
                f"Web Data:\n{json.dumps(web_data)}"
            )
            try:
                response = self.llm_manager.generate_response(prompt)
                response = response.replace("```json", "").replace("```", "").strip()
                vehicle_info[section] = json.loads(response)
            except Exception as e:
                logger.error(f"Error extracting {section} for {vehicle_name}: {e}")
                vehicle_info[section] = {prop: "Not Available" for prop in props}

        # Research Commercial and EV Specs
        comm_props = self.schema.get("ProductAttributes", {}).get("CommercialInformation", [])
        ev_props = self.schema.get("ProductAttributes", {}).get("EVSpecifications", [])

        for section, props in [("Commercial", comm_props), ("EV", ev_props)]:
            query = f"{company_name} {vehicle_name} {section} details"
            web_data = self.crawler.crawl_web(query)
            prompt = (
                f"Extract the following {section} details for {company_name} {vehicle_name}: {', '.join(props)}.\n"
                f"Return as a JSON object. If not found, use 'Not Available'.\n\n"
                f"Web Data:\n{json.dumps(web_data)}"
            )
            try:
                response = self.llm_manager.generate_response(prompt)
                response = response.replace("```json", "").replace("```", "").strip()
                vehicle_info[section] = json.loads(response)
            except Exception as e:
                logger.error(f"Error extracting {section} for {vehicle_name}: {e}")
                vehicle_info[section] = {prop: "Not Available" for prop in props}

        return vehicle_info

```
