# kg_manager.py

**Path:** `apps\backend\crawler\kg_manager.py`

## Imports
- `json`
- `sqlite3`
- `hashlib`
- `neo4j`
- `config`
- `os`

## Classes
- `KGManager`

## Functions
- `__init__`
- `init_sqlite`
- `load_json`
- `save_json`
- `compute_hash`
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
import os


class KGManager:
    def __init__(self):
        # Ensure DB path exists
        os.makedirs(os.path.dirname(config.SQLITE_DB_PATH), exist_ok=True)
        self.sqlite_conn = sqlite3.connect(config.SQLITE_DB_PATH)

        # We will wrap neo4j in try/except so it doesn't crash if neo4j isn't running yet
        try:
            self.neo4j_driver = GraphDatabase.driver(
                config.NEO4J_URI, auth=(config.NEO4J_USER, config.NEO4J_PASSWORD)
            )
        except Exception as e:
            print(f"Warning: Could not connect to Neo4j at {config.NEO4J_URI}: {e}")
            self.neo4j_driver = None

        self.init_sqlite()

    def init_sqlite(self):
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, "r") as f:
            self.sqlite_conn.executescript(f.read())
        self.sqlite_conn.commit()

    def load_json(self):
        try:
            with open(config.JSON_MASTER_FILE, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Could not find JSON master file at {config.JSON_MASTER_FILE}")
            return {"oems": []}

    def save_json(self, data):
        with open(config.JSON_MASTER_FILE, "w") as f:
            json.dump(data, f, indent=2)

    def compute_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def sync_to_sqlite(self, data):
        cursor = self.sqlite_conn.cursor()
        for oem in data.get("oems", []):
            oem_id = oem.get("oem_id", oem["name"])
            cursor.execute(
                """
                INSERT INTO OEM (oem_id, name, country, headquarters, website, description, annual_revenue, employees)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(oem_id) DO UPDATE SET
                    country=excluded.country,
                    headquarters=excluded.headquarters,
                    website=excluded.website,
                    description=excluded.description,
                    annual_revenue=excluded.annual_revenue,
                    employees=excluded.employees
            """,
                (
                    oem_id,
                    oem["name"],
                    oem.get("country"),
                    oem.get("headquarters"),
                    oem.get("website"),
                    oem.get("description"),
                    oem.get("annual_revenue"),
                    oem.get("employees"),
                ),
            )

            for vehicle in oem.get("products", []):
                v_id = vehicle.get("vehicle_id", vehicle["model_name"])
                cursor.execute(
                    """
                    INSERT INTO Vehicle (vehicle_id, oem_id, category, sub_category, model_name, model_code, variant, generation, launch_date, discontinued, status, image_url, brochure_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(vehicle_id) DO UPDATE SET
                        category=excluded.category,
                        sub_category=excluded.sub_category,
                        model_name=excluded.model_name,
                        model_code=excluded.model_code,
                        variant=excluded.variant,
                        generation=excluded.generation,
                        launch_date=excluded.launch_date,
                        discontinued=excluded.discontinued,
                        status=excluded.status,
                        image_url=excluded.image_url,
                        brochure_url=excluded.brochure_url
                """,
                    (
                        v_id,
                        oem_id,
                        vehicle.get("category"),
                        vehicle.get("sub_category"),
                        vehicle["model_name"],
                        vehicle.get("model_code"),
                        vehicle.get("variant"),
                        vehicle.get("generation"),
                        vehicle.get("launch_date"),
                        vehicle.get("discontinued", False),
                        vehicle.get("status"),
                        vehicle.get("image_url"),
                        vehicle.get("brochure_url"),
                    ),
                )

                # Flatten the specs for sqlite
                ts = vehicle.get("technical_specifications", {})
                dims = ts.get("dimensions", {})
                wt = ts.get("weight", {})
                eng = ts.get("engine", {})
                trans = ts.get("transmission", {})
                ev = ts.get("ev_specifications", {})
                ci = vehicle.get("commercial_information", {})

                cursor.execute(
                    """
                    INSERT INTO Specification (
                        vehicle_id, price, ex_showroom_price, length, width, height, payload, gvw, 
                        engine_name, horsepower, torque, battery_capacity, range
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(vehicle_id) DO UPDATE SET
                        price=excluded.price,
                        payload=excluded.payload,
                        gvw=excluded.gvw,
                        horsepower=excluded.horsepower,
                        torque=excluded.torque,
                        battery_capacity=excluded.battery_capacity,
                        range=excluded.range
                """,
                    (
                        v_id,
                        ci.get("price"),
                        ci.get("ex_showroom_price"),
                        dims.get("length"),
                        dims.get("width"),
                        dims.get("height"),
                        wt.get("payload"),
                        wt.get("gvw"),
                        eng.get("engine_name"),
                        eng.get("horsepower"),
                        eng.get("torque"),
                        ev.get("battery_capacity"),
                        ev.get("range"),
                    ),
                )

        self.sqlite_conn.commit()

    def sync_to_neo4j(self, data):
        if not self.neo4j_driver:
            return
        with self.neo4j_driver.session() as session:
            for oem in data.get("oems", []):
                session.run(
                    """
                    MERGE (o:OEM {name: $name})
                    SET o.country = $country, o.headquarters = $hq, o.website = $web
                """,
                    name=oem["name"],
                    country=oem.get("country"),
                    hq=oem.get("headquarters"),
                    web=oem.get("website"),
                )

                for vehicle in oem.get("products", []):
                    session.run(
                        """
                        MERGE (o:OEM {name: $oem_name})
                        MERGE (v:Vehicle {vehicle_id: $v_id})
                        SET v.model_name = $model_name, v.category = $category
                        MERGE (o)-[:MANUFACTURES]->(v)
                    """,
                        oem_name=oem["name"],
                        v_id=vehicle.get("vehicle_id", vehicle["model_name"]),
                        model_name=vehicle["model_name"],
                        category=vehicle.get("category"),
                    )

                    if "application" in vehicle and isinstance(vehicle["application"], list):
                        for app in vehicle["application"]:
                            session.run(
                                """
                                MERGE (v:Vehicle {vehicle_id: $v_id})
                                MERGE (a:Application {name: $app})
                                MERGE (v)-[:USED_FOR]->(a)
                            """,
                                v_id=vehicle.get("vehicle_id"),
                                app=app,
                            )

    def close(self):
        self.sqlite_conn.close()
        if self.neo4j_driver:
            self.neo4j_driver.close()

```
