-- =========================================================================
-- DeviceFilter Database Schema (MySQL)
-- =========================================================================

-- Disable foreign key checks temporarily for seamless dropping/recreating tables during setup
SET FOREIGN_KEY_CHECKS = 0;

-- -------------------------------------------------------------------------
-- 1. USERS TABLE
-- Stores user authentication profiles, handling both local and OAuth flows.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    auth_provider ENUM('local', 'google', 'github', 'facebook') DEFAULT 'local',
    provider_id VARCHAR(255) COMMENT 'Holds the remote ID if using OAuth provider',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- -------------------------------------------------------------------------
-- 2. DEVICES TABLE
-- Central catalog repository containing macro information for all items.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS devices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    category ENUM('mobile', 'laptop') NOT NULL,
    price DECIMAL(10, 2) NOT NULL COMMENT 'Base average / MSRP track',
    image_url VARCHAR(1024),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- -------------------------------------------------------------------------
-- 3. MOBILE SPECS TABLE
-- Granular hardware specifications unique to smartphone logic.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mobile_specs (
    device_id INT PRIMARY KEY,
    display_size VARCHAR(50),
    display_type VARCHAR(100),
    resolution VARCHAR(100),
    processor VARCHAR(150),
    ram VARCHAR(50),
    storage VARCHAR(50),
    rear_camera_mp VARCHAR(100),
    front_camera_mp VARCHAR(50),
    battery_mah INT,
    os VARCHAR(100),
    weight_g INT,
    dimensions VARCHAR(100),
    screen_design ENUM('flat', 'curved', 'quadcurve', 'folding') DEFAULT 'flat',
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- -------------------------------------------------------------------------
-- 4. LAPTOP SPECS TABLE
-- Granular hardware specifications unique to laptop systems.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS laptop_specs (
    device_id INT PRIMARY KEY,
    display_size VARCHAR(50),
    display_type VARCHAR(100),
    resolution VARCHAR(100),
    processor VARCHAR(150),
    gpu VARCHAR(150),
    ram VARCHAR(50),
    storage VARCHAR(50),
    os VARCHAR(100),
    battery_life_hrs FLOAT,
    weight_kg FLOAT,
    ports VARCHAR(255),
    screen_design VARCHAR(100) DEFAULT 'flat',
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- -------------------------------------------------------------------------
-- 5. DEVICE SCORES TABLE
-- Objective ML/Scraped statistical rankings mapping perfectly to Front-End parameter checks.
-- All scores represent 0.0 to 100.0 representations. NULL implicitly maps to N/A.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS device_scores (
    device_id INT PRIMARY KEY,
    category VARCHAR(50) NOT NULL COMMENT 'Logical tracker for rapid context checks',
    camera_score FLOAT CHECK (camera_score BETWEEN 0 AND 100),
    performance_score FLOAT CHECK (performance_score BETWEEN 0 AND 100),
    battery_score FLOAT CHECK (battery_score BETWEEN 0 AND 100),
    multimedia_score FLOAT CHECK (multimedia_score BETWEEN 0 AND 100),
    ui_score FLOAT CHECK (ui_score BETWEEN 0 AND 100),
    processor_score FLOAT CHECK (processor_score BETWEEN 0 AND 100),
    gpu_score FLOAT CHECK (gpu_score BETWEEN 0 AND 100),
    screen_size_score FLOAT CHECK (screen_size_score BETWEEN 0 AND 100),
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- -------------------------------------------------------------------------
-- 6. BUY LINKS TABLE
-- Maps scraped external retailer URLs and dynamic pricing points back to the device.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS buy_links (
    id INT AUTO_INCREMENT PRIMARY KEY,
    device_id INT NOT NULL,
    retailer_name VARCHAR(100) NOT NULL COMMENT 'e.g. Amazon, Flipkart, Target',
    url VARCHAR(2048) NOT NULL,
    price_at_link DECIMAL(10, 2),
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- -------------------------------------------------------------------------
-- 7. COMPARE SESSIONS TABLE
-- Records states tracked via the Compare UI framework for persistence.
-- -------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS compare_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL COMMENT 'Anonymous if NULL',
    device_1_id INT NOT NULL,
    device_2_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (device_1_id) REFERENCES devices(id) ON DELETE CASCADE,
    FOREIGN KEY (device_2_id) REFERENCES devices(id) ON DELETE CASCADE
);

-- Restore foreign key checks
SET FOREIGN_KEY_CHECKS = 1;


-- =========================================================================
-- OPTIMIZATION INDEXES
-- Accelerates rapid sorting calls and specific table mapping joins
-- =========================================================================
CREATE INDEX idx_devices_brand ON devices(brand);
CREATE INDEX idx_devices_category ON devices(category);
CREATE INDEX idx_devices_price ON devices(price);

-- Note: In InnoDB, Primary/Foreign keys are implicitly indexed logically. 
-- Adding them explicitly entirely to fulfill architecture mandates mapping:
CREATE INDEX idx_device_scores_device_id ON device_scores(device_id);
CREATE INDEX idx_buy_links_device_id ON buy_links(device_id);
