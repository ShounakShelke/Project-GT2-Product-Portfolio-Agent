// neo4j_queries.cypher
// Node creation and Relationships for Commercial Vehicle Knowledge Graph

// 1. Constraints (Run these once to ensure data integrity)
CREATE CONSTRAINT IF NOT EXISTS FOR (o:OEM) REQUIRE o.name IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.model_name IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (a:Application) REQUIRE a.name IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (s:Source) REQUIRE s.url IS UNIQUE;

// 2. Upsert OEM
// Parameters: $oem_name, $country, $headquarters, $website
MERGE (o:OEM {name: $oem_name})
ON CREATE SET o.country = $country,
              o.headquarters = $headquarters,
              o.website = $website,
              o.created_at = datetime()
ON MATCH SET o.updated_at = datetime(),
             o.country = coalesce($country, o.country),
             o.website = coalesce($website, o.website);

// 3. Upsert Vehicle and Link to OEM
// Parameters: $oem_name, $model_name, $category, $launch_date
MERGE (o:OEM {name: $oem_name})
MERGE (v:Vehicle {model_name: $model_name})
ON CREATE SET v.launch_date = $launch_date, v.created_at = datetime()
ON MATCH SET v.updated_at = datetime()
MERGE (o)-[:MANUFACTURES]->(v);

// 4. Link Vehicle to Category
// Parameters: $model_name, $category_name
MERGE (v:Vehicle {model_name: $model_name})
MERGE (c:Category {name: $category_name})
MERGE (v)-[:BELONGS_TO]->(c);

// 5. Link Vehicle to Application
// Parameters: $model_name, $application_name
MERGE (v:Vehicle {model_name: $model_name})
MERGE (a:Application {name: $application_name})
MERGE (v)-[:USED_FOR]->(a);

// 6. Link Vehicle to Market
// Parameters: $model_name, $country, $region
MERGE (v:Vehicle {model_name: $model_name})
MERGE (m:Market {country: $country, region: $region})
MERGE (v)-[:SOLD_IN]->(m);

// 7. Add Specification to Vehicle
// Parameters: $model_name, $payload, $gvw, $engine_power
MERGE (v:Vehicle {model_name: $model_name})
MERGE (s:Specification {id: v.model_name + "_specs"})
SET s.payload = $payload, s.gvw = $gvw, s.engine_power = $engine_power
MERGE (v)-[:HAS_SPECIFICATION]->(s);

// 8. Add Brochure to Vehicle
// Parameters: $model_name, $brochure_url
MERGE (v:Vehicle {model_name: $model_name})
MERGE (b:Brochure {url: $brochure_url})
MERGE (v)-[:HAS_BROCHURE]->(b);

// 9. Add Source Attribution
// Parameters: $model_name, $source_url
MERGE (v:Vehicle {model_name: $model_name})
MERGE (src:Source {url: $source_url})
MERGE (v)-[:CITED_FROM]->(src);
