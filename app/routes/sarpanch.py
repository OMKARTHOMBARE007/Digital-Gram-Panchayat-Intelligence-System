from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import execute_query
from app.routes.auth import login_required, role_required

sarpanch_bp = Blueprint('sarpanch', __name__)

@sarpanch_bp.route('/dashboard')
@login_required
@role_required(['Sarpanch'])
def dashboard():
    # 1. Summary Statistics
    complaints_stats = execute_query(
        "SELECT "
        "COUNT(*) as total, "
        "SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending, "
        "SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress, "
        "SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) as resolved "
        "FROM complaints", fetchone=True
    )
    
    # Check for streetlight faults
    light_faults = execute_query(
        "SELECT COUNT(*) FROM electricity WHERE status = 'Faulty'", fetchone=True
    )
    
    # Check for poor roads
    poor_roads = execute_query(
        "SELECT COUNT(*) FROM roads WHERE condition_score <= 4", fetchone=True
    )
    
    # Check for water shortage warnings
    water_shortages = 0
    wards = execute_query("SELECT id, population FROM wards", fetchall=True)
    for w in wards:
        w_id, pop = w
        latest_water = execute_query(
            "SELECT tank_capacity_liters, current_water_level_liters, supply_duration_hours, water_quality_index "
            "FROM water_supply WHERE ward_id = %s ORDER BY supply_date DESC LIMIT 1",
            (w_id,), fetchone=True
        )
        if latest_water:
            cap, lvl, dur, qual = latest_water
            # Use ML service logic directly
            from app.services.ml_service import predict_water_shortage
            if predict_water_shortage(w_id, cap, lvl, dur, pop, 32.0, qual) == 1:
                water_shortages += 1
                
    # 2. Main Grids
    # Fetch all complaints
    complaints = execute_query(
        "SELECT c.id, cit.first_name, cit.last_name, c.category, c.description, c.priority, c.status, c.created_at "
        "FROM complaints c JOIN citizens cit ON c.citizen_id = cit.id "
        "ORDER BY CASE c.priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, c.created_at DESC",
        fetchall=True
    )
    
    # Fetch all scheme applications
    applications = execute_query(
        "SELECT b.id, cit.first_name, cit.last_name, s.scheme_name, s.category, b.application_status, b.applied_date, b.disbursed_amount "
        "FROM beneficiaries b "
        "JOIN citizens cit ON b.citizen_id = cit.id "
        "JOIN schemes s ON b.scheme_id = s.id "
        "ORDER BY b.application_status = 'Applied' DESC, b.applied_date DESC",
        fetchall=True
    )
    
    # Fetch Wards list for forms
    wards_list = execute_query("SELECT id, ward_number, ward_name FROM wards ORDER BY ward_number", fetchall=True)
    
    # Fetch Water tank logs
    water_logs = execute_query(
        "SELECT w.id, w.ward_name, w.ward_number, ws.id, ws.tank_capacity_liters, ws.current_water_level_liters, ws.supply_duration_hours, ws.water_quality_index, ws.status "
        "FROM wards w "
        "LEFT JOIN water_supply ws ON w.id = ws.ward_id "
        "AND ws.supply_date = (SELECT MAX(supply_date) FROM water_supply WHERE ward_id = w.id) "
        "ORDER BY w.ward_number", fetchall=True
    )
    
    # Fetch Street light list
    street_lights = execute_query(
        "SELECT e.id, w.ward_name, e.street_light_id, e.status, e.repair_status, e.power_consumption_kwh "
        "FROM electricity e JOIN wards w ON e.ward_id = w.id "
        "ORDER BY e.status = 'Faulty' DESC, w.ward_number", fetchall=True
    )
    
    # Fetch Road list
    roads = execute_query(
        "SELECT r.id, w.ward_name, r.road_name, r.condition_score, r.damage_type, r.repair_status, r.cost_estimate "
        "FROM roads r JOIN wards w ON r.ward_id = w.id "
        "ORDER BY r.condition_score, w.ward_number", fetchall=True
    )
    
    # Fetch Notifications
    notifications = execute_query(
        "SELECT id, message, is_read, created_at FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 10",
        (session.get('user'),), fetchall=True
    )
    
    # Fetch Total Citizens count
    total_citizens_count = execute_query("SELECT COUNT(*) FROM citizens", fetchone=True)[0]
    
    summary = {
        'total': complaints_stats[0] if complaints_stats else 0,
        'pending': complaints_stats[1] if complaints_stats and complaints_stats[1] is not None else 0,
        'in_progress': complaints_stats[2] if complaints_stats and complaints_stats[2] is not None else 0,
        'resolved': complaints_stats[3] if complaints_stats and complaints_stats[3] is not None else 0,
        'light_faults': light_faults[0] if light_faults else 0,
        'poor_roads': poor_roads[0] if poor_roads else 0,
        'water_warnings': water_shortages,
        'total_citizens': total_citizens_count
    }
    
    return render_template(
        'sarpanch_dashboard.html',
        summary=summary,
        complaints=complaints,
        applications=applications,
        wards=wards_list,
        water=water_logs,
        lights=street_lights,
        roads=roads,
        notifications=notifications
    )

