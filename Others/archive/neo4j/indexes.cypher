// Query acceleration indexes for GraphRAG and portfolio analytics.

CREATE INDEX product_name IF NOT EXISTS
FOR (n:Product) ON (n.name);

CREATE INDEX product_category IF NOT EXISTS
FOR (n:Product) ON (n.category);

CREATE INDEX product_variant_name IF NOT EXISTS
FOR (n:ProductVariant) ON (n.name);

CREATE INDEX feature_name IF NOT EXISTS
FOR (n:Feature) ON (n.name);

CREATE INDEX technology_name IF NOT EXISTS
FOR (n:Technology) ON (n.name);

CREATE INDEX competitor_name IF NOT EXISTS
FOR (n:Competitor) ON (n.name);

CREATE INDEX market_segment_name IF NOT EXISTS
FOR (n:MarketSegment) ON (n.name);

CREATE INDEX source_url IF NOT EXISTS
FOR (n:Source) ON (n.url);

CREATE FULLTEXT INDEX product_search IF NOT EXISTS
FOR (n:Product|ProductVariant|Feature|Technology|Competitor|MarketSegment)
ON EACH [n.name, n.description, n.application, n.category, n.fuel_type];
