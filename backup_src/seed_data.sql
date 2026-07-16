-- Digital Gram Panchayat Intelligence System (DGPIS) Seed Data

-- Clear data if needed in order
-- (These will execute only if the db is clean and initialized)

-- 1. Insert Wards
INSERT INTO wards (id, ward_number, ward_name, population, area_sq_km, boundary_geojson) VALUES
(1, 1, 'Ganesh Nagar', 1200, 1.25, '{"type":"Polygon","coordinates":[[[72.825,18.960],[72.830,18.960],[72.830,18.965],[72.825,18.965],[72.825,18.960]]]}'),
(2, 2, 'Shivaji Chowk', 1500, 1.50, '{"type":"Polygon","coordinates":[[[72.830,18.963],[72.835,18.963],[72.835,18.968],[72.830,18.968],[72.830,18.963]]]}'),
(3, 3, 'Ambedkar Nagar', 980, 0.95, '{"type":"Polygon","coordinates":[[[72.820,18.958],[72.825,18.958],[72.825,18.963],[72.820,18.963],[72.820,18.958]]]}'),
(4, 4, 'Hanuman Wadi', 1100, 1.10, '{"type":"Polygon","coordinates":[[[72.832,18.966],[72.837,18.966],[72.837,18.971],[72.832,18.971],[72.832,18.966]]]}'),
(5, 5, 'Shanti Nagar', 850, 0.85, '{"type":"Polygon","coordinates":[[[72.818,18.956],[72.823,18.956],[72.823,18.961],[72.818,18.961],[72.818,18.956]]]}');

-- 2. Insert Users
-- Default Passwords:
-- admin -> admin123
-- sarpanch -> sarpanch123
-- citizen -> citizen123
INSERT INTO users (id, username, password_hash, email, role) VALUES
(1, 'admin', 'scrypt:32768:16:1$F8Nl1X1Z2G7k2Y8Z$540bb92ef43c49f1db12e6c4695e1ee354a3a60a747970d4d12c8ff46c0397b2049be5cb6a218525b64df42d87e07662c5e55e098f98ec4d8fbd86dbd7830cb4', 'admin@dgpis.gov.in', 'Admin'),
(2, 'sarpanch', 'scrypt:32768:16:1$Y6H1k9P3m5T4b8V7$928ebae8a28fe7a7df49e0c52bb7eb1525048cd3c5eb2913e9a5c8dfcd3a4fb4258ba7d21051515ef4ebcd389f41de6bc8fc623565eb63ad5cb9b51fa6d82089', 'sarpanch@dgpis.gov.in', 'Sarpanch'),
(3, 'citizen', 'scrypt:32768:16:1$P9L8k3n2v1x0Z7R5$5e40bb8e9b38ff4a3df4981ee28be52e67df1bb2098d62689ef2bcfa39bf2a9d2da1f76de6b9eb9ee0d1de6bbcd1968840e6c523414995ebcb9c02015fa4db8ba', 'citizen@dgpis.gov.in', 'Citizen'),
(4, 'citizen_suresh', 'scrypt:32768:16:1$P9L8k3n2v1x0Z7R5$5e40bb8e9b38ff4a3df4981ee28be52e67df1bb2098d62689ef2bcfa39bf2a9d2da1f76de6b9eb9ee0d1de6bbcd1968840e6c523414995ebcb9c02015fa4db8ba', 'suresh@gmail.com', 'Citizen'),
(5, 'citizen_anita', 'scrypt:32768:16:1$P9L8k3n2v1x0Z7R5$5e40bb8e9b38ff4a3df4981ee28be52e67df1bb2098d62689ef2bcfa39bf2a9d2da1f76de6b9eb9ee0d1de6bbcd1968840e6c523414995ebcb9c02015fa4db8ba', 'anita.devi@gmail.com', 'Citizen'),
(6, 'gramsevak', 'scrypt:32768:16:1$P9L8k3n2v1x0Z7R5$5e40bb8e9b38ff4a3df4981ee28be52e67df1bb2098d62689ef2bcfa39bf2a9d2da1f76de6b9eb9ee0d1de6bbcd1968840e6c523414995ebcb9c02015fa4db8ba', 'gramsevak@dgpis.gov.in', 'Gramsevak');

-- 3. Insert Citizens
INSERT INTO citizens (id, user_id, first_name, last_name, gender, dob, phone, email, address, ward_id, family_head_id, income_level, education, occupation) VALUES
(1, 3, 'Ramesh', 'Kumar', 'Male', '1985-05-15', '9876543210', 'citizen@dgpis.gov.in', 'House No. 12, Ganesh Nagar', 1, NULL, 'BPL', '10th Pass', 'Agriculture'),
(2, 4, 'Suresh', 'Patil', 'Male', '1978-08-20', '9876543211', 'suresh@gmail.com', 'Plot No. 45, Shivaji Chowk', 2, NULL, 'APL', 'Graduate', 'Business'),
(3, 5, 'Anita', 'Devi', 'Female', '1990-11-12', '9876543212', 'anita.devi@gmail.com', 'Near Well, Ambedkar Nagar', 3, NULL, 'BPL', '8th Pass', 'Housewife'),
(4, NULL, 'Kavita', 'Patil', 'Female', '1995-02-14', '9876543213', 'kavita@gmail.com', 'Plot No. 45, Shivaji Chowk', 2, 2, 'APL', 'Post Graduate', 'Teacher'),
(5, NULL, 'Ganesh', 'Shinde', 'Male', '2000-04-05', '9876543214', 'ganesh@gmail.com', 'Hari Mandir Marg, Hanuman Wadi', 4, NULL, 'BPL', '12th Pass', 'Laborer');

