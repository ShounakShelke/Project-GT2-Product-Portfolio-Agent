"""
One-Time JSON -> Neo4j Import Script.
"""
import os
import json
import asyncio
import logging
from typing import Dict, Any

# Ensure neo4j is installed: pip install neo4j
from neo4j import AsyncGraphDatabase

logger = logging.getLogger(__name__)

async def migrate_data(json_dir: str, neo4j_uri: str, neo4j_user: str, neo4j_password: str):
    logger.info(f"Starting migration from {json_dir} to Neo4j")
    
    driver = AsyncGraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
    
    try:
        # Connect to DB and verify schema
        async with driver.session() as session:
            logger.info("Connected to Neo4j successfully.")
            
            total_processed = 0
            if not os.path.exists(json_dir):
                logger.warning(f"Directory {json_dir} does not exist.")
                return

            # Read JSON files
            for filename in os.listdir(json_dir):
                if not filename.endswith('.json'):
                    continue
                    
                file_path = os.path.join(json_dir, filename)
                with open(file_path, 'r') as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError:
                        logger.error(f"Failed to parse {file_path}")
                        continue
                    
                # Assuming data is a list of nodes
                if isinstance(data, list):
                    for item in data:
                        entity_type = item.get("type", "GenericNode")
                        props = item.get("properties", {})
                        
                        # Use MERGE to avoid duplicates
                        cypher = f"MERGE (n:{entity_type} {{id: $id}}) SET n += $props"
                        await session.run(cypher, id=props.get("id"), props=props)
                        total_processed += 1
                        
            logger.info(f"Migration completed. Processed {total_processed} entities.")
            
            # Validation Step
            result = await session.run("MATCH (n) RETURN count(n) as count")
            record = await result.single()
            if record:
                logger.info(f"Total nodes in Neo4j after migration: {record['count']}")
            
    except Exception as e:
        logger.error(f"Migration failed: {e}")
    finally:
        await driver.close()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Configure with actual paths and credentials when running
    asyncio.run(migrate_data(
        json_dir="../../Profolio Vault/knowledge",
        neo4j_uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        neo4j_user=os.getenv("NEO4J_USER", "neo4j"),
        neo4j_password=os.getenv("NEO4J_PASSWORD", "password")
    ))
