# DGPIS Final Year B.Tech Viva Questions & Answers

This manual compiles 30 standard and project-specific Viva defense questions with answers, designed to help you prepare for your B.Tech B.Tech Project Viva and DIPEX Project Exhibition examinations.

---

## 1. Core Web Backend & Flask Architecture

### Q1: Why did you choose Flask over Django for the DGPIS backend?
* **Answer**: Flask is a lightweight micro-framework that provides structural flexibility. It allows us to integrate raw SQL queries (for clear database diagnostics required in B.Tech audits) and custom machine learning pipelines (`joblib` model weights) without the overhead of Django's default ORM and monolithic settings. Django enforces rigid structures, whereas Flask allows a modular design using Blueprints.

### Q2: What is a Flask Blueprint, and why did you use it?
* **Answer**: Blueprints are logical components used to organize related views and routes. Instead of writing all endpoints in a single file, we grouped them into distinct files under `app/routes/` (`auth.py`, `admin.py`, `sarpanch.py`, `gramsevak.py`, `citizen.py`, `api.py`). This makes the codebase maintainable, scalable, and easy to debug.

### Q3: How did you implement Role-Based Access Control (RBAC) in Flask?
* **Answer**: We created a custom decorator function named `@role_required(['RoleName'])` using Python's `functools.wraps`. This decorator checks the session parameters (`session.get('role')`) of the logged-in user. If the user's role is not in the authorized list, it intercepts the request, generates a flash alert, and redirects them to their respective dashboard, preventing unauthorized access.

### Q4: How does your database layer handle fallback operations?
* **Answer**: Our database manager (`app/models.py`) checks the configuration settings. If configured for MySQL, it attempts to connect. If it fails (e.g., if MySQL server is offline during local evaluation), it intercepts the error, dynamically switches the configuration database type to SQLite, generates a local SQLite file (`database/dgpis.db`), parses the SQL syntax constraints dynamically to match SQLite formats, and seeds mock records to keep the application running.

---

## 2. Machine Learning & Computer Vision (AI Layer)

### Q5: Explain the pipeline for Complaint Priority Auto-Prioritization.
* **Answer**: The pipeline converts text descriptions into numerical features using a `TfidfVectorizer` (Term Frequency-Inverse Document Frequency) config. The feature matrix is then passed to an **XGBoost Classifier** (with a Random Forest fallback). The classifier predicts the priority level (`Low`, `Medium`, or `High`) and saves the prediction, reducing manual routing delays.

### Q6: Why did you choose XGBoost for text classification?
* **Answer**: XGBoost (Extreme Gradient Boosting) is an optimized, scalable decision tree gradient boosting library. It achieves high classification performance on structured data and tabular features, training faster and outperforming standard classifiers (like Naive Bayes or SVM) when feature weights are highly non-linear.

### Q7: How does the Water Shortage Prediction module function?
* **Answer**: It runs a **Random Forest Classifier** trained on daily telemetry features: Ward ID, Tank Capacity, Current Water Level, Supply Hours, Ward Population, Water Quality, and Temperature. If a ward's water levels fall below 25% of capacity, or if high summer temperatures (>35°C) coincide with low supply hours, the model flags a High Shortage Risk, triggering a dashboard alert.

### Q8: How is the Village Development Index (VDI) computed and forecasted?
* **Answer**: VDI is calculated using a weighted composite formula:
  $$VDI = 0.20 \cdot I + 0.15 \cdot E + 0.20 \cdot W + 0.15 \cdot L + 0.15 \cdot R + 0.15 \cdot H$$
  To predict future VDI trends, we compile historical scores (2024–2026) for each ward and train a **Linear Regression model** to forecast values for 2027 and 2028.

### Q9: How did you integrate YOLOv8 for smart CCTV analytics?
* **Answer**: We integrated **YOLOv8** (using the `ultralytics` library) within our `cctv_service.py` script. The model analyzes surveillance feed frames at $640 \times 640$ resolution. Detected objects are mapped to municipal categories (e.g. `trash` is flagged as Garbage, and low-confidence vehicles act as Pothole proxies). If a fault is detected, the system logs an automated complaint with coordinates matching the camera node.

### Q10: What is your fallback mechanism if YOLOv8 dependencies fail to load?
* **Answer**: If `ultralytics` is not installed or fails due to hardware limits, the service falls back to a simulated computer vision engine. This engine parses incoming frame filenames for keywords (like `garbage.jpg` or `leak.jpg`) to generate simulated bounding box coordinates, allowing the dashboard UI to function during evaluations.

---

## 3. GIS Mapping, WhatsApp, and Power BI

### Q11: How is OpenStreetMap (GIS) integrated into the frontend?
* **Answer**: We used **LeafletJS**, a lightweight open-source JavaScript library, to load interactive maps. It fetches base street tiles from CartoDB Dark Matter. Using our `/api/gis_infrastructure` endpoint, Leaflet retrieves coordinate parameters (latitude and longitude) to plot assets, CCTV feeds, and complaints as interactive layers.

### Q12: How does the WhatsApp Governance webhook work?
* **Answer**: We built an API endpoint `/whatsapp/webhook` that accepts incoming JSON payloads mimicking message providers (like Twilio). The webhook parses incoming texts using keywords. For example, `COMPLAINT: [Cat]: [Desc]` registers a complaint, while `TRACK [ID]` returns the status from the database. The interaction is logged in the `whatsapp_logs` table.

### Q13: How do you connect Power BI to the MySQL database?
* **Answer**: In MySQL, we created dedicated database views (`view_citizen_demographics`, `view_complaint_analytics`, `view_water_analytics`, `view_scheme_analytics`, `view_vdi_analytics`). In Power BI Desktop, we connect to the database via **Get Data -> MySQL Database**, load the views, define table relationships, and build visual dashboards.
