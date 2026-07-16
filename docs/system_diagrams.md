# DGPIS System Diagrams and UML Modeling

This document contains B.Tech thesis standard UML and Data Flow Diagrams (DFD) for the **Digital Gram Panchayat Intelligence System (DGPIS)**. All diagrams are rendered using standard Mermaid syntax for easy reproduction.

---

## 1. Use Case Diagram

Visualizes user roles and their interactions with system modules.

```mermaid
graph TD
    subgraph Users
        Citizen[Citizen]
        Sarpanch[Sarpanch]
        Admin[System Admin]
    end

    subgraph DGPIS System
        UC_Auth(Secure Authentication)
        UC_Complaint(File & Geotag Complaint)
        UC_Track(Track Complaint Status)
        UC_SchemeChecker(Check Scheme Eligibility)
        UC_SchemeApply(Apply for Welfare Schemes)
        UC_Resolve(Resolve Complaints & Assign Crew)
        UC_WaterLog(Log Water & Supply Data)
        UC_Infra(Monitor Roads & Streetlights)
        UC_ML(Retrain XGBoost/RF Models)
        UC_UserMgmt(Manage User Accounts & Roles)
        UC_CitizenMgmt(Manage Citizen Demographics)
        UC_VDI(View VDI Forecasts)
    end

    Citizen --> UC_Auth
    Citizen --> UC_Complaint
    Citizen --> UC_Track
    Citizen --> UC_SchemeChecker
    Citizen --> UC_SchemeApply
    Citizen --> UC_VDI

    Sarpanch --> UC_Auth
    Sarpanch --> UC_Resolve
    Sarpanch --> UC_WaterLog
    Sarpanch --> UC_Infra
    Sarpanch --> UC_VDI

    Admin --> UC_Auth
    Admin --> UC_UserMgmt
    Admin --> UC_CitizenMgmt
    Admin --> UC_ML
    Admin --> UC_VDI
```

---

## 2. Data Flow Diagrams (DFD)

### 2.1 DFD Level 0 (Context Diagram)

Displays the boundary of the DGPIS system and its inputs/outputs from external entities.

```mermaid
graph LR
    Citizen[Citizen]
    Sarpanch[Sarpanch]
    Admin[Admin]
    System((DGPIS System))

    Citizen -- "Files complaints, enters demographics, applies for schemes" --> System
    System -- "Status updates, eligibility recommendations, notifications" --> Citizen

    Sarpanch -- "Logs utilities telemetry, reviews complaints/welfares" --> System
    System -- "VDI score analytics, complaint lists, shortage warnings" --> Sarpanch

    Admin -- "Manages user databases, launches schemes, retrains models" --> System
    System -- "Database status, telemetry diagnostics logs" --> Admin
```

### 2.2 DFD Level 1 (Subsystem Overview)

Details the data streams between subsystems and database storage blocks.

```mermaid
graph TD
    %% Entities
    C[Citizen]
    S[Sarpanch]
    A[Admin]

    %% Process blocks
    P1(1.0 Auth & RBAC)
    P2(2.0 Complaint Processing)
    P3(3.0 Utility Management)
    P4(4.0 Scheme recommendation)
    P5(5.0 AI & VDI Analytics Engine)

    %% Data Stores
    D1[(Users Table)]
    D2[(Citizens/Wards Table)]
    D3[(Complaints Table)]
    D4[(Utility Logs Table)]
    D5[(Schemes & Beneficiaries Table)]
    D6[(AI/VDI Tables)]

    %% Connections
    C & S & A --> P1
    P1 <--> D1
    
    C --> P2
    P2 --> D3
    P2 -. "triggers ML priority predict" .-> P5
    
    S --> P2
    P2 --> D3
    
    S --> P3
    P3 --> D4
    P3 -. "triggers ML shortage risk" .-> P5
    
    C --> P4
    P4 --> D5
    P4 <--> D2
    
    A --> P4
    A --> P1
    
    P5 <--> D6
    P5 <--> D2
    P5 <--> D3
    P5 <--> D4
```

### 2.3 DFD Level 2 (Detailed Complaint Processing Pipeline)

Drills down into the process of a citizen submitting a complaint, priority classification, and resolution logs.

```mermaid
graph TD
    C[Citizen] -->|Input text + coords| P1(2.1 Submit Complaint Form)
    P1 -->|Fetch draft text| P2(2.2 Run NLP TF-IDF vectorization)
    P2 -->|TF-IDF vector| P3(2.3 Evaluate XGBoost Classifier)
    P3 -->|Assigned Priority Low/Med/High| P4(2.4 Create DB Record)
    P4 -->|Insert complaint details| DB[(Complaints Table)]
    P4 -->|Fire Notification event| P5(2.5 Log Alerts and send Notifications)
    P5 -->|Alert message text| DB_Notif[(Notifications Table)]
    DB_Notif -->|Display message| S[Sarpanch]
```

---

## 3. Class Diagram

Defines the structure, classes, and relationships inside the backend codebase.

```mermaid
classDiagram
    class FlaskApp {
        +create_app() Flask
        +init_db() void
    }
    
    class Config {
        +SECRET_KEY string
        +MYSQL_HOST string
        +MYSQL_PORT int
        +MYSQL_DB string
        +SQLITE_DB_PATH string
    }
    
    class DBConnection {
        +get_db_connection() Connection
        +execute_query(query, params, fetchall, fetchone, commit) object
    }
    
    class MLService {
        +predict_complaint_priority(desc) string
        +predict_water_shortage(ward, cap, lvl, dur, pop, temp, qual) int
        +predict_vdi_forecast(years, scores) dict
    }
    
    class Blueprints {
        +auth_bp
        +admin_bp
        +sarpanch_bp
        +citizen_bp
        +api_bp
    }

    FlaskApp --> Config
    FlaskApp --> DBConnection
    Blueprints --> DBConnection
    Blueprints --> MLService
    MLService --> Config
```

---

## 4. Sequence Diagram: Geotagged Complaint Filing & AI Priority Allocation

Traces the execution sequence of a complaint submission.

```mermaid
sequenceLine
    actor Citizen
    participant Browser
    participant FlaskServer
    participant MLService
    participant MySQL_DB
    actor Sarpanch

    Citizen->>Browser: Enters complaint details & clicks map
    Browser->>FlaskServer: POST /citizen/complaint/new (Image + Coords)
    FlaskServer->>MLService: predict_complaint_priority(description)
    MLService-->>FlaskServer: Return priority string ("High")
    FlaskServer->>MySQL_DB: INSERT INTO complaints (citizen_id, category, description, priority, latitude, longitude, status='Pending')
    MySQL_DB-->>FlaskServer: Return Insert Success (complaint_id)
    FlaskServer->>MySQL_DB: INSERT INTO notifications (user_id=2, message="New high-priority...", type="Alert")
    MySQL_DB-->>FlaskServer: Log Success
    FlaskServer-->>Browser: Redirect back with flash alert
    Browser-->>Citizen: Renders dashboard: "Complaint registered with AI priority: High"
    MySQL_DB->>Sarpanch: Alerts load on dashboard
```
