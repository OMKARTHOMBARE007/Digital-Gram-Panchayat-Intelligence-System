import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from app.models import execute_query
from app.routes.auth import login_required, role_required
from app.services.ml_service import predict_complaint_priority, predict_water_shortage

citizen_bp = Blueprint('citizen', __name__)

def allowed_file(filename):
    from app.config import Config
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def allowed_doc_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf', 'png', 'jpg', 'jpeg'}

def is_citizen_verified(citizen_id):
    verification = execute_query(
        "SELECT verification_status FROM citizen_verifications WHERE citizen_id = %s ORDER BY created_at DESC LIMIT 1",
        (citizen_id,), fetchone=True
    )
    return verification and verification[0] == 'Verified'

@citizen_bp.route('/dashboard')
@login_required
@role_required(['Citizen'])
def dashboard():
    citizen_id = session.get('citizen_id')
    ward_id = session.get('ward_id')
    
    if not citizen_id:
        flash("Citizen profile details not found. Please contact administration.", "danger")
        return redirect(url_for('public.index'))
        
    # 1. Fetch Citizen details
    citizen_info = execute_query(
        "SELECT c.id, c.first_name, c.last_name, c.gender, c.dob, c.phone, c.address, w.ward_name, w.ward_number, c.income_level, c.education, c.occupation "
        "FROM citizens c JOIN wards w ON c.ward_id = w.id WHERE c.id = %s",
        (citizen_id,), fetchone=True
    )
    
    # 2. Fetch Citizen complaints
    complaints = execute_query(
        "SELECT id, category, description, status, priority, created_at, photo_path FROM complaints WHERE citizen_id = %s ORDER BY created_at DESC",
        (citizen_id,), fetchall=True
    )
    
    # 3. Fetch Ward Infrastructure Water Telemetry
    water_records = execute_query(
        "SELECT tank_capacity_liters, current_water_level_liters, supply_duration_hours, water_quality_index, status "
        "FROM water_supply WHERE ward_id = %s ORDER BY supply_date DESC LIMIT 1",
        (ward_id,), fetchall=True
    )
    
    # Calculate water level percentage
    water_telemetry = None
    if water_records:
        cap, lvl, dur, qual, stat = water_records[0]
        fill_pct = round((lvl / cap) * 100, 1) if cap > 0 else 0
        
        # Use ML fallback prediction for shortage risk display
        from app.config import Config
        import random
        # Assume 30C default for citizen local dashboard display
        temp = 32.0
        # Get ward population
        ward_pop = execute_query("SELECT population FROM wards WHERE id = %s", (ward_id,), fetchone=True)
        pop = ward_pop[0] if ward_pop else 1000
        
        shortage_code = predict_water_shortage(ward_id, cap, lvl, dur, pop, temp, qual)
        shortage_risk = "High Risk" if shortage_code == 1 else "Low Risk"
        
        water_telemetry = {
            'capacity': cap,
            'level': lvl,
            'fill_percent': fill_pct,
            'duration': float(dur),
            'quality': qual,
            'status': stat,
            'shortage_risk': shortage_risk
        }
        
    # 4. Fetch notifications
    notifications = execute_query(
        "SELECT id, message, is_read, created_at FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 10",
        (session.get('user'),), fetchall=True
    )
    
    # 5. Fetch Scheme Eligibility Check
    # Age calculation
    dob_val = citizen_info[4]
    age = 30  # Default fallback age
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
    gender = citizen_info[3]
    income_level = citizen_info[9]
    occupation = citizen_info[11]
    
    all_schemes = execute_query("SELECT id, scheme_name, description, category, eligibility_criteria_json, budget FROM schemes", fetchall=True)
    eligible_schemes = []
    
    import json
    for sc in all_schemes:
        sc_id, s_name, s_desc, s_cat, criteria_json, s_budget = sc
        try:
            criteria = json.loads(criteria_json)
        except Exception:
            criteria = {}
            
        eligible = True
        # Check eligibility limits
        if 'min_age' in criteria and age < int(criteria['min_age']):
            eligible = False
        if 'max_age' in criteria and age > int(criteria['max_age']):
            eligible = False
        if 'gender' in criteria and criteria['gender'] != 'Any' and criteria['gender'] != gender:
            eligible = False
        if 'income_level' in criteria and criteria['income_level'] != 'Any' and income_level == 'APL' and criteria['income_level'] == 'BPL':
            eligible = False
        if 'occupation' in criteria and criteria['occupation'] != 'Any' and criteria['occupation'] != occupation:
            eligible = False
            
        # Check if already applied
        applied = execute_query(
            "SELECT application_status FROM beneficiaries WHERE citizen_id = %s AND scheme_id = %s",
            (citizen_id, sc_id), fetchone=True
        )
        
        status_label = applied[0] if applied else "Not Applied"
        
        eligible_schemes.append({
            'id': sc_id,
            'name': s_name,
            'description': s_desc,
            'category': s_cat,
            'budget': s_budget,
            'eligible': eligible,
            'status': status_label
        })
        
    # 6. Fetch verification status
    verification = execute_query(
        "SELECT verification_status, rejection_reason FROM citizen_verifications WHERE citizen_id = %s ORDER BY created_at DESC LIMIT 1",
        (citizen_id,), fetchone=True
    )
    verification_status = verification[0] if verification else None
    rejection_reason = verification[1] if verification else None

    return render_template(
        'citizen_dashboard.html',
        citizen=citizen_info,
        complaints=complaints,
        water=water_telemetry,
        notifications=notifications,
        schemes=eligible_schemes,
        verification_status=verification_status,
        rejection_reason=rejection_reason
    )

