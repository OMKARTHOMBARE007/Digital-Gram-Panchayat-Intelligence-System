# DGPIS Database Design and ER Diagram

This document details the relational database schema design, keys, indexes, table structures, and entity relationships for the **Digital Gram Panchayat Intelligence System (DGPIS)**.

---

## 1. Entity-Relationship (ER) Diagram

Below is the conceptual and logical ER diagram represented using Mermaid notation. It represents all system entities, primary keys, foreign keys, and cardinalities.

```mermaid
erDiagram
    USERS ||--o| CITIZENS : "links login"
    WARDS ||--o{ CITIZENS : "belongs to"
    CITIZENS ||--o{ COMPLAINTS : "files"
    USERS ||--o{ COMPLAINTS : "assigned to"
    WARDS ||--o{ WATER_SUPPLY : "monitors"
    WARDS ||--o{ ELECTRICITY : "monitors"
    WARDS ||--o{ ROADS : "monitors"
    CITIZENS ||--o{ BENEFICIARIES : "applies"
    SCHEMES ||--o{ BENEFICIARIES : "enrolled in"
    WARDS ||--o{ VILLAGE_INDEX : "scores"
    USERS ||--o{ NOTIFICATIONS : "receives"

    USERS {
        int id PK
        string username UNIQUE
        string password_hash
        string email UNIQUE
        string role
        timestamp created_at
    }

    WARDS {
        int id PK
        int ward_number UNIQUE
        string ward_name
        int population
        decimal area_sq_km
        text boundary_geojson
        timestamp created_at
    }

    CITIZENS {
        int id PK
        int user_id FK
        string first_name
        string last_name
        string gender
        date dob
        string phone UNIQUE
        string email UNIQUE
        text address
        int ward_id FK
        int family_head_id FK
        string income_level
        string education
        string occupation
        timestamp created_at
    }

    COMPLAINTS {
        int id PK
        int citizen_id FK
        string category
        text description
        decimal latitude
        decimal longitude
        string photo_path
        string status
        string priority
        text comments
        int assigned_to_user_id FK
        timestamp created_at
        datetime resolved_at
    }

    WATER_SUPPLY {
        int id PK
        int ward_id FK
        int tank_capacity_liters
        int current_water_level_liters
        date supply_date
        decimal supply_duration_hours
        string status
        int water_quality_index
        timestamp created_at
    }

    ELECTRICITY {
        int id PK
        int ward_id FK
        string street_light_id UNIQUE
        string status
        decimal latitude
        decimal longitude
        datetime fault_report_date
        string repair_status
        datetime resolved_at
        decimal power_consumption_kwh
        timestamp created_at
    }

    ROADS {
        int id PK
        int ward_id FK
        string road_name
        int condition_score
        string damage_type
        decimal latitude
        decimal longitude
        string repair_status
        decimal cost_estimate
        timestamp created_at
    }

    SCHEMES {
        int id PK
        string scheme_name UNIQUE
        text description
        string category
        text eligibility_criteria_json
        decimal budget
        date launch_date
        timestamp created_at
    }

    BENEFICIARIES {
        int id PK
        int citizen_id FK
        int scheme_id FK
        string application_status
        decimal disbursed_amount
        date applied_date
        date approval_date
    }

    VILLAGE_INDEX {
        int id PK
        int ward_id FK
        int year
        decimal infrastructure_score
        decimal education_score
        decimal water_score
        decimal electricity_score
        decimal road_score
        decimal health_score
        decimal vdi_score
        timestamp created_at
    }

    NOTIFICATIONS {
        int id PK
        int user_id FK
        text message
        int is_read
        string notification_type
        timestamp created_at
    }
```

---

## 2. Table Data Dictionary

### 2.1 Users Table
Stores credentials and system authentication roles.
* **id** (INT, PK, AUTO_INCREMENT): Unique identifier.
* **username** (VARCHAR(100), UNIQUE): Profile log name.
* **password_hash** (VARCHAR(255)): Securely encoded credentials.
* **email** (VARCHAR(150), UNIQUE): Notification mailing address.
* **role** (VARCHAR(20)): RBAC profiles (`Admin`, `Sarpanch`, `Citizen`).
* **created_at** (TIMESTAMP): Timestamp of account creation.