@sarpanch_bp.route('/complaint/update/<int:comp_id>', methods=['POST'])
@login_required
@role_required(['Sarpanch'])
def update_complaint(comp_id):
    status = request.form.get('status')
    priority = request.form.get('priority')
    comments = request.form.get('comments')
    
    try:
        resolved_date = None
        if status == 'Resolved':
            resolved_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
        # Update details
        if resolved_date:
            execute_query(
                "UPDATE complaints SET status = %s, priority = %s, comments = %s, resolved_at = %s, assigned_to_user_id = %s WHERE id = %s",
                (status, priority, comments, resolved_date, session.get('user'), comp_id), commit=True
            )
        else:
            execute_query(
                "UPDATE complaints SET status = %s, priority = %s, comments = %s, assigned_to_user_id = %s WHERE id = %s",
                (status, priority, comments, session.get('user'), comp_id), commit=True
            )
            
        # Get citizen user ID to notify
        citizen = execute_query(
            "SELECT c.user_id, c.first_name, cp.category FROM complaints cp JOIN citizens c ON cp.citizen_id = c.id WHERE cp.id = %s",
            (comp_id,), fetchone=True
        )
        if citizen and citizen[0]:
            user_id, name, cat = citizen
            msg = f"Dear {name}, your complaint for '{cat}' has been updated to Status: '{status}' by Sarpanch."
            execute_query(
                "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
                (user_id, msg), commit=True
            )
            
        flash(f"Complaint ID {comp_id} updated successfully.", "success")
    except Exception as e:
        flash(f"Error updating complaint: {e}", "danger")
        
    return redirect(url_for('sarpanch.dashboard'))

@sarpanch_bp.route('/scheme/application/<int:app_id>/<string:action>', methods=['POST'])
@login_required
@role_required(['Sarpanch'])
def review_application(app_id, action):
    amount_str = request.form.get('disbursed_amount', '0')
    try:
        amount = float(amount_str)
    except ValueError:
        amount = 0.0
        
    status = 'Approved' if action == 'approve' else 'Rejected'
    approval_date = datetime.now().strftime("%Y-%m-%d") if action == 'approve' else None
    
    try:
        execute_query(
            "UPDATE beneficiaries SET application_status = %s, disbursed_amount = %s, approval_date = %s WHERE id = %s",
            (status, amount, approval_date, app_id), commit=True
        )
        
        # Get citizen info
        info = execute_query(
            "SELECT c.user_id, c.first_name, s.scheme_name FROM beneficiaries b "
            "JOIN citizens c ON b.citizen_id = c.id "
            "JOIN schemes s ON b.scheme_id = s.id WHERE b.id = %s",
            (app_id,), fetchone=True
        )
        if info and info[0]:
            u_id, name, s_name = info
            msg = f"Your application for scheme '{s_name}' has been {status}."
            if status == 'Approved':
                msg += f" Disbursed Amount: Rs. {amount}."
            execute_query(
                "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
                (u_id, msg), commit=True
            )
            
        flash(f"Application {status} successfully.", "success")
    except Exception as e:
        flash(f"Error reviewing application: {e}", "danger")
        
    return redirect(url_for('sarpanch.dashboard'))

