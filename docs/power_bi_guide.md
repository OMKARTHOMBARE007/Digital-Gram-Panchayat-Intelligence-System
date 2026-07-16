# Power BI Analytics and Dashboard Guide

This document details the configuration, SQL query views, data relationships model, and DAX metric measures required to build the B.Tech project analytical dashboards for the **Digital Gram Panchayat Intelligence System (DGPIS)** in Power BI Desktop.

---

## 1. Database Connection and Import View Scripts

To avoid complex data transformations in Power BI, run the following SQL scripts in your MySQL database. These scripts create optimized views that can be directly imported into Power BI via **Get Data -> MySQL Database**.

### 1.1 View for Citizen Demographics Dashboard (`view_citizen_demographics`)
```sql
CREATE OR REPLACE VIEW view_citizen_demographics AS
SELECT 
    c.id AS citizen_id,
    CONCAT(c.first_name, ' ', c.last_name) AS full_name,
    c.gender,
    FLOOR(DATEDIFF(NOW(), c.dob) / 365) AS age,
    c.income_level,
    c.education,
    c.occupation,
    w.ward_number,
    w.ward_name,
    w.population AS ward_population
FROM citizens c
JOIN wards w ON c.ward_id = w.id;
```

### 1.2 View for Complaint Resolution Dashboard (`view_complaint_analytics`)
```sql
CREATE OR REPLACE VIEW view_complaint_analytics AS
SELECT 
    c.id AS complaint_id,
    c.category,
    c.description,
    c.status,
    c.priority,
    c.created_at,
    c.resolved_at,
    TIMESTAMPDIFF(HOUR, c.created_at, c.resolved_at) AS resolution_time_hours,
    w.ward_name,
    w.ward_number
FROM complaints c
JOIN citizens cit ON c.citizen_id = cit.id
JOIN wards w ON cit.ward_id = w.id;
```

### 1.3 View for Water Supply Analytics Dashboard (`view_water_analytics`)
```sql
CREATE OR REPLACE VIEW view_water_analytics AS
SELECT 
    ws.id AS water_record_id,
    w.ward_name,
    w.ward_number,
    ws.tank_capacity_liters,
    ws.current_water_level_liters,
    (ws.current_water_level_liters / ws.tank_capacity_liters) * 100 AS fill_percentage,
    ws.supply_date,
    ws.supply_duration_hours,
    ws.water_quality_index,
    ws.status
FROM water_supply ws
JOIN wards w ON ws.ward_id = w.id;
```

### 1.4 View for Government Welfare Schemes Dashboard (`view_scheme_analytics`)
```sql
CREATE OR REPLACE VIEW view_scheme_analytics AS
SELECT 
    b.id AS beneficiary_record_id,
    CONCAT(c.first_name, ' ', c.last_name) AS citizen_name,
    c.income_level,
    w.ward_name,
    s.scheme_name,
    s.category AS scheme_category,
    b.application_status,
    b.disbursed_amount,
    b.applied_date,
    b.approval_date
FROM beneficiaries b
JOIN citizens c ON b.citizen_id = c.id
JOIN wards w ON c.ward_id = w.id
JOIN schemes s ON b.scheme_id = s.id;
```

### 1.5 View for AI Development Index Dashboard (`view_vdi_analytics`)
```sql
CREATE OR REPLACE VIEW view_vdi_analytics AS
SELECT 
    vi.id AS vdi_record_id,
    w.ward_name,
    w.ward_number,
    vi.year,
    vi.infrastructure_score,
    vi.education_score,
    vi.water_score,
    vi.electricity_score,
    vi.road_score,
    vi.health_score,
    vi.vdi_score
FROM village_index vi
JOIN wards w ON vi.ward_id = w.id;
```

---

## 2. Power BI Data Model (Relationships)

Once the tables/views are imported, set up the relationship model in the Power BI Model tab:
* **One-to-Many** from `wards` to `view_citizen_demographics` on `ward_number`.
* **One-to-Many** from `view_citizen_demographics` to `view_complaint_analytics` on `citizen_id`.
* **One-to-Many** from `view_citizen_demographics` to `view_scheme_analytics` on `citizen_id`.
* **One-to-Many** from `wards` to `view_water_analytics` on `ward_number`.
* **One-to-Many** from `wards` to `view_vdi_analytics` on `ward_number`.

---

## 3. Key DAX (Data Analysis Expressions) Measures

Create these custom measures to compute KPIs inside the dashboards:

### 3.1 Complaint Resolution Rate (%)
Calculates the ratio of successfully solved complaints to the total filed.
```dax
ResolutionRate = 
DIVIDE(
    CALCULATE(COUNT(view_complaint_analytics[complaint_id]), view_complaint_analytics[status] = "Resolved"),
    COUNT(view_complaint_analytics[complaint_id]),
    0
) * 100
```

### 3.2 Average Resolution Time (Hours)
```dax
AvgResolutionTime = AVERAGE(view_complaint_analytics[resolution_time_hours])
```

### 3.3 Total Disbursed Welfare Funds (Rs.)
```dax
TotalDisbursedFunds = SUM(view_scheme_analytics[disbursed_amount])
```

### 3.4 Water Quality Index Baseline Alert
```dax
WaterPurityAlert = IF(AVERAGE(view_water_analytics[water_quality_index]) < 85, "Poor Quality Warning", "Safe Purity Levels")
```

---

## 4. Power BI Dashboard Layout Specifications

### 4.1 Citizen Demographics Dashboard
* **Visuals**:
  1. Card: Total Population (`SUM(wards[population])`).
  2. Pie Chart: Population by Income Tier (`APL` vs `BPL`).
  3. Bar Chart: Citizen count by Occupation.
  4. Donut Chart: Citizen count by Ward.

### 4.2 Complaint Management Dashboard
* **Visuals**:
  1. Card KPI: Resolution Rate (%).
  2. Donut Chart: Complaints count by category (Water, Roads, Electricity, etc.).
  3. Bar Chart: Complaint count by status (Pending, In Progress, Resolved).
  4. Stacked Column Chart: Complaint volume by Ward showing predicted Priorities.

### 4.3 AI Predictions & VDI Dashboard
* **Visuals**:
  1. Card: Average Village Development Index.
  2. Line Chart: Year-over-Year VDI progress per ward (2024 to 2028).
  3. Scatter Plot: Correlation between infrastructure score and composite VDI score.
  4. Radar Chart: Wards performance overlay comparison across the 6 sub-indices (Infra, Education, Water, Electricity, Road, Health).