### 2.2 Wards Table
Stores geographic boundaries and demographic profiles for different wards.
* **id** (INT, PK, AUTO_INCREMENT): Unique ward identifier.
* **ward_number** (INT, UNIQUE): Administrative number.
* **ward_name** (VARCHAR(100)): Local name.
* **population** (INT): Residents count.
* **area_sq_km** (DECIMAL(5,2)): Geographic size coverage.
* **boundary_geojson** (TEXT): Geographic polygon boundaries for GIS map layers.

### 2.3 Citizens Table
Demographics linked to security logins and family relations.
* **id** (INT, PK, AUTO_INCREMENT): Unique profile identifier.
* **user_id** (INT, FK -> users.id, NULL): Associated login account.
* **first_name**, **last_name** (VARCHAR(100)): Legal names.
* **gender** (VARCHAR(10)): `Male` / `Female` / `Other`.
* **dob** (DATE): Birth date for age eligibility calculation.
* **phone**, **email** (VARCHAR): Contact details.
* **address** (TEXT): Address details.
* **ward_id** (INT, FK -> wards.id): Residence ward.
* **family_head_id** (INT, FK -> citizens.id): Self-referencing link indicating family grouping.
* **income_level** (VARCHAR(10)): welfare classification (`APL` or `BPL`).
* **education**, **occupation** (VARCHAR): Demographics parameters.

### 2.4 Complaints Table
Tracks citizen complaints with geolocation and priority.
* **id** (INT, PK, AUTO_INCREMENT): Reference tracking code.
* **citizen_id** (INT, FK -> citizens.id): Filer.
* **category** (VARCHAR(50)): `Water`, `Electricity`, `Road`, `Sanitation`, etc.
* **description** (TEXT): Issue description.
* **latitude**, **longitude** (DECIMAL): Geolocation coordinates for Leaflet pins.
* **photo_path** (VARCHAR): Uploaded image path.
* **status** (VARCHAR(20)): `Pending`, `In Progress`, `Resolved`, `Rejected`.
* **priority** (VARCHAR(10)): AI-assigned priority (`Low`, `Medium`, `High`).
* **comments** (TEXT): Resolution logs.
* **assigned_to_user_id** (INT, FK -> users.id): Action officer.
* **created_at** (TIMESTAMP), **resolved_at** (DATETIME).

### 2.5 Infrastructure and Grid Tables
* **water_supply**: Tracks tank capacity, current level, daily logs, and water quality index.
* **electricity**: Geotagged streetlights list, working status, and power consumption telemetry.
* **roads**: Road name, condition index score (1-10), damage type, coordinates, and maintenance cost estimates.

### 2.6 Schemes & Beneficiaries Tables
* **schemes**: Contains name, category, eligibility parameters stored in a JSON schema (e.g. `{"min_age": 18, "income_level": "BPL"}`), and launch date.
* **beneficiaries**: Maps citizens enrolled in schemes, showing approval state (`Applied`, `Approved`, `Rejected`), application/approval dates, and disbursed amounts.

### 2.7 Village Index (VDI) Table
Stores year-by-year infrastructure, sanitation, road, and water scores used to compute composite Village Development Index (VDI) trends.

---

## 3. Database Indexes and Optimization

To support quick lookups and fast dashboard load speeds, the following indexes are applied:
1. **Index on User Role**: `CREATE INDEX idx_user_role ON users(role);`
2. **Index on Citizen Ward**: `CREATE INDEX idx_citizen_ward ON citizens(ward_id);`
3. **Index on Complaint Coordinates**: `CREATE INDEX idx_complaint_coords ON complaints(latitude, longitude);`
4. **Index on Beneficiary Status**: `CREATE INDEX idx_beneficiary_status ON beneficiaries(application_status);`
