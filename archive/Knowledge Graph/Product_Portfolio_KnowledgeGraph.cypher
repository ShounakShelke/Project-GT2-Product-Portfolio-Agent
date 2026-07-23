// =============================================================================
// PRODUCT PORTFOLIO INTELLIGENCE PLATFORM — NEO4J KNOWLEDGE GRAPH
// Generated from: company_product_details.json + TATA_MOTORS_CV.json
// Target: Neo4j 5.x
// =============================================================================


// =============================================================================
// SECTION 1: CONSTRAINTS
// =============================================================================

CREATE CONSTRAINT oem_name_unique              IF NOT EXISTS FOR (o:OEM)            REQUIRE o.name IS UNIQUE;
CREATE CONSTRAINT vehicle_id_unique            IF NOT EXISTS FOR (v:Vehicle)        REQUIRE v.id IS UNIQUE;
CREATE CONSTRAINT variant_id_unique            IF NOT EXISTS FOR (vr:Variant)       REQUIRE vr.id IS UNIQUE;
CREATE CONSTRAINT category_code_unique         IF NOT EXISTS FOR (c:Category)       REQUIRE c.code IS UNIQUE;
CREATE CONSTRAINT productfamily_name_unique    IF NOT EXISTS FOR (pf:ProductFamily) REQUIRE pf.name IS UNIQUE;
CREATE CONSTRAINT fueltype_name_unique         IF NOT EXISTS FOR (ft:FuelType)      REQUIRE ft.name IS UNIQUE;
CREATE CONSTRAINT market_code_unique           IF NOT EXISTS FOR (m:Market)         REQUIRE m.code IS UNIQUE;
CREATE CONSTRAINT region_name_unique           IF NOT EXISTS FOR (r:Region)         REQUIRE r.name IS UNIQUE;
CREATE CONSTRAINT application_name_unique      IF NOT EXISTS FOR (a:Application)    REQUIRE a.name IS UNIQUE;
CREATE CONSTRAINT source_url_unique            IF NOT EXISTS FOR (s:Source)         REQUIRE s.url IS UNIQUE;
CREATE CONSTRAINT brochure_url_unique          IF NOT EXISTS FOR (b:Brochure)       REQUIRE b.url IS UNIQUE;
CREATE CONSTRAINT technology_name_unique       IF NOT EXISTS FOR (t:Technology)     REQUIRE t.name IS UNIQUE;
CREATE CONSTRAINT platform_name_unique         IF NOT EXISTS FOR (p:Platform)       REQUIRE p.name IS UNIQUE;
CREATE CONSTRAINT competitorgroup_name_unique  IF NOT EXISTS FOR (cg:CompetitorGroup) REQUIRE cg.name IS UNIQUE;
CREATE CONSTRAINT dealer_id_unique             IF NOT EXISTS FOR (d:Dealer)         REQUIRE d.id IS UNIQUE;
CREATE CONSTRAINT news_id_unique               IF NOT EXISTS FOR (n:News)           REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT launchevent_id_unique        IF NOT EXISTS FOR (le:LaunchEvent)   REQUIRE le.id IS UNIQUE;
CREATE CONSTRAINT report_id_unique             IF NOT EXISTS FOR (rp:Report)        REQUIRE rp.id IS UNIQUE;
CREATE CONSTRAINT image_url_unique             IF NOT EXISTS FOR (img:Image)        REQUIRE img.url IS UNIQUE;
CREATE CONSTRAINT document_url_unique          IF NOT EXISTS FOR (doc:Document)     REQUIRE doc.url IS UNIQUE;
CREATE CONSTRAINT battery_id_unique            IF NOT EXISTS FOR (bat:Battery)      REQUIRE bat.id IS UNIQUE;
CREATE CONSTRAINT sentiment_id_unique          IF NOT EXISTS FOR (sen:Sentiment)    REQUIRE sen.id IS UNIQUE;


// =============================================================================
// SECTION 2: INDEXES
// =============================================================================

CREATE INDEX vehicle_name_idx          IF NOT EXISTS FOR (v:Vehicle)        ON (v.name);
CREATE INDEX vehicle_category_idx      IF NOT EXISTS FOR (v:Vehicle)        ON (v.category_code);
CREATE INDEX vehicle_fuel_idx          IF NOT EXISTS FOR (v:Vehicle)        ON (v.fuel_type);
CREATE INDEX vehicle_gvw_idx           IF NOT EXISTS FOR (v:Vehicle)        ON (v.gvw);
CREATE INDEX vehicle_payload_idx       IF NOT EXISTS FOR (v:Vehicle)        ON (v.payload);
CREATE INDEX vehicle_updated_idx       IF NOT EXISTS FOR (v:Vehicle)        ON (v.last_updated);
CREATE INDEX oem_name_idx              IF NOT EXISTS FOR (o:OEM)            ON (o.name);
CREATE INDEX category_parent_idx       IF NOT EXISTS FOR (c:Category)       ON (c.parent_category);
CREATE INDEX source_type_idx           IF NOT EXISTS FOR (s:Source)         ON (s.source_type);
CREATE INDEX source_verified_idx       IF NOT EXISTS FOR (s:Source)         ON (s.last_verified);
CREATE INDEX news_date_idx             IF NOT EXISTS FOR (n:News)           ON (n.published_date);
CREATE INDEX launchevent_date_idx      IF NOT EXISTS FOR (le:LaunchEvent)   ON (le.date);
CREATE FULLTEXT INDEX vehicle_fulltext IF NOT EXISTS FOR (v:Vehicle)        ON EACH [v.name, v.application, v.description];
CREATE FULLTEXT INDEX oem_fulltext     IF NOT EXISTS FOR (o:OEM)            ON EACH [o.name, o.description];


// =============================================================================
// SECTION 3: CATEGORY SEED DATA
// =============================================================================

UNWIND [
  { code: 'SCV',                   name: 'Small Commercial Vehicle',           parent: null },
  { code: 'PICKUP',                name: 'Pickup Truck',                        parent: null },
  { code: 'LCV',                   name: 'Light Commercial Vehicle',            parent: null },
  { code: 'ICV',                   name: 'Intermediate Commercial Vehicle',     parent: null },
  { code: 'MCV',                   name: 'Medium Commercial Vehicle',           parent: null },
  { code: 'HCV',                   name: 'Heavy Commercial Vehicle',            parent: null },
  { code: 'TIPPER',                name: 'Tipper / Dumper Truck',               parent: 'HCV' },
  { code: 'TRACTOR',               name: 'Tractor Truck / Prime Mover',         parent: 'HCV' },
  { code: 'BUS_CITY',              name: 'City Bus',                            parent: null },
  { code: 'BUS_SCHOOL',            name: 'School Bus',                          parent: null },
  { code: 'BUS_STAFF',             name: 'Staff / Shuttle Bus',                 parent: null },
  { code: 'BUS_COACH',             name: 'Luxury / Touring Coach',              parent: null },
  { code: 'BUS_ELECTRIC',          name: 'Electric Bus',                        parent: null },
  { code: 'THREE_WHEELER_CARGO',   name: 'Three-Wheeler Cargo',                 parent: 'SCV' },
  { code: 'THREE_WHEELER_PASSENGER', name: 'Three-Wheeler Passenger',           parent: null },
  { code: 'VAN',                   name: 'Cargo / Passenger Van',               parent: null },
  { code: 'SPECIAL_PURPOSE',       name: 'Special Purpose Vehicle',             parent: null },
  { code: 'AUTONOMOUS',            name: 'Autonomous / Self-Driving Vehicle',   parent: null },
  { code: 'HYDROGEN',              name: 'Hydrogen Fuel Cell Vehicle',           parent: null },
  { code: 'SOLAR_EV',              name: 'Solar Electric Vehicle',              parent: null },
  { code: 'CONCEPT',               name: 'Concept / Prototype',                 parent: null }
] AS cat
MERGE (c:Category { code: cat.code })
SET c.name            = cat.name,
    c.parent_category = cat.parent,
    c.last_updated    = datetime();


// =============================================================================
// SECTION 4: FUEL TYPES
// =============================================================================

UNWIND ['Diesel', 'Petrol', 'CNG', 'LNG', 'Electric', 'Hydrogen', 'Bi-Fuel', 'Hybrid'] AS fuel
MERGE (ft:FuelType { name: fuel });


// =============================================================================
// SECTION 5: REGIONS & MARKETS
// =============================================================================

MERGE (r_india:Region { name: 'India' });
MERGE (r_global:Region { name: 'Global' });
MERGE (r_europe:Region { name: 'Europe' });
MERGE (r_na:Region { name: 'North America' });

MERGE (m_india:Market { code: 'IN' })
SET m_india.name = 'India', m_india.currency = 'INR';

MERGE (m_global:Market { code: 'GLOBAL' })
SET m_global.name = 'Global', m_global.currency = 'USD';

MERGE (m_eu:Market { code: 'EU' })
SET m_eu.name = 'European Union', m_eu.currency = 'EUR';

MERGE (m_us:Market { code: 'US' })
SET m_us.name = 'United States', m_us.currency = 'USD';

MATCH (m:Market { code: 'IN' }), (r:Region { name: 'India' })      MERGE (m)-[:LOCATED_IN]->(r);
MATCH (m:Market { code: 'GLOBAL' }), (r:Region { name: 'Global' }) MERGE (m)-[:LOCATED_IN]->(r);
MATCH (m:Market { code: 'EU' }), (r:Region { name: 'Europe' })     MERGE (m)-[:LOCATED_IN]->(r);
MATCH (m:Market { code: 'US' }), (r:Region { name: 'North America' }) MERGE (m)-[:LOCATED_IN]->(r);


// =============================================================================
// SECTION 6: TECHNOLOGIES
// =============================================================================

UNWIND [
  'Battery Electric Vehicle (BEV)',
  'Compressed Natural Gas (CNG)',
  'Liquefied Natural Gas (LNG)',
  'Hydrogen Fuel Cell (FCEV)',
  'Diesel Common Rail',
  'BS6 Emission Compliant',
  'Bi-Fuel (CNG + Petrol)',
  'Regenerative Braking',
  'Fleet Telematics',
  'Advanced Driver Assistance Systems (ADAS)',
  'Autonomous Driving',
  'Solar Charging',
  'Over-the-Air Updates (OTA)',
  'Lithium Iron Phosphate (LFP) Battery',
  '4x4 Drive'
] AS tech
MERGE (t:Technology { name: tech });


// =============================================================================
// SECTION 7: PLATFORMS
// =============================================================================

UNWIND [
  { name: 'Ace Platform',         oem: 'TATA MOTORS' },
  { name: 'Intra Platform',       oem: 'TATA MOTORS' },
  { name: 'Yodha Platform',       oem: 'TATA MOTORS' },
  { name: 'Ultra Platform',       oem: 'TATA MOTORS' },
  { name: 'Signa-Prima Platform', oem: 'TATA MOTORS' },
  { name: 'Starbus Platform',     oem: 'TATA MOTORS' },
  { name: 'EV Bus Platform',      oem: 'MULTI-OEM'   },
  { name: 'Generic LCV Platform', oem: 'MULTI-OEM'   }
] AS plat
MERGE (p:Platform { name: plat.name })
SET p.owner_oem = plat.oem;


// =============================================================================
// SECTION 8: PRODUCT FAMILIES (TATA MOTORS)
// =============================================================================

UNWIND [
  { name: 'Ace',      description: 'Sub-1T Mini Truck Family' },
  { name: 'Intra',    description: 'Pickup Truck 1T–1.7T Family' },
  { name: 'Yodha',    description: 'Pickup Truck 1.1T–2T Rugged Family' },
  { name: 'Ultra',    description: 'Light Truck 7T Payload Family' },
  { name: 'LPT',      description: 'Light-Medium Truck Platform Family' },
  { name: '407',      description: '2.5T Short-Haul Truck Family' },
  { name: 'Signa',    description: 'Heavy Truck & Tipper Family' },
  { name: 'Prima',    description: 'Long-Haul Premium Truck Family' },
  { name: 'Azura',    description: 'Performance Logistics Truck Family' },
  { name: 'Starbus',  description: 'City & School Bus Family' },
  { name: 'Winger',   description: 'Mini-Bus / Van Family' },
  { name: 'CityRide', description: 'Suburban Bus Family' }
] AS fam
MERGE (pf:ProductFamily { name: fam.name })
SET pf.description = fam.description,
    pf.oem         = 'TATA MOTORS';


// =============================================================================
// SECTION 9: TATA MOTORS OEM NODE
// =============================================================================

