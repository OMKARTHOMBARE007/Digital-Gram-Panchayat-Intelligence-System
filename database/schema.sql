-- Digital Gram Panchayat Intelligence System (DGPIS) Extended Database Schema

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    role VARCHAR(20) NOT NULL, -- 'Admin', 'Sarpanch', 'Gramsevak', 'Citizen'
    email_verified INT DEFAULT 0, -- 0 for false, 1 for true
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_number INT UNIQUE NOT NULL,
    ward_name VARCHAR(100) NOT NULL,
    population INT NOT NULL DEFAULT 0,
    area_sq_km DECIMAL(5,2) DEFAULT 0.00,
    boundary_geojson TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS citizens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    dob DATE NOT NULL,
    phone VARCHAR(15) UNIQUE NULL,
    email VARCHAR(150) UNIQUE NULL,
    address TEXT NOT NULL,
    ward_id INT NOT NULL,
    family_head_id INT NULL, -- Self-referencing FK for family mapping
    income_level VARCHAR(10) DEFAULT 'APL', -- 'APL' or 'BPL'
    education VARCHAR(100) DEFAULT 'None',
    occupation VARCHAR(100) DEFAULT 'Agriculture',
    latitude DECIMAL(10,8) NULL,
    longitude DECIMAL(11,8) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE,
    FOREIGN KEY (family_head_id) REFERENCES citizens(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS houses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    house_number VARCHAR(50) NOT NULL,
    ward_id INT NOT NULL,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    owner_name VARCHAR(150) NULL,
    status VARCHAR(20) DEFAULT 'Active', -- 'Active', 'Maintenance Required', 'Fault'
    condition_score INT DEFAULT 10,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    citizen_id INT NOT NULL,
    category VARCHAR(50) NOT NULL, -- 'Water', 'Electricity', 'Road', 'Waste', 'Sanitation', 'Other'
    description TEXT NOT NULL,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    photo_path VARCHAR(255) NULL,
    status VARCHAR(20) DEFAULT 'Pending', -- 'Pending', 'In Progress', 'Resolved', 'Rejected'
    priority VARCHAR(10) DEFAULT 'Medium', -- 'Low', 'Medium', 'High' (Predicted by ML)
    comments TEXT NULL,
    assigned_to_user_id INT NULL, -- Assigned to Sarpanch/Engineer
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    FOREIGN KEY (citizen_id) REFERENCES citizens(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_to_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS water_supply (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_id INT NOT NULL,
    tank_capacity_liters INT NOT NULL,
    current_water_level_liters INT NOT NULL,
    supply_date DATE NOT NULL,
    supply_duration_hours DECIMAL(4,2) DEFAULT 0.00,
    status VARCHAR(20) DEFAULT 'Active', -- 'Active', 'Maintenance', 'Inactive'
    water_quality_index INT DEFAULT 100, -- pH, Turbidity proxy
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS electricity (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_id INT NOT NULL,
    street_light_id VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'Working', -- 'Working', 'Faulty'
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    fault_report_date DATETIME NULL,
    repair_status VARCHAR(20) DEFAULT 'Good', -- 'Good', 'Pending Repair', 'Under Repair'
    resolved_at DATETIME NULL,
    power_consumption_kwh DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS roads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_id INT NOT NULL,
    road_name VARCHAR(150) NOT NULL,
    condition_score INT NOT NULL, -- 1 to 10 (1 worst, 10 best)
    damage_type VARCHAR(50) DEFAULT 'None', -- 'Potholes', 'Cracks', 'Flooding', 'None'
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    repair_status VARCHAR(20) DEFAULT 'Good', -- 'Good', 'Needs Repair', 'Under Repair'
    cost_estimate DECIMAL(12,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS schemes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    scheme_name VARCHAR(150) UNIQUE NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) NOT NULL, -- 'Agriculture', 'Education', 'Welfare', 'Housing', 'Healthcare'
    eligibility_criteria_json TEXT NOT NULL, -- JSON string mapping rules: min_age, gender, income_level
    budget DECIMAL(15,2) DEFAULT 0.00,
    launch_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS beneficiaries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    citizen_id INT NOT NULL,
    scheme_id INT NOT NULL,
    application_status VARCHAR(20) DEFAULT 'Applied', -- 'Applied', 'Approved', 'Rejected'
    disbursed_amount DECIMAL(12,2) DEFAULT 0.00,
    applied_date DATE NOT NULL,
    approval_date DATE NULL,
    FOREIGN KEY (citizen_id) REFERENCES citizens(id) ON DELETE CASCADE,
    FOREIGN KEY (scheme_id) REFERENCES schemes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ai_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    module_name VARCHAR(50) NOT NULL, -- 'priority', 'water_shortage', 'vdi_trend', 'asset_maintenance'
    target_id INT NOT NULL, -- Reference ID (complaint_id, ward_id, asset_id etc.)
    prediction_value_json TEXT NOT NULL, -- Serialized prediction outcomes
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS village_index (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ward_id INT NOT NULL,
    year INT NOT NULL,
    infrastructure_score DECIMAL(5,2) NOT NULL, -- Uptime, roads, school counts
    education_score DECIMAL(5,2) NOT NULL, -- Literacy, enrollment rates
    water_score DECIMAL(5,2) NOT NULL, -- Availability, purity
    electricity_score DECIMAL(5,2) NOT NULL, -- Light grid uptime
    road_score DECIMAL(5,2) NOT NULL, -- Road quality average
    health_score DECIMAL(5,2) NOT NULL, -- Sanitation index
    vdi_score DECIMAL(5,2) NOT NULL, -- Village Development Index (composite)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message TEXT NOT NULL,
    is_read INT DEFAULT 0, -- 0 for Unread, 1 for Read
    notification_type VARCHAR(20) DEFAULT 'Normal', -- 'Normal', 'Alert', 'Email', 'Disaster'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- NEW COMPONENT TABLES: Assets, CCTV cameras, WhatsApp, Weather Alerts, QR tokens

CREATE TABLE IF NOT EXISTS assets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    asset_name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL, -- 'Water Tank', 'School', 'Hospital', 'Community Hall', 'Road', 'Street Light'
    ward_id INT NOT NULL,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    condition_score INT DEFAULT 10, -- 1 (worst) to 10 (perfect)
    installation_date DATE NOT NULL,
    cost_estimate DECIMAL(15,2) DEFAULT 0.00,
    next_maintenance_date DATE NULL,
    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS cctv_cameras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    camera_name VARCHAR(100) NOT NULL,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    status VARCHAR(20) DEFAULT 'Active', -- 'Active', 'Inactive'
    ip_address VARCHAR(50) NULL,
    latest_alert_type VARCHAR(50) DEFAULT 'None', -- 'Garbage', 'Road Damage', 'Water Leakage', 'Illegal Dumping', 'None' (Detected by YOLOv8)
    latest_alert_timestamp DATETIME NULL,
    detection_image_path VARCHAR(255) NULL
);

CREATE TABLE IF NOT EXISTS whatsapp_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    phone_number VARCHAR(15) NOT NULL,
    message_direction VARCHAR(10) NOT NULL, -- 'Incoming', 'Outgoing'
    message_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS weather_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL, -- 'Heavy Rain', 'Flood', 'Heatwave', 'Cyclone'
    severity VARCHAR(20) DEFAULT 'Medium', -- 'Low', 'Medium', 'High'
    message TEXT NOT NULL,
    broadcasted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    active INT DEFAULT 1 -- 1 for Active, 0 for Inactive/Cleared
);

CREATE TABLE IF NOT EXISTS citizen_qr_tokens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    citizen_id INT NOT NULL,
    qr_token VARCHAR(255) UNIQUE NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (citizen_id) REFERENCES citizens(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS citizen_verifications (
    verification_id INT AUTO_INCREMENT PRIMARY KEY,
    citizen_id INT NOT NULL,
    aadhaar_number VARCHAR(20) NOT NULL,
    aadhaar_file VARCHAR(255) NOT NULL,
    pan_number VARCHAR(20) NULL,
    pan_file VARCHAR(255) NULL,
    government_id_type VARCHAR(50) NOT NULL, -- 'Voter ID', 'Driving License', 'Passport'
    government_id_number VARCHAR(50) NOT NULL,
    government_id_file VARCHAR(255) NOT NULL,
    verification_status VARCHAR(20) DEFAULT 'Pending', -- 'Pending', 'Verified', 'Rejected'
    verified_by INT NULL,
    verified_date DATETIME NULL,
    rejection_reason TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (citizen_id) REFERENCES citizens(id) ON DELETE CASCADE,
    FOREIGN KEY (verified_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS email_otps (
    otp_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    email VARCHAR(150) NOT NULL,
    otp_code VARCHAR(10) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NOT NULL,
    attempts INT DEFAULT 0,
    is_verified INT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