-- Update self reference for family head linkages
UPDATE citizens SET family_head_id = 1 WHERE id = 1;
UPDATE citizens SET family_head_id = 2 WHERE id = 2;
UPDATE citizens SET family_head_id = 3 WHERE id = 3;
UPDATE citizens SET family_head_id = 5 WHERE id = 5;

-- 4. Insert Schemes
INSERT INTO schemes (id, scheme_name, description, category, eligibility_criteria_json, budget, launch_date) VALUES
(1, 'PM Kisan Samman Nidhi', 'Income support of Rs. 6000 per year in three equal installments to all landholding farmer families.', 'Agriculture', '{"min_age": 18, "income_level": "BPL", "occupation": "Agriculture"}', 50000.00, '2019-02-24'),
(2, 'Pradhan Mantri Awas Yojana', 'Provide affordable housing for all rural BPL families with financial assistance.', 'Housing', '{"min_age": 18, "income_level": "BPL", "occupation": "Any"}', 200000.00, '2015-06-25'),
(3, 'Savitribai Phule Education Scholarship', 'Special financial support for female students from weaker sections to pursue higher education.', 'Education', '{"min_age": 10, "gender": "Female", "income_level": "Any"}', 30000.00, '2020-01-03'),
(4, 'Sanjay Gandhi Niradhar Yojana', 'Financial help to destitute persons, blind, disabled, widows, and people suffering from major illnesses.', 'Welfare', '{"min_age": 60, "income_level": "BPL"}', 75000.00, '1980-10-02'),
(5, 'Ayushman Bharat Card', 'Free health coverage up to 5 Lakhs per family per year for secondary and tertiary care hospitalisation.', 'Healthcare', '{"income_level": "BPL"}', 100000.00, '2018-09-23');

-- 5. Insert Beneficiaries
INSERT INTO beneficiaries (id, citizen_id, scheme_id, application_status, disbursed_amount, applied_date, approval_date) VALUES
(1, 1, 1, 'Approved', 6000.00, '2026-01-10', '2026-01-25'),
(2, 3, 3, 'Applied', 0.00, '2026-05-18', NULL),
(3, 5, 2, 'Approved', 120000.00, '2026-02-12', '2026-03-01'),
(4, 3, 5, 'Approved', 0.00, '2026-04-05', '2026-04-10'),
(5, 2, 1, 'Rejected', 0.00, '2026-03-01', '2026-03-05');

-- 6. Insert Water Supply records
INSERT INTO water_supply (id, ward_id, tank_capacity_liters, current_water_level_liters, supply_date, supply_duration_hours, status, water_quality_index) VALUES
(1, 1, 50000, 32000, '2026-06-10', 2.0, 'Active', 92),
(2, 2, 80000, 75000, '2026-06-10', 3.0, 'Active', 95),
(3, 3, 40000, 12000, '2026-06-10', 1.5, 'Active', 88),
(4, 4, 60000, 48000, '2026-06-10', 2.5, 'Active', 91),
(5, 5, 30000, 8000, '2026-06-10', 1.0, 'Maintenance', 85);

-- 7. Insert Electricity (Street lights) records
INSERT INTO electricity (id, ward_id, street_light_id, status, latitude, longitude, fault_report_date, repair_status, power_consumption_kwh) VALUES
(1, 1, 'SL-101', 'Working', 18.96290000, 72.82850000, NULL, 'Good', 12.50),
(2, 1, 'SL-102', 'Faulty', 18.96350000, 72.82900000, '2026-06-09 20:30:00', 'Pending Repair', 0.00),
(3, 2, 'SL-201', 'Working', 18.96500000, 72.83100000, NULL, 'Good', 15.20),
(4, 3, 'SL-301', 'Working', 18.96100000, 72.82500000, NULL, 'Good', 10.10),
(5, 5, 'SL-501', 'Faulty', 18.95900000, 72.82200000, '2026-06-10 09:15:00', 'Under Repair', 0.00);

