// ============================================================================
// Neo4j Knowledge Graph Initialization Script (v0.6)
// This script is idempotent. It can be run multiple times safely.
// It creates constraints, indexes, and merges standard nodes/relationships.
// ============================================================================

// 1. CONSTRAINTS (Ensures uniqueness and prevents duplicates)
CREATE CONSTRAINT oem_name_unique IF NOT EXISTS FOR (o:OEM) REQUIRE o.name IS UNIQUE;
CREATE CONSTRAINT vehicle_id_unique IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.id IS UNIQUE;
CREATE CONSTRAINT category_name_unique IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;
CREATE CONSTRAINT source_url_unique IF NOT EXISTS FOR (s:Source) REQUIRE s.url IS UNIQUE;
CREATE CONSTRAINT market_code_unique IF NOT EXISTS FOR (m:Market) REQUIRE m.code IS UNIQUE;
CREATE CONSTRAINT report_id_unique IF NOT EXISTS FOR (r:Report) REQUIRE r.id IS UNIQUE;
CREATE CONSTRAINT competitor_group_id_unique IF NOT EXISTS FOR (cg:CompetitorGroup) REQUIRE cg.id IS UNIQUE;

// 2. INDEXES (Optimizes lookup speeds)
CREATE INDEX vehicle_name_idx IF NOT EXISTS FOR (v:Vehicle) ON (v.name);
CREATE INDEX source_domain_idx IF NOT EXISTS FOR (s:Source) ON (s.domain);
CREATE INDEX dealer_location_idx IF NOT EXISTS FOR (d:Dealer) ON (d.location);

// 3. BASE NODE MERGES (Reference Data)
MERGE (c1:Category {name: 'SCV'})
MERGE (c2:Category {name: 'LCV'})
MERGE (c3:Category {name: 'ICV'})
MERGE (c4:Category {name: 'MCV'})
MERGE (c5:Category {name: 'HCV'})
MERGE (c6:Category {name: 'BUS'})
MERGE (c7:Category {name: 'EV'})

MERGE (m1:Market {code: 'IN', name: 'India', currency: 'INR'})
MERGE (m2:Market {code: 'GLOBAL', name: 'Global', currency: 'USD'})
MERGE (m3:Market {code: 'EU', name: 'European Union', currency: 'EUR'})
MERGE (m4:Market {code: 'US', name: 'United States', currency: 'USD'})

// 4. DATA IMPORT TEMPLATE (Example of how nodes and relationships are structured)
// In production, this would be wrapped in a LOAD CSV or APOC call traversing the JSON/CSV dump.

// MERGE OEM
MERGE (oem:OEM {name: 'Tata Motors CV'})
  ON CREATE SET oem.founded = 1945, oem.headquarters = 'Mumbai'

// MERGE Vehicle
MERGE (v:Vehicle {id: 'v_tata_ace_gold', name: 'Tata Ace Gold'})
  ON CREATE SET v.payload = '710 kg', v.gvw = '1615 kg'

// RELATIONSHIP: OEM -> MANUFACTURES -> Vehicle
MERGE (oem)-[:MANUFACTURES]->(v)

// RELATIONSHIP: Vehicle -> BELONGS_TO -> Category
WITH v
MATCH (c:Category {name: 'SCV'})
MERGE (v)-[:BELONGS_TO]->(c)

// RELATIONSHIP: Vehicle -> AVAILABLE_IN -> Market
WITH v
MATCH (m:Market {code: 'IN'})
MERGE (v)-[:AVAILABLE_IN]->(m)

// MERGE Source & Brochure
MERGE (src:Source {url: 'https://ace.tatamotors.com/'})
MERGE (brochure:Brochure {url: 'https://ace.tatamotors.com/brochures/tata-ace-brochure.pdf'})
MERGE (v)-[:HAS_SOURCE]->(src)
MERGE (v)-[:HAS_BROCHURE]->(brochure)

// MERGE Sentiment
MERGE (sent:Sentiment {score: 85, summary: 'Highly reliable last-mile delivery truck.'})
MERGE (v)-[:HAS_SENTIMENT]->(sent)

// MERGE Competitor
MERGE (comp:Vehicle {id: 'v_mahindra_jeeto', name: 'Mahindra Jeeto'})
MERGE (v)-[:COMPETES_WITH {strength: 0.9}]->(comp)
MERGE (v)-[:SIMILAR_TO]->(comp)
MERGE (v)-[:ALTERNATIVE_TO]->(comp)

// MERGE Competitor Group
MERGE (cg:CompetitorGroup {id: 'cg_scv_india', name: 'Indian SCV Segment'})
MERGE (v)-[:INCLUDED_IN]->(cg)
MERGE (comp)-[:INCLUDED_IN]->(cg)

// MERGE Battery & EV linking
MERGE (ev:Vehicle {id: 'v_tata_ace_ev', name: 'Tata Ace EV'})
MERGE (batt:Battery {capacity: '21.3 kWh', type: 'LFP'})
MERGE (ev)-[:POWERED_BY]->(batt)
MERGE (ev)-[:HAS_VARIANT]->(v) // Base variant relationship
MERGE (oem)-[:MANUFACTURES]->(ev)

// MERGE Dealer
MERGE (dlr:Dealer {name: 'Tata Motors Dealership Delhi', location: 'Delhi'})
MERGE (ev)-[:AVAILABLE_AT]->(dlr)

// MERGE LaunchEvent
MERGE (le:LaunchEvent {date: '2022-05-05', event_name: 'Ace EV Launch India'})
MERGE (ev)-[:LAUNCHED_IN]->(le)

// MERGE Report
MERGE (r:Report {id: 'rep_tata_2026', title: 'Tata Portfolio 2026', generated_at: timestamp()})
MERGE (v)-[:INCLUDED_IN]->(r)
MERGE (ev)-[:INCLUDED_IN]->(r)
