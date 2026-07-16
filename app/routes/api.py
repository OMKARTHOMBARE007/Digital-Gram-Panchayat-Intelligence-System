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
        dob_val = citizen[3]
        age = 30
        if dob_val:
            try:
                if isinstance(dob_val, str):
                    dob_date = datetime.strptime(dob_val, "%Y-%m-%d").date()
                elif isinstance(dob_val, datetime):
                    dob_date = dob_val.date()
                else:
                    dob_date = dob_val
                age = (datetime.now().date() - dob_date).days // 365
            except Exception:
                pass
                
        return jsonify({
            'success': True,
            'citizen_name': f"{citizen[0]} {citizen[1]}",
            'gender': citizen[2],
            'age': age,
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

# --- DIGITAL TWIN API ENDPOINTS ---

@api_bp.route('/api/assets')
def get_assets_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    category_filter = request.args.get('category')
    status_filter = request.args.get('status')
    
    query = (
        "SELECT a.id, a.asset_name, a.category, w.ward_name, a.latitude, a.longitude, "
        "a.condition_score, a.installation_date, a.next_maintenance_date, a.ward_id "
        "FROM assets a JOIN wards w ON a.ward_id = w.id"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("a.ward_id = %s")
        params.append(ward_id)
    if category_filter:
        where_clauses.append("a.category = %s")
        params.append(category_filter)
        
    # Status mapping: 8-10 -> Healthy, 5-7 -> Warning, 1-4 -> Critical
    if status_filter:
        if status_filter == 'Healthy':
            where_clauses.append("a.condition_score >= 8")
        elif status_filter == 'Warning':
            where_clauses.append("a.condition_score BETWEEN 5 AND 7")
        elif status_filter == 'Critical':
            where_clauses.append("a.condition_score <= 4")
            
    if where_clauses:
        query += f" WHERE {' AND '.join(where_clauses)}"
        
    count_query = f"SELECT COUNT(*) FROM assets a WHERE {' AND '.join(where_clauses)}" if where_clauses else "SELECT COUNT(*) FROM assets"
    total_count = execute_query(count_query, tuple(params), fetchone=True)[0]
    
    query += " ORDER BY a.id LIMIT %s OFFSET %s"
    offset = (page - 1) * limit
    params.extend([limit, offset])
    
    rows = execute_query(query, tuple(params), fetchall=True)
    data = []
    for r in rows:
        a_id, name, cat, w_name, lat, lng, score, inst_date, next_maint, w_id = r
        
        if score >= 8:
            status = 'Healthy'
        elif score >= 5:
            status = 'Warning'
        else:
            status = 'Critical'
            
        data.append({
            'id': a_id,
            'name': name,
            'category': cat,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'condition_score': score,
            'installation_date': str(inst_date),
            'next_maintenance': str(next_maint) if next_maint else 'N/A',
            'status': status,
            'last_inspection': str(inst_date)
        })
        
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    return jsonify({
        'success': True,
        'data': data,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/complaints')
def get_complaints_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    category_filter = request.args.get('category')
    
    query = (
        "SELECT c.id, cit.first_name, cit.last_name, c.category, c.description, "
        "c.latitude, c.longitude, c.status, c.priority, c.created_at, w.ward_name "
        "FROM complaints c JOIN citizens cit ON c.citizen_id = cit.id "
        "JOIN wards w ON cit.ward_id = w.id"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("cit.ward_id = %s")
        params.append(ward_id)
    if category_filter:
        where_clauses.append("c.category = %s")
        params.append(category_filter)
        
    # Status mapping: Resolved -> Healthy, In Progress -> Warning, Pending/Rejected -> Critical
    if status_filter:
        if status_filter == 'Healthy':
            where_clauses.append("c.status = 'Resolved'")
        elif status_filter == 'Warning':
            where_clauses.append("c.status = 'In Progress'")
        elif status_filter == 'Critical':
            where_clauses.append("(c.status = 'Pending' OR c.status = 'Rejected')")
            
    if where_clauses:
        query += f" WHERE {' AND '.join(where_clauses)}"
        
    count_query = "SELECT COUNT(*) FROM complaints c JOIN citizens cit ON c.citizen_id = cit.id"
    if where_clauses:
        count_query += f" WHERE {' AND '.join(where_clauses)}"
    total_count = execute_query(count_query, tuple(params), fetchone=True)[0]
    
    query += " ORDER BY c.id DESC LIMIT %s OFFSET %s"
    offset = (page - 1) * limit
    params.extend([limit, offset])
    
    rows = execute_query(query, tuple(params), fetchall=True)
    data = []
    for r in rows:
        c_id, f_name, l_name, cat, desc, lat, lng, comp_status, prio, created, w_name = r
        
        if comp_status == 'Resolved':
            status = 'Healthy'
        elif comp_status == 'In Progress':
            status = 'Warning'
        else:
            status = 'Critical'
            
        data.append({
            'id': c_id,
            'name': f"Complaint #{c_id}",
            'citizen_name': f"{f_name} {l_name}",
            'category': cat,
            'description': desc,
            'latitude': float(lat),
            'longitude': float(lng),
            'status': status,
            'priority': prio,
            'created_at': str(created),
            'last_inspection': str(created).split(' ')[0] if created else 'N/A',
            'ward_name': w_name
        })
        
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    return jsonify({
        'success': True,
        'data': data,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/water-tanks')
def get_water_tanks_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    
    query = (
        "SELECT a.id, a.asset_name, w.ward_name, a.latitude, a.longitude, "
        "a.condition_score, a.installation_date, a.ward_id, w.population "
        "FROM assets a JOIN wards w ON a.ward_id = w.id WHERE a.category = 'Water Tank'"
    )
    
    tanks = []
    raw_tanks = execute_query(query, fetchall=True)
    
    for row in raw_tanks:
        t_id, name, w_name, lat, lng, cond_score, inst_date, w_id, w_pop = row
        
        # Get latest supply telemetry
        latest = execute_query(
            "SELECT tank_capacity_liters, current_water_level_liters, supply_duration_hours, water_quality_index, status "
            "FROM water_supply WHERE ward_id = %s ORDER BY supply_date DESC LIMIT 1",
            (w_id,), fetchone=True
        )
        
        capacity = latest[0] if latest else 50000
        level = latest[1] if latest else 25000
        duration = float(latest[2]) if latest else 2.0
        quality = latest[3] if latest else 90
        supply_status = latest[4] if latest else 'Active'
        
        fill_percent = round((level / capacity) * 100, 1) if capacity > 0 else 0.0
        
        # Shortage risk
        shortage_code = predict_water_shortage(w_id, capacity, level, duration, w_pop, 32.0, quality)
        shortage_risk = "High" if shortage_code == 1 else "Low"
        
        if supply_status == 'Active' and shortage_risk == 'Low' and fill_percent >= 30.0:
            status = 'Healthy'
        elif supply_status == 'Maintenance' or shortage_risk == 'High' or (30.0 > fill_percent >= 15.0):
            status = 'Warning'
        else:
            status = 'Critical'
            
        tank_data = {
            'id': t_id,
            'name': name,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'condition_score': cond_score,
            'installation_date': str(inst_date),
            'capacity': capacity,
            'level': level,
            'fill_percent': fill_percent,
            'supply_duration': duration,
            'water_quality': quality,
            'status': status,
            'shortage_risk': shortage_risk,
            'last_inspection': str(inst_date)
        }
        
        if ward_id and w_id != ward_id:
            continue
        if status_filter and status != status_filter:
            continue
            
        tanks.append(tank_data)
        
    total_count = len(tanks)
    offset = (page - 1) * limit
    paginated_tanks = tanks[offset : offset + limit]
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    
    return jsonify({
        'success': True,
        'data': paginated_tanks,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/roads')
def get_roads_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    
    query = (
        "SELECT r.id, r.road_name, w.ward_name, r.latitude, r.longitude, "
        "r.condition_score, r.damage_type, r.repair_status, r.cost_estimate, r.created_at "
        "FROM roads r JOIN wards w ON r.ward_id = w.id"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("r.ward_id = %s")
        params.append(ward_id)
        
    if status_filter:
        if status_filter == 'Healthy':
            where_clauses.append("r.repair_status = 'Good'")
        elif status_filter == 'Warning':
            where_clauses.append("r.repair_status = 'Under Repair'")
        elif status_filter == 'Critical':
            where_clauses.append("r.repair_status = 'Needs Repair'")
            
    if where_clauses:
        query += f" WHERE {' AND '.join(where_clauses)}"
        
    count_query = f"SELECT COUNT(*) FROM roads r WHERE {' AND '.join(where_clauses)}" if where_clauses else "SELECT COUNT(*) FROM roads"
    total_count = execute_query(count_query, tuple(params), fetchone=True)[0]
    
    query += " ORDER BY r.id LIMIT %s OFFSET %s"
    offset = (page - 1) * limit
    params.extend([limit, offset])
    
    rows = execute_query(query, tuple(params), fetchall=True)
    data = []
    for r in rows:
        r_id, name, w_name, lat, lng, cond_score, dmg, rep_status, cost, created = r
        
        if rep_status == 'Good':
            status = 'Healthy'
        elif rep_status == 'Under Repair':
            status = 'Warning'
        else:
            status = 'Critical'
            
        data.append({
            'id': r_id,
            'name': name,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'condition_score': cond_score,
            'damage_type': dmg,
            'repair_status': rep_status,
            'cost_estimate': float(cost),
            'status': status,
            'last_inspection': str(created).split(' ')[0] if created else 'N/A'
        })
        
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    return jsonify({
        'success': True,
        'data': data,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/streetlights')
def get_streetlights_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    
    query = (
        "SELECT e.id, e.street_light_id, w.ward_name, e.latitude, e.longitude, "
        "e.status, e.repair_status, e.power_consumption_kwh, e.created_at "
        "FROM electricity e JOIN wards w ON e.ward_id = w.id"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("e.ward_id = %s")
        params.append(ward_id)
        
    if status_filter:
        if status_filter == 'Healthy':
            where_clauses.append("e.status = 'Working'")
        elif status_filter == 'Warning':
            where_clauses.append("e.repair_status = 'Under Repair'")
        elif status_filter == 'Critical':
            where_clauses.append("e.status = 'Faulty'")
            
    if where_clauses:
        query += f" WHERE {' AND '.join(where_clauses)}"
        
    count_query = f"SELECT COUNT(*) FROM electricity e WHERE {' AND '.join(where_clauses)}" if where_clauses else "SELECT COUNT(*) FROM electricity"
    total_count = execute_query(count_query, tuple(params), fetchone=True)[0]
    
    query += " ORDER BY e.id LIMIT %s OFFSET %s"
    offset = (page - 1) * limit
    params.extend([limit, offset])
    
    rows = execute_query(query, tuple(params), fetchall=True)
    data = []
    for r in rows:
        e_id, sl_id, w_name, lat, lng, e_status, rep_status, power, created = r
        
        if e_status == 'Working':
            status = 'Healthy'
        elif rep_status == 'Under Repair':
            status = 'Warning'
        else:
            status = 'Critical'
            
        data.append({
            'id': e_id,
            'name': f"Street Light {sl_id}",
            'street_light_id': sl_id,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'power_consumption': float(power),
            'status': status,
            'last_inspection': str(created).split(' ')[0] if created else 'N/A'
        })
        
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    return jsonify({
        'success': True,
        'data': data,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/houses')
def get_houses_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    
    query = (
        "SELECT h.id, h.house_number, w.ward_name, h.latitude, h.longitude, "
        "h.owner_name, h.status, h.condition_score, h.created_at "
        "FROM houses h JOIN wards w ON h.ward_id = w.id"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("h.ward_id = %s")
        params.append(ward_id)
        
    if status_filter:
        if status_filter == 'Healthy':
            where_clauses.append("h.status = 'Active'")
        elif status_filter == 'Warning':
            where_clauses.append("h.status = 'Maintenance Required'")
        elif status_filter == 'Critical':
            where_clauses.append("h.status = 'Fault'")
            
    if where_clauses:
        query += f" WHERE {' AND '.join(where_clauses)}"
        
    count_query = f"SELECT COUNT(*) FROM houses h WHERE {' AND '.join(where_clauses)}" if where_clauses else "SELECT COUNT(*) FROM houses"
    total_count = execute_query(count_query, tuple(params), fetchone=True)[0]
    
    query += " ORDER BY h.id LIMIT %s OFFSET %s"
    offset = (page - 1) * limit
    params.extend([limit, offset])
    
    rows = execute_query(query, tuple(params), fetchall=True)
    data = []
    for r in rows:
        h_id, hn, w_name, lat, lng, owner, h_status, score, created = r
        
        if h_status == 'Active':
            status = 'Healthy'
        elif h_status == 'Maintenance Required':
            status = 'Warning'
        else:
            status = 'Critical'
            
        data.append({
            'id': h_id,
            'name': f"House {hn}",
            'house_number': hn,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'owner_name': owner or 'N/A',
            'status': status,
            'condition_score': score,
            'last_inspection': str(created).split(' ')[0] if created else 'N/A'
        })
        
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    return jsonify({
        'success': True,
        'data': data,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/citizens')
def get_citizens_api():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    ward_id = request.args.get('ward_id', type=int)
    status_filter = request.args.get('status')
    
    query = (
        "SELECT c.id, c.first_name, c.last_name, c.gender, c.dob, c.phone, c.occupation, "
        "w.ward_name, c.latitude, c.longitude, c.created_at "
        "FROM citizens c JOIN wards w ON c.ward_id = w.id "
        "WHERE c.latitude IS NOT NULL AND c.longitude IS NOT NULL"
    )
    where_clauses = []
    params = []
    
    if ward_id:
        where_clauses.append("c.ward_id = %s")
        params.append(ward_id)
        
    if where_clauses:
        query += f" AND {' AND '.join(where_clauses)}"
        
    citizens_list = []
    raw_citizens = execute_query(query, tuple(params), fetchall=True)
    
    for r in raw_citizens:
        c_id, f_name, l_name, gender, dob, phone, occ, w_name, lat, lng, created = r
        
        verification = execute_query(
            "SELECT verification_status FROM citizen_verifications WHERE citizen_id = %s ORDER BY created_at DESC LIMIT 1",
            (c_id,), fetchone=True
        )
        v_status = verification[0] if verification else 'Unverified'
        
        if v_status == 'Verified':
            status = 'Healthy'
        elif v_status == 'Pending':
            status = 'Warning'
        else:
            status = 'Critical'
            
        if status_filter and status != status_filter:
            continue
            
        citizens_list.append({
            'id': c_id,
            'name': f"{f_name} {l_name}",
            'gender': gender,
            'dob': str(dob),
            'phone': phone or 'N/A',
            'occupation': occ,
            'ward_name': w_name,
            'latitude': float(lat),
            'longitude': float(lng),
            'status': status,
            'last_inspection': str(created).split(' ')[0] if created else 'N/A'
        })
        
    total_count = len(citizens_list)
    offset = (page - 1) * limit
    paginated_citizens = citizens_list[offset : offset + limit]
    total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
    
    return jsonify({
        'success': True,
        'data': paginated_citizens,
        'page': page,
        'limit': limit,
        'total_count': total_count,
        'total_pages': total_pages
    })

@api_bp.route('/api/wards')
def get_wards_api():
    try:
        wards = execute_query(
            "SELECT id, ward_number, ward_name, population, area_sq_km, boundary_geojson FROM wards",
            fetchall=True
        )
        features = []
        for w in wards:
            w_id, w_num, w_name, pop, area, geo_str = w
            
            # AI shortage risk prediction
            latest_water = execute_query(
                "SELECT tank_capacity_liters, current_water_level_liters, supply_duration_hours, water_quality_index "
                "FROM water_supply WHERE ward_id = %s ORDER BY supply_date DESC LIMIT 1",
                (w_id,), fetchone=True
            )
            
            shortage_risk = "Low"
            if latest_water:
                cap, lvl, dur, qual = latest_water
                shortage_code = predict_water_shortage(w_id, cap, lvl, dur, pop, 32.0, qual)
                if shortage_code == 1:
                    shortage_risk = "High"
                    
            # Infrastructure risk calculation
            avg_asset_score = execute_query(
                "SELECT AVG(condition_score) FROM assets WHERE ward_id = %s",
                (w_id,), fetchone=True
            )
            avg_road_score = execute_query(
                "SELECT AVG(condition_score) FROM roads WHERE ward_id = %s",
                (w_id,), fetchone=True
            )
            avg_light_score = execute_query(
                "SELECT AVG(CASE WHEN status = 'Working' THEN 10 ELSE 3 END) FROM electricity WHERE ward_id = %s",
                (w_id,), fetchone=True
            )
            
            scores = []
            if avg_asset_score and avg_asset_score[0] is not None:
                scores.append(float(avg_asset_score[0]))
            if avg_road_score and avg_road_score[0] is not None:
                scores.append(float(avg_road_score[0]))
            if avg_light_score and avg_light_score[0] is not None:
                scores.append(float(avg_light_score[0]))
                
            avg_infra = sum(scores) / len(scores) if scores else 10.0
            infra_risk = "Low"
            if avg_infra < 5.0:
                infra_risk = "High"
            elif avg_infra < 7.5:
                infra_risk = "Medium"
                
            vdi_row = execute_query(
                "SELECT vdi_score FROM village_index WHERE ward_id = %s ORDER BY year DESC LIMIT 1",
                (w_id,), fetchone=True
            )
            vdi_score = float(vdi_row[0]) if vdi_row else 65.0
            
            import json
            geom = None
            if geo_str:
                try:
                    geom = json.loads(geo_str)
                except Exception:
                    pass
                    
            features.append({
                'type': 'Feature',
                'geometry': geom,
                'properties': {
                    'id': w_id,
                    'ward_number': w_num,
                    'ward_name': w_name,
                    'population': pop,
                    'area_sq_km': float(area) if area else 0.0,
                    'water_shortage_risk': shortage_risk,
                    'infrastructure_risk': infra_risk,
                    'infra_score': round(avg_infra, 1),
                    'vdi_score': vdi_score
                }
            })
            
        return jsonify({
            'type': 'FeatureCollection',
            'features': features
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

