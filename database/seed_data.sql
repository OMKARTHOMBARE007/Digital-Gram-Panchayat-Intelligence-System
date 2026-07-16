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
-- admin -> Admin@123
-- sarpanch -> Sarpanch@123
-- citizen -> Citizen@123
-- gramsevak -> Gramsevak@123
INSERT INTO users (id, username, password_hash, email, role, email_verified) VALUES
(1, 'admin', 'scrypt:32768:8:1$ofr1K4xVmPykrntc$b26e9b2da2d53e8d0efcab0378954515eb0599de185bda7c0ad219c6ffc0a34ea4d5f5b15a7ec65c9b20fea5ddbe47fbb8f432e26c9d9bad773e5a5219cd859c', 'admin@dgpis.com', 'Admin', 1),
(2, 'sarpanch', 'scrypt:32768:8:1$ppFDGnLUeLdAuqhS$1c7151265051ca61d0ddb9be1fea81241cafd2f34b4545a17d0fb4b6fd3b2a6c5c2eabdbfe756143707df17defbff2642b8dc999e419fa655f7caf17af3c5b51', 'sarpanch@dgpis.com', 'Sarpanch', 1),
(3, 'citizen', 'scrypt:32768:8:1$EmFZj2UHg8zZuYis$5f952d315907723bdf11dffa228c269f2bb49c89b4a9f5d516ddfb1ac35fd529e17747341d8bf89bb5779826f18d3885bf5e4cee571aa23fa0a292d2d0ee2d8f', 'citizen@dgpis.com', 'Citizen', 1),
(4, 'citizen_suresh', 'scrypt:32768:8:1$EmFZj2UHg8zZuYis$5f952d315907723bdf11dffa228c269f2bb49c89b4a9f5d516ddfb1ac35fd529e17747341d8bf89bb5779826f18d3885bf5e4cee571aa23fa0a292d2d0ee2d8f', 'suresh@gmail.com', 'Citizen', 1),
(5, 'citizen_anita', 'scrypt:32768:8:1$EmFZj2UHg8zZuYis$5f952d315907723bdf11dffa228c269f2bb49c89b4a9f5d516ddfb1ac35fd529e17747341d8bf89bb5779826f18d3885bf5e4cee571aa23fa0a292d2d0ee2d8f', 'anita.devi@gmail.com', 'Citizen', 1),
(6, 'gramsevak', 'scrypt:32768:8:1$sq0zy3hBlcWY4Dwv$f46b212312825906d8a880f93e60290123e64e8381ef62ea7b76790f6ae4ff22a3738f1bf3be82066e31379675767bbd5e231f51d970c081479f27b9ee2127a0', 'gramsevak@dgpis.com', 'Gramsevak', 1);

-- 3. Insert Citizens
INSERT INTO citizens (id, user_id, first_name, last_name, gender, dob, phone, email, address, ward_id, family_head_id, income_level, education, occupation, latitude, longitude) VALUES
(1, 3, 'Ramesh', 'Kumar', 'Male', '1985-05-15', '9876543210', 'citizen@dgpis.gov.in', 'House No. 12, Ganesh Nagar', 1, NULL, 'BPL', '10th Pass', 'Agriculture', 18.96250000, 72.82780000),
(2, 4, 'Suresh', 'Patil', 'Male', '1978-08-20', '9876543211', 'suresh@gmail.com', 'Plot No. 45, Shivaji Chowk', 2, NULL, 'APL', 'Graduate', 'Business', 18.96480000, 72.83050000),
(3, 5, 'Anita', 'Devi', 'Female', '1990-11-12', '9876543212', 'anita.devi@gmail.com', 'Near Well, Ambedkar Nagar', 3, NULL, 'BPL', '8th Pass', 'Housewife', 18.96080000, 72.82480000),
(4, NULL, 'Kavita', 'Patil', 'Female', '1995-02-14', '9876543213', 'kavita@gmail.com', 'Plot No. 45, Shivaji Chowk', 2, 2, 'APL', 'Post Graduate', 'Teacher', 18.96520000, 72.83120000),
(5, NULL, 'Ganesh', 'Shinde', 'Male', '2000-04-05', '9876543214', 'ganesh@gmail.com', 'Hari Mandir Marg, Hanuman Wadi', 4, NULL, 'BPL', '12th Pass', 'Laborer', 18.96800000, 72.83400000);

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

-- 12. Insert Houses
INSERT INTO houses (id, house_number, ward_id, latitude, longitude, owner_name, status, condition_score) VALUES
(1, 'HN-12', 1, 18.96250000, 72.82780000, 'Ramesh Kumar', 'Active', 9),
(2, 'HN-45', 2, 18.96480000, 72.83050000, 'Suresh Patil', 'Active', 10),
(3, 'HN-8', 3, 18.96080000, 72.82480000, 'Anita Devi', 'Maintenance Required', 6),
(4, 'HN-15', 4, 18.96800000, 72.83400000, 'Ganesh Shinde', 'Active', 8),
(5, 'HN-22', 5, 18.95820000, 72.82120000, 'Suhas Mane', 'Fault', 3);

-- 13. Insert Municipal Assets
INSERT INTO assets (id, asset_name, category, ward_id, latitude, longitude, condition_score, installation_date) VALUES
(1, 'Ganesh Nagar Primary School', 'School', 1, 18.96280000, 72.82700000, 10, '2021-02-15'),
(2, 'Ambedkar Nagar School', 'School', 3, 18.96020000, 72.82420000, 4, '2019-06-10'),
(3, 'Hanuman Wadi High School', 'School', 4, 18.96820000, 72.83380000, 9, '2022-08-20'),
(4, 'Ward 2 Health Clinic', 'Hospital', 2, 18.96620000, 72.83220000, 7, '2020-11-05'),
(5, 'Gram Panchayat Headquarters', 'Gram Panchayat', 1, 18.96350000, 72.82820000, 9, '2015-01-01'),
(6, 'Shivaji Chowk Community Hall', 'Community Hall', 2, 18.96580000, 72.83180000, 5, '2018-05-12'),
(7, 'Ward 1 Main Water Reservoir', 'Water Tank', 1, 18.96220000, 72.82890000, 9, '2020-04-10'),
(8, 'Ward 3 Overhead Water Tank', 'Water Tank', 3, 18.96040000, 72.82560000, 3, '2017-03-15'),
(9, 'Ward 5 Storage Water Tank', 'Water Tank', 5, 18.95800000, 72.82220000, 6, '2019-09-01');
