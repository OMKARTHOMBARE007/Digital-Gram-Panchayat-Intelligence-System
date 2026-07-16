# DGPIS REST API Specifications Design

This document details the REST API specifications for the **Digital Gram Panchayat Intelligence System (DGPIS)**. These APIs facilitate communication between the browser interface, GIS Leaflet map layer controllers, AI services, and external integrations (such as the WhatsApp webhook simulator).

---

## 1. Authentication Endpoint API

### 1.1 User Login Check
* **Endpoint**: `/auth/login`
* **Method**: `POST`
* **Content-Type**: `application/x-www-form-urlencoded`
* **Request Parameters**:
  * `username` (string, required): Profile login name.
  * `password` (string, required): Raw text credentials.
* **Response**:
  * Redirects to the respective dashboard based on the RBAC role (`Admin`, `Sarpanch`, `Gramsevak`, `Citizen`).

---

## 2. GIS & Mapping Data API

### 2.1 Get GIS Layers
* **Endpoint**: `/api/gis_infrastructure`
* **Method**: `GET`
* **Response Format**: `application/json`
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "complaints": [
      {
        "id": 1,
        "category": "Water",
        "description": "Main water pipeline leak causing flooding...",
        "latitude": 18.9615,
        "longitude": 72.8275,
        "status": "Pending",
        "priority": "High",
        "citizen": "Ramesh Kumar"
      }
    ],
    "lights": [
      {
        "id": 1,
        "street_light_id": "SL-101",
        "status": "Working",
        "repair_status": "Good",
        "latitude": 18.9629,
        "longitude": 72.8285
      }
    ],
    "roads": [
      {
        "id": 1,
        "road_name": "Main Bazaar Road",
        "condition_score": 4,
        "damage_type": "Potholes",
        "latitude": 18.962,
        "longitude": 72.827,
        "repair_status": "Needs Repair"
      }
    ],
    "cameras": [
      {
        "id": 1,
        "camera_name": "CCTV Cam #1",
        "latitude": 18.9631,
        "longitude": 72.8289,
        "status": "Active",
        "latest_alert_type": "Garbage",
        "ip_address": "192.168.1.101"
      }
    ],
    "assets": [
      {
        "id": 1,
        "asset_name": "Village School A",
        "category": "School",
        "latitude": 18.961,
        "longitude": 72.826,
        "condition_score": 9,
        "installation_date": "2022-03-01",
        "next_maintenance_date": "2026-09-01"
      }
    ]
  }
  ```

---

## 3. Artificial Intelligence API

### 3.1 Live Complaint Priority Classifier
* **Endpoint**: `/api/predict_priority`
* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
  ```json
  {
    "description": "Main pipeline burst and water is flooding primary school road."
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "priority": "High",
    "badge_class": "bg-danger"
  }
  ```

### 3.2 Live Water Shortage Risk Predictor
* **Endpoint**: `/api/water_shortage_risk`
* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
  ```json
  {
    "ward_id": 1,
    "tank_capacity": 50000,
    "current_level": 12000,
    "supply_duration": 1.5,
    "population": 1200,
    "temperature": 38.0,
    "water_quality": 90
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "risk_code": 1,
    "risk_label": "High Shortage Risk",
    "alert_class": "alert-danger"
  }
  ```

### 3.3 Citizen QR Code Verification Check
* **Endpoint**: `/api/citizen/verify/<token>`
* **Method**: `GET`
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "citizen_name": "Suresh Patil",
    "gender": "Male",
    "age": 48,
    "income_level": "APL",
    "occupation": "Business",
    "ward": "Ward 2: Shivaji Chowk",
    "status": "VERIFIED CITIZEN PROFILE"
  }
  ```

---

## 4. Chatbot & Webhook API

### 4.1 Marathi AI Chat Assistant
* **Endpoint**: `/chat/ask`
* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
  ```json
  {
    "query": "कोणत्या वॉर्डमध्ये सर्वात जास्त तक्रारी आहेत?"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "response": "सर्वाधिक तक्रारी वॉर्ड क्रमांक २ (Shivaji Chowk) मध्ये आहेत. तेथे एकूण ५ तक्रारी दाखल झाल्या आहेत."
  }
  ```

### 4.2 WhatsApp Bot Webhook
* **Endpoint**: `/whatsapp/webhook`
* **Method**: `POST`
* **Content-Type**: `application/json`
* **Request Payload**:
  ```json
  {
    "From": "+919876543210",
    "Body": "SCHEMES"
  }
  ```
* **Success Response (200 OK)**:
  ```json
  {
    "success": true,
    "reply": "🎁 Active Welfare Schemes:\n- PM Kisan Samman Nidhi (Agriculture)\n- Pradhan Mantri Awas Yojana (Housing)\n- Savitribai Phule Education Scholarship (Education)\n\nApply via Gram Panchayat portal."
  }
  ```
