-
CREATE EXTENSION IF NOT EXISTS postgis;


SELECT PostGIS_version();

-- ============================================================================
-- TABLE: driver_account
-- Stores driver user accounts
-- ============================================================================
CREATE TABLE IF NOT EXISTS driver_account (
    id SERIAL PRIMARY KEY,
    gmail VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_driver_account_gmail ON driver_account(gmail);

COMMENT ON TABLE driver_account IS 'Driver user accounts with email and password';

-- ============================================================================
-- TABLE: accounts (landowner accounts)
-- Stores landowner user accounts
-- ============================================================================
CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    gmail VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_accounts_gmail ON accounts(gmail);

COMMENT ON TABLE accounts IS 'Landowner user accounts with email and password';

-- ============================================================================
-- TABLE: admin_accounts
-- Stores admin user accounts
-- ============================================================================
CREATE TABLE IF NOT EXISTS admin_accounts (
    id SERIAL PRIMARY KEY,
    gmail VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_admin_accounts_gmail ON admin_accounts(gmail);

COMMENT ON TABLE admin_accounts IS 'Administrator accounts for spot verification';

-- ============================================================================
-- TABLE: spot_data
-- Stores parking spot information with geospatial data
-- ============================================================================
CREATE TABLE IF NOT EXISTS spot_data (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    place TEXT NOT NULL,
    coordinates_text VARCHAR(100),  -- stores "lat,lon" string for backward compat
    location GEOGRAPHY(POINT, 4326) NOT NULL,  -- PostGIS geography type (lat/lon in WGS84)
    email VARCHAR(255) NOT NULL,
    vehicle VARCHAR(20) NOT NULL CHECK (vehicle IN ('bus', 'car', 'bike')),
    number BIGINT NOT NULL,
    slots INTEGER NOT NULL,
    land_hour INTEGER NOT NULL,
    land_minute INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'Approve', 'Reject')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create spatial index on location (GIST index for geography)
-- This index is CRITICAL for fast geospatial queries
CREATE INDEX idx_spot_data_location ON spot_data USING GIST(location);

-- Additional indexes for common queries
CREATE INDEX idx_spot_data_email ON spot_data(email);
CREATE INDEX idx_spot_data_status ON spot_data(status);
CREATE INDEX idx_spot_data_vehicle ON spot_data(vehicle);
CREATE INDEX idx_spot_data_status_vehicle ON spot_data(status, vehicle);

COMMENT ON TABLE spot_data IS 'Parking spot listings with geospatial location data';
COMMENT ON COLUMN spot_data.location IS 'PostGIS geography point (WGS84, lat/lon) for spatial queries';
COMMENT ON COLUMN spot_data.coordinates_text IS 'Text representation of coordinates for backward compatibility';
COMMENT ON INDEX idx_spot_data_location IS 'GIST spatial index for efficient geospatial queries using ST_DWithin';

-- ============================================================================
-- TABLE: driver_details
-- Stores driver search/view history
-- ============================================================================
CREATE TABLE IF NOT EXISTS driver_details (
    id SERIAL PRIMARY KEY,
    gmail VARCHAR(255) NOT NULL,
    place TEXT,
    gps_lat DOUBLE PRECISION,
    gps_lon DOUBLE PRECISION,
    vehicle VARCHAR(20) CHECK (vehicle IN ('bus', 'car', 'bike')),
    max_d INTEGER,  -- max distance in meters
    park_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_driver_details_gmail ON driver_details(gmail);

COMMENT ON TABLE driver_details IS 'Driver search history and preferences';

-- ============================================================================
-- TABLE: book_spot
-- Stores booking requests and approvals
-- ============================================================================
CREATE TABLE IF NOT EXISTS book_spot (
    id SERIAL PRIMARY KEY,
    rid INTEGER NOT NULL,  -- booking request id
    land_email VARCHAR(255) NOT NULL,
    user_email VARCHAR(255) NOT NULL,
    driver_name VARCHAR(255) NOT NULL,
    place TEXT,
    gps_lat DOUBLE PRECISION,
    gps_lon DOUBLE PRECISION,
    vehicle VARCHAR(20) CHECK (vehicle IN ('bus', 'car', 'bike')),
    contact BIGINT,
    time TIMESTAMP,
    max_distance INTEGER,  -- meters
    park_type VARCHAR(50),
    starting_date VARCHAR(20),  -- DD/MM/YYYY format
    ending_date VARCHAR(20),    -- DD/MM/YYYY format
    startime VARCHAR(10),       -- hh:mmam/pm format
    endtime VARCHAR(10),        -- hh:mmam/pm format
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'Approve', 'Reject')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_book_spot_land_email ON book_spot(land_email);
CREATE INDEX idx_book_spot_user_email ON book_spot(user_email);
CREATE INDEX idx_book_spot_status ON book_spot(status);
CREATE INDEX idx_book_spot_land_email_status ON book_spot(land_email, status);
CREATE INDEX idx_book_spot_rid ON book_spot(rid);

COMMENT ON TABLE book_spot IS 'Parking spot booking requests and their status';

-- ============================================================================
-- TABLE: feed_back
-- Stores user feedback
-- ============================================================================
CREATE TABLE IF NOT EXISTS feed_back (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    user_type VARCHAR(50),  -- 'admin', 'driver', 'landowner'
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_feed_back_email ON feed_back(email);

COMMENT ON TABLE feed_back IS 'User feedback and comments';

-- ============================================================================
-- SAMPLE DATA (optional - for testing)
-- ============================================================================

-- Insert sample admin account (password: admin12)
INSERT INTO admin_accounts (gmail, password) 
VALUES ('admin@gmail.com', 'admin12')
ON CONFLICT (gmail) DO NOTHING;

-- ============================================================================
-- VERIFICATION QUERIES
-- ============================================================================

-- Count records in all tables
SELECT 'driver_account' AS table_name, COUNT(*) AS record_count FROM driver_account
UNION ALL
SELECT 'accounts', COUNT(*) FROM accounts
UNION ALL
SELECT 'admin_accounts', COUNT(*) FROM admin_accounts
UNION ALL
SELECT 'spot_data', COUNT(*) FROM spot_data
UNION ALL
SELECT 'driver_details', COUNT(*) FROM driver_details
UNION ALL
SELECT 'book_spot', COUNT(*) FROM book_spot
UNION ALL
SELECT 'feed_back', COUNT(*) FROM feed_back;

-- Verify spatial index exists
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'spot_data' AND indexname LIKE '%location%';

-- Test PostGIS functions
SELECT ST_AsText(ST_SetSRID(ST_MakePoint(77.5946, 12.9716), 4326)::geography) AS sample_point;



\echo 'Schema created successfully!'
\echo 'PostGIS version:'
SELECT PostGIS_version();
