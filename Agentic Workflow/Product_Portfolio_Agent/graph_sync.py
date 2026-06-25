import json
import logging
from typing import Any
from .graph_service import GraphService

logger = logging.getLogger(__name__)

class GraphSyncAgent:
    """
    Knowledge Graph Agent responsible for synchronizing extracted portfolio intelligence
    into the Neo4j Knowledge Graph.
    """
    def __init__(self, graph_service: GraphService):
        self.graph = graph_service

    async def sync_company_portfolio(self, company_name: str, portfolio_data: dict[str, Any]):
        """
        Takes verified portfolio data and writes it into Neo4j using idempotent MERGE queries.
        """
        try:
            # 1. Merge OEM
            await self.graph.execute_query(
                "MERGE (oem:OEM {name: $oem_name})",
                {"oem_name": company_name}
            )

            # 2. Iterate through vehicles
            catalog = portfolio_data.get("detailed_catalog", [])
            if isinstance(catalog, str):
                try:
                    catalog = json.loads(catalog)
                except Exception:
                    catalog = []
            
            for vehicle in catalog:
                v_name = vehicle.get("name")
                if not v_name:
                    continue
                
                # Merge Vehicle
                await self.graph.execute_query(
                    """
                    MERGE (v:Vehicle {name: $v_name})
                    ON CREATE SET v.payload = $payload, v.gvw = $gvw
                    WITH v
                    MATCH (oem:OEM {name: $oem_name})
                    MERGE (oem)-[:MANUFACTURES]->(v)
                    """,
                    {
                        "v_name": v_name,
                        "oem_name": company_name,
                        "payload": vehicle.get("payload", ""),
                        "gvw": vehicle.get("GVW", "")
                    }
                )

            logger.info(f"Successfully synchronized portfolio for {company_name} to Neo4j.")
            return True
        except Exception as e:
            logger.error(f"Failed to sync graph data: {e}")
            return False