MERGE (tata:OEM { name: 'TATA MOTORS' })
SET tata.full_name    = 'Tata Motors Limited',
    tata.hq           = 'Mumbai, India',
    tata.official_url = 'https://commercial.tatamotors.com/',
    tata.description  = 'Indias largest commercial vehicle manufacturer',
    tata.founded      = 1945,
    tata.last_updated = datetime();

MATCH (tata:OEM { name: 'TATA MOTORS' }), (m:Market { code: 'IN' })
MERGE (tata)-[:OPERATES_IN]->(m);


// =============================================================================
// SECTION 10: TATA MOTORS VEHICLES (from TATA_MOTORS_CV.json)
// =============================================================================

// ----- ACE FAMILY -----

MERGE (v1:Vehicle { id: 'TM-ACE-001' })
SET v1.name             = 'Tata Ace',
    v1.application      = 'Last-mile delivery, urban logistics',
    v1.price            = '₹4.0–4.5 Lakh',
    v1.payload          = 710,
    v1.gvw              = 1510,
    v1.passengers       = 'Driver + 1',
    v1.range            = 450,
    v1.fuel_type        = 'Diesel',
    v1.category_code    = 'SCV',
    v1.description      = 'Entry-level mini truck for last-mile delivery',
    v1.last_updated     = datetime(),
    v1.confidence_score = 0.95;

MERGE (v2:Vehicle { id: 'TM-ACE-002' })
SET v2.name             = 'Tata Ace Gold',
    v2.application      = 'Last-mile delivery, FMCG distribution',
    v2.price            = '₹4.5–6.0 Lakh',
    v2.payload          = 750,
    v2.gvw              = 1615,
    v2.passengers       = 'Driver + 1',
    v2.range            = 400,
    v2.fuel_type        = 'Diesel',
    v2.category_code    = 'SCV',
    v2.description      = 'Gold variant of Tata Ace with higher payload',
    v2.last_updated     = datetime(),
    v2.confidence_score = 0.95;

MERGE (v3:Vehicle { id: 'TM-ACE-003' })
SET v3.name             = 'Tata Ace EV',
    v3.application      = 'Last-mile delivery, e-commerce, green logistics',
    v3.price            = '₹8.5–12.0 Lakh',
    v3.payload          = 600,
    v3.gvw              = 1840,
    v3.passengers       = 'Driver + 1',
    v3.range            = 154,
    v3.fuel_type        = 'Electric',
    v3.category_code    = 'SCV',
    v3.description      = 'All-electric Ace for zero-emission urban delivery',
    v3.last_updated     = datetime(),
    v3.confidence_score = 0.95;

MERGE (v4:Vehicle { id: 'TM-ACE-004' })
SET v4.name             = 'Tata Ace Pro',
    v4.application      = 'Urban distribution, retail transportation',
    v4.price            = '₹5.0–6.0 Lakh',
    v4.payload          = 750,
    v4.gvw              = 1460,
    v4.passengers       = 'Driver + 1',
    v4.range            = 350,
    v4.fuel_type        = 'Petrol',
    v4.category_code    = 'SCV',
    v4.description      = 'Petrol-powered Ace for retail transport',
    v4.last_updated     = datetime(),
    v4.confidence_score = 0.95;

MERGE (v5:Vehicle { id: 'TM-ACE-005' })
SET v5.name             = 'Tata Ace Bi-Fuel',
    v5.application      = 'Inter-city & intra-city operations',
    v5.price            = '₹6.0–6.5 Lakh',
    v5.payload          = 600,
    v5.gvw              = 1535,
    v5.passengers       = 'Driver + 1',
    v5.range            = 500,
    v5.fuel_type        = 'Bi-Fuel',
    v5.category_code    = 'SCV',
    v5.description      = 'CNG + Petrol Ace for extended range operations',
    v5.last_updated     = datetime(),
    v5.confidence_score = 0.95;

// ----- INTRA FAMILY -----

MERGE (v6:Vehicle { id: 'TM-INTRA-001' })
SET v6.name             = 'Tata Intra V10',
    v6.application      = 'Moderate load delivery, urban distribution',
    v6.price            = '₹7.2–7.5 Lakh',
    v6.payload          = 1000,
    v6.gvw              = 2120,
    v6.passengers       = 'Driver + 1',
    v6.range            = 500,
    v6.fuel_type        = 'Diesel',
    v6.category_code    = 'PICKUP',
    v6.description      = 'Entry Intra pickup for 1T payload urban runs',
    v6.last_updated     = datetime(),
    v6.confidence_score = 0.95;

MERGE (v7:Vehicle { id: 'TM-INTRA-002' })
SET v7.name             = 'Tata Intra V20',
    v7.application      = 'Heavy payload distribution',
    v7.price            = '₹8.0–8.5 Lakh',
    v7.payload          = 1200,
    v7.gvw              = 2275,
    v7.passengers       = 'Driver + 1',
    v7.range            = 450,
    v7.fuel_type        = 'Diesel',
    v7.category_code    = 'PICKUP',
    v7.description      = 'Mid-range Intra pickup for 1.2T payload',
    v7.last_updated     = datetime(),
    v7.confidence_score = 0.95;

MERGE (v8:Vehicle { id: 'TM-INTRA-003' })
SET v8.name             = 'Tata Intra V20 Gold',
    v8.application      = 'Premium payload distribution',
    v8.price            = '₹8.1–9.5 Lakh',
    v8.payload          = 1200,
    v8.gvw              = 2275,
    v8.passengers       = 'Driver + 1',
    v8.range            = 450,
    v8.fuel_type        = 'Diesel',
    v8.category_code    = 'PICKUP',
    v8.description      = 'Gold trim Intra V20 with premium features',
    v8.last_updated     = datetime(),
    v8.confidence_score = 0.95;

MERGE (v9:Vehicle { id: 'TM-INTRA-004' })
SET v9.name             = 'Tata Intra V20 Bi-Fuel',
    v9.application      = 'Eco-friendly operations, longer trips',
    v9.price            = '₹8.5–9.0 Lakh',
    v9.payload          = 1000,
    v9.gvw              = 2275,
    v9.passengers       = 'Driver + 1',
    v9.range            = 700,
    v9.fuel_type        = 'CNG',
    v9.category_code    = 'PICKUP',
    v9.description      = 'CNG-powered Intra V20 for eco-friendly long hauls',
    v9.last_updated     = datetime(),
    v9.confidence_score = 0.95;

MERGE (v10:Vehicle { id: 'TM-INTRA-005' })
SET v10.name             = 'Tata Intra V30',
    v10.application      = 'High-capacity commercial distribution',
    v10.price            = '₹8.5–9.0 Lakh',
    v10.payload          = 1300,
    v10.gvw              = 2565,
    v10.passengers       = 'Driver + 1',
    v10.range            = 500,
    v10.fuel_type        = 'Diesel',
    v10.category_code    = 'PICKUP',
    v10.description      = 'High-capacity Intra for 1.3T distribution',
    v10.last_updated     = datetime(),
    v10.confidence_score = 0.95;

MERGE (v11:Vehicle { id: 'TM-INTRA-006' })
SET v11.name             = 'Tata Intra V30 Gold',
    v11.application      = 'Premium high-capacity distribution',
    v11.price            = '₹8.2–8.5 Lakh',
    v11.payload          = 1300,
    v11.gvw              = 2565,
    v11.passengers       = 'Driver + 1',
    v11.range            = 500,
    v11.fuel_type        = 'Diesel',
    v11.category_code    = 'PICKUP',
    v11.description      = 'Gold trim Intra V30',
    v11.last_updated     = datetime(),
    v11.confidence_score = 0.95;

MERGE (v12:Vehicle { id: 'TM-INTRA-007' })
SET v12.name             = 'Tata Intra V40',
    v12.application      = 'Inter-city heavy transport',
    v12.price            = '₹9.0–9.3 Lakh',
    v12.payload          = 1525,
    v12.gvw              = 3000,
    v12.passengers       = 'Driver + 1',
    v12.range            = 600,
    v12.fuel_type        = 'Diesel',
    v12.category_code    = 'PICKUP',
    v12.description      = 'Inter-city heavy pickup at 3T GVW',
    v12.last_updated     = datetime(),
    v12.confidence_score = 0.95;

MERGE (v13:Vehicle { id: 'TM-INTRA-008' })
SET v13.name             = 'Tata Intra V40 CNG',
    v13.application      = 'Inter-city green heavy transport',
    v13.price            = '₹9.3–9.6 Lakh',
    v13.payload          = 1500,
    v13.gvw              = 3000,
    v13.passengers       = 'Driver + 1',
    v13.range            = 800,
    v13.fuel_type        = 'CNG',
    v13.category_code    = 'PICKUP',
    v13.description      = 'CNG Intra V40 for green inter-city runs',
    v13.last_updated     = datetime(),
    v13.confidence_score = 0.95;

MERGE (v14:Vehicle { id: 'TM-INTRA-009' })
SET v14.name             = 'Tata Intra V50',
    v14.application      = 'Bulky material transport, logistics',
    v14.price            = '₹9.4–9.8 Lakh',
    v14.payload          = 1500,
    v14.gvw              = 2940,
    v14.passengers       = 'Driver + 1',
    v14.range            = 600,
    v14.fuel_type        = 'Diesel',
    v14.category_code    = 'PICKUP',
    v14.description      = 'Bulky cargo Intra with wide deck',
    v14.last_updated     = datetime(),
    v14.confidence_score = 0.95;

MERGE (v15:Vehicle { id: 'TM-INTRA-010' })
SET v15.name             = 'Tata Intra V50 Gold',
    v15.application      = 'Premium bulky material transport',
    v15.price            = '₹9.5–10.0 Lakh',
    v15.payload          = 1500,
    v15.gvw              = 2940,
    v15.passengers       = 'Driver + 1',
    v15.range            = 600,
    v15.fuel_type        = 'Diesel',
    v15.category_code    = 'PICKUP',
    v15.description      = 'Gold trim Intra V50',
    v15.last_updated     = datetime(),
    v15.confidence_score = 0.95;

MERGE (v16:Vehicle { id: 'TM-INTRA-011' })
SET v16.name             = 'Tata Intra V70',
    v16.application      = 'Heavy-duty pickup operations, wide cargo',
    v16.price            = '₹9.7–10.5 Lakh',
    v16.payload          = 1700,
    v16.gvw              = 3210,
    v16.passengers       = 'Driver + 1',
    v16.range            = 650,
    v16.fuel_type        = 'Diesel',
    v16.category_code    = 'PICKUP',
    v16.description      = 'Top-end Intra for 1.7T heavy-duty cargo',
    v16.last_updated     = datetime(),
    v16.confidence_score = 0.95;

// ----- YODHA FAMILY -----

MERGE (v17:Vehicle { id: 'TM-YODHA-001' })
SET v17.name             = 'Tata Yodha 2.0',
    v17.application      = 'Agri-goods, heavy construction materials',
    v17.price            = '₹9.5–10.0 Lakh',
    v17.payload          = 2000,
    v17.gvw              = 3840,
    v17.passengers       = 'Driver + 1',
    v17.range            = 700,
    v17.fuel_type        = 'Diesel',
    v17.category_code    = 'PICKUP',
    v17.description      = 'Heavy-duty Yodha for 2T agri and construction',
    v17.last_updated     = datetime(),
    v17.confidence_score = 0.95;

MERGE (v18:Vehicle { id: 'TM-YODHA-002' })
SET v18.name             = 'Tata Yodha Pickup',
    v18.application      = 'General cargo, rural logistics',
    v18.price            = '₹9.9–10.5 Lakh',
    v18.payload          = 1700,
    v18.gvw              = 3490,
    v18.passengers       = 'Driver + 1',
    v18.range            = 650,
    v18.fuel_type        = 'Diesel',
    v18.category_code    = 'PICKUP',
    v18.description      = 'Standard Yodha for rural logistics',
    v18.last_updated     = datetime(),
    v18.confidence_score = 0.95;

MERGE (v19:Vehicle { id: 'TM-YODHA-003' })
SET v19.name             = 'Tata Yodha Crew Cabin',
    v19.application      = 'Dual-use passenger and cargo transport',
    v19.price            = '₹10.0–10.6 Lakh',
    v19.payload          = 1140,
    v19.gvw              = 2990,
    v19.passengers       = 'Driver + 3',
    v19.range            = 650,
    v19.fuel_type        = 'Diesel',
    v19.category_code    = 'PICKUP',
    v19.description      = 'Crew cabin Yodha for passenger + cargo dual use',
    v19.last_updated     = datetime(),
    v19.confidence_score = 0.95;

