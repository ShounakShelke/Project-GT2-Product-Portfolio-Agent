# kg_manager.py

**Path:** `archive\kg_manager.py`

## Imports
- `json`
- `sqlite3`
- `hashlib`
- `neo4j`
- `config`

## Classes
- `KGManager`

## Functions
- `__init__`
- `init_sqlite`
- `get_page_hash`
- `update_page_hash`
- `compute_hash`
- `load_json`
- `save_json`
- `sync_to_sqlite`
- `sync_to_neo4j`
- `close`

## Source Code
```python
import json
import sqlite3
import hashlib
from neo4j import GraphDatabase
import config

class KGManager:
    def __init__(self):
        self.sqlite_conn = sqlite3.connect(config.SQLITE_DB_PATH)
        self.neo4j_driver = GraphDatabase.driver(
            config.NEO4J_URI, 
            auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
        )
        self.init_sqlite()

    def init_sqlite(self):
        try:
            with open('schema.sql', 'r', encoding='utf-8') as f:
                self.sqlite_conn.executescript(f.read())
            self.sqlite_conn.commit()
        except Exception as e:
            print(f"Error initializing SQLite: {e}")
            raise

    def get_page_hash(self, url):
        cursor = self.sqlite_conn.cursor()
        cursor.execute("SELECT page_hash FROM Source WHERE url=?", (url,))
        result = cursor.fetchone()
        return result[0] if result else None

    def update_page_hash(self, url, new_hash, tier=1, desc=""):
        cursor = self.sqlite_conn.cursor()
        cursor.execute("""
            INSERT INTO Source (url, tier, description) 
            VALUES (?, ?, ?)
            ON CONFLICT(url) DO NOTHING
        """, (url, tier, desc))
        
        # update hash logic here...
        # For simplicity, if we added a page_hash column to Source...
        # Or store it in Vehicle/Brochure as per schema.
        self.sqlite_conn.commit()

    def compute_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def load_json(self):
        try:
            with open(config.JSON_MASTER_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"oems": []}

    def save_json(self, data):
        with open(config.JSON_MASTER_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    def sync_to_sqlite(self, data):
        cursor = self.sqlite_conn.cursor()
        for oem in data.get('oems', []):
            cursor.execute("""
                INSERT INTO OEM (name, country, headquarters, website)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    country=excluded.country,
                    headquarters=excluded.headquarters,
                    website=excluded.website
            """, (oem['name'], oem.get('country'), oem.get('headquarters'), oem.get('website')))
            
            cursor.execute("SELECT oem_id FROM OEM WHERE name=?", (oem['name'],))
            oem_id = cursor.fetchone()[0]
            
            for vehicle in oem.get('vehicles', []):
                cursor.execute("""
                    INSERT INTO Vehicle (oem_id, model_name, launch_date, brochure_url)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(model_name) DO UPDATE SET
                        launch_date=excluded.launch_date,
                        brochure_url=excluded.brochure_url
                """, (oem_id, vehicle['model_name'], vehicle.get('launch_date'), vehicle.get('brochure_url')))
        
        self.sqlite_conn.commit()

    def sync_to_neo4j(self, data):
        with self.neo4j_driver.session() as session:
            for oem in data.get('oems', []):
                session.run("""
                    MERGE (o:OEM {name: $name})
                    SET o.country = $country, o.headquarters = $hq, o.website = $web
                """, name=oem['name'], country=oem.get('country'), hq=oem.get('headquarters'), web=oem.get('website'))
                
                for vehicle in oem.get('vehicles', []):
                    session.run("""
                        MERGE (o:OEM {name: $oem_name})
                        MERGE (v:Vehicle {model_name: $model_name})
                        SET v.launch_date = $launch_date
                        MERGE (o)-[:MANUFACTURES]->(v)
                    """, oem_name=oem['name'], model_name=vehicle['model_name'], launch_date=vehicle.get('launch_date'))
                    
                    if 'category' in vehicle:
                        session.run("""
                            MERGE (v:Vehicle {model_name: $model_name})
                            MERGE (c:Category {name: $category})
                            MERGE (v)-[:BELONGS_TO]->(c)
                        """, model_name=vehicle['model_name'], category=vehicle['category'])

    def close(self):
        self.sqlite_conn.close()
        self.neo4j_driver.close()

```
