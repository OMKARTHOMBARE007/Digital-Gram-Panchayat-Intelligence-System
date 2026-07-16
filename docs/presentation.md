# B.Tech Presentation: Digital Gram Panchayat Intelligence System (DGPIS)

---

## Slide 1: Title & Project Scope
### Digital Gram Panchayat Intelligence System (DGPIS)
*Smart e-Governance, municipal tracking, and resource management platform for rural transformation.*

**B.Tech Final Year Exhibition Standard (DIPEX)**

* **User Roles**: Admin, Sarpanch, Gramsevak, Citizen.
* **Core Stack**: Flask, Python, MySQL, OpenStreetMap (Leaflet).
* **AI Layer**: XGBoost NLP Priority Classifier, YOLOv8 CCTV Analyzer, RandomForest Water Shortage Predictor, Linear Regression VDI Trend Forecaster, Marathi AI SQL Chatbot.

---

## Slide 2: Motivation & Problem Statement
* **Manual Record-keeping**: Slow response times, lost files, and non-traceable complaints.
* **Reactive Maintenance**: Infrastructure breakdowns (pipelines, lighting grids) remain unrepaired due to lack of real-time tracking.
* **Uninformed Planning**: Village development index calculation lacks objective data-driven projections.
* **Scheme Access & Fraud**: Lack of verification mechanisms for citizen welfare claims.

---

## Slide 3: Unified MVC Architecture
```text
  [Citizen / Staff Browser UI] 
               │
        JSON / HTTP
               ▼
   [Flask Backend blueprints Controller]
         /            \
        /              \
       ▼ Queries        ▼ Inferences
  [PyMySQL Adapter]   [ML Service Core Wrapper] ◄── [Serialized Models]
       │                        │
       ▼                        ▼
  [MySQL Database]     [Priority & Shortage Predictions]
```
* Custom decorators enforce Role-Based Access Control (RBAC).

---

## Slide 4: Database Design (1000-Citizen Seeding)
* **Tables**: `users`, `citizens`, `wards`, `complaints`, `water_supply`, `electricity`, `roads`, `schemes`, `beneficiaries`, `village_index`, `notifications`, `assets`, `cctv_cameras`, `whatsapp_logs`, `weather_alerts`, `citizen_qr_tokens`.
* **Programmatic Generator**: `generate_large_dataset.py` seeds 1,000 realistic Indian citizens, family structures, income tiers, and ward allocations dynamically.

---

## Slide 5: Machine Learning Models
1. **XGBoost Priority Classifier**: TF-IDF text features $\rightarrow$ XGBoost Class model. Auto-assigns severity (`Low`, `Medium`, `High`), reducing manual routing delay.
2. **YOLOv8 CCTV Monitor**: Custom object mapping (Garbage, Potholes, Pipeline Leakage). Automatically logs complaints when issues are detected with high confidence ($\ge 0.60$).
3. **Random Forest Water shortfalls**: Predicts shortage risk based on tank capacity, level, population, and temperature metrics.

---

## Slide 6: Citizen Portal & QR Verification ID
* **QR-Based Citizen Access**: Integrates base64-encoded QR codes linking to `/api/citizen/verify/<token>` for validation cards.
* **Dynamic Complaint Filing**: Map coordinates selection via Leaflet OSM. Keyup AJAX checks run the NLP classifier, displaying the predicted priority level.
* **Scheme Recommendation**: Checks citizen eligibility against JSON rules engines.

---

## Slide 7: Gramsevak operations Console
* **Emergency Operations Center**: Broadcasters emergency weather alerts (Heavy Rain, Cyclones, Heatwaves) across the village network.
* **Asset Register**: Tracks municipal assets (reservoirs, clinics, community halls) and schedules maintenance based on condition scores and installation age.
* **Citizen Directory**: Audits BPL/APL rosters and prints QR ID cards.

---

## Slide 8: Sarpanch Management Cockpit
* **Operations Dashboard**: Displays active warnings, pending complaints, and streetlight faults.
* **Welfare Vetting**: Approves scheme applications and specifies funding disbursement.
* **Marathi AI Assistant**: Sarpanch can ask questions like *"Which schemes have low coverage?"* or *"What infrastructure needs urgent attention?"* in Marathi, which the chatbot compiles into SQL queries.

---

## Slide 9: OpenStreetMap GIS Mapping
* Leaflet layer controller plots village assets dynamically:
  * **Red/Yellow/Green Circles**: Geotagged complaints by priority.
  * **Blue Circles**: Water reservoirs.
  * **Bulb Icons**: Active/faulty streetlights.
  * **Camera Pins**: YOLOv8 CCTV feeds.
* Clicking markers displays real-time telemetry logs.

---

## Slide 10: WhatsApp Governance Bot
* **Simulated Webhook Web Service**: Endpoints at `/whatsapp/webhook` process text messages.
* **Commands**:
  * `COMPLAINT: [Cat]: [Desc]` registers a complaint.
  * `TRACK [ID]` returns ticket details.
  * `SCHEMES` lists welfare programs.
* Integrates a simulator page to test webhook responses.

---

## Slide 11: Power BI Integrations
* Connects directly to MySQL views: `view_citizen_demographics`, `view_complaint_analytics`, `view_water_analytics`, `view_scheme_analytics`, `view_vdi_analytics`.
* **DAX Metrics**:
  * *Resolution Rate* = $\frac{\text{Resolved Complaints}}{\text{Total Filed}} \times 100$
  * *Average Resolution Time (Hours)*
  * *Total Welfare Funds Disbursed (Rs.)*

---

## Slide 12: Summary & Project Impact
* **Exhibition Readiness**: Programmatically seeded with 1,000 citizens, family networks, and active municipal telemetry records.
* **Future Scope**:
  * Integration with IoT sensors for water tank levels and streetlight power metrics.
  * SMS gateway integration for offline users.
  * Automated budget recommendation engines.