MERGE (v20:Vehicle { id: 'TM-YODHA-004' })
SET v20.name             = 'Tata Yodha 4x4',
    v20.application      = 'Off-road transport, hilly terrains',
    v20.price            = '₹10.5–11.5 Lakh',
    v20.payload          = 1210,
    v20.gvw              = 2990,
    v20.passengers       = 'Driver + 1',
    v20.range            = 600,
    v20.fuel_type        = 'Diesel',
    v20.category_code    = 'PICKUP',
    v20.description      = '4x4 Yodha for off-road and hilly terrain operations',
    v20.last_updated     = datetime(),
    v20.confidence_score = 0.95;

// ----- LIGHT & MEDIUM TRUCK FAMILY -----

MERGE (v21:Vehicle { id: 'TM-LT-001' })
SET v21.name             = 'Tata Ultra series',
    v21.application      = 'FMCG, e-commerce, white goods, logistics',
    v21.price            = '₹15.0–30.0 Lakh',
    v21.payload          = 7000,
    v21.gvw              = 10300,
    v21.passengers       = 'Driver + 2',
    v21.range            = 800,
    v21.fuel_type        = 'Diesel',
    v21.category_code    = 'LCV',
    v21.description      = 'Light truck series for urban logistics up to 7T payload',
    v21.last_updated     = datetime(),
    v21.confidence_score = 0.90;

MERGE (v22:Vehicle { id: 'TM-LT-002' })
SET v22.name             = 'Tata LPT series',
    v22.application      = 'Long haulage, versatile cargo, bulk transport',
    v22.price            = '₹16.0–28.0 Lakh',
    v22.payload          = 10000,
    v22.gvw              = 16300,
    v22.passengers       = 'Driver + 2',
    v22.range            = 1000,
    v22.fuel_type        = 'Diesel',
    v22.category_code    = 'ICV',
    v22.description      = 'Long-haul LPT series for up to 10T payload',
    v22.last_updated     = datetime(),
    v22.confidence_score = 0.90;

MERGE (v23:Vehicle { id: 'TM-LT-003' })
SET v23.name             = 'Tata 407 platform variants',
    v23.application      = 'Short-haul distribution, intra-city logistics',
    v23.price            = '₹12.0–15.0 Lakh',
    v23.payload          = 2500,
    v23.gvw              = 4995,
    v23.passengers       = 'Driver + 1',
    v23.range            = 500,
    v23.fuel_type        = 'Diesel',
    v23.category_code    = 'LCV',
    v23.description      = 'Classic Tata 407 platform for short-haul city runs',
    v23.last_updated     = datetime(),
    v23.confidence_score = 0.90;

// ----- HEAVY TRUCK FAMILY -----

MERGE (v24:Vehicle { id: 'TM-HT-001' })
SET v24.name             = 'Tata Signa series',
    v24.application      = 'Heavy construction, mining, bulk freight',
    v24.price            = '₹30.0–55.0 Lakh',
    v24.payload          = 28000,
    v24.gvw              = 40000,
    v24.passengers       = 'Driver + 1',
    v24.range            = 1200,
    v24.fuel_type        = 'Diesel',
    v24.category_code    = 'HCV',
    v24.description      = 'Heavy truck for construction and mining up to 28T payload',
    v24.last_updated     = datetime(),
    v24.confidence_score = 0.90;

MERGE (v25:Vehicle { id: 'TM-HT-002' })
SET v25.name             = 'Tata Prima series',
    v25.application      = 'Long-haul highway transport, severe mining',
    v25.price            = '₹35.0–65.0 Lakh',
    v25.payload          = 40000,
    v25.gvw              = 55000,
    v25.passengers       = 'Driver + 1',
    v25.range            = 1500,
    v25.fuel_type        = 'Diesel',
    v25.category_code    = 'HCV',
    v25.description      = 'Premium long-haul Prima for 40T payload operations',
    v25.last_updated     = datetime(),
    v25.confidence_score = 0.90;

MERGE (v26:Vehicle { id: 'TM-HT-003' })
SET v26.name             = 'Tata Azura series',
    v26.application      = 'Performance logistics, long-haul operations',
    v26.price            = '₹22.0–28.0 Lakh',
    v26.payload          = 12600,
    v26.gvw              = 18500,
    v26.passengers       = 'Driver + 2',
    v26.range            = 1000,
    v26.fuel_type        = 'Diesel',
    v26.category_code    = 'MCV',
    v26.description      = 'Mid-range Azura for performance long-haul logistics',
    v26.last_updated     = datetime(),
    v26.confidence_score = 0.90;

MERGE (v27:Vehicle { id: 'TM-HT-004' })
SET v27.name             = 'Tata tipper variants',
    v27.application      = 'Construction, mining, aggregate transport',
    v27.price            = '₹15.0–60.0 Lakh',
    v27.payload          = 18000,
    v27.gvw              = 28000,
    v27.passengers       = 'Driver + 1',
    v27.range            = 800,
    v27.fuel_type        = 'Diesel',
    v27.category_code    = 'TIPPER',
    v27.description      = 'Tipper range for construction and mining aggregate',
    v27.last_updated     = datetime(),
    v27.confidence_score = 0.90;

MERGE (v28:Vehicle { id: 'TM-HT-005' })
SET v28.name             = 'Tata tractor-trailer variants',
    v28.application      = 'Heavy inter-state haulage, containers',
    v28.price            = '₹30.0–55.0 Lakh',
    v28.payload          = 40000,
    v28.gvw              = 55000,
    v28.passengers       = 'Driver + 2',
    v28.range            = 1500,
    v28.fuel_type        = 'Diesel',
    v28.category_code    = 'TRACTOR',
    v28.description      = 'Tractor-trailer for inter-state container haulage',
    v28.last_updated     = datetime(),
    v28.confidence_score = 0.90;

// ----- ELECTRIC CARGO -----

MERGE (v29:Vehicle { id: 'TM-EV-001' })
SET v29.name             = 'Tata electric cargo offerings',
    v29.application      = 'Zero-emission logistics',
    v29.price            = '₹11.0–16.0 Lakh',
    v29.payload          = 2500,
    v29.gvw              = 4500,
    v29.passengers       = 'Driver + 1',
    v29.range            = 200,
    v29.fuel_type        = 'Electric',
    v29.category_code    = 'LCV',
    v29.description      = 'Electric cargo LCV for zero-emission city logistics',
    v29.last_updated     = datetime(),
    v29.confidence_score = 0.85;

// ----- BUS FAMILY -----

MERGE (v30:Vehicle { id: 'TM-BUS-001' })
SET v30.name             = 'Tata electric buses',
    v30.application      = 'City public transport, intercity mobility',
    v30.price            = '₹1.5–2.5 Crore',
    v30.payload          = 3500,
    v30.gvw              = 12000,
    v30.passengers       = '35 Seats',
    v30.range            = 250,
    v30.fuel_type        = 'Electric',
    v30.category_code    = 'BUS_ELECTRIC',
    v30.description      = 'Electric city bus for public transit',
    v30.last_updated     = datetime(),
    v30.confidence_score = 0.90;

MERGE (v31:Vehicle { id: 'TM-BUS-002' })
SET v31.name             = 'Tata Starbus',
    v31.application      = 'Staff, school, and urban public transit',
    v31.price            = '₹18.0–40.0 Lakh',
    v31.payload          = 4000,
    v31.gvw              = 9000,
    v31.passengers       = '40 Seats',
    v31.range            = 600,
    v31.fuel_type        = 'Diesel',
    v31.category_code    = 'BUS_CITY',
    v31.description      = 'Multi-role Starbus for staff, school and city transit',
    v31.last_updated     = datetime(),
    v31.confidence_score = 0.95;

MERGE (v32:Vehicle { id: 'TM-BUS-003' })
SET v32.name             = 'Tata Winger',
    v32.application      = 'Staff commute, ambulance, school van',
    v32.price            = '₹16.0–20.0 Lakh',
    v32.payload          = 1200,
    v32.gvw              = 3200,
    v32.passengers       = '15 Seats',
    v32.range            = 700,
    v32.fuel_type        = 'Diesel',
    v32.category_code    = 'BUS_STAFF',
    v32.description      = 'Mini-bus Winger for staff commute and ambulance use',
    v32.last_updated     = datetime(),
    v32.confidence_score = 0.95;

MERGE (v33:Vehicle { id: 'TM-BUS-004' })
SET v33.name             = 'Tata CityRide',
    v33.application      = 'Suburban and intra-city passenger transport',
    v33.price            = '₹18.0–25.0 Lakh',
    v33.payload          = 3500,
    v33.gvw              = 8000,
    v33.passengers       = '32 Seats',
    v33.range            = 500,
    v33.fuel_type        = 'Diesel',
    v33.category_code    = 'BUS_CITY',
    v33.description      = 'Suburban and intra-city bus platform',
    v33.last_updated     = datetime(),
    v33.confidence_score = 0.90;

MERGE (v34:Vehicle { id: 'TM-BUS-005' })
SET v34.name             = 'Other active commercial bus platforms',
    v34.application      = 'Long distance tourist and premium transit',
    v34.price            = '₹40.0–65.0 Lakh',
    v34.payload          = 5000,
    v34.gvw              = 16000,
    v34.passengers       = '45 Seats',
    v34.range            = 800,
    v34.fuel_type        = 'Diesel',
    v34.category_code    = 'BUS_COACH',
    v34.description      = 'Premium coach and long-distance bus platforms',
    v34.last_updated     = datetime(),
    v34.confidence_score = 0.80;


// =============================================================================
// SECTION 11: TATA MOTORS — OEM → VEHICLE RELATIONSHIPS
// =============================================================================

MATCH (tata:OEM { name: 'TATA MOTORS' })
MATCH (v:Vehicle)
WHERE v.id STARTS WITH 'TM-'
MERGE (tata)-[:MANUFACTURES]->(v);


// =============================================================================
// SECTION 12: VEHICLE → CATEGORY RELATIONSHIPS
// =============================================================================

MATCH (v:Vehicle), (c:Category)
WHERE v.category_code = c.code
MERGE (v)-[:BELONGS_TO]->(c);


// =============================================================================
// SECTION 13: VEHICLE → PRODUCT FAMILY RELATIONSHIPS
// =============================================================================

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Ace' })
WHERE v.id IN ['TM-ACE-001','TM-ACE-002','TM-ACE-003','TM-ACE-004','TM-ACE-005']
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Intra' })
WHERE v.id IN ['TM-INTRA-001','TM-INTRA-002','TM-INTRA-003','TM-INTRA-004','TM-INTRA-005',
               'TM-INTRA-006','TM-INTRA-007','TM-INTRA-008','TM-INTRA-009','TM-INTRA-010','TM-INTRA-011']
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Yodha' })
WHERE v.id IN ['TM-YODHA-001','TM-YODHA-002','TM-YODHA-003','TM-YODHA-004']
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Ultra' })
WHERE v.id = 'TM-LT-001'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'LPT' })
WHERE v.id = 'TM-LT-002'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: '407' })
WHERE v.id = 'TM-LT-003'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Signa' })
WHERE v.id = 'TM-HT-001'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Prima' })
WHERE v.id IN ['TM-HT-002','TM-HT-005']
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Azura' })
WHERE v.id = 'TM-HT-003'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Starbus' })
WHERE v.id IN ['TM-BUS-001','TM-BUS-002']
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'Winger' })
WHERE v.id = 'TM-BUS-003'
MERGE (v)-[:PART_OF]->(pf);

MATCH (v:Vehicle), (pf:ProductFamily { name: 'CityRide' })
WHERE v.id IN ['TM-BUS-004','TM-BUS-005']
MERGE (v)-[:PART_OF]->(pf);


// =============================================================================
// SECTION 14: VEHICLE → FUEL TYPE RELATIONSHIPS
// =============================================================================

MATCH (v:Vehicle), (ft:FuelType)
WHERE v.fuel_type = ft.name
MERGE (v)-[:USES_FUEL]->(ft);


// =============================================================================
// SECTION 15: VEHICLE → PLATFORM RELATIONSHIPS
// =============================================================================

MATCH (v:Vehicle), (p:Platform { name: 'Ace Platform' })
WHERE v.id IN ['TM-ACE-001','TM-ACE-002','TM-ACE-003','TM-ACE-004','TM-ACE-005']
MERGE (v)-[:BUILT_ON]->(p);

MATCH (v:Vehicle), (p:Platform { name: 'Intra Platform' })
WHERE v.id IN ['TM-INTRA-001','TM-INTRA-002','TM-INTRA-003','TM-INTRA-004','TM-INTRA-005',
               'TM-INTRA-006','TM-INTRA-007','TM-INTRA-008','TM-INTRA-009','TM-INTRA-010','TM-INTRA-011']
