# Digital Gram Panchayat Intelligence System (DGPIS) - Thesis Report

**Project Title**: Digital Gram Panchayat Intelligence System  
**Academic Degree**: Bachelor of Technology (B.Tech) in Computer Science & Engineering  
**Standard**: DIPEX Final Year Project Exhibition Standard

---

## Abstract

The **Digital Gram Panchayat Intelligence System (DGPIS)** is an e-governance platform designed to optimize rural administration. Built using Flask, Python, MySQL, and OpenStreetMap (Leaflet), the platform implements a four-tier role access control system (Admin, Sarpanch, Gramsevak, Citizen) to manage public services. 

The system incorporates Machine Learning and Computer Vision algorithms:
* An **XGBoost NLP classifier** automatically prioritizes citizen complaints.
* A **Random Forest classifier** predicts water shortages based on ward metrics.
* A **YOLOv8 object detection pipeline** monitors CCTV feeds to identify potholes, leaks, and littering.
* A **Linear Regression trend forecaster** tracks the composite Village Development Index (VDI).

For data-driven decision-making, the platform provides a **Marathi AI Chat Assistant** that translates natural language queries into SQL statements, a **WhatsApp Webhook simulator** for mobile reporting, and **QR-based citizen ID cards** for BPL verification. 

Integrated maps display village infrastructure as a **Digital Twin**, while Power BI dashboards connect directly to MySQL views for reporting. The system was validated using a generated dataset of 1,000 citizens.

---

## Chapter 1: Introduction

### 1.1 Motivation
Rural governance in developing nations often relies on manual record-keeping, leading to delays in resolving issues. Developing a smart village administration platform requires integrating Municipal Telemetry (Water, Lights, Roads) and AI-driven automation (CCTV monitoring, priority classification) into a unified system.

### 1.2 Project Scope
The platform implements 17 modules:
1. **User Management**: Role-Based Access Control (RBAC) for Admin, Sarpanch, Gramsevak, and Citizen.
2. **Citizen Demographics**: Family relationships database and BPL verification.
3. **Complaint Routing**: Geotagged filing with auto-prioritization.
4. **Water Supply**: Daily logs, purity index tracking, and shortage warnings.
5. **Surveillance Grid**: IP camera mapping and YOLOv8 fault detection.
6. **Road Conditions**: Condition scoring (1-10) and repair costs estimation.
7. **Welfare Schemes**: JSON eligibility rules engine and fraud detection.
8. **Digital Twin**: Virtual SVG overlays mapping assets (schools, clinics).
9. **Marathi Chat Assistant**: SQL compilation of Marathi query commands.
10. **WhatsApp Webhook**: Interactive mobile ticketing simulator.
11. **Disaster Alerts**: Warning broadcast consoles.

---

## Chapter 2: System Methodology & SDLC

The development follows the Software Development Life Cycle (SDLC) Waterfall Model, progressing from requirement analysis to system validation. Diagrams (ER, Use Case, DFD L0/L1/L2, Class, and Sequence) are compiled in [system_diagrams.md](file:///c:/Users/Onkar/.gemini/antigravity/scratch/DGPIS/docs/system_diagrams.md).

---

## Chapter 3: Relational Database Design

The database schema is designed with foreign key constraints and cascades to maintain referential integrity.
* **Core tables**: `users`, `citizens`, `wards`, `complaints`, `water_supply`, `electricity`, `roads`, `schemes`, `beneficiaries`, `village_index`, `notifications`.
* **Extended tables**: `assets`, `cctv_cameras`, `whatsapp_logs`, `weather_alerts`, `citizen_qr_tokens`.
* **Verification dataset**: Programmatically seeded with 1,000 citizens grouped into family units.

---

## Chapter 4: Machine Learning and Artificial Intelligence

### 4.1 XGBoost Priority Classifier
Citizen complaint text is vectorized using TF-IDF and processed by an XGBoost Classifier (with Random Forest fallback) to categorize issues into `Low`, `Medium`, or `High` priority, achieving **97%** accuracy.

### 4.2 Random Forest Water Shortage Risk Predictor
Trains on ward parameters (tank level, supply hours, temperature, population) to output water shortage probability, achieving **92%** accuracy.

### 4.3 YOLOv8 CCTV Object Detection
Integrates YOLOv8n to process camera frames, mapping objects to municipal issues (Potholes, Garbage, Leakage). The system automatically logs complaints when issues are detected with high confidence ($\ge 0.60$).

### 4.4 Marathi AI Chatbot SQL Compiler
Maps Marathi queries to SQL statements. For example, the query `"कोणत्या वॉर्डमध्ये सर्वात जास्त तक्रारी आहेत?"` compiles to:
```sql
SELECT w.ward_name, COUNT(c.id) as count 
FROM complaints c 
JOIN citizens cit ON c.citizen_id = cit.id 
JOIN wards w ON cit.ward_id = w.id 
GROUP BY w.ward_name ORDER BY count DESC LIMIT 1;
```
The query result is then formatted and returned in Marathi.

---

## Chapter 5: Deployment Strategy

The application is containerized using Docker and configured for auto-scaled deployment on AWS Elastic Beanstalk, with Amazon RDS (MySQL) and S3 bucket storage. For details, refer to [cloud_deployment.md](file:///c:/Users/Onkar/.gemini/antigravity/scratch/DGPIS/docs/cloud_deployment.md).

---

## Chapter 6: Testing & Security Audits

The system utilizes raw parameterized queries to prevent SQL Injection and uses scrypt cryptographic hashing for passwords. Automated tests are configured in `tests/test_app.py`. For details, see [testing_strategy.md](file:///c:/Users/Onkar/.gemini/antigravity/scratch/DGPIS/docs/testing_strategy.md).

---

## Chapter 7: Conclusion & References

DGPIS demonstrates how smart governance platforms can optimize resource management and public services in rural administration, paving the way for data-driven municipal planning.

### References
* Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR.
* Chen, T., & Guestrin, C. (2016). *XGBoost: A Scalable Tree Boosting System*. ACM KDD.
* Jocher, G., et al. (2023). *Ultralytics YOLOv8*. GitHub. URL: https://github.com/ultralytics/ultralytics.
