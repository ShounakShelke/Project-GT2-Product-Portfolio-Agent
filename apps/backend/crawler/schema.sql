-- OEM Table
CREATE TABLE IF NOT EXISTS OEM (
    oem_id TEXT PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    country TEXT,
    headquarters TEXT,
    founded TEXT,
    website TEXT,
    ownership TEXT,
    parent_company TEXT,
    stock_symbol TEXT,
    logo TEXT,
    description TEXT,
    annual_revenue TEXT,
    employees TEXT,
    manufacturing_locations TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Category Table
CREATE TABLE IF NOT EXISTS Category (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Application Table
CREATE TABLE IF NOT EXISTS Application (
    application_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Market Table
CREATE TABLE IF NOT EXISTS Market (
    market_id INTEGER PRIMARY KEY AUTOINCREMENT,
    country TEXT,
    region TEXT,
    state TEXT,
    UNIQUE(country, region, state)
);

-- Vehicle Table (Basic Info)
CREATE TABLE IF NOT EXISTS Vehicle (
    vehicle_id TEXT PRIMARY KEY,
    oem_id TEXT,
    category TEXT,
    sub_category TEXT,
    model_name TEXT NOT NULL,
    model_code TEXT,
    variant TEXT,
    generation TEXT,
    launch_date TEXT,
    discontinued BOOLEAN DEFAULT 0,
    status TEXT,
    image_url TEXT,
    brochure_url TEXT,
    page_hash TEXT,
    last_crawled DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (oem_id) REFERENCES OEM(oem_id)
);

-- Vehicle Specifications (Wide Table for Commercial, Technical, EV, Cabin, Maintenance, etc)
CREATE TABLE IF NOT EXISTS Specification (
    spec_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id TEXT UNIQUE,
    -- Commercial
    price TEXT, ex_showroom_price TEXT, on_road_price TEXT, finance_options TEXT, emi TEXT, warranty TEXT, service_package TEXT,
    -- Dimensions
    length TEXT, width TEXT, height TEXT, wheelbase TEXT, ground_clearance TEXT, turning_radius TEXT,
    -- Weight
    kerb_weight TEXT, payload TEXT, gvw TEXT, gcw TEXT, axle_load TEXT,
    -- Engine
    engine_name TEXT, engine_code TEXT, fuel_type TEXT, displacement TEXT, cylinders TEXT, bs_norm TEXT, horsepower TEXT, torque TEXT, rpm TEXT,
    -- Transmission
    gearbox TEXT, number_of_gears TEXT, amt TEXT, manual TEXT, automatic TEXT, pto TEXT,
    -- Chassis
    frame_type TEXT, suspension TEXT, brakes TEXT, steering TEXT, tyres TEXT,
    -- Performance
    mileage TEXT, fuel_tank TEXT, adblue_tank TEXT, top_speed TEXT, gradeability TEXT,
    -- EV Specs
    battery_chemistry TEXT, battery_capacity TEXT, range TEXT, charging_time TEXT, fast_charging TEXT, motor_power TEXT, motor_torque TEXT, regenerative_braking TEXT, charging_standards TEXT,
    -- Passenger Info
    driver_seats TEXT, passenger_seats TEXT, sleeper_berths TEXT, standing_capacity TEXT,
    -- Cabin Info
    ac TEXT, sleeper TEXT, infotainment TEXT, telematics TEXT, gps TEXT, driver_monitoring TEXT, safety_features TEXT,
    -- Maintenance
    service_interval TEXT, amc TEXT, spare_cost TEXT, maintenance_cost TEXT, fuel_efficiency TEXT,
    -- Dealer Info
    available_states TEXT, dealer_count TEXT, service_center_count TEXT, nearest_dealer TEXT,
    -- Market Intelligence
    sales_volume TEXT, market_share TEXT, growth TEXT, competitors TEXT,
    -- Regulatory
    bs6 TEXT, ais_standards TEXT, safety_certifications TEXT, homologation TEXT,
    -- Financial
    tco TEXT, roi TEXT, cost_per_km TEXT, residual_value TEXT, resale_value TEXT,
    FOREIGN KEY (vehicle_id) REFERENCES Vehicle(vehicle_id)
);

-- ChangeLog
CREATE TABLE IF NOT EXISTS ChangeLog (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT,
    entity_id TEXT,
    field_name TEXT,
    old_value TEXT,
    new_value TEXT,
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