MERGE (v)-[:BUILT_ON]->(p);

MATCH (v:Vehicle), (p:Platform { name: 'Yodha Platform' })
WHERE v.id IN ['TM-YODHA-001','TM-YODHA-002','TM-YODHA-003','TM-YODHA-004']
MERGE (v)-[:BUILT_ON]->(p);

MATCH (v:Vehicle), (p:Platform { name: 'Ultra Platform' })
WHERE v.id = 'TM-LT-001'
MERGE (v)-[:BUILT_ON]->(p);

MATCH (v:Vehicle), (p:Platform { name: 'Signa-Prima Platform' })
WHERE v.id IN ['TM-HT-001','TM-HT-002','TM-HT-004','TM-HT-005']
MERGE (v)-[:BUILT_ON]->(p);

MATCH (v:Vehicle), (p:Platform { name: 'Starbus Platform' })
WHERE v.id IN ['TM-BUS-001','TM-BUS-002','TM-BUS-003','TM-BUS-004','TM-BUS-005']
MERGE (v)-[:BUILT_ON]->(p);


// =============================================================================
// SECTION 16: VEHICLE SPECIFICATIONS
// =============================================================================

UNWIND [
  { vid: 'TM-ACE-001', payload: 710,   gvw: 1510,  range: 450, power: '24 kW',  torque: '80 Nm',  dims: '3730x1500x1750 mm', pax: 2  },
  { vid: 'TM-ACE-002', payload: 750,   gvw: 1615,  range: 400, power: '25 kW',  torque: '85 Nm',  dims: '3770x1530x1760 mm', pax: 2  },
  { vid: 'TM-ACE-003', payload: 600,   gvw: 1840,  range: 154, power: '21 kW',  torque: '120 Nm', dims: '3800x1560x1780 mm', pax: 2  },
  { vid: 'TM-ACE-004', payload: 750,   gvw: 1460,  range: 350, power: '28 kW',  torque: '90 Nm',  dims: '3730x1500x1750 mm', pax: 2  },
  { vid: 'TM-ACE-005', payload: 600,   gvw: 1535,  range: 500, power: '24 kW',  torque: '80 Nm',  dims: '3730x1500x1750 mm', pax: 2  },
  { vid: 'TM-INTRA-001', payload: 1000, gvw: 2120, range: 500, power: '70 kW',  torque: '180 Nm', dims: '4900x1790x1820 mm', pax: 2  },
  { vid: 'TM-INTRA-002', payload: 1200, gvw: 2275, range: 450, power: '70 kW',  torque: '180 Nm', dims: '5200x1810x1840 mm', pax: 2  },
  { vid: 'TM-INTRA-007', payload: 1525, gvw: 3000, range: 600, power: '85 kW',  torque: '220 Nm', dims: '5600x1900x1880 mm', pax: 2  },
  { vid: 'TM-YODHA-001', payload: 2000, gvw: 3840, range: 700, power: '100 kW', torque: '280 Nm', dims: '5700x1960x1920 mm', pax: 2  },
  { vid: 'TM-YODHA-004', payload: 1210, gvw: 2990, range: 600, power: '85 kW',  torque: '250 Nm', dims: '5450x1900x1900 mm', pax: 2  },
  { vid: 'TM-HT-001',    payload: 28000,gvw: 40000,range: 1200,power: '280 kW', torque: '1200 Nm',dims: '9500x2500x3700 mm', pax: 2  },
  { vid: 'TM-HT-002',    payload: 40000,gvw: 55000,range: 1500,power: '330 kW', torque: '1600 Nm',dims: '11000x2600x3900 mm',pax: 2  },
  { vid: 'TM-BUS-002',   payload: 4000, gvw: 9000, range: 600, power: '130 kW', torque: '460 Nm', dims: '9000x2500x3300 mm', pax: 40 },
  { vid: 'TM-BUS-003',   payload: 1200, gvw: 3200, range: 700, power: '66 kW',  torque: '200 Nm', dims: '6200x2000x2900 mm', pax: 15 }
] AS spec
MATCH (v:Vehicle { id: spec.vid })
MERGE (s:Specification { vehicle_id: spec.vid })
SET s.payload            = spec.payload,
    s.gvw                = spec.gvw,
    s.range              = spec.range,
    s.power              = spec.power,
    s.torque             = spec.torque,
    s.dimensions         = spec.dims,
    s.passenger_capacity = spec.pax,
    s.last_updated       = datetime()
MERGE (v)-[:HAS_SPECIFICATION]->(s);


// =============================================================================
// SECTION 17: VEHICLE → SOURCE & BROCHURE RELATIONSHIPS (TATA MOTORS)
// =============================================================================

UNWIND [
  { vid: 'TM-ACE-001', url: 'https://ace.tatamotors.com/',                              stype: 'official_product' },
  { vid: 'TM-ACE-002', url: 'https://ace.tatamotors.com/mini-trucks/tata-ace-gold',     stype: 'official_product' },
  { vid: 'TM-ACE-003', url: 'https://ace.tatamotors.com/electric/tata-ace-ev',          stype: 'official_product' },
  { vid: 'TM-ACE-004', url: 'https://ace.tatamotors.com/',                              stype: 'official_product' },
  { vid: 'TM-ACE-005', url: 'https://ace.tatamotors.com/',                              stype: 'official_product' },
  { vid: 'TM-INTRA-001', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-002', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-003', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-004', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-005', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-006', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-007', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-008', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-009', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-010', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-INTRA-011', url: 'https://intrapickup.tatamotors.com/',                    stype: 'official_product' },
  { vid: 'TM-YODHA-001', url: 'https://yodha.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-YODHA-002', url: 'https://yodha.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-YODHA-003', url: 'https://yodha.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-YODHA-004', url: 'https://yodha.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-LT-001',    url: 'https://light-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-LT-002',    url: 'https://light-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-LT-003',    url: 'https://light-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-HT-001',    url: 'https://heavy-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-HT-002',    url: 'https://heavy-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-HT-003',    url: 'https://heavy-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-HT-004',    url: 'https://heavy-trucks.tatamotors.com/tippers',            stype: 'official_product' },
  { vid: 'TM-HT-005',    url: 'https://heavy-trucks.tatamotors.com/',                   stype: 'official_product' },
  { vid: 'TM-EV-001',    url: 'https://cvhub.tatamotors.com/electric',                  stype: 'official_product' },
  { vid: 'TM-BUS-001',   url: 'https://buses.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-BUS-002',   url: 'https://buses.tatamotors.com/starbus',                   stype: 'official_product' },
  { vid: 'TM-BUS-003',   url: 'https://buses.tatamotors.com/winger',                    stype: 'official_product' },
  { vid: 'TM-BUS-004',   url: 'https://buses.tatamotors.com/',                          stype: 'official_product' },
  { vid: 'TM-BUS-005',   url: 'https://buses.tatamotors.com/',                          stype: 'official_product' }
] AS src
MATCH (v:Vehicle { id: src.vid })
MERGE (s:Source { url: src.url })
SET s.source_type    = src.stype,
    s.trust_score    = 0.95,
    s.crawl_date     = date(),
    s.last_verified  = datetime()
MERGE (v)-[:HAS_SOURCE]->(s);

