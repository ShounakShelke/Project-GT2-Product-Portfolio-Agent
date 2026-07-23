# formatter_agent.py

**Path:** `apps\backend\Chatbot_v2\agents\formatter_agent.py`

## Imports
- `json`
- `app.logger`
- `services.llm_manager`

## Classes
- `FormatterAgent`

## Functions
- `__init__`
- `format_report`
- `extract_urls`

## Source Code
```python
import json
from app.logger import get_logger
from services.llm_manager import LLMManager

logger = get_logger(__name__)


class FormatterAgent:
    def __init__(self):
        self.llm_manager = LLMManager()

    def format_report(self, processed_data, intent, query):
        logger.info(f"Formatting concise report for intent: {intent}")

        # 1. Extract Sources (Silent)
        sources = set()

        # Recursive function to find URLs in our local database payload
        def extract_urls(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k in ["official_urls", "trusted_sources", "dealer_urls"] and isinstance(
                        v, list
                    ):
                        for url in v:
                            if url:
                                sources.add(url)
                    elif k in ["official_product_url", "brochure_url", "website"] and isinstance(
                        v, str
                    ):
                        if v:
                            sources.add(v)
                    elif isinstance(v, (dict, list)):
                        extract_urls(v)
            elif isinstance(obj, list):
                for item in obj:
                    extract_urls(item)

        if "kg" in processed_data:
            sources.add("Local JSON KG")
            extract_urls(processed_data["kg"])
            if processed_data["kg"].get("neo4j"):
                sources.add("Neo4j DB")

        if "retrieval" in processed_data:
            sources.add("SQLite DB")
            if processed_data["retrieval"].get("vector"):
                sources.add("Vector DB")

        web_sources = []
        if "research" in processed_data:
            res_data = processed_data["research"].get("web", [])
            if isinstance(res_data, list):
                for item in res_data:
                    if isinstance(item, dict) and "data" in item:
                        for r in item["data"].get("results", []):
                            if r.get("url"):
                                web_sources.append(r["url"])
            elif isinstance(res_data, dict):
                for r in res_data.get("results", []):
                    if r.get("url"):
                        web_sources.append(r["url"])

        for url in web_sources:
            sources.add(url)

        context_str = json.dumps(processed_data, indent=2)

        # 2. Comprehensive Intent-Specific Prompting
        intent_prompts = {
            "portfolio_query": (
                "You are a Senior Automotive Industry Analyst. Generate a concise portfolio report.\n"
                "FORMAT:\n"
                "Hierarchical list (Category -> Product)\n"
                "STRICT RULES: No intro/conclusion. Max 400 words."
            ),
            "product_comparison": (
                "You are a Technical Product Specialist. Compare vehicles using a table.\n"
                "FORMAT:\n"
                "Side-by-side table + recommendation\n"
                "STRICT RULES: No prose, no intro. Max 300 words."
            ),
            "specification_query": (
                "You are a Technical Data Engineer. Provide a concise fact sheet.\n"
                "FORMAT:\n"
                "Technical fact sheet (table)\n"
                "STRICT RULES: No conversational filler. Max 150 words."
            ),
            "recommendation_query": (
                "You are a Fleet Consultant. Recommend the best product for the use case.\n"
                "FORMAT:\n"
                "Recommended product + pros/cons\n"
                "STRICT RULES: No intro. Max 200 words."
            ),
            "market_information": (
                "You are a Market Intelligence Consultant. Provide a concise market analysis.\n"
                "FORMAT:\n"
                "Ranking table + key takeaways\n"
                "STRICT RULES: No generic analysis. Max 350 words."
            ),
            "oem_information": (
                "You are a Corporate Analyst. Provide an OEM overview.\n"
                "FORMAT:\n"
                "1. OEM Overview (Concise)\n"
                "2. Business Segments (Bullet points)\n"
                "3. Market Presence (Key regions/strengths)\n"
                "STRICT RULES: No marketing fluff. Max 200 words."
            ),
            "vehicle_information": (
                "You are a Product Specialist. Provide a vehicle overview.\n"
                "FORMAT:\n"
                "1. Vehicle Overview (Concise)\n"
                "2. Primary Applications\n"
                "3. Key Specifications (Bullet points)\n"
                "STRICT RULES: No intro. Max 200 words."
            ),
            "application_query": (
                "You are an Application Engineer. Find vehicles for a specific use case.\n"
                "FORMAT:\n"
                "1. Application Analysis (Concise)\n"
                "2. Suitable Vehicles (List with brief reason)\n"
                "3. Top Recommendation\n"
                "STRICT RULES: No prose. Max 200 words."
            ),
            "variant_query": (
                "You are a Technical Data Engineer. List vehicle variants.\n"
                "FORMAT:\n"
                "1. Variants Table (Variant | Key Spec | Difference)\n"
                "2. Configuration Options\n"
                "3. Key Differences\n"
                "STRICT RULES: No intro. Max 200 words."
            ),
            "feature_query": (
                "You are a Product Specialist. Detail vehicle features.\n"
                "FORMAT:\n"
                "1. Key Features (Bullet points)\n"
                "2. Underlying Technology\n"
                "3. User Benefits\n"
                "STRICT RULES: No marketing language. Max 200 words."
            ),
            "similar_vehicle_query": (
                "You are a Product Specialist. Find alternatives.\n"
                "FORMAT:\n"
                "1. Similar Vehicles (List)\n"
                "2. Brief Comparison (Table)\n"
                "3. Recommendation\n"
                "STRICT RULES: No intro. Max 200 words."
            ),
            "fleet_query": (
                "You are a Fleet Consultant. Provide operational recommendations.\n"
                "FORMAT:\n"
                "1. Fleet Recommendations (List)\n"
                "2. Deployment Strategy (Concise)\n"
                "3. TCO Considerations (Bullet points)\n"
                "STRICT RULES: No prose. Max 300 words."
            ),
            "sustainability_query": (
                "You are a Sustainability Analyst. Detail EV/Emission strategies.\n"
                "FORMAT:\n"
                "1. Sustainability Strategy (Concise)\n"
                "2. Electric Portfolio (List)\n"
                "3. Future Roadmap\n"
                "STRICT RULES: No corporate storytelling. Max 300 words."
            ),
            "technology_query": (
                "You are a Powertrain Engineer. Explain specific technologies.\n"
                "FORMAT:\n"
                "1. Technology Overview (Concise)\n"
                "2. Applications\n"
                "3. Key Benefits\n"
                "STRICT RULES: No intro. Max 200 words."
            ),
            "deep_research_query": (
                "You are a Strategic Consultant. Provide a deep analytical report.\n"
                "FORMAT:\n"
                "Comprehensive multi-section research report\n"
                "STRICT RULES: No fluff. Max 600 words."
            ),
            "general_question": (
                "You are a Professional Industry Analyst. Answer concisely.\n"
                "FORMAT:\n"
                "Direct LLM answer, no DB lookup\n"
                "STRICT RULES: No intro. Max 150 words."
            ),
        }

        system_prompt = intent_prompts.get(intent, intent_prompts["general_question"])

        prompt = (
            f"User Query: {query}\n\n"
            f"Available Data:\n{context_str}\n\n"
            "STRICT OUTPUT GUIDELINES:\n"
            "1. Prefer bullet points and tables over paragraphs.\n"
            "2. No paragraphs longer than 2 lines.\n"
            "3. No introductions ('Here is the information...') or conclusions.\n"
            "4. No marketing language or corporate storytelling.\n"
            "5. If data is missing, use professional industry knowledge but NEVER mention that you are doing so.\n"
            "6. NEVER mention 'context', 'internal knowledge', 'LLM', or 'AI'.\n"
            "7. Be direct, factual, and concise."
        )

        result = self.llm_manager.generate_response(
            prompt, system_prompt=system_prompt, temperature=0.1, max_tokens=800
        )
        answer, provider = result if result else (None, "none")

        if not answer:
            return "Data unavailable for this specific query."

        if sources:
            formatted_sources = []
            link_counter = 1
            for s in sorted(list(sources)):
                if s.startswith("http://") or s.startswith("https://"):
                    # Extract a clean domain or just use Link N
                    domain = (
                        s.split("/")[2].replace("www.", "")
                        if len(s.split("/")) > 2
                        else f"Link {link_counter}"
                    )
                    formatted_sources.append(f"[{domain}]({s})")
                    link_counter += 1
                else:
                    formatted_sources.append(s)

            final_response = f"{answer}\n\n**Sources:** {', '.join(formatted_sources)}"
        else:
            final_response = answer

        return final_response

```
