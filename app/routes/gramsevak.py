from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import execute_query
from app.routes.auth import login_required, role_required
from app.services.weather_service import get_active_weather_alerts, broadcast_disaster_alert, clear_active_alerts
from app.services.qr_service import generate_citizen_qr_url

gramsevak_bp = Blueprint('gramsevak', __name__)

@gramsevak_bp.route('/dashboard')
@login_required
@role_required(['Gramsevak', 'Admin'])
def dashboard():
    # 1. Fetch assets
    assets = execute_query(
        "SELECT a.id, a.asset_name, a.category, w.ward_name, a.condition_score, a.installation_date, a.next_maintenance_date, a.cost_estimate "
        "FROM assets a JOIN wards w ON a.ward_id = w.id ORDER BY a.category, a.condition_score",
        fetchall=True
    )
    
    # 2. Predictive Maintenance Engine
    # Evaluate assets condition and installation age to flag critical items
    predictive_maintenance = []
    today = datetime.now().date()
    
    for asset in assets:
        a_id, a_name, a_cat, w_name, score, inst_date, next_maint, cost = asset
        
        # Parse install date
        try:
            if isinstance(inst_date, str):
                inst_dt = datetime.strptime(inst_date, "%Y-%m-%d").date()
            elif isinstance(inst_date, datetime):
                inst_dt = inst_date.date()
            else:
                inst_dt = inst_date
            age_years = (today - inst_dt).days / 365.25
        except Exception:
            age_years = 0.0
            
        maint_reason = None
        priority = "Low"
        
        # Simple heuristic predictive rule-base
        if score <= 5:
            maint_reason = "Condition score critical (below 5/10)."
            priority = "High"
        elif a_cat == 'Water Tank' and age_years > 5.0 and score <= 7:
            maint_reason = "Water Tank structural wear (Age > 5 yrs, Condition <= 7)."
            priority = "Medium"
        elif a_cat == 'Road' and score <= 6:
            maint_reason = "Road structural decay reported. Risk of asphalt erosion."
            priority = "Medium"
        elif a_cat == 'Street Light' and score <= 4:
            maint_reason = "Bulb burn-out indicator / voltage spikes detected."
            priority = "High"
            
        if maint_reason:
            predictive_maintenance.append({
                'id': a_id,
                'name': a_name,
                'category': a_cat,
                'ward': w_name,
                'reason': maint_reason,
                'priority': priority,
                'score': score
            })
            
    # Sort warnings by High priority first
    predictive_maintenance.sort(key=lambda x: 1 if x['priority'] == 'High' else (2 if x['priority'] == 'Medium' else 3))
    
    # 3. Fetch Wards for asset forms
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards ORDER BY ward_number", fetchall=True)
    
    # 4. Fetch Active disaster warnings
    active_warnings = get_active_weather_alerts()
    
    # 5. Fetch Citizen listing (limit to 50 for quick display, with sorting)
    citizens = execute_query(
        "SELECT c.id, c.first_name, c.last_name, w.ward_name, c.income_level, c.phone, c.occupation "
        "FROM citizens c JOIN wards w ON c.ward_id = w.id ORDER BY c.id DESC LIMIT 100",
        fetchall=True
    )
    
    # Generate QR urls for display
    citizen_cards = []
    for c in citizens:
        verify_url, qr_img = generate_citizen_qr_url(c[0])
        citizen_cards.append({
            'id': c[0],
            'name': f"{c[1]} {c[2]}",
            'ward': c[3],
            'income': c[4],
            'phone': c[5],
            'occupation': c[6],
            'qr_img': qr_img,
            'verify_url': verify_url
        })
        
    return render_template(
        'gramsevak_dashboard.html',
        assets=assets,
        predictions=predictive_maintenance,
        wards=wards,
        warnings=active_warnings,
        citizens=citizen_cards
    )

@gramsevak_bp.route('/asset/add', methods=['POST'])
@login_required
@role_required(['Gramsevak', 'Admin'])
def add_asset():
    name = request.form.get('asset_name')
    category = request.form.get('category')
    ward_id = request.form.get('ward_id')
    lat = request.form.get('latitude', '18.9630')
    lng = request.form.get('longitude', '72.8280')
    score = request.form.get('condition_score', '10')
    inst_date = request.form.get('installation_date')
    cost = request.form.get('cost_estimate', '0')
    
    # Predict maintenance date as +180 days out
    next_maint = (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d")
    
    try:
        execute_query(
            "INSERT INTO assets (asset_name, category, ward_id, latitude, longitude, condition_score, installation_date, cost_estimate, next_maintenance_date) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (name, category, ward_id, lat, lng, score, inst_date, cost, next_maint), commit=True
        )
        flash(f"Asset '{name}' registered in municipal logs.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
        
    return redirect(url_for('gramsevak.dashboard'))

@gramsevak_bp.route('/weather/broadcast', methods=['POST'])
@login_required
@role_required(['Gramsevak', 'Admin'])
def broadcast_alert():
    alert_type = request.form.get('alert_type')
    severity = request.form.get('severity')
    message = request.form.get('message')
    
    alert_id = broadcast_disaster_alert(alert_type, severity, message)
    if alert_id:
        flash(f"EMERGENCY BROADCAST DISPATCHED: {alert_type} warning launched.", "danger")
    else:
        flash("Failed to dispatch weather broadcast.", "warning")
        
    return redirect(url_for('gramsevak.dashboard'))

@gramsevak_bp.route('/weather/clear', methods=['POST'])
@login_required
@role_required(['Gramsevak', 'Admin'])
def clear_alerts():
    clear_active_alerts()
    flash("All active weather disaster alerts have been cleared.", "success")
    return redirect(url_for('gramsevak.dashboard'))
