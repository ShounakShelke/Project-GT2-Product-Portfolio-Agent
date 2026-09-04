// Full schema bootstrap. Run constraints first, then indexes.

:source neo4j/constraints.cypher
:source neo4j/indexes.cypher

// --- SCHEMA DEFINITIONS ---

// OEM
// (:OEM { id, name, country, headquarters, founded, website, ownership, parent_company, stock_symbol, logo, description, annual_revenue, employees, manufacturing_locations, market_cap, created_at, updated_at })

// Vehicle
// (:Vehicle { id, model_name, model_code, variant, generation, launch_date, discontinued, image_url, brochure_url, category, sub_category, status, description, created_at, updated_at })

// Category
// (:Category { code, name, description })

// Application
// (:Application { name, description })

// Dealer
// (:Dealer { dealer_name, city, state, address, phone, service_center, email, website })

// Market
// (:Market { country, region, state, code })

// Engine
// (:Engine { name, code, fuel_type, displacement_cc, cylinders, emission_norm, horsepower, torque, rpm })

// Battery
// (:Battery { chemistry, capacity_kwh, usable_capacity, charging_time, fast_charging, motor_power, motor_torque, regenerative_braking, charging_standard, range_km })

// Dimensions
// (:Dimensions { length_mm, width_mm, height_mm, wheelbase_mm, ground_clearance_mm, turning_radius_m })

// Weight
// (:Weight { kerb_weight, payload, gvw, gcw, axle_load })

// Performance
// (:Performance { mileage, fuel_tank, adblue_tank, top_speed, gradeability })

// PassengerInfo
// (:PassengerInfo { driver_seats, passenger_seats, sleeper_berths, standing_capacity })

// Cabin
// (:Cabin { ac, sleeper, infotainment, telematics, gps, driver_monitoring, safety_features })

// Maintenance
// (:Maintenance { service_interval, amc, spare_cost, maintenance_cost, fuel_efficiency })

// DealerStats
// (:DealerStats { available_states, dealer_count, service_center_count, nearest_dealer })

// MarketIntelligence
// (:MarketIntelligence { sales_volume, market_share, growth, competitors })

// Financial
// (:Financial { tco, roi, cost_per_km, residual_value, resale_value })

// Regulatory
// (:Regulatory { bs6, ais_standards, safety_certifications, homologation })

// Brochure
// (:Brochure { title, pdf_url, release_date, language, version })

// Media
// (:Media { image_url, video_url, view360_url, interior_image, exterior_image })

// SourceProperty
// (:SourceProperty { property_name, value, source_url, source_type, confidence_score, extraction_method, last_updated })

// --- RELATIONSHIPS ---
// (OEM)-[:MANUFACTURES]->(Vehicle)
// (OEM)-[:OPERATES_IN]->(Market)
// (OEM)-[:HAS_DEALER]->(Dealer)
// (OEM)-[:COMPETES_WITH]->(OEM)
// (Vehicle)-[:BELONGS_TO]->(Category)
// (Vehicle)-[:USED_FOR]->(Application)
// (Vehicle)-[:HAS_ENGINE]->(Engine)
// (Vehicle)-[:HAS_BATTERY]->(Battery)
// (Vehicle)-[:HAS_DIMENSIONS]->(Dimensions)
// (Vehicle)-[:HAS_WEIGHT]->(Weight)
// (Vehicle)-[:HAS_PERFORMANCE]->(Performance)
// (Vehicle)-[:HAS_CABIN]->(Cabin)
// (Vehicle)-[:HAS_MAINTENANCE]->(Maintenance)
// (Vehicle)-[:HAS_FINANCIALS]->(Financial)
// (Vehicle)-[:HAS_REGULATORY]->(Regulatory)
// (Vehicle)-[:HAS_BROCHURE]->(Brochure)
// (Vehicle)-[:HAS_MEDIA]->(Media)
// (Vehicle)-[:HAS_SOURCE]->(SourceProperty)
// (Vehicle)-[:HAS_DEALER_STATS]->(DealerStats)
// (Vehicle)-[:HAS_MARKET_INTELLIGENCE]->(MarketIntelligence)
// (Vehicle)-[:COMPETES_WITH]->(Vehicle)
// (Vehicle)-[:SIMILAR_TO]->(Vehicle)
// (Vehicle)-[:EVOLVED_TO]->(Vehicle)
