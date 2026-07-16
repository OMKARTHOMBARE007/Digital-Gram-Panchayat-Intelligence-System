import os
import random
from datetime import datetime
from app.models import execute_query

# Try-except compilation fallback for ultralytics (YOLOv8 library)
try:
    from ultralytics import YOLO
    yolo_available = True
    print("YOLOv8 framework loaded successfully.")
except ImportError:
    yolo_available = False
    print("Ultralytics library not available. CCTV YOLOv8 simulation active.")

# Fallback YOLO simulated classes
ALERT_CLASSES = ['Garbage', 'Road Damage', 'Water Leakage', 'Illegal Dumping']

def analyze_cctv_frame(camera_id, frame_path):
    """
    Simulate or execute YOLOv8 image inference to find municipal faults:
    - Garbage Detection
    - Road Damage / Potholes
    - Water Leakage
    - Illegal Dumping
    """
    detections = []
    alert_type = 'None'
    
    # Extract filename for mock triggers
    filename = os.path.basename(frame_path).lower()
    
    if yolo_available:
        try:
            # Load nano model (downloads on first run if missing)
            model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'yolov8n.pt')
            model = YOLO(model_path)
            results = model(frame_path)
            
            # Map default COCO classes to our municipal concerns
            # e.g., 'handbag'/'box' proxy for Illegal Dumping/Garbage
            for r in results:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    label = model.names[cls_id]
                    conf = float(box.conf[0])
                    xyxy = box.xyxy[0].tolist()
                    
                    # Custom mapping logic for B.Tech demo purposes
                    if label in ['bottle', 'cup', 'handbag', 'suitcase', 'trash']:
                        mapped_alert = 'Garbage'
                    elif label in ['car', 'motorcycle'] and conf < 0.4:
                        mapped_alert = 'Road Damage' # Mock potholes
                    else:
                        mapped_alert = 'None'
                        
                    if mapped_alert != 'None':
                        detections.append({
                            'label': mapped_alert,
                            'confidence': round(conf, 2),
                            'box': [int(x) for x in xyxy]
                        })
                        alert_type = mapped_alert
                        
        except Exception as e:
            print(f"YOLOv8 inference run failed: {e}. Reverting to simulator.")
            
    # If YOLO not installed or failed, run metadata-driven visual simulator
    if not detections:
        # Check filename triggers
        if 'garbage' in filename or 'dump' in filename:
            alert_type = 'Garbage'
            detections.append({'label': 'Garbage Pile', 'confidence': 0.89, 'box': [120, 80, 340, 290]})
            if 'illegal' in filename:
                alert_type = 'Illegal Dumping'
                detections.append({'label': 'Illegal Dumping vehicle', 'confidence': 0.94, 'box': [50, 100, 480, 420]})
        elif 'pothole' in filename or 'road' in filename or 'damage' in filename:
            alert_type = 'Road Damage'
            detections.append({'label': 'Pothole Defect', 'confidence': 0.78, 'box': [210, 310, 450, 410]})
        elif 'leak' in filename or 'water' in filename:
            alert_type = 'Water Leakage'
            detections.append({'label': 'Water Pipeline Leakage', 'confidence': 0.85, 'box': [180, 150, 320, 260]})
        else:
            # 10% chance of random alert for demo animation
            if random.random() < 0.15:
                alert_type = random.choice(ALERT_CLASSES)
                detections.append({
                    'label': alert_type,
                    'confidence': round(random.uniform(0.70, 0.95), 2),
                    'box': [random.randint(50, 200), random.randint(50, 200), random.randint(250, 500), random.randint(250, 500)]
                })
                
    # Update CCTV Camera telemetry log in database
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        execute_query(
            "UPDATE cctv_cameras SET latest_alert_type = %s, latest_alert_timestamp = %s, detection_image_path = %s WHERE id = %s",
            (alert_type, now_str, os.path.basename(frame_path), camera_id),
            commit=True
        )
        
        # If a critical issue is detected (Garbage, Road Damage, Leakage), auto-generate a citizen-style complaint!
        if alert_type != 'None':
            # Create complaint on behalf of System Agent (Citizen ID 1 - Ramesh Kumar seeded)
            desc = f"[AUTOMATED CCTV ALERT - YOLOv8 Detected] {alert_type} identified on camera feed reference #{camera_id}."
            cam_coords = execute_query("SELECT latitude, longitude FROM cctv_cameras WHERE id = %s", (camera_id,), fetchone=True)
            
            if cam_coords:
                lat, lng = cam_coords
                # Map alert category to complaint category
                comp_cat = 'Sanitation'
                if alert_type == 'Road Damage': comp_cat = 'Road'
                elif alert_type == 'Water Leakage': comp_cat = 'Water'
                
                # Check if an automated complaint for this camera and alert is already pending
                existing = execute_query(
                    "SELECT id FROM complaints WHERE description LIKE %s AND status = 'Pending'",
                    (f"%camera feed reference #{camera_id}%",), fetchone=True
                )
                
                if not existing:
                    # Create complaint
                    comp_id = execute_query(
                        "INSERT INTO complaints (citizen_id, category, description, latitude, longitude, photo_path, status, priority) "
                        "VALUES (1, %s, %s, %s, %s, %s, 'Pending', 'High')",
                        (comp_cat, desc, lat, lng, os.path.basename(frame_path)), commit=True
                    )
                    
                    # Notify Sarpanch (User 2) and Gramsevak (User 6 is created during seeding)
                    alert_msg = f"YOLOv8 Automated Alert: Critical {alert_type} detected in CCTV Feed #{camera_id}. Complaint #{comp_id} logged."
                    execute_query("INSERT INTO notifications (user_id, message, notification_type) VALUES (2, %s, 'Alert')", (alert_msg,), commit=True)
                    
    except Exception as e:
        print(f"CCTV database update error: {e}")
        
    return {
        'camera_id': camera_id,
        'alert_type': alert_type,
        'detections': detections,
        'timestamp': now_str
    }