@sarpanch_bp.route('/water/update', methods=['POST'])
@login_required
@role_required(['Sarpanch'])
def update_water():
    ward_id = request.form.get('ward_id')
    tank_capacity = request.form.get('tank_capacity')
    current_level = request.form.get('current_level')
    supply_duration = request.form.get('supply_duration')
    water_quality = request.form.get('water_quality')
    status = request.form.get('status', 'Active')
    
    if not ward_id or not tank_capacity or not current_level:
        flash("Ward, Tank Capacity and Current Level are required.", "danger")
        return redirect(url_for('sarpanch.dashboard'))
        
    try:
        today_date = datetime.now().strftime("%Y-%m-%d")
        
        # Check if record exists for today, else insert
        existing = execute_query(
            "SELECT id FROM water_supply WHERE ward_id = %s AND supply_date = %s",
            (ward_id, today_date), fetchone=True
        )
        
        if existing:
            execute_query(
                "UPDATE water_supply SET tank_capacity_liters = %s, current_water_level_liters = %s, "
                "supply_duration_hours = %s, water_quality_index = %s, status = %s WHERE id = %s",
                (tank_capacity, current_level, supply_duration, water_quality, status, existing[0]),
                commit=True
            )
        else:
            execute_query(
                "INSERT INTO water_supply (ward_id, tank_capacity_liters, current_water_level_liters, supply_date, supply_duration_hours, water_quality_index, status) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (ward_id, tank_capacity, current_level, today_date, supply_duration, water_quality, status),
                commit=True
            )
            
        # ML shortage prediction logic to generate system alerts
        # Get ward population
        ward_pop = execute_query("SELECT population FROM wards WHERE id = %s", (ward_id,), fetchone=True)
        pop = ward_pop[0] if ward_pop else 1000
        
        from app.services.ml_service import predict_water_shortage
        is_shortage = predict_water_shortage(ward_id, tank_capacity, current_level, supply_duration, pop, 32.0, water_quality)
        
        if is_shortage == 1:
            # Create alert in AI predictions table
            import json
            pred_json = json.dumps({'risk': 'High', 'level_liters': current_level, 'cap_liters': tank_capacity})
            execute_query(
                "INSERT INTO ai_predictions (module_name, target_id, prediction_value_json) VALUES ('water_shortage', %s, %s)",
                (ward_id, pred_json), commit=True
            )
            # Notify Sarpanch & Admin
            alert_msg = f"CRITICAL: AI Model predicts HIGH WATER SHORTAGE risk for Ward ID {ward_id} (Water level < 25%)."
            execute_query("INSERT INTO notifications (user_id, message, notification_type) VALUES (1, %s, 'Alert')", (alert_msg,), commit=True)
            execute_query("INSERT INTO notifications (user_id, message, notification_type) VALUES (2, %s, 'Alert')", (alert_msg,), commit=True)
            
        flash("Water supply record updated successfully.", "success")
    except Exception as e:
        flash(f"Error updating water log: {e}", "danger")
        
    return redirect(url_for('sarpanch.dashboard'))

@sarpanch_bp.route('/electricity/update/<int:light_id>', methods=['POST'])
@login_required
@role_required(['Sarpanch'])
def update_light(light_id):
    status = request.form.get('status')
    repair_status = request.form.get('repair_status')
    power = request.form.get('power', '0')
    
    try:
        resolved_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if status == 'Working' else None
        
        execute_query(
            "UPDATE electricity SET status = %s, repair_status = %s, resolved_at = %s, power_consumption_kwh = %s WHERE id = %s",
            (status, repair_status, resolved_date, power, light_id), commit=True
        )
        
        flash("Streetlight status updated.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
        
    return redirect(url_for('sarpanch.dashboard'))

@sarpanch_bp.route('/roads/update/<int:road_id>', methods=['POST'])
@login_required
@role_required(['Sarpanch'])
def update_road(road_id):
    condition = request.form.get('condition')
    damage = request.form.get('damage')
    repair = request.form.get('repair')
    cost = request.form.get('cost', '0')
    
    try:
        execute_query(
            "UPDATE roads SET condition_score = %s, damage_type = %s, repair_status = %s, cost_estimate = %s WHERE id = %s",
            (condition, damage, repair, cost, road_id), commit=True
        )
        flash("Road condition metrics updated.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
        
    return redirect(url_for('sarpanch.dashboard'))
