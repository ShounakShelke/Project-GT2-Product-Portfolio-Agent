export interface CypherPreset {
  id: string;
  category: string;
  title: string;
  description: string;
  cypher: string;
}

export const cypherPresets: CypherPreset[] = [
  // =================================================
  // GRAPH HEALTH
  // =================================================
  {
    id: "health-1",
    category: "Graph Health",
    title: "Node Count by Label",
    description: "Returns the count of nodes for each label in the database.",
    cypher:
      "MATCH (n)\nRETURN labels(n)[0] AS Label, count(n) AS Count\nORDER BY Count DESC",
  },
  {
    id: "health-2",
    category: "Graph Health",
    title: "Relationship Count",
    description:
      "Returns the count of relationships for each type in the database.",
    cypher: "MATCH ()-[r]->()\nRETURN type(r), count(*)",
  },
  {
    id: "health-3",
    category: "Graph Health",
    title: "All Labels",
    description: "Returns all node labels present in the database.",
    cypher: "CALL db.labels()",
  },
  {
    id: "health-4",
    category: "Graph Health",
    title: "All Relationship Types",
    description: "Returns all relationship types present in the database.",
    cypher: "CALL db.relationshipTypes()",
  },
  // =================================================
  // OEM ANALYSIS
  // =================================================
  {
    id: "oem-1",
    category: "OEM Analysis",
    title: "All OEMs",
    description: "Returns a list of all OEMs in alphabetical order.",
    cypher: "MATCH (o:OEM)\nRETURN o.name\nORDER BY o.name",
  },
  {
    id: "oem-2",
    category: "OEM Analysis",
    title: "OEM Details",
    description: "Returns detailed information about all OEMs.",
    cypher:
      "MATCH (o:OEM)\nRETURN\no.name,\no.full_name,\no.hq,\no.founded,\no.official_url",
  },
  {
    id: "oem-3",
    category: "OEM Analysis",
    title: "Tata Products",
    description: "Returns all vehicles manufactured by Tata Motors.",
    cypher:
      "MATCH (o:OEM {name:'TATA MOTORS'})-[:MANUFACTURES]->(v:Vehicle)\nRETURN v.name\nORDER BY v.name",
  },
  {
    id: "oem-4",
    category: "OEM Analysis",
    title: "Products per OEM",
    description: "Returns the number of products manufactured by each OEM.",
    cypher:
      "MATCH (o:OEM)-[:MANUFACTURES]->(v)\nRETURN\no.name,\ncount(v) AS Products\nORDER BY Products DESC",
  },
  // =================================================
  // VEHICLE ANALYSIS
  // =================================================
  {
    id: "vehicle-1",
    category: "Vehicle Analysis",
    title: "All Vehicles",
    description: "Returns a list of all vehicles.",
    cypher: "MATCH (v:Vehicle)\nRETURN v.name",
  },
  {
    id: "vehicle-2",
    category: "Vehicle Analysis",
    title: "Vehicle Details",
    description: "Returns detailed specifications of all vehicles.",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.name,\nv.price,\nv.payload,\nv.gvw,\nv.range,\nv.fuel_type",
  },
  {
    id: "vehicle-3",
    category: "Vehicle Analysis",
    title: "Search Vehicle",
    description: "Searches for vehicles containing 'Ace' in their name.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE toLower(v.name)\nCONTAINS toLower('Ace')\nRETURN v",
  },
  // =================================================
  // CATEGORY ANALYSIS
  // =================================================
  {
    id: "category-1",
    category: "Categories",
    title: "Products by Category",
    description: "Returns the number of vehicles in each category.",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.category_code,\ncount(*)\nORDER BY count(*) DESC",
  },
  {
    id: "category-2",
    category: "Categories",
    title: "All SCVs",
    description: "Returns all Small Commercial Vehicles (SCV).",
    cypher: "MATCH (v:Vehicle)\nWHERE v.category_code='SCV'\nRETURN v.name",
  },
  {
    id: "category-3",
    category: "Categories",
    title: "All Pickups",
    description: "Returns all Pickup vehicles.",
    cypher: "MATCH (v:Vehicle)\nWHERE v.category_code='PICKUP'\nRETURN v",
  },
  // =================================================
  // FUEL ANALYSIS
  // =================================================
  {
    id: "fuel-1",
    category: "Fuel Analysis",
    title: "All Electric Vehicles",
    description: "Returns all Electric Vehicles.",
    cypher: "MATCH (v:Vehicle)\nWHERE v.fuel_type='Electric'\nRETURN v",
  },
  {
    id: "fuel-2",
    category: "Fuel Analysis",
    title: "All CNG Vehicles",
    description: "Returns all CNG Vehicles.",
    cypher: "MATCH (v:Vehicle)\nWHERE v.fuel_type='CNG'\nRETURN v",
  },
  {
    id: "fuel-3",
    category: "Fuel Analysis",
    title: "Count by Fuel Type",
    description: "Returns the number of vehicles by fuel type.",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.fuel_type,\ncount(*)\nORDER BY count(*) DESC",
  },
  // =================================================
  // PAYLOAD ANALYSIS
  // =================================================
  {
    id: "payload-1",
    category: "Payload Analysis",
    title: "Payload > 1000kg",
    description:
      "Returns vehicles with a payload capacity greater than 1000kg.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE v.payload > 1000\nRETURN\nv.name,\nv.payload\nORDER BY v.payload DESC",
  },
  {
    id: "payload-2",
    category: "Payload Analysis",
    title: "Highest Payload Vehicle",
    description: "Returns the vehicle with the highest payload capacity.",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.name,\nv.payload\nORDER BY v.payload DESC\nLIMIT 1",
  },
  {
    id: "payload-3",
    category: "Payload Analysis",
    title: "Payload Between 1T and 2T",
    description:
      "Returns vehicles with a payload capacity between 1 and 2 tonnes.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\nv.payload >=1000\nAND\nv.payload <=2000\nRETURN v",
  },
  // =================================================
  // GVW ANALYSIS
  // =================================================
  {
    id: "gvw-1",
    category: "GVW Analysis",
    title: "Top 10 GVW Vehicles",
    description: "Returns the top 10 vehicles by Gross Vehicle Weight (GVW).",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.name,\nv.gvw\nORDER BY v.gvw DESC\nLIMIT 10",
  },
  {
    id: "gvw-2",
    category: "GVW Analysis",
    title: "Vehicles Above 16T GVW",
    description: "Returns vehicles with a GVW of 16 tonnes or more.",
    cypher: "MATCH (v:Vehicle)\nWHERE v.gvw >=16000\nRETURN v",
  },
  // =================================================
  // RANGE ANALYSIS
  // =================================================
  {
    id: "range-1",
    category: "Range Analysis",
    title: "Highest Range Vehicles",
    description: "Returns vehicles ordered by their range.",
    cypher:
      "MATCH (v:Vehicle)\nRETURN\nv.name,\nv.range\nORDER BY v.range DESC",
  },
  {
    id: "range-2",
    category: "Range Analysis",
    title: "EVs Above 150km Range",
    description: "Returns Electric Vehicles with a range greater than 150km.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\nv.fuel_type='Electric'\nAND\nv.range >150\nRETURN v",
  },
  // =================================================
  // PRICE ANALYSIS
  // =================================================
  {
    id: "price-1",
    category: "Price Analysis",
    title: "Cheapest Vehicle",
    description: "Returns the vehicle with the lowest price.",
    cypher: "MATCH (v:Vehicle)\nRETURN\nv.name,\nv.price\nLIMIT 1",
  },
  {
    id: "price-2",
    category: "Price Analysis",
    title: "Vehicles Under ₹10L",
    description: "Returns vehicles with a numeric price under 10 Lakhs.",
    cypher: "MATCH (v:Vehicle)\nWHERE v.price_numeric <10\nRETURN v",
  },
  // =================================================
  // MARKET ANALYSIS
  // =================================================
  {
    id: "market-1",
    category: "Market Analysis",
    title: "OEMs Operating in India",
    description: "Returns OEMs operating in the Indian market.",
    cypher:
      "MATCH (o:OEM)-[:OPERATES_IN]->(m:Market)\nWHERE m.code='IN'\nRETURN o",
  },
  {
    id: "market-2",
    category: "Market Analysis",
    title: "Markets",
    description: "Returns all markets.",
    cypher: "MATCH (m:Market)\nRETURN m",
  },
  {
    id: "market-3",
    category: "Market Analysis",
    title: "Regions",
    description: "Returns all regions.",
    cypher: "MATCH (r:Region)\nRETURN r",
  },
  // =================================================
  // COMPARATIVE ANALYSIS
  // =================================================
  {
    id: "comp-1",
    category: "Comparative Analysis",
    title: "Tata vs Ashok Portfolio",
    description:
      "Compares the portfolio size of Tata Motors and Ashok Leyland.",
    cypher:
      "MATCH (o:OEM)-[:MANUFACTURES]->(v)\nWHERE o.name IN ['TATA MOTORS','ASHOK LEYLAND']\nRETURN\no.name,\ncount(v)",
  },
  {
    id: "comp-2",
    category: "Comparative Analysis",
    title: "EV Portfolio Analysis",
    description:
      "Returns the number of Electric Vehicles produced by each OEM.",
    cypher:
      "MATCH (o:OEM)-[:MANUFACTURES]->(v)\nWHERE v.fuel_type='Electric'\nRETURN\no.name,\ncount(v)\nORDER BY count(v) DESC",
  },
  {
    id: "comp-3",
    category: "Comparative Analysis",
    title: "Portfolio Size by OEM",
    description: "Returns the total number of vehicles produced by each OEM.",
    cypher:
      "MATCH (o:OEM)-[:MANUFACTURES]->(v)\nRETURN\no.name,\ncount(v)\nORDER BY count(v) DESC",
  },
  // =================================================
  // BUSINESS QUERIES
  // =================================================
  {
    id: "biz-1",
    category: "Business Queries",
    title: "Last Mile Vehicles",
    description: "Returns vehicles suitable for last-mile applications.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\ntoLower(v.application)\nCONTAINS 'last-mile'\nRETURN v",
  },
  {
    id: "biz-2",
    category: "Business Queries",
    title: "E-Commerce Vehicles",
    description: "Returns vehicles suitable for e-commerce applications.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\ntoLower(v.application)\nCONTAINS 'e-commerce'\nRETURN v",
  },
  {
    id: "biz-3",
    category: "Business Queries",
    title: "Logistics Vehicles",
    description: "Returns vehicles suitable for logistics applications.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\ntoLower(v.application)\nCONTAINS 'logistics'\nRETURN v",
  },
  // =================================================
  // RECOMMENDATION QUERIES
  // =================================================
  {
    id: "rec-1",
    category: "Recommendation Queries",
    title: "Diesel Pickups Under 2T",
    description: "Returns diesel pickups with a payload under 2 tonnes.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\nv.fuel_type='Diesel'\nAND\nv.payload <2000\nAND\nv.category_code='PICKUP'\nRETURN v",
  },
  {
    id: "rec-2",
    category: "Recommendation Queries",
    title: "High Range CNG Vehicles",
    description: "Returns CNG vehicles with a range greater than 500km.",
    cypher:
      "MATCH (v:Vehicle)\nWHERE\nv.fuel_type='CNG'\nAND\nv.range >500\nRETURN v",
  },
  {
    id: "rec-3",
    category: "Recommendation Queries",
    title: "Electric Vehicles",
    description: "Returns all Electric Vehicles.",
    cypher: "MATCH (v:Vehicle)\nWHERE\nv.fuel_type='Electric'\nRETURN v",
  },
  // =================================================
  // ADVANCED GRAPH QUERIES
  // =================================================
  {
    id: "adv-1",
    category: "Advanced Graph Queries",
    title: "Competitors",
    description: "Returns competing vehicles.",
    cypher: "MATCH (v)-[:COMPETES_WITH]->(c)\nRETURN v,c",
  },
  {
    id: "adv-2",
    category: "Advanced Graph Queries",
    title: "Similar Products",
    description: "Returns similar products.",
    cypher: "MATCH (v)-[:SIMILAR_TO]->(s)\nRETURN v,s",
  },
  {
    id: "adv-3",
    category: "Advanced Graph Queries",
    title: "Product Evolution",
    description: "Returns product evolution relationships.",
    cypher: "MATCH (v)-[:EVOLVED_TO]->(n)\nRETURN v,n",
  },
  {
    id: "adv-4",
    category: "Advanced Graph Queries",
    title: "Dealers",
    description: "Returns dealers and the vehicles they sell.",
    cypher: "MATCH (d:Dealer)-[:SELLS]->(v)\nRETURN d,v",
  },
  {
    id: "adv-5",
    category: "Advanced Graph Queries",
    title: "Brochures",
    description: "Returns vehicles and their brochures.",
    cypher: "MATCH (v)-[:HAS_BROCHURE]->(b)\nRETURN v,b",
  },
  {
    id: "adv-6",
    category: "Advanced Graph Queries",
    title: "Features",
    description: "Returns vehicles and their features.",
    cypher: "MATCH (v)-[:HAS_FEATURE]->(f)\nRETURN v,f",
  },
  {
    id: "adv-7",
    category: "Advanced Graph Queries",
    title: "Prices",
    description: "Returns vehicles and their prices.",
    cypher: "MATCH (v)-[:HAS_PRICE]->(p)\nRETURN v,p",
  },
  // =================================================
  // GRAPH ANALYTICS
  // =================================================
  {
    id: "ana-1",
    category: "Graph Analytics",
    title: "Most Connected OEMs",
    description: "Returns OEMs with the highest number of relationships.",
    cypher:
      "MATCH (o:OEM)-[r]-()\nRETURN\no.name,\ncount(r)\nORDER BY count(r) DESC",
  },
  {
    id: "ana-2",
    category: "Graph Analytics",
    title: "Most Connected Vehicles",
    description: "Returns vehicles with the highest number of relationships.",
    cypher:
      "MATCH (v:Vehicle)-[r]-()\nRETURN\nv.name,\ncount(r)\nORDER BY count(r) DESC",
  },
  {
    id: "ana-3",
    category: "Graph Analytics",
    title: "Degree Centrality",
    description: "Calculates degree centrality for nodes in the product graph.",
    cypher:
      "CALL gds.degree.stream('productGraph')\nYIELD nodeId, score\nRETURN\ngds.util.asNode(nodeId).name,\nscore\nORDER BY score DESC",
  },
  {
    id: "ana-4",
    category: "Graph Analytics",
    title: "PageRank",
    description: "Calculates PageRank for nodes in the product graph.",
    cypher:
      "CALL gds.pageRank.stream('productGraph')\nYIELD nodeId, score\nRETURN\ngds.util.asNode(nodeId).name,\nscore\nORDER BY score DESC",
  },
  {
    id: "ana-5",
    category: "Graph Analytics",
    title: "Community Detection",
    description: "Detects communities using the Louvain method.",
    cypher:
      "CALL gds.louvain.stream('productGraph')\nYIELD nodeId, communityId\nRETURN\ngds.util.asNode(nodeId).name,\ncommunityId\nORDER BY communityId",
  },
];
