# DGPIS High-Level Design (HLD) and Low-Level Design (LLD)

This design manual details the software architecture, modular interactions, and algorithm parameters for the **Digital Gram Panchayat Intelligence System (DGPIS)**.

---

## 1. High-Level Design (HLD)

### 1.1 Architecture Pattern
DGPIS is designed around a three-tier model-view-controller (MVC) architecture, with standalone AI microservices integrated directly into Flask's application loop.

```mermaid
graph TD
    Client[Client UI Browser]
    
    subgraph Web Server Layer
        Ctrl[Blueprints Controllers]
        Auth[Authentication & RBAC]
        GIS[GIS & Leaflet Services]
    end
    
    subgraph AI Layer
        NLP[XGBoost NLP Engine]
        CV[YOLOv8 Computer Vision]
        TS[VDI Trend Regression]
    end
    
    subgraph Database Layer
        Pool[PyMySQL DB Pool]
        MySQL[(MySQL Server)]
    end
    
    Client <--> Web Server Layer
    Web Server Layer <--> AI Layer
    Web Server Layer <--> Database Layer
    Database Layer <--> Pool <--> MySQL
```

### 1.2 User Roles & Access Hierarchy
DGPIS implements Role-Based Access Control (RBAC) across four administrative layers:
1. **Admin**: Global system access, CRUD controls for user databases, welfare programs criteria publisher, and ML model retraining hooks.
2. **Sarpanch**: Consolidated village telemetry cockpit (VDI scores, water levels, road damages), complaint resolution routing, and scheme application disbursement approvals.
3. **Gramsevak**: Ward registrar, assets audit logs updates, disaster warning trigger panels, and citizen QR ID validation.
4. **Citizen**: Geotagged complaint submissions, tracking portals, scheme matching recommendation checks, and daily water supply schedules.

---

## 2. Low-Level Design (LLD)

### 2.1 AI NLP Priority Classifier (XGBoost Specification)
* **Vectorization**: TfidfVectorizer.
  * Parameters: `ngram_range=(1,2)`, `max_features=1000`, `stop_words='english'`.
* **Classifier Model**: XGBoost Classifier.
  * Hyperparameters: `n_estimators=100`, `max_depth=4`, `learning_rate=0.1`, `objective='multi:softprob'`.
* **Flow**: User drafts text $\rightarrow$ TF-IDF calculates TF-IDF matrix $\rightarrow$ XGBoost evaluates probabilities $\rightarrow$ assigns priority class (`Low`, `Medium`, `High`).

### 2.2 YOLOv8 CCTV Surveillance Pipeline
* **Model Size**: YOLOv8 Nano (`yolov8n.pt`).
* **Frame Target Resolution**: $640 \times 640$ pixels.
* **Confidence Limit**: $0.25$ baseline threshold.
* **Detections Mapping**:
  * `bottle`, `cup`, `trash` $\rightarrow$ Mapped to `Garbage` alerts.
  * `car`, `motorcycle` (where conf < 0.40) $\rightarrow$ Mapped to `Road Damage` (pothole proxy).
  * `truck` / unauthorized dumping $\rightarrow$ Mapped to `Illegal Dumping`.
* **Automated Webhook**: If a bounding box is validated at confidence $\ge 0.60$, the system automatically creates a pending complaint with coordinates corresponding to the camera node.

### 2.3 Water Shortage Risk Predictor (Random Forest)
* **Model Type**: Random Forest Classifier (`scikit-learn`).
  * Parameters: `n_estimators=100`, `max_depth=5`.
* **Input Features Vector**:
  $$\vec{x} = [\text{ward\_id}, \text{capacity}, \text{level}, \text{fill\_pct}, \text{supply\_hours}, \text{population}, \text{temperature}, \text{quality}]$$
* **Classification Criteria**:
  * High Risk ($1$): Tank fill percent < 25%, or supply duration < 1.5 hrs combined with summer temps > 35°C.
  * Low Risk ($0$): Tank levels stable relative to demographic needs.

### 2.4 Village Development Index (VDI) Calculation
VDI is calculated dynamically per ward using weighted scoring indicators:
$$VDI = 0.20 \cdot I + 0.15 \cdot E + 0.20 \cdot W + 0.15 \cdot L + 0.15 \cdot R + 0.15 \cdot H$$

VDI values are parsed into `scikit-learn` Linear Regression model:
$$y = m \cdot x + c$$
to forecast indices for the years 2027 and 2028.