@citizen_bp.route('/complaint/new', methods=['POST'])
@login_required
@role_required(['Citizen'])
def register_complaint():
    citizen_id = session.get('citizen_id')
    if not citizen_id:
        flash("Citizen profile profile not found.", "danger")
        return redirect(url_for('public.index'))
        
    if not is_citizen_verified(citizen_id):
        flash("Access restricted. Your identity is not verified. Please submit documents for review.", "warning")
        return redirect(url_for('citizen.dashboard'))
        
    category = request.form.get('category')
    description = request.form.get('description')
    latitude_str = request.form.get('latitude')
    longitude_str = request.form.get('longitude')
    
    if not category or not description or not latitude_str or not longitude_str:
        flash("All fields including coordinates are required.", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    try:
        latitude = float(latitude_str)
        longitude = float(longitude_str)
    except ValueError:
        flash("Invalid location coordinates.", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    # Handle image upload
    file = request.files.get('photo')
    filename = None
    if file and file.filename != '':
        if allowed_file(file.filename):
            from app.config import Config
            # Unique file naming
            ext = file.filename.rsplit('.', 1)[1].lower()
            unique_name = f"complaint_{citizen_id}_{int(datetime.now().timestamp())}.{ext}"
            file_path = os.path.join(Config.UPLOAD_FOLDER, unique_name)
            file.save(file_path)
            filename = unique_name
        else:
            flash("Allowed image formats are PNG, JPG, JPEG, and GIF.", "danger")
            return redirect(url_for('citizen.dashboard'))
            
    # ML priority assignment
    priority = predict_complaint_priority(description)
    
    try:
        # Create complaint in DB
        complaint_id = execute_query(
            "INSERT INTO complaints (citizen_id, category, description, latitude, longitude, photo_path, status, priority) "
            "VALUES (%s, %s, %s, %s, %s, %s, 'Pending', %s)",
            (citizen_id, category, description, latitude, longitude, filename, priority),
            commit=True
        )
        
        # Log prediction result in AI_Predictions table
        import json
        pred_val_json = json.dumps({'predicted_priority': priority, 'input_length': len(description)})
        execute_query(
            "INSERT INTO ai_predictions (module_name, target_id, prediction_value_json) VALUES ('priority', %s, %s)",
            (complaint_id, pred_val_json), commit=True
        )
        
        # Add notification for Sarpanch (User 2 is seeded as Sarpanch)
        sarpanch_msg = f"New {priority} priority complaint registered for Category '{category}' by citizen."
        execute_query(
            "INSERT INTO notifications (user_id, message, notification_type) VALUES (2, %s, 'Alert')",
            (sarpanch_msg,), commit=True
        )
        
        # Send notification to self
        self_msg = f"Your complaint regarding '{category}' has been registered with predicted priority: {priority}."
        execute_query(
            "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
            (session.get('user'), self_msg), commit=True
        )
        
        flash(f"Complaint registered successfully! AI assigned priority: {priority}.", "success")
    except Exception as e:
        flash(f"Error registering complaint: {e}", "danger")
        
    return redirect(url_for('citizen.dashboard'))

@citizen_bp.route('/schemes/apply/<int:scheme_id>')
@login_required
@role_required(['Citizen'])
def apply_scheme(scheme_id):
    citizen_id = session.get('citizen_id')
    if not is_citizen_verified(citizen_id):
        flash("Access restricted. Your identity is not verified. Please submit documents for review.", "warning")
        return redirect(url_for('citizen.dashboard'))
    
    # Check if already applied
    existing = execute_query(
        "SELECT id FROM beneficiaries WHERE citizen_id = %s AND scheme_id = %s",
        (citizen_id, scheme_id), fetchone=True
    )
    if existing:
        flash("You have already applied for this scheme.", "warning")
        return redirect(url_for('citizen.dashboard'))
        
    try:
        today_date = datetime.now().strftime("%Y-%m-%d")
        execute_query(
            "INSERT INTO beneficiaries (citizen_id, scheme_id, application_status, applied_date) VALUES (%s, %s, 'Applied', %s)",
            (citizen_id, scheme_id, today_date), commit=True
        )
        
        # Notify Sarpanch for scheme request
        scheme_name = execute_query("SELECT scheme_name FROM schemes WHERE id = %s", (scheme_id,), fetchone=True)
        s_name = scheme_name[0] if scheme_name else "Welfare Scheme"
        execute_query(
            "INSERT INTO notifications (user_id, message, notification_type) VALUES (2, %s, 'Normal')",
            (f"New scheme application received for '{s_name}' from citizen.",), commit=True
        )
        
        flash("Application submitted successfully! Awaiting Sarpanch approval.", "success")
    except Exception as e:
        flash(f"Error applying for scheme: {e}", "danger")
        
    return redirect(url_for('citizen.dashboard'))

@citizen_bp.route('/notifications/read/<int:notif_id>')
@login_required
def mark_read(notif_id):
    execute_query("UPDATE notifications SET is_read = 1 WHERE id = %s AND user_id = %s", (notif_id, session.get('user')), commit=True)
    return redirect(request.referrer or url_for('citizen.dashboard'))

@citizen_bp.route('/verification/upload', methods=['POST'])
@login_required
@role_required(['Citizen'])
def upload_verification():
    citizen_id = session.get('citizen_id')
    if not citizen_id:
        flash("Citizen profile not found.", "danger")
        return redirect(url_for('public.index'))
        
    # Check if already verified
    verification = execute_query(
        "SELECT verification_status FROM citizen_verifications WHERE citizen_id = %s ORDER BY created_at DESC LIMIT 1",
        (citizen_id,), fetchone=True
    )
    status = verification[0] if verification else None
    if status == 'Verified':
        flash("Your account is already verified.", "info")
        return redirect(url_for('citizen.dashboard'))
        
    aadhaar_number = request.form.get('aadhaar_number')
    pan_number = request.form.get('pan_number')
    government_id_type = request.form.get('government_id_type')
    government_id_number = request.form.get('government_id_number')
    
    if not aadhaar_number or not government_id_type or not government_id_number:
        flash("Aadhaar Number, Government ID Type, and Government ID Number are required.", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    # Process files
    aadhaar_file = request.files.get('aadhaar_file')
    pan_file = request.files.get('pan_file')
    government_id_file = request.files.get('government_id_file')
    
    if not aadhaar_file or aadhaar_file.filename == '':
        flash("Aadhaar Card document is required.", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    if not government_id_file or government_id_file.filename == '':
        flash("Government-issued ID document is required.", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    # Helper to check file size and extension
    def validate_file(file, required=True):
        if not file or file.filename == '':
            return None if not required else "File is missing."
        if not allowed_doc_file(file.filename):
            return "Invalid file extension. Only PDF, PNG, JPG, and JPEG are allowed."
        # Check size (max 2MB)
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        if size > 2 * 1024 * 1024:
            return "File size exceeds 2MB limit."
        return None
        
    err = validate_file(aadhaar_file, True)
    if err:
        flash(f"Aadhaar file error: {err}", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    if pan_file and pan_file.filename != '':
        err = validate_file(pan_file, False)
        if err:
            flash(f"PAN file error: {err}", "danger")
            return redirect(url_for('citizen.dashboard'))
            
    err = validate_file(government_id_file, True)
    if err:
        flash(f"Govt ID file error: {err}", "danger")
        return redirect(url_for('citizen.dashboard'))
        
    # Save files
    from flask import current_app
    doc_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'documents')
    os.makedirs(doc_folder, exist_ok=True)
    
    # Generate secure, unique file names
    ts = int(datetime.now().timestamp())
    
    ext = aadhaar_file.filename.rsplit('.', 1)[1].lower()
    aadhaar_name = secure_filename(f"aadhaar_{citizen_id}_{ts}.{ext}")
    aadhaar_file.save(os.path.join(doc_folder, aadhaar_name))
    
    pan_name = None
    if pan_file and pan_file.filename != '':
        ext = pan_file.filename.rsplit('.', 1)[1].lower()
        pan_name = secure_filename(f"pan_{citizen_id}_{ts}.{ext}")
        pan_file.save(os.path.join(doc_folder, pan_name))
        
    ext = government_id_file.filename.rsplit('.', 1)[1].lower()
    gov_name = secure_filename(f"gov_{citizen_id}_{ts}.{ext}")
    government_id_file.save(os.path.join(doc_folder, gov_name))
    
    try:
        execute_query(
            "INSERT INTO citizen_verifications (citizen_id, aadhaar_number, aadhaar_file, pan_number, pan_file, government_id_type, government_id_number, government_id_file, verification_status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Pending')",
            (citizen_id, aadhaar_number, f"documents/{aadhaar_name}", pan_number, f"documents/{pan_name}" if pan_name else None, government_id_type, government_id_number, f"documents/{gov_name}"),
            commit=True
        )
        flash("Verification documents uploaded successfully. Administrator will review shortly.", "success")
    except Exception as e:
        flash(f"Error saving verification details: {e}", "danger")
        
    return redirect(url_for('citizen.dashboard'))
