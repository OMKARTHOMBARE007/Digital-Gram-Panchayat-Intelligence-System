from flask import Blueprint, jsonify, request
from app.models import execute_query
from app.services.ml_service import predict_complaint_priority, predict_water_shortage, predict_vdi_forecast

api_bp = Blueprint('api', __name__)

@api_bp.route('/vdi_data')
def get_vdi_data():
    """
    JSON API returning historical VDI scores and forecasted development scores (2027, 2028)
    for all wards. Used for interactive Chart.js line charts.
    """
    try:
        wards = execute_query("SELECT id, ward_number, ward_name FROM wards ORDER BY ward_number", fetchall=True)
        response_data = []
        
        for w in wards:
            ward_id, w_num, w_name = w
            
            # Fetch historical VDI data
            history = execute_query(
                "SELECT year, vdi_score FROM village_index WHERE ward_id = %s ORDER BY year",
                (ward_id,), fetchall=True
            )
            
            years = [int(row[0]) for row in history]
            scores = [float(row[1]) for row in history]
            
            # Forecast 2027 and 2028
            forecast = predict_vdi_forecast(years, scores)
            
            # Merge history and forecasts
            all_years = list(years)
            all_scores = list(scores)
            
            for fy, f_score in forecast.items():
                all_years.append(fy)
                all_scores.append(f_score)
                
            response_data.append({
                'ward_id': ward_id,
                'ward_name': w_name,
                'ward_number': w_num,
                'years': all_years,
                'scores': all_scores,
                'history_len': len(years)
            })
            
        return jsonify({'success': True, 'data': response_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/gis_infrastructure')
def get_gis_infrastructure():
    """
    JSON API returning geolocation markers for complaints, street lights, road status, 
    CCTV cameras, and municipal buildings (Digital Twin).
    Feeds the Leaflet OpenStreetMap layers.
    """
    try:
        # 1. Fetch complaints
        complaints_raw = execute_query(
            "SELECT c.id, c.category, c.description, c.latitude, c.longitude, c.status, c.priority, cit.first_name, cit.last_name "
            "FROM complaints c JOIN citizens cit ON c.citizen_id = cit.id", fetchall=True
        )
        complaints = []
        for r in complaints_raw:
            complaints.append({
                'id': r[0],
                'category': r[1],
                'description': r[2],
                'latitude': float(r[3]),
                'longitude': float(r[4]),
                'status': r[5],
                'priority': r[6],
                'citizen': f"{r[7]} {r[8]}"
            })
            
        # 2. Fetch Street lights (electricity)
        lights_raw = execute_query(
            "SELECT id, street_light_id, status, latitude, longitude, repair_status FROM electricity", fetchall=True
        )
        lights = []
        for r in lights_raw:
            lights.append({
                'id': r[0],
                'street_light_id': r[1],
                'status': r[2],
                'latitude': float(r[3]),
                'longitude': float(r[4]),
                'repair_status': r[5]
            })
            
        # 3. Fetch Roads
        roads_raw = execute_query(
            "SELECT id, road_name, condition_score, damage_type, latitude, longitude, repair_status FROM roads", fetchall=True
        )
        roads = []
        for r in roads_raw:
            roads.append({
                'id': r[0],
                'road_name': r[1],
                'condition_score': r[2],
                'damage_type': r[3],
                'latitude': float(r[4]),
                'longitude': float(r[5]),
                'repair_status': r[6]
            })
            
        # 4. Fetch CCTV Cameras
        cameras_raw = execute_query(
            "SELECT id, camera_name, latitude, longitude, status, latest_alert_type, ip_address FROM cctv_cameras", fetchall=True
        )
        cameras = []
        for r in cameras_raw:
            cameras.append({
                'id': r[0],
                'camera_name': r[1],
                'latitude': float(r[2]),
                'longitude': float(r[3]),
                'status': r[4],
                'latest_alert_type': r[5],
                'ip_address': r[6]
            })
            
        # 5. Fetch Assets (Digital Twin)
        assets_raw = execute_query(
            "SELECT a.id, a.asset_name, a.category, a.latitude, a.longitude, a.condition_score, a.installation_date, a.next_maintenance_date FROM assets a", fetchall=True
        )
        assets = []
        for r in assets_raw:
            assets.append({
                'id': r[0],
                'asset_name': r[1],
                'category': r[2],
                'latitude': float(r[3]),
                'longitude': float(r[4]),
                'condition_score': r[5],
                'installation_date': str(r[6]),
                'next_maintenance_date': str(r[7]) if r[7] else 'None'
            })
            
        return jsonify({
            'success': True,
            'complaints': complaints,
            'lights': lights,
            'roads': roads,
            'cameras': cameras,
            'assets': assets
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/citizen/verify/<string:token>')
def verify_citizen_qr(token):
    """
    Public verification endpoint scanned by QR Code reader.
    Returns citizen profile and BPL eligibility status.
    """
    try:
        citizen = execute_query(
            "SELECT c.first_name, c.last_name, c.gender, c.dob, c.income_level, c.occupation, w.ward_name, w.ward_number "
            "FROM citizen_qr_tokens qr "
            "JOIN citizens c ON qr.citizen_id = c.id "
            "JOIN wards w ON c.ward_id = w.id "
            "WHERE qr.qr_token = %s", (token,), fetchone=True
        )
        
        if not citizen:
            return jsonify({'success': False, 'message': 'Invalid Verification QR ID Token.'}), 404
            
        return jsonify({
            'success': True,
            'citizen_name': f"{citizen[0]} {citizen[1]}",
            'gender': citizen[2],
            'age': (datetime.now().date() - datetime.strptime(str(citizen[3]), "%Y-%m-%d").date()).days // 365 if isinstance(citizen[3], str) else (datetime.now().date() - citizen[3]).days // 365,
            'income_level': citizen[4],
            'occupation': citizen[5],
            'ward': f"Ward {citizen[7]}: {citizen[6]}",
            'status': 'VERIFIED CITIZEN PROFILE'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
from datetime import datetime

@api_bp.route('/predict_priority', methods=['POST'])
def predict_priority():
    """
    JSON API exposing complaint priority classifier as the user drafts text.
    """
    data = request.get_json() or {}
    description = data.get('description', '')
    
    if not description:
        return jsonify({'success': False, 'error': 'No description provided'}), 400
        
    priority = predict_complaint_priority(description)
    
    # Priority badge mappings
    bg_class = 'bg-danger' if priority == 'High' else ('bg-warning text-dark' if priority == 'Medium' else 'bg-success')
    
    return jsonify({
        'success': True, 
        'priority': priority,
        'badge_class': bg_class
    })

@api_bp.route('/water_shortage_risk', methods=['POST'])
def get_water_shortage_risk():
    """
    JSON API predicting water shortage risk for a specific ward parameters.
    """
    data = request.get_json() or {}
    ward_id = data.get('ward_id')
    tank_capacity = data.get('tank_capacity', 50000)
    current_level = data.get('current_level', 25000)
    supply_duration = data.get('supply_duration', 2.0)
    population = data.get('population', 1000)
    temperature = data.get('temperature', 30.0)
    water_quality = data.get('water_quality', 90)
    
    if not ward_id:
        return jsonify({'success': False, 'error': 'ward_id is required'}), 400
        
    risk = predict_water_shortage(
        ward_id, tank_capacity, current_level, supply_duration, population, temperature, water_quality
    )
    
    return jsonify({
        'success': True,
        'risk_code': risk, # 0 or 1
        'risk_label': 'High Shortage Risk' if risk == 1 else 'Low Shortage Risk',
        'alert_class': 'alert-danger' if risk == 1 else 'alert-success'
    })
