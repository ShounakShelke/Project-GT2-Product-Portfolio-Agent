// Product Portfolio Agent knowledge graph constraints.
// Neo4j 5.x compatible and safe to re-run for incremental deployments.

CREATE CONSTRAINT oem_id IF NOT EXISTS
FOR (n:OEM) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT brand_id IF NOT EXISTS
FOR (n:Brand) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT product_id IF NOT EXISTS
FOR (n:Product) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT product_variant_id IF NOT EXISTS
FOR (n:ProductVariant) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT vehicle_category_id IF NOT EXISTS
FOR (n:VehicleCategory) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT fuel_type_id IF NOT EXISTS
FOR (n:FuelType) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT competitor_id IF NOT EXISTS
FOR (n:Competitor) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT market_segment_id IF NOT EXISTS
FOR (n:MarketSegment) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT brochure_id IF NOT EXISTS
FOR (n:Brochure) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT source_id IF NOT EXISTS
FOR (n:Source) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT technology_id IF NOT EXISTS
FOR (n:Technology) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT feature_id IF NOT EXISTS
FOR (n:Feature) REQUIRE n.id IS UNIQUE;

CREATE CONSTRAINT region_id IF NOT EXISTS
FOR (n:Region) REQUIRE n.id IS UNIQUE;