UNWIND [
  { vid: 'TM-ACE-001',    url: 'https://ace.tatamotors.com/brochures/tata-ace-brochure.pdf' },
  { vid: 'TM-ACE-002',    url: 'https://ace.tatamotors.com/brochures/tata-ace-gold.pdf' },
  { vid: 'TM-ACE-003',    url: 'https://ace.tatamotors.com/brochures/ace-ev-brochure.pdf' },
  { vid: 'TM-ACE-004',    url: 'https://ace.tatamotors.com/brochures/ace-pro.pdf' },
  { vid: 'TM-ACE-005',    url: 'https://ace.tatamotors.com/brochures/ace-bifuel.pdf' },
  { vid: 'TM-INTRA-001',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v10.pdf' },
  { vid: 'TM-INTRA-002',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v20.pdf' },
  { vid: 'TM-INTRA-003',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v20-gold.pdf' },
  { vid: 'TM-INTRA-004',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v20-bifuel.pdf' },
  { vid: 'TM-INTRA-005',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v30.pdf' },
  { vid: 'TM-INTRA-006',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v30-gold.pdf' },
  { vid: 'TM-INTRA-007',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v40.pdf' },
  { vid: 'TM-INTRA-008',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v40-cng.pdf' },
  { vid: 'TM-INTRA-009',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v50.pdf' },
  { vid: 'TM-INTRA-010',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v50-gold.pdf' },
  { vid: 'TM-INTRA-011',  url: 'https://intrapickup.tatamotors.com/brochures/intra-v70.pdf' },
  { vid: 'TM-YODHA-001',  url: 'https://yodha.tatamotors.com/brochures/yodha-2-0.pdf' },
  { vid: 'TM-YODHA-002',  url: 'https://yodha.tatamotors.com/brochures/yodha-pickup.pdf' },
  { vid: 'TM-YODHA-003',  url: 'https://yodha.tatamotors.com/brochures/yodha-crew-cabin.pdf' },
  { vid: 'TM-YODHA-004',  url: 'https://yodha.tatamotors.com/brochures/yodha-4x4.pdf' },
  { vid: 'TM-LT-001',     url: 'https://light-trucks.tatamotors.com/brochures/ultra-series.pdf' },
  { vid: 'TM-LT-002',     url: 'https://light-trucks.tatamotors.com/brochures/lpt-series.pdf' },
  { vid: 'TM-LT-003',     url: 'https://light-trucks.tatamotors.com/brochures/tata-407.pdf' },
  { vid: 'TM-HT-001',     url: 'https://heavy-trucks.tatamotors.com/brochures/signa-series.pdf' },
  { vid: 'TM-HT-002',     url: 'https://heavy-trucks.tatamotors.com/brochures/prima-series.pdf' },
  { vid: 'TM-HT-003',     url: 'https://heavy-trucks.tatamotors.com/brochures/azura-series.pdf' },
  { vid: 'TM-HT-004',     url: 'https://heavy-trucks.tatamotors.com/brochures/tippers.pdf' },
  { vid: 'TM-HT-005',     url: 'https://heavy-trucks.tatamotors.com/brochures/tractor-trailers.pdf' },
  { vid: 'TM-EV-001',     url: 'https://cvhub.tatamotors.com/brochures/electric-cargo.pdf' },
  { vid: 'TM-BUS-001',    url: 'https://buses.tatamotors.com/brochures/electric-buses.pdf' },
  { vid: 'TM-BUS-002',    url: 'https://buses.tatamotors.com/brochures/starbus.pdf' },
  { vid: 'TM-BUS-003',    url: 'https://buses.tatamotors.com/brochures/winger.pdf' },
  { vid: 'TM-BUS-004',    url: 'https://buses.tatamotors.com/brochures/cityride.pdf' },
  { vid: 'TM-BUS-005',    url: 'https://buses.tatamotors.com/brochures/premium-buses.pdf' }
] AS bro
MATCH (v:Vehicle { id: bro.vid })
MERGE (b:Brochure { url: bro.url })
SET b.format       = 'PDF',
    b.last_updated = datetime()
MERGE (v)-[:HAS_BROCHURE]->(b);


// =============================================================================
// SECTION 18: VEHICLE → APPLICATION RELATIONSHIPS
// =============================================================================

UNWIND [
  { vid: 'TM-ACE-001',    apps: ['Last-Mile Delivery', 'Urban Logistics'] },
  { vid: 'TM-ACE-002',    apps: ['Last-Mile Delivery', 'FMCG Distribution'] },
  { vid: 'TM-ACE-003',    apps: ['Last-Mile Delivery', 'E-Commerce Logistics', 'Green Logistics'] },
  { vid: 'TM-ACE-004',    apps: ['Urban Distribution', 'Retail Transportation'] },
  { vid: 'TM-ACE-005',    apps: ['Inter-City Operations', 'Intra-City Operations'] },
  { vid: 'TM-INTRA-001',  apps: ['Urban Distribution', 'Moderate Load Delivery'] },
  { vid: 'TM-INTRA-002',  apps: ['Heavy Payload Distribution'] },
  { vid: 'TM-INTRA-007',  apps: ['Inter-City Transport'] },
  { vid: 'TM-INTRA-008',  apps: ['Inter-City Transport', 'Green Logistics'] },
  { vid: 'TM-YODHA-001',  apps: ['Agricultural Goods Transport', 'Construction Material Transport'] },
  { vid: 'TM-YODHA-002',  apps: ['Rural Logistics', 'General Cargo'] },
  { vid: 'TM-YODHA-003',  apps: ['Passenger Transport', 'Cargo Transport'] },
  { vid: 'TM-YODHA-004',  apps: ['Off-Road Transport', 'Hilly Terrain Logistics'] },
  { vid: 'TM-LT-001',     apps: ['FMCG Distribution', 'E-Commerce Logistics', 'White Goods Transport'] },
  { vid: 'TM-LT-002',     apps: ['Long Haulage', 'Bulk Transport'] },
  { vid: 'TM-HT-001',     apps: ['Construction', 'Mining', 'Bulk Freight'] },
  { vid: 'TM-HT-002',     apps: ['Long-Haul Highway Transport', 'Mining'] },
  { vid: 'TM-HT-004',     apps: ['Construction', 'Mining', 'Aggregate Transport'] },
  { vid: 'TM-HT-005',     apps: ['Inter-State Haulage', 'Container Transport'] },
  { vid: 'TM-EV-001',     apps: ['Zero-Emission Logistics'] },
  { vid: 'TM-BUS-001',    apps: ['City Public Transport', 'Intercity Mobility'] },
  { vid: 'TM-BUS-002',    apps: ['Staff Transport', 'School Transport', 'Urban Transit'] },
  { vid: 'TM-BUS-003',    apps: ['Staff Commute', 'Ambulance', 'School Van'] },
  { vid: 'TM-BUS-004',    apps: ['Suburban Transport', 'Intra-City Passenger Transport'] },
  { vid: 'TM-BUS-005',    apps: ['Long Distance Tourism', 'Premium Transit'] }
] AS row
MATCH (v:Vehicle { id: row.vid })
UNWIND row.apps AS appName
MERGE (a:Application { name: appName })
MERGE (v)-[:HAS_APPLICATION]->(a);


// =============================================================================
// SECTION 19: VEHICLE → TECHNOLOGY RELATIONSHIPS
// =============================================================================

MATCH (v:Vehicle { id: 'TM-ACE-003' }), (t:Technology { name: 'Battery Electric Vehicle (BEV)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-ACE-005' }), (t:Technology { name: 'Bi-Fuel (CNG + Petrol)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-INTRA-004' }), (t:Technology { name: 'Compressed Natural Gas (CNG)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-INTRA-008' }), (t:Technology { name: 'Compressed Natural Gas (CNG)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-YODHA-004' }), (t:Technology { name: '4x4 Drive' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-EV-001' }), (t:Technology { name: 'Battery Electric Vehicle (BEV)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle { id: 'TM-BUS-001' }), (t:Technology { name: 'Battery Electric Vehicle (BEV)' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle)
WHERE v.id IN ['TM-ACE-001','TM-ACE-002','TM-ACE-003','TM-ACE-004','TM-ACE-005',
               'TM-INTRA-001','TM-INTRA-002','TM-HT-001','TM-HT-002','TM-BUS-002']
MATCH (t:Technology { name: 'BS6 Emission Compliant' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);

MATCH (v:Vehicle)
WHERE v.id IN ['TM-HT-001','TM-HT-002','TM-HT-003','TM-BUS-001','TM-BUS-002']
MATCH (t:Technology { name: 'Fleet Telematics' })
MERGE (v)-[:USES_TECHNOLOGY]->(t);


// =============================================================================
// SECTION 20: VEHICLE → BATTERY (ELECTRIC VEHICLES)
// =============================================================================

MERGE (bat1:Battery { id: 'BAT-ACE-EV' })
SET bat1.capacity      = '21.3 kWh',
    bat1.chemistry     = 'LFP',
    bat1.charging_type = 'AC & DC Fast Charge',
    bat1.warranty      = '3 years',
    bat1.last_updated  = datetime();

MERGE (bat2:Battery { id: 'BAT-EBUS-01' })
SET bat2.capacity      = '120 kWh',
    bat2.chemistry     = 'LFP',
    bat2.charging_type = 'DC Fast Charge',
    bat2.warranty      = '5 years',
    bat2.last_updated  = datetime();

MERGE (bat3:Battery { id: 'BAT-EV-CARGO' })
SET bat3.capacity      = '42 kWh',
    bat3.chemistry     = 'LFP',
    bat3.charging_type = 'AC Charge',
    bat3.warranty      = '3 years',
    bat3.last_updated  = datetime();

MATCH (v:Vehicle { id: 'TM-ACE-003' }), (b:Battery { id: 'BAT-ACE-EV' })
MERGE (v)-[:HAS_BATTERY]->(b);

MATCH (v:Vehicle { id: 'TM-BUS-001' }), (b:Battery { id: 'BAT-EBUS-01' })
MERGE (v)-[:HAS_BATTERY]->(b);

MATCH (v:Vehicle { id: 'TM-EV-001' }), (b:Battery { id: 'BAT-EV-CARGO' })
MERGE (v)-[:HAS_BATTERY]->(b);


// =============================================================================
// SECTION 21: VEHICLE MARKET AVAILABILITY
// =============================================================================

MATCH (v:Vehicle), (m:Market { code: 'IN' })
WHERE v.id STARTS WITH 'TM-'
MERGE (v)-[:AVAILABLE_IN]->(m);


// =============================================================================
// SECTION 22: TATA MOTORS INTERNAL VARIANT RELATIONSHIPS
// =============================================================================

// Ace Gold is successor of Ace
MATCH (ace:Vehicle { id: 'TM-ACE-001' }), (gold:Vehicle { id: 'TM-ACE-002' })
MERGE (gold)-[:SUCCESSOR_OF]->(ace)
MERGE (ace)-[:PREDECESSOR_OF]->(gold);

// Ace EV is alternative to Ace (electric alternative)
MATCH (ace:Vehicle { id: 'TM-ACE-001' }), (ev:Vehicle { id: 'TM-ACE-003' })
MERGE (ev)-[:ALTERNATIVE_TO]->(ace);

// Ace Bi-Fuel is alternative to Ace
MATCH (ace:Vehicle { id: 'TM-ACE-001' }), (bf:Vehicle { id: 'TM-ACE-005' })
MERGE (bf)-[:ALTERNATIVE_TO]->(ace);

// Intra variants - similar_to within family
MATCH (v20:Vehicle { id: 'TM-INTRA-002' }), (v20g:Vehicle { id: 'TM-INTRA-003' })
MERGE (v20)-[:SIMILAR_TO]->(v20g)
MERGE (v20g)-[:SIMILAR_TO]->(v20);

MATCH (v30:Vehicle { id: 'TM-INTRA-005' }), (v30g:Vehicle { id: 'TM-INTRA-006' })
MERGE (v30)-[:SIMILAR_TO]->(v30g)
MERGE (v30g)-[:SIMILAR_TO]->(v30);

MATCH (v50:Vehicle { id: 'TM-INTRA-009' }), (v50g:Vehicle { id: 'TM-INTRA-010' })
MERGE (v50)-[:SIMILAR_TO]->(v50g)
MERGE (v50g)-[:SIMILAR_TO]->(v50);

// Intra V40 CNG is alternative to V40 diesel
MATCH (v40:Vehicle { id: 'TM-INTRA-007' }), (v40cng:Vehicle { id: 'TM-INTRA-008' })
MERGE (v40cng)-[:ALTERNATIVE_TO]->(v40);

// Yodha 2.0 is successor of Yodha Pickup
MATCH (yp:Vehicle { id: 'TM-YODHA-002' }), (y2:Vehicle { id: 'TM-YODHA-001' })
MERGE (y2)-[:SUCCESSOR_OF]->(yp)
MERGE (yp)-[:PREDECESSOR_OF]->(y2);

// Signa and Prima compete within heavy segment
MATCH (signa:Vehicle { id: 'TM-HT-001' }), (prima:Vehicle { id: 'TM-HT-002' })
MERGE (prima)-[:SUCCESSOR_OF]->(signa);

// Tippers built on Signa platform
MATCH (signa:Vehicle { id: 'TM-HT-001' }), (tipper:Vehicle { id: 'TM-HT-004' })
MERGE (tipper)-[:SIMILAR_TO]->(signa);

// Electric Bus is alternative to Starbus
MATCH (eb:Vehicle { id: 'TM-BUS-001' }), (sb:Vehicle { id: 'TM-BUS-002' })
MERGE (eb)-[:ALTERNATIVE_TO]->(sb);


// =============================================================================
// SECTION 23: COMPETITOR OEM NODES (from company_product_details.json)
// =============================================================================

UNWIND [
  { name: 'ALTIGREEN',                          url: 'https://www.altigreen.com/',             hq: 'India' },
  { name: 'ARRIVAL',                             url: 'https://arrival.com',                    hq: 'UK' },
  { name: 'ASHOK LEYLAND',                       url: 'https://www.ashokleyland.com/',          hq: 'India' },
  { name: 'ASHWA MOBILITY',                      url: '',                                       hq: 'India' },
  { name: 'ATUL AUTO',                           url: 'https://www.atulauto.co.in/',            hq: 'India' },
  { name: 'BLUE ENERGY MOTORS',                  url: 'https://blueenergymotors.com/',          hq: 'India' },
  { name: 'DAF',                                 url: 'https://www.daf.com/',                   hq: 'Netherlands' },
  { name: 'BHARATBENZ',                          url: 'https://www.bharatbenz.com/',            hq: 'India' },
  { name: 'EINRIDE',                             url: 'https://www.einride.tech/',              hq: 'Sweden' },
  { name: 'EKA MOBILITY',                        url: 'https://eka.mobility/',                  hq: 'India' },
  { name: 'EULER MOTORS',                        url: 'https://www.eulermotors.com/en/',        hq: 'India' },
  { name: 'FORCE MOTORS',                        url: 'https://www.forcemotors.com/',           hq: 'India' },
  { name: 'GREENPOWER MOTOR',                    url: 'https://greenpowermotor.com/',           hq: 'USA' },
  { name: 'ISUZU INDIA',                         url: 'https://www.isuzu.in/',                  hq: 'India' },
  { name: 'JBM AUTO',                            url: 'https://www.jbmauto.com/',               hq: 'India' },
  { name: 'KINETIC GREEN',                       url: 'https://kineticgreen.com/',              hq: 'India' },
  { name: 'LION ELECTRIC',                       url: 'https://thelionelectric.com/',           hq: 'Canada' },
  { name: 'MONTRA ELECTRIC',                     url: 'https://montraelectric.com/',            hq: 'India' },
  { name: 'NIKOLA',                              url: 'https://nikolamotor.com/',               hq: 'USA' },
  { name: 'OLECTRA GREENTECH',                   url: 'https://www.olectra.com/',               hq: 'India' },
  { name: 'OMEGA SEIKI MOBILITY',                url: 'https://omegaseikimobility.com/',        hq: 'India' },
  { name: 'PIAGGIO VEHICLES INDIA',              url: 'https://www.piaggio-cv.co.in/',          hq: 'India' },
  { name: 'PROTERRA',                            url: '',                                       hq: 'USA' },
  { name: 'SCANIA INDIA',                        url: 'https://www.scania.com/in/',             hq: 'India' },
  { name: 'SML ISUZU',                           url: 'https://www.smlisuzu.com/',              hq: 'India' },
  { name: 'STROM MOTORS',                        url: 'https://strommotors.com/',               hq: 'India' },
  { name: 'SWITCH MOBILITY',                     url: 'https://switchmobility.tech/',           hq: 'UK' },
  { name: 'VAYVE MOBILITY',                      url: 'https://vayve.in/',                      hq: 'India' },
  { name: 'VE COMMERCIAL VEHICLES (EICHER)',     url: 'https://www.eichertrucksandbuses.com/',  hq: 'India' },
  { name: 'VOLTA TRUCKS',                        url: 'https://www.voltatrucks.com/',           hq: 'UK' },
  { name: 'VOLVO BUSES INDIA',                   url: 'https://www.volvobuses.com/in/',         hq: 'India' },
  { name: 'WARDWIZARD INNOVATIONS',              url: 'https://wardwizard.in/',                 hq: 'India' },
  { name: 'XOS TRUCKS',                          url: 'https://www.xostrucks.com/',             hq: 'USA' }
] AS oem
MERGE (o:OEM { name: oem.name })
SET o.official_url  = oem.url,
    o.hq            = oem.hq,
    o.last_updated  = datetime();

// Mark all competitor OEMs as operating in India (most are India-focused)
UNWIND ['ALTIGREEN','ASHOK LEYLAND','ASHWA MOBILITY','ATUL AUTO','BLUE ENERGY MOTORS',
        'BHARATBENZ','EKA MOBILITY','EULER MOTORS','FORCE MOTORS','ISUZU INDIA','JBM AUTO',
        'KINETIC GREEN','MONTRA ELECTRIC','OLECTRA GREENTECH','OMEGA SEIKI MOBILITY',
        'PIAGGIO VEHICLES INDIA','SCANIA INDIA','SML ISUZU','STROM MOTORS',
        'VAYVE MOBILITY','VE COMMERCIAL VEHICLES (EICHER)','VOLVO BUSES INDIA',
        'WARDWIZARD INNOVATIONS'] AS oemName
MATCH (o:OEM { name: oemName }), (m:Market { code: 'IN' })
MERGE (o)-[:OPERATES_IN]->(m);


// =============================================================================
// SECTION 24: COMPETITOR VEHICLES (from company_product_details.json)
// =============================================================================

// ALTIGREEN
MERGE (o:OEM { name: 'ALTIGREEN' });
UNWIND [
  { id: 'ALTI-001', name: 'neEV Low Deck',  cat: 'THREE_WHEELER_CARGO', fuel: 'Electric', app: 'EV Cargo 3W Last-Mile' },
  { id: 'ALTI-002', name: 'neEV High Deck', cat: 'THREE_WHEELER_CARGO', fuel: 'Electric', app: 'EV Cargo 3W Last-Mile' },
  { id: 'ALTI-003', name: 'neEV TEZ',       cat: 'THREE_WHEELER_CARGO', fuel: 'Electric', app: 'EV Cargo 3W Last-Mile' },
  { id: 'ALTI-004', name: 'neEV Bhai',      cat: 'THREE_WHEELER_CARGO', fuel: 'Electric', app: 'EV Cargo 3W Last-Mile' },
  { id: 'ALTI-005', name: 'neEV Rahi',      cat: 'THREE_WHEELER_PASSENGER', fuel: 'Electric', app: 'EV Passenger Auto' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.7
WITH vn, v
MATCH (o:OEM { name: 'ALTIGREEN' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// ASHOK LEYLAND
UNWIND [
  { id: 'AL-001', name: 'Dost+',        cat: 'LCV',    fuel: 'Diesel',   app: 'Light Distribution' },
  { id: 'AL-002', name: 'BADA DOST i5', cat: 'LCV',    fuel: 'Diesel',   app: 'Heavy LCV Distribution' },
  { id: 'AL-003', name: 'Partner 6 Tyre', cat: 'LCV',  fuel: 'Diesel',   app: 'Urban Distribution' },
  { id: 'AL-004', name: '2820 Tipper',  cat: 'TIPPER', fuel: 'Diesel',   app: 'Construction & Mining' },
  { id: 'AL-005', name: '1920 Truck',   cat: 'HCV',    fuel: 'Diesel',   app: 'Heavy Haulage' },
  { id: 'AL-006', name: 'Saathi',       cat: 'SCV',    fuel: 'Diesel',   app: 'Last-Mile Delivery' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'ASHOK LEYLAND' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// ISUZU INDIA
UNWIND [
  { id: 'ISUZU-001', name: 'D-MAX Regular Cab', cat: 'PICKUP', fuel: 'Diesel', app: 'General Cargo & Pickup' },
  { id: 'ISUZU-002', name: 'D-MAX S-CAB',       cat: 'PICKUP', fuel: 'Diesel', app: 'Light Cargo Pickup' },
  { id: 'ISUZU-003', name: 'D-MAX Hi-Lander',   cat: 'PICKUP', fuel: 'Diesel', app: 'Utility Pickup' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'ISUZU INDIA' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// OLECTRA GREENTECH
UNWIND [
  { id: 'OLE-001', name: 'CX2',              cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'City Electric Bus' },
  { id: 'OLE-002', name: '9M Electric Bus',  cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'City Electric Bus' },
  { id: 'OLE-003', name: '12M Electric Bus', cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'City Electric Bus' },
  { id: 'OLE-004', name: 'Intercity Coach',  cat: 'BUS_COACH',    fuel: 'Electric', app: 'Intercity Electric Coach' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'OLECTRA GREENTECH' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// JBM AUTO
UNWIND [
  { id: 'JBM-001', name: 'ECOLIFE Electric City Bus', cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'City Electric Bus' },
  { id: 'JBM-002', name: 'Luxury Coach',              cat: 'BUS_COACH',    fuel: 'Diesel',   app: 'Luxury Coach' },
  { id: 'JBM-003', name: 'Staff Bus',                 cat: 'BUS_STAFF',    fuel: 'Diesel',   app: 'Staff Transportation' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'JBM AUTO' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// VE COMMERCIAL VEHICLES (EICHER)
UNWIND [
  { id: 'EICHER-001', name: 'Pro 2049',      cat: 'LCV',    fuel: 'Diesel', app: 'Light Distribution' },
  { id: 'EICHER-002', name: 'Pro 2095XP',    cat: 'LCV',    fuel: 'Diesel', app: 'Urban Distribution' },
  { id: 'EICHER-003', name: 'Pro 3015',      cat: 'HCV',    fuel: 'Diesel', app: 'Heavy Distribution' },
  { id: 'EICHER-004', name: 'Pro 6028T',     cat: 'TIPPER', fuel: 'Diesel', app: 'Construction Tipper' },
  { id: 'EICHER-005', name: 'Skyline Pro Bus', cat: 'BUS_COACH', fuel: 'Diesel', app: 'Long Distance Coach' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'VE COMMERCIAL VEHICLES (EICHER)' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// BHARATBENZ
UNWIND [
  { id: 'BB-001', name: '1917R',   cat: 'HCV',    fuel: 'Diesel', app: 'Long Haulage' },
  { id: 'BB-002', name: '2823C',   cat: 'TIPPER', fuel: 'Diesel', app: 'Mining & Construction Tipper' },
  { id: 'BB-003', name: '5528TT',  cat: 'TRACTOR', fuel: 'Diesel', app: 'Tractor-Trailer Operations' },
  { id: 'BB-004', name: '1017 Bus', cat: 'BUS_CITY', fuel: 'Diesel', app: 'City Bus' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'BHARATBENZ' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// SCANIA INDIA
UNWIND [
  { id: 'SCANIA-001', name: 'G410 XT',       cat: 'HCV',       fuel: 'Diesel', app: 'Heavy Mining Truck' },
  { id: 'SCANIA-002', name: 'R500',           cat: 'HCV',       fuel: 'Diesel', app: 'Long-Haul Highway' },
  { id: 'SCANIA-003', name: 'Citywide Bus',   cat: 'BUS_CITY',  fuel: 'Diesel', app: 'City Bus' },
  { id: 'SCANIA-004', name: 'Touring Coach',  cat: 'BUS_COACH', fuel: 'Diesel', app: 'Luxury Coach' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'SCANIA INDIA' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// VOLVO BUSES INDIA
UNWIND [
  { id: 'VOLVO-001', name: 'Volvo 9600',              cat: 'BUS_COACH',   fuel: 'Diesel',   app: 'Luxury Long Distance Coach' },
  { id: 'VOLVO-002', name: 'Volvo 9600 Sleeper',      cat: 'BUS_COACH',   fuel: 'Diesel',   app: 'Sleeper Coach' },
  { id: 'VOLVO-003', name: 'Volvo BZL Electric Bus',  cat: 'BUS_ELECTRIC',fuel: 'Electric', app: 'Electric City Bus' },
  { id: 'VOLVO-004', name: 'Volvo 8400',              cat: 'BUS_CITY',    fuel: 'Diesel',   app: 'City Bus' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'VOLVO BUSES INDIA' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// NIKOLA
UNWIND [
  { id: 'NKL-001', name: 'Nikola Tre BEV',   cat: 'HCV',      fuel: 'Electric',  app: 'Electric Heavy Truck' },
  { id: 'NKL-002', name: 'Nikola Tre FCEV',  cat: 'HYDROGEN', fuel: 'Hydrogen',  app: 'Hydrogen Fuel Cell Truck' },
  { id: 'NKL-003', name: 'Nikola Two',        cat: 'HCV',      fuel: 'Hydrogen',  app: 'Heavy Truck Platform' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.70
WITH vn, v
MATCH (o:OEM { name: 'NIKOLA' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// EINRIDE (Autonomous)
UNWIND [
  { id: 'EINRIDE-001', name: 'Einride Pod',                cat: 'AUTONOMOUS', fuel: 'Electric', app: 'Autonomous Freight' },
  { id: 'EINRIDE-002', name: 'Flatbed Pod',                cat: 'AUTONOMOUS', fuel: 'Electric', app: 'Autonomous Flatbed Freight' },
  { id: 'EINRIDE-003', name: 'Freight Mobility Platform',  cat: 'AUTONOMOUS', fuel: 'Electric', app: 'Electric Freight Platform' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.70
WITH vn, v
MATCH (o:OEM { name: 'EINRIDE' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// EULER MOTORS
UNWIND [
  { id: 'EULER-001', name: 'HiLoad EV',       cat: 'THREE_WHEELER_CARGO', fuel: 'Electric', app: 'Last-Mile EV Cargo' },
  { id: 'EULER-002', name: 'Storm EV T1250',  cat: 'LCV',                 fuel: 'Electric', app: 'Electric LCV Delivery' },
  { id: 'EULER-003', name: 'Storm EV T1500',  cat: 'LCV',                 fuel: 'Electric', app: 'Electric LCV Delivery' },
  { id: 'EULER-004', name: 'Turbo EV',        cat: 'LCV',                 fuel: 'Electric', app: 'Electric Cargo Vehicle' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'EULER MOTORS' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// PIAGGIO VEHICLES INDIA
UNWIND [
  { id: 'PGO-001', name: 'Ape Xtra LDX',    cat: 'THREE_WHEELER_CARGO',     fuel: 'Diesel',   app: 'Cargo 3W Delivery' },
  { id: 'PGO-002', name: 'Ape E-Xtra FX',   cat: 'THREE_WHEELER_CARGO',     fuel: 'Electric', app: 'Electric Cargo 3W' },
  { id: 'PGO-003', name: 'Ape Auto DX',     cat: 'THREE_WHEELER_PASSENGER', fuel: 'Petrol',   app: 'Passenger Auto' },
  { id: 'PGO-004', name: 'Porter 700',      cat: 'LCV',                     fuel: 'Diesel',   app: 'Light Load Distribution' },
  { id: 'PGO-005', name: 'Ape City+',       cat: 'THREE_WHEELER_PASSENGER', fuel: 'Petrol',   app: 'City Passenger Auto' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.75
WITH vn, v
MATCH (o:OEM { name: 'PIAGGIO VEHICLES INDIA' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// VAYVE MOBILITY (Solar EV)
UNWIND [
  { id: 'VAYVE-001', name: 'EVA',                           cat: 'SOLAR_EV', fuel: 'Electric', app: 'Solar Electric Urban Mobility' },
  { id: 'VAYVE-002', name: 'EVA Nova',                      cat: 'SOLAR_EV', fuel: 'Electric', app: 'Urban Solar EV' },
  { id: 'VAYVE-003', name: 'EVA Commercial Variant',        cat: 'CONCEPT',  fuel: 'Electric', app: 'Compact EV Utility Concept' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.65
WITH vn, v
MATCH (o:OEM { name: 'VAYVE MOBILITY' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);

// SWITCH MOBILITY
UNWIND [
  { id: 'SWITCH-001', name: 'SWITCH EiV 12', cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'Electric City Bus' },
  { id: 'SWITCH-002', name: 'SWITCH EiV 22', cat: 'BUS_ELECTRIC', fuel: 'Electric', app: 'Electric City Bus' },
  { id: 'SWITCH-003', name: 'SWITCH IeV3',   cat: 'LCV',          fuel: 'Electric', app: 'Electric LCV' },
  { id: 'SWITCH-004', name: 'SWITCH IeV4',   cat: 'LCV',          fuel: 'Electric', app: 'Electric LCV' }
] AS v
MERGE (vn:Vehicle { id: v.id })
SET vn.name = v.name, vn.fuel_type = v.fuel, vn.category_code = v.cat,
    vn.application = v.app, vn.last_updated = datetime(), vn.confidence_score = 0.70
WITH vn, v
MATCH (o:OEM { name: 'SWITCH MOBILITY' }), (c:Category { code: v.cat }), (ft:FuelType { name: v.fuel })
MERGE (o)-[:MANUFACTURES]->(vn)
MERGE (vn)-[:BELONGS_TO]->(c)
MERGE (vn)-[:USES_FUEL]->(ft);


// =============================================================================
// SECTION 25: COMPETITOR GROUPS & COMPETES_WITH RELATIONSHIPS
// =============================================================================

// --- SCV Competitor Group ---
MERGE (cg_scv:CompetitorGroup { name: 'SCV Competitor Group' })
SET cg_scv.segment = 'SCV', cg_scv.description = 'Sub-1T Mini Trucks and Cargo 3W';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-ACE-001','TM-ACE-002','TM-ACE-004','TM-ACE-005','AL-006']
WITH collect(v) AS vehicles, cg_scv
UNWIND vehicles AS veh
MERGE (cg_scv)-[:CONTAINS]->(veh);

// Ace competes with Saathi
MATCH (ace:Vehicle { id: 'TM-ACE-001' }), (saathi:Vehicle { id: 'AL-006' })
MERGE (ace)-[:COMPETES_WITH]->(saathi)
MERGE (saathi)-[:COMPETES_WITH]->(ace);

MATCH (ace:Vehicle { id: 'TM-ACE-002' }), (saathi:Vehicle { id: 'AL-006' })
MERGE (ace)-[:COMPETES_WITH]->(saathi)
MERGE (saathi)-[:COMPETES_WITH]->(ace);

// Ace vs Piaggio Ape (SCV segment)
MATCH (ace:Vehicle { id: 'TM-ACE-001' }), (ape:Vehicle { id: 'PGO-001' })
MERGE (ace)-[:COMPETES_WITH]->(ape)
MERGE (ape)-[:COMPETES_WITH]->(ace);

// Ace EV vs Altigreen EV
MATCH (aceev:Vehicle { id: 'TM-ACE-003' }), (alti:Vehicle { id: 'ALTI-001' })
MERGE (aceev)-[:COMPETES_WITH]->(alti)
MERGE (alti)-[:COMPETES_WITH]->(aceev);

MATCH (aceev:Vehicle { id: 'TM-ACE-003' }), (euler:Vehicle { id: 'EULER-001' })
MERGE (aceev)-[:COMPETES_WITH]->(euler)
MERGE (euler)-[:COMPETES_WITH]->(aceev);

// --- PICKUP Competitor Group ---
MERGE (cg_pickup:CompetitorGroup { name: 'Pickup Competitor Group' })
SET cg_pickup.segment = 'PICKUP', cg_pickup.description = '1T–2T Pickup Trucks';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-YODHA-001','TM-YODHA-002','ISUZU-001','ISUZU-002','ISUZU-003',
               'TM-INTRA-007','TM-INTRA-011']
WITH collect(v) AS vehicles, cg_pickup
UNWIND vehicles AS veh
MERGE (cg_pickup)-[:CONTAINS]->(veh);

// Yodha competes with Isuzu D-MAX
MATCH (yodha:Vehicle { id: 'TM-YODHA-001' }), (dmax:Vehicle { id: 'ISUZU-001' })
MERGE (yodha)-[:COMPETES_WITH]->(dmax)
MERGE (dmax)-[:COMPETES_WITH]->(yodha);

MATCH (yodha:Vehicle { id: 'TM-YODHA-002' }), (dmax:Vehicle { id: 'ISUZU-002' })
MERGE (yodha)-[:COMPETES_WITH]->(dmax)
MERGE (dmax)-[:COMPETES_WITH]->(yodha);

// Yodha 4x4 alternative to D-MAX Hi-Lander
MATCH (y4x4:Vehicle { id: 'TM-YODHA-004' }), (hl:Vehicle { id: 'ISUZU-003' })
MERGE (y4x4)-[:COMPETES_WITH]->(hl)
MERGE (hl)-[:COMPETES_WITH]->(y4x4);

// --- LCV Competitor Group ---
MERGE (cg_lcv:CompetitorGroup { name: 'LCV Competitor Group' })
SET cg_lcv.segment = 'LCV', cg_lcv.description = 'Light Commercial Vehicles 7-10T';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-LT-001','EICHER-001','EICHER-002','AL-001','AL-002','BB-001']
WITH collect(v) AS vehicles, cg_lcv
UNWIND vehicles AS veh
MERGE (cg_lcv)-[:CONTAINS]->(veh);

// Ultra vs Eicher Pro
MATCH (ultra:Vehicle { id: 'TM-LT-001' }), (eicher:Vehicle { id: 'EICHER-002' })
MERGE (ultra)-[:COMPETES_WITH]->(eicher)
MERGE (eicher)-[:COMPETES_WITH]->(ultra);

// Ultra vs Dost+
MATCH (ultra:Vehicle { id: 'TM-LT-001' }), (dost:Vehicle { id: 'AL-001' })
MERGE (ultra)-[:COMPETES_WITH]->(dost)
MERGE (dost)-[:COMPETES_WITH]->(ultra);

// --- HCV Competitor Group ---
MERGE (cg_hcv:CompetitorGroup { name: 'HCV Competitor Group' })
SET cg_hcv.segment = 'HCV', cg_hcv.description = 'Heavy Commercial Vehicles';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-HT-001','TM-HT-002','BB-001','SCANIA-001','SCANIA-002','AL-005']
WITH collect(v) AS vehicles, cg_hcv
UNWIND vehicles AS veh
MERGE (cg_hcv)-[:CONTAINS]->(veh);

// Signa competes with BharatBenz and Eicher
MATCH (signa:Vehicle { id: 'TM-HT-001' }), (bb:Vehicle { id: 'BB-001' })
MERGE (signa)-[:COMPETES_WITH]->(bb)
MERGE (bb)-[:COMPETES_WITH]->(signa);

MATCH (signa:Vehicle { id: 'TM-HT-001' }), (al:Vehicle { id: 'AL-005' })
MERGE (signa)-[:COMPETES_WITH]->(al)
MERGE (al)-[:COMPETES_WITH]->(signa);

// Prima competes with Scania
MATCH (prima:Vehicle { id: 'TM-HT-002' }), (scania:Vehicle { id: 'SCANIA-002' })
MERGE (prima)-[:COMPETES_WITH]->(scania)
MERGE (scania)-[:COMPETES_WITH]->(prima);

// --- TIPPER Competitor Group ---
MERGE (cg_tipper:CompetitorGroup { name: 'Tipper Competitor Group' })
SET cg_tipper.segment = 'TIPPER', cg_tipper.description = 'Construction and Mining Tippers';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-HT-004','BB-002','EICHER-004','AL-004','SCANIA-001']
WITH collect(v) AS vehicles, cg_tipper
UNWIND vehicles AS veh
MERGE (cg_tipper)-[:CONTAINS]->(veh);

// Tata Tipper vs BharatBenz Tipper
MATCH (tt:Vehicle { id: 'TM-HT-004' }), (bbt:Vehicle { id: 'BB-002' })
MERGE (tt)-[:COMPETES_WITH]->(bbt)
MERGE (bbt)-[:COMPETES_WITH]->(tt);

// Tata Tipper vs Eicher Tipper
MATCH (tt:Vehicle { id: 'TM-HT-004' }), (et:Vehicle { id: 'EICHER-004' })
MERGE (tt)-[:COMPETES_WITH]->(et)
MERGE (et)-[:COMPETES_WITH]->(tt);

// --- TRACTOR Competitor Group ---
MERGE (cg_tractor:CompetitorGroup { name: 'Tractor Competitor Group' })
SET cg_tractor.segment = 'TRACTOR', cg_tractor.description = 'Tractor-Trailers & Prime Movers';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-HT-005','BB-003','SCANIA-002','VOLVO-001']
WITH collect(v) AS vehicles, cg_tractor
UNWIND vehicles AS veh
MERGE (cg_tractor)-[:CONTAINS]->(veh);

// Prima Tractor vs BharatBenz Tractor
MATCH (prima:Vehicle { id: 'TM-HT-005' }), (bbt:Vehicle { id: 'BB-003' })
MERGE (prima)-[:COMPETES_WITH]->(bbt)
MERGE (bbt)-[:COMPETES_WITH]->(prima);

// Prima Tractor vs Scania
MATCH (prima:Vehicle { id: 'TM-HT-005' }), (scania:Vehicle { id: 'SCANIA-002' })
MERGE (prima)-[:COMPETES_WITH]->(scania)
MERGE (scania)-[:COMPETES_WITH]->(prima);

// --- Electric Bus Competitor Group ---
MERGE (cg_ebus:CompetitorGroup { name: 'Electric Bus Competitor Group' })
SET cg_ebus.segment = 'BUS_ELECTRIC', cg_ebus.description = 'Electric City Buses';

MATCH (v:Vehicle)
WHERE v.id IN ['TM-BUS-001','OLE-001','OLE-002','OLE-003','JBM-001',
               'SWITCH-001','SWITCH-002','VOLVO-003']
WITH collect(v) AS vehicles, cg_ebus
UNWIND vehicles AS veh
MERGE (cg_ebus)-[:CONTAINS]->(veh);

// Starbus EV competes with Olectra
MATCH (tataeb:Vehicle { id: 'TM-BUS-001' }), (ole:Vehicle { id: 'OLE-002' })
MERGE (tataeb)-[:COMPETES_WITH]->(ole)
MERGE (ole)-[:COMPETES_WITH]->(tataeb);

MATCH (tataeb:Vehicle { id: 'TM-BUS-001' }), (ole:Vehicle { id: 'OLE-003' })
MERGE (tataeb)-[:COMPETES_WITH]->(ole)
MERGE (ole)-[:COMPETES_WITH]->(tataeb);

// Starbus EV vs JBM ECOLIFE
MATCH (tataeb:Vehicle { id: 'TM-BUS-001' }), (jbm:Vehicle { id: 'JBM-001' })
MERGE (tataeb)-[:COMPETES_WITH]->(jbm)
MERGE (jbm)-[:COMPETES_WITH]->(tataeb);

// Starbus EV vs Switch Mobility
MATCH (tataeb:Vehicle { id: 'TM-BUS-001' }), (sw:Vehicle { id: 'SWITCH-001' })
MERGE (tataeb)-[:COMPETES_WITH]->(sw)
MERGE (sw)-[:COMPETES_WITH]->(tataeb);

// Tata E-Bus vs Volvo BZL
MATCH (tataeb:Vehicle { id: 'TM-BUS-001' }), (volvo:Vehicle { id: 'VOLVO-003' })
MERGE (tataeb)-[:COMPETES_WITH]->(volvo)
MERGE (volvo)-[:COMPETES_WITH]->(tataeb);

// --- OEM Level Competition ---
MATCH (tata:OEM { name: 'TATA MOTORS' }), (al:OEM { name: 'ASHOK LEYLAND' })
MERGE (tata)-[:COMPETES_WITH]->(al)
MERGE (al)-[:COMPETES_WITH]->(tata);

MATCH (tata:OEM { name: 'TATA MOTORS' }), (bb:OEM { name: 'BHARATBENZ' })
MERGE (tata)-[:COMPETES_WITH]->(bb)
MERGE (bb)-[:COMPETES_WITH]->(tata);

MATCH (tata:OEM { name: 'TATA MOTORS' }), (eicher:OEM { name: 'VE COMMERCIAL VEHICLES (EICHER)' })
MERGE (tata)-[:COMPETES_WITH]->(eicher)
MERGE (eicher)-[:COMPETES_WITH]->(tata);

MATCH (tata:OEM { name: 'TATA MOTORS' }), (scania:OEM { name: 'SCANIA INDIA' })
MERGE (tata)-[:COMPETES_WITH]->(scania)
MERGE (scania)-[:COMPETES_WITH]->(tata);

MATCH (tata:OEM { name: 'TATA MOTORS' }), (volvo:OEM { name: 'VOLVO BUSES INDIA' })
MERGE (tata)-[:COMPETES_WITH]->(volvo)
MERGE (volvo)-[:COMPETES_WITH]->(tata);

MATCH (tata:OEM { name: 'TATA MOTORS' }), (isuzu:OEM { name: 'ISUZU INDIA' })
MERGE (tata)-[:COMPETES_WITH]->(isuzu)
MERGE (isuzu)-[:COMPETES_WITH]->(tata);


// =============================================================================
// SECTION 26: SAMPLE SENTIMENT NODES
// =============================================================================

MERGE (sen1:Sentiment { id: 'SEN-ACE-001' })
SET sen1.score           = 0.82,
    sen1.label           = 'Positive',
    sen1.summary         = 'Ace is highly rated for fuel efficiency and last-mile reliability',
    sen1.positive_themes = ['fuel economy', 'easy maintenance', 'low TCO', 'payload capacity'],
    sen1.negative_themes = ['cabin comfort', 'highway performance'],
    sen1.last_updated    = datetime();

MERGE (sen2:Sentiment { id: 'SEN-PRIMA-001' })
SET sen2.score           = 0.78,
    sen2.label           = 'Positive',
    sen2.summary         = 'Prima praised for long haul performance and driver comfort',
    sen2.positive_themes = ['engine power', 'driver comfort', 'fuel efficiency on highway'],
    sen2.negative_themes = ['high upfront cost', 'service network gaps'],
    sen2.last_updated    = datetime();

MERGE (sen3:Sentiment { id: 'SEN-ACEEV-001' })
SET sen3.score           = 0.75,
    sen3.label           = 'Positive',
    sen3.summary         = 'Ace EV appreciated for zero emission but range concerns noted',
    sen3.positive_themes = ['zero emission', 'low running cost', 'government incentives'],
    sen3.negative_themes = ['range anxiety', 'charging infrastructure', 'higher upfront cost'],
    sen3.last_updated    = datetime();

MATCH (v:Vehicle { id: 'TM-ACE-001' }), (s:Sentiment { id: 'SEN-ACE-001' })
MERGE (v)-[:HAS_SENTIMENT]->(s);

MATCH (v:Vehicle { id: 'TM-HT-002' }), (s:Sentiment { id: 'SEN-PRIMA-001' })
MERGE (v)-[:HAS_SENTIMENT]->(s);

MATCH (v:Vehicle { id: 'TM-ACE-003' }), (s:Sentiment { id: 'SEN-ACEEV-001' })
MERGE (v)-[:HAS_SENTIMENT]->(s);


// =============================================================================
// SECTION 27: SAMPLE LAUNCH EVENTS
// =============================================================================

MERGE (le1:LaunchEvent { id: 'LE-ACE-EV-2022' })
SET le1.date        = date('2022-01-13'),
    le1.event_type  = 'Product Launch',
    le1.description = 'Tata Ace EV officially launched at Auto Expo 2022 in Greater Noida',
    le1.source_url  = 'https://commercial.tatamotors.com/news/ace-ev-launch';

MERGE (le2:LaunchEvent { id: 'LE-PRIMA-2012' })
SET le2.date        = date('2012-01-10'),
    le2.event_type  = 'Product Launch',
    le2.description = 'Tata Prima launched at Auto Expo 2012 as flagship HCV',
    le2.source_url  = 'https://commercial.tatamotors.com/news/prima-launch';

MERGE (le3:LaunchEvent { id: 'LE-INTRA-2018' })
SET le3.date        = date('2018-02-07'),
    le3.event_type  = 'Product Launch',
    le3.description = 'Tata Intra compact pickup range launched at Auto Expo 2018',
    le3.source_url  = 'https://commercial.tatamotors.com/news/intra-launch';

MERGE (le4:LaunchEvent { id: 'LE-YODHA-2019' })
SET le4.date        = date('2019-03-15'),
    le4.event_type  = 'Product Launch',
    le4.description = 'Tata Yodha 2.0 launched with upgraded powertrain',
    le4.source_url  = 'https://commercial.tatamotors.com/news/yodha-2-launch';

MATCH (v:Vehicle { id: 'TM-ACE-003' }), (le:LaunchEvent { id: 'LE-ACE-EV-2022' })
MERGE (v)-[:LAUNCHED_IN]->(le);

MATCH (v:Vehicle { id: 'TM-HT-002' }), (le:LaunchEvent { id: 'LE-PRIMA-2012' })
MERGE (v)-[:LAUNCHED_IN]->(le);

MATCH (v:Vehicle { id: 'TM-INTRA-001' }), (le:LaunchEvent { id: 'LE-INTRA-2018' })
MERGE (v)-[:LAUNCHED_IN]->(le);

MATCH (v:Vehicle { id: 'TM-YODHA-001' }), (le:LaunchEvent { id: 'LE-YODHA-2019' })
MERGE (v)-[:LAUNCHED_IN]->(le);


// =============================================================================
// SECTION 28: SAMPLE REPORTS
// =============================================================================

MERGE (rpt1:Report { id: 'RPT-SEGMENT-SCV-2024' })
SET rpt1.title       = 'India SCV Market Report 2024',
    rpt1.description = 'Annual sub-1T commercial vehicle market analysis covering Ace, Saathi, Jeeto',
    rpt1.published   = date('2024-04-01'),
    rpt1.source_url  = 'https://industry-reports.example.com/india-scv-2024';

MERGE (rpt2:Report { id: 'RPT-EV-BUS-2024' })
SET rpt2.title       = 'India Electric Bus Fleet 2024',
    rpt2.description = 'Market overview of electric city bus procurement tenders and deployments',
    rpt2.published   = date('2024-06-01'),
    rpt2.source_url  = 'https://industry-reports.example.com/ev-bus-2024';

MATCH (v:Vehicle { id: 'TM-ACE-001' }), (r:Report { id: 'RPT-SEGMENT-SCV-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'TM-ACE-002' }), (r:Report { id: 'RPT-SEGMENT-SCV-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'TM-ACE-003' }), (r:Report { id: 'RPT-SEGMENT-SCV-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'AL-006' }), (r:Report { id: 'RPT-SEGMENT-SCV-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'TM-BUS-001' }), (r:Report { id: 'RPT-EV-BUS-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'OLE-002' }), (r:Report { id: 'RPT-EV-BUS-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);

MATCH (v:Vehicle { id: 'JBM-001' }), (r:Report { id: 'RPT-EV-BUS-2024' })
MERGE (v)-[:INCLUDED_IN]->(r);


// =============================================================================
// SECTION 29: OEM OFFICIAL SOURCES
// =============================================================================

UNWIND [
  { oem: 'TATA MOTORS',       url: 'https://commercial.tatamotors.com/',            st: 'official_homepage', ts: 0.98 },
  { oem: 'ASHOK LEYLAND',     url: 'https://www.ashokleyland.com/',                 st: 'official_homepage', ts: 0.95 },
  { oem: 'BHARATBENZ',        url: 'https://www.bharatbenz.com/',                   st: 'official_homepage', ts: 0.95 },
  { oem: 'ISUZU INDIA',       url: 'https://www.isuzu.in/',                         st: 'official_homepage', ts: 0.95 },
  { oem: 'OLECTRA GREENTECH', url: 'https://www.olectra.com/',                      st: 'official_homepage', ts: 0.95 },
  { oem: 'JBM AUTO',          url: 'https://www.jbmauto.com/',                      st: 'official_homepage', ts: 0.90 },
  { oem: 'SCANIA INDIA',      url: 'https://www.scania.com/in/',                    st: 'official_homepage', ts: 0.95 },
  { oem: 'VOLVO BUSES INDIA', url: 'https://www.volvobuses.com/in/',                st: 'official_homepage', ts: 0.95 },
  { oem: 'EULER MOTORS',      url: 'https://www.eulermotors.com/en/',               st: 'official_homepage', ts: 0.90 },
  { oem: 'ALTIGREEN',         url: 'https://www.altigreen.com/',                    st: 'official_homepage', ts: 0.90 },
  { oem: 'PIAGGIO VEHICLES INDIA', url: 'https://www.piaggio-cv.co.in/',            st: 'official_homepage', ts: 0.90 },
  { oem: 'VE COMMERCIAL VEHICLES (EICHER)', url: 'https://www.eichertrucksandbuses.com/', st: 'official_homepage', ts: 0.95 }
] AS osrc
MATCH (o:OEM { name: osrc.oem })
MERGE (s:Source { url: osrc.url })
SET s.source_type   = osrc.st,
    s.trust_score   = osrc.ts,
    s.crawl_date    = date(),
    s.last_verified = datetime()
MERGE (o)-[:HAS_SOURCE]->(s);


// =============================================================================
// SECTION 30: VISUALIZATION QUERIES (Run these in Neo4j Browser)
// =============================================================================

// --- 1. Full Tata Motors Portfolio Overview ---
// MATCH (o:OEM { name: 'TATA MOTORS' })-[:MANUFACTURES]->(v:Vehicle)-[:BELONGS_TO]->(c:Category)
// RETURN o, v, c
// LIMIT 80;

// --- 2. Product Family Tree ---
// MATCH (pf:ProductFamily)<-[:PART_OF]-(v:Vehicle)
// WHERE pf.oem = 'TATA MOTORS'
// RETURN pf, v
// ORDER BY pf.name;

// --- 3. SCV Competitive Landscape ---
// MATCH path = (cg:CompetitorGroup { name: 'SCV Competitor Group' })-[:CONTAINS]->(v:Vehicle)
//              <-[:MANUFACTURES]-(o:OEM)
// RETURN path;

// --- 4. Ace Family Deep Dive (with specifications and sources) ---
// MATCH (pf:ProductFamily { name: 'Ace' })<-[:PART_OF]-(v:Vehicle)
// OPTIONAL MATCH (v)-[:HAS_SPECIFICATION]->(spec:Specification)
// OPTIONAL MATCH (v)-[:HAS_SOURCE]->(src:Source)
// OPTIONAL MATCH (v)-[:HAS_BROCHURE]->(bro:Brochure)
// OPTIONAL MATCH (v)-[:USES_FUEL]->(ft:FuelType)
// RETURN v, spec, src, bro, ft;

// --- 5. Electric Vehicle Segment Map ---
// MATCH (v:Vehicle)-[:USES_FUEL]->(ft:FuelType { name: 'Electric' })
//       <-[:MANUFACTURES]-(o:OEM)
// RETURN o, v, ft;

// --- 6. Head-to-Head Competitor Map (Tata vs Rivals) ---
// MATCH (tata:OEM { name: 'TATA MOTORS' })-[:MANUFACTURES]->(tv:Vehicle)
//       -[:COMPETES_WITH]->(rv:Vehicle)<-[:MANUFACTURES]-(rival:OEM)
// RETURN tata, tv, rv, rival;

// --- 7. Vehicle Successor/Predecessor Chain ---
// MATCH path = (v1:Vehicle)-[:SUCCESSOR_OF|PREDECESSOR_OF*1..3]->(v2:Vehicle)
// WHERE v1.id STARTS WITH 'TM-'
// RETURN path;

// --- 8. Applications Landscape ---
// MATCH (a:Application)<-[:HAS_APPLICATION]-(v:Vehicle)<-[:MANUFACTURES]-(o:OEM)
// RETURN a.name AS Application, collect(DISTINCT o.name) AS OEMs,
//        collect(DISTINCT v.name) AS Vehicles
// ORDER BY size(collect(v)) DESC;

// --- 9. Full Knowledge Graph Mini-View ---
// MATCH (o:OEM)-[r]->(v:Vehicle)
// WHERE o.name = 'TATA MOTORS'
// RETURN o, r, v
// LIMIT 50;

// --- 10. Portfolio by Payload Range ---
// MATCH (v:Vehicle)
// WHERE v.payload IS NOT NULL
// RETURN v.name AS Vehicle, v.payload AS Payload_kg, v.gvw AS GVW_kg,
//        v.category_code AS Category, v.fuel_type AS Fuel
// ORDER BY v.payload ASC;

// --- 11. OEM Competition Network ---
// MATCH (o1:OEM)-[:COMPETES_WITH]->(o2:OEM)
// RETURN o1, o2;

// --- 12. Technology Adoption Map ---
// MATCH (v:Vehicle)-[:USES_TECHNOLOGY]->(t:Technology)
// RETURN t.name AS Technology, collect(v.name) AS Vehicles, count(v) AS Count
// ORDER BY Count DESC;

// --- 13. Sentiment Overview ---
// MATCH (v:Vehicle)-[:HAS_SENTIMENT]->(s:Sentiment)
// RETURN v.name AS Vehicle, s.score AS Score, s.label AS Sentiment,
//        s.positive_themes AS Positives, s.negative_themes AS Negatives
// ORDER BY s.score DESC;

// --- 14. Launch Timeline ---
// MATCH (v:Vehicle)-[:LAUNCHED_IN]->(le:LaunchEvent)
// RETURN le.date AS Date, v.name AS Vehicle, le.event_type AS Type,
//        le.description AS Description
// ORDER BY le.date;

// --- 15. RAG-Ready Vehicle Property Dump ---
// MATCH (v:Vehicle)<-[:MANUFACTURES]-(o:OEM)
// OPTIONAL MATCH (v)-[:BELONGS_TO]->(c:Category)
// OPTIONAL MATCH (v)-[:PART_OF]->(pf:ProductFamily)
// OPTIONAL MATCH (v)-[:USES_FUEL]->(ft:FuelType)
// OPTIONAL MATCH (v)-[:HAS_SPECIFICATION]->(spec:Specification)
// RETURN o.name AS OEM, v.name AS Vehicle, c.name AS Category,
//        pf.name AS Family, ft.name AS Fuel,
//        v.payload AS Payload_kg, v.gvw AS GVW_kg,
//        v.range AS Range_km, v.price AS Price,
//        v.application AS Application,
//        spec.power AS Power, spec.torque AS Torque
// ORDER BY o.name, v.payload;