-- 8. Insert Roads records
INSERT INTO roads (id, ward_id, road_name, condition_score, damage_type, latitude, longitude, repair_status, cost_estimate) VALUES
(1, 1, 'Main Bazaar Road', 4, 'Potholes', 18.96200000, 72.82700000, 'Needs Repair', 50000.00),
(2, 2, 'Station Link Road', 8, 'None', 18.96600000, 72.83200000, 'Good', 0.00),
(3, 3, 'Ambedkar Marg Bypass', 3, 'Cracks', 18.96050000, 72.82450000, 'Needs Repair', 85000.00),
(4, 4, 'Hanuman Mandir Road', 9, 'None', 18.96850000, 72.83450000, 'Good', 0.00),
(5, 5, 'Shanti Nagar Alley', 6, 'Flooding', 18.95850000, 72.82150000, 'Under Repair', 20000.00);

-- 9. Insert Village Index records (Historical data for VDI Trend Analysis)
-- Ward 1
INSERT INTO village_index (ward_id, year, infrastructure_score, education_score, water_score, electricity_score, road_score, health_score, vdi_score) VALUES
(1, 2024, 60.00, 65.00, 70.00, 80.00, 50.00, 68.00, 65.50),
(1, 2025, 62.00, 68.00, 72.00, 82.00, 55.00, 70.00, 68.20),
(1, 2026, 65.00, 70.00, 75.00, 85.00, 60.00, 72.00, 71.20);
-- Ward 2
INSERT INTO village_index (ward_id, year, infrastructure_score, education_score, water_score, electricity_score, road_score, health_score, vdi_score) VALUES
(2, 2024, 72.00, 78.00, 80.00, 85.00, 70.00, 76.00, 76.80),
(2, 2025, 75.00, 80.00, 82.00, 88.00, 75.00, 78.00, 79.70),
(2, 2026, 78.00, 82.00, 85.00, 90.00, 80.00, 82.00, 82.80);
-- Ward 3
INSERT INTO village_index (ward_id, year, infrastructure_score, education_score, water_score, electricity_score, road_score, health_score, vdi_score) VALUES
(3, 2024, 50.00, 60.00, 55.00, 70.00, 45.00, 58.00, 56.30),
(3, 2025, 52.00, 62.00, 58.00, 72.00, 48.00, 60.00, 58.70),
(3, 2026, 56.00, 65.00, 62.00, 75.00, 52.00, 64.00, 62.30);
-- Ward 4
INSERT INTO village_index (ward_id, year, infrastructure_score, education_score, water_score, electricity_score, road_score, health_score, vdi_score) VALUES
(4, 2024, 65.00, 70.00, 75.00, 78.00, 65.00, 72.00, 70.80),
(4, 2025, 68.00, 72.00, 77.00, 80.00, 68.00, 74.00, 73.20),
(4, 2026, 70.00, 75.00, 80.00, 83.00, 72.00, 76.00, 76.00);
-- Ward 5
INSERT INTO village_index (ward_id, year, infrastructure_score, education_score, water_score, electricity_score, road_score, health_score, vdi_score) VALUES
(5, 2024, 55.00, 62.00, 60.00, 68.00, 58.00, 62.00, 60.80),
(5, 2025, 58.00, 65.00, 62.00, 70.00, 60.00, 65.00, 63.30),
(5, 2026, 60.00, 68.00, 65.00, 73.00, 62.00, 68.00, 66.00);

-- 10. Insert Complaints
INSERT INTO complaints (id, citizen_id, category, description, latitude, longitude, photo_path, status, priority, comments, assigned_to_user_id) VALUES
(1, 1, 'Water', 'Ganesh Nagar main water pipeline leak causing massive wastage and water accumulation in front of primary school.', 18.96150000, 72.82750000, NULL, 'Pending', 'High', NULL, NULL),
(2, 3, 'Electricity', 'Streetlight SL-301 has not been glowing for the past 4 nights. Deep dark alley poses safety concerns for children and elderly.', 18.96100000, 72.82500000, NULL, 'In Progress', 'Medium', 'Electricity department crew assigned.', 2),
(3, 5, 'Road', 'Huge potholes near Hanuman temple road making it extremely dangerous for two-wheelers. Multiple minor slips reported.', 18.96850000, 72.83450000, NULL, 'Resolved', 'High', 'Potholes filled with gravel. Fully repaired.', 2),
(4, 3, 'Sanitation', 'Garbage dumping on the street corner has not been cleared for over a week. Foul smell and street dog menace growing.', 18.96020000, 72.82400000, NULL, 'Pending', 'Low', NULL, NULL),
(5, 2, 'Water', 'Low pressure supply in Shivaji Chowk areas. Water is supplied for only 30 minutes in the morning instead of scheduled 2 hours.', 18.96550000, 72.83150000, NULL, 'In Progress', 'High', 'Checking booster pumps.', 2);

-- 11. Insert Notifications
INSERT INTO notifications (user_id, message, is_read, notification_type) VALUES
(2, 'New high-priority complaint registered for Water in Ganesh Nagar.', 0, 'Alert'),
(2, 'Electricity fault report SL-301 submitted by Anita Devi.', 0, 'Normal'),
(3, 'Your complaint regarding Hanuman temple road potholes has been marked as Resolved.', 0, 'Normal'),
(3, 'Eligible Scheme Alert: Savitribai Phule Education Scholarship scheme has been launched. Check eligibility!', 0, 'Email');
