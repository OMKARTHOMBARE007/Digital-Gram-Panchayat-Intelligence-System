import subprocess
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from app.models import execute_query
from app.routes.auth import login_required, role_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
@role_required(['Admin'])
def dashboard():
    # Fetch all users
    users = execute_query(
        "SELECT u.id, u.username, u.email, u.role, u.created_at, u.email_verified, "
        "(SELECT eo.created_at FROM email_otps eo WHERE eo.user_id = u.id AND eo.is_verified = 1 ORDER BY eo.created_at DESC LIMIT 1) as verify_date "
        "FROM users u ORDER BY u.role, u.username", fetchall=True
    )
    
    # Fetch all citizens
    citizens = execute_query(
        "SELECT c.id, c.first_name, c.last_name, c.gender, c.phone, c.income_level, w.ward_name, u.username "
        "FROM citizens c "
        "JOIN wards w ON c.ward_id = w.id "
        "LEFT JOIN users u ON c.user_id = u.id "
        "ORDER BY c.first_name", fetchall=True
    )
    
    # Fetch wards
    wards = execute_query("SELECT id, ward_number, ward_name, population, area_sq_km FROM wards ORDER BY ward_number", fetchall=True)
    
    # Fetch schemes
    schemes = execute_query("SELECT id, scheme_name, description, category, eligibility_criteria_json, budget, launch_date FROM schemes ORDER BY launch_date DESC", fetchall=True)
    
    # Fetch predictions history
    predictions = execute_query(
        "SELECT id, module_name, target_id, prediction_value_json, prediction_date FROM ai_predictions ORDER BY prediction_date DESC LIMIT 15",
        fetchall=True
    )

    # Fetch verification metrics
    pending_count = execute_query("SELECT COUNT(*) FROM citizen_verifications WHERE verification_status = 'Pending'", fetchone=True)[0]
    verified_count = execute_query("SELECT COUNT(*) FROM citizen_verifications WHERE verification_status = 'Verified'", fetchone=True)[0]
    rejected_count = execute_query("SELECT COUNT(*) FROM citizen_verifications WHERE verification_status = 'Rejected'", fetchone=True)[0]
    
    # Fetch all verification requests
    verifications = execute_query(
        "SELECT cv.verification_id, c.first_name, c.last_name, cv.aadhaar_number, cv.aadhaar_file, cv.pan_number, cv.pan_file, cv.government_id_type, cv.government_id_number, cv.government_id_file, cv.verification_status, cv.created_at, cv.rejection_reason "
        "FROM citizen_verifications cv "
        "JOIN citizens c ON cv.citizen_id = c.id "
        "ORDER BY cv.created_at DESC", fetchall=True
    )
    
    return render_template(
        'admin_dashboard.html',
        users=users,
        citizens=citizens,
        wards=wards,
        schemes=schemes,
        predictions=predictions,
        verifications=verifications,
        verification_metrics={'pending': pending_count, 'verified': verified_count, 'rejected': rejected_count}
    )

@admin_bp.route('/user/add', methods=['POST'])
@login_required
@role_required(['Admin'])
def add_user():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')
    
    if not username or not email or not password or not role:
        flash("All fields are required.", "danger")
        return redirect(url_for('admin.dashboard'))
        
    try:
        # Hashing
        hashed = generate_password_hash(password)
        execute_query(
            "INSERT INTO users (username, password_hash, email, role) VALUES (%s, %s, %s, %s)",
            (username, hashed, email, role), commit=True
        )
        flash(f"User '{username}' created successfully.", "success")
    except Exception as e:
        flash(f"Error creating user: {e}", "danger")
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/user/delete/<int:u_id>', methods=['POST'])
@login_required
@role_required(['Admin'])
def delete_user(u_id):
    if u_id == session.get('user'):
        flash("Cannot delete your own active administrator profile.", "danger")
        return redirect(url_for('admin.dashboard'))
        
    try:
        execute_query("DELETE FROM users WHERE id = %s", (u_id,), commit=True)
        flash("User deleted successfully.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/citizen/add', methods=['POST'])
@login_required
@role_required(['Admin'])
def add_citizen():
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    gender = request.form.get('gender')
    dob = request.form.get('dob')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')
    ward_id = request.form.get('ward_id')
    income = request.form.get('income_level', 'APL')
    education = request.form.get('education', 'None')
    occupation = request.form.get('occupation', 'Agriculture')
    
    try:
        cit_id = execute_query(
            "INSERT INTO citizens (first_name, last_name, gender, dob, phone, email, address, ward_id, income_level, education, occupation) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (first_name, last_name, gender, dob, phone, email, address, ward_id, income, education, occupation),
            commit=True
        )
        # Auto set self as family head
        execute_query("UPDATE citizens SET family_head_id = %s WHERE id = %s", (cit_id, cit_id), commit=True)
        flash("Citizen profile added successfully.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/citizen/delete/<int:c_id>', methods=['POST'])
@login_required
@role_required(['Admin'])
def delete_citizen(c_id):
    try:
        # Delete user linked to this citizen if any
        user_id = execute_query("SELECT user_id FROM citizens WHERE id = %s", (c_id,), fetchone=True)
        execute_query("DELETE FROM citizens WHERE id = %s", (c_id,), commit=True)
        if user_id and user_id[0]:
            execute_query("DELETE FROM users WHERE id = %s", (user_id[0],), commit=True)
        flash("Citizen profile and associated logins deleted.", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/scheme/add', methods=['POST'])
@login_required
@role_required(['Admin'])
def add_scheme():
    name = request.form.get('scheme_name')
    desc = request.form.get('description')
    category = request.form.get('category')
    budget = request.form.get('budget', 0.0)
    launch_date = request.form.get('launch_date')
    
    # Eligibility rules
    min_age = request.form.get('min_age', '18')
    gender = request.form.get('eligibility_gender', 'Any')
    income = request.form.get('eligibility_income', 'Any')
    occupation = request.form.get('eligibility_occupation', 'Any')
    
    import json
    criteria_dict = {}
    if min_age: criteria_dict['min_age'] = int(min_age)
    if gender != 'Any': criteria_dict['gender'] = gender
    if income != 'Any': criteria_dict['income_level'] = income
    if occupation != 'Any': criteria_dict['occupation'] = occupation
    
    criteria_json = json.dumps(criteria_dict)
    
    try:
        execute_query(
            "INSERT INTO schemes (scheme_name, description, category, eligibility_criteria_json, budget, launch_date) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (name, desc, category, criteria_json, budget, launch_date), commit=True
        )
        flash(f"Scheme '{name}' published successfully.", "success")
    except Exception as e:
        flash(f"Error creating scheme: {e}", "danger")
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/ml/retrain', methods=['POST'])
@login_required
@role_required(['Admin'])
def retrain_models():
    """
    Retrain the underlying machine learning pickle models.
    Calls python shell scripts.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    priority_script = os.path.join(base_dir, 'ml_models', 'train_priority.py')
    water_script = os.path.join(base_dir, 'ml_models', 'train_water.py')
    
    try:
        # Trigger python processes
        p1 = subprocess.run(['python', priority_script], capture_output=True, text=True, check=True)
        p2 = subprocess.run(['python', water_script], capture_output=True, text=True, check=True)
        
        flash("Machine Learning models retrained successfully! Saved updated weights.", "success")
        print(f"ML priority output: {p1.stdout}")
        print(f"ML water output: {p2.stdout}")
    except Exception as e:
        flash(f"ML retrain failed: {e}", "danger")
        print(f"ML retrain error: {e}")
        
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/verifications/review/<int:v_id>/<string:action>', methods=['POST'])
@login_required
@role_required(['Admin'])
def review_verification(v_id, action):
    from datetime import datetime
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    admin_user_id = session.get('user')
    
    if action == 'approve':
        try:
            execute_query(
                "UPDATE citizen_verifications SET verification_status = 'Verified', verified_by = %s, verified_date = %s, rejection_reason = NULL WHERE verification_id = %s",
                (admin_user_id, now_str, v_id), commit=True
            )
            # Find the user_id for citizen linked to this verification
            citizen_data = execute_query(
                "SELECT c.user_id, c.first_name FROM citizen_verifications cv JOIN citizens c ON cv.citizen_id = c.id WHERE cv.verification_id = %s",
                (v_id,), fetchone=True
            )
            if citizen_data and citizen_data[0]:
                user_id = citizen_data[0]
                first_name = citizen_data[1]
                execute_query(
                    "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
                    (user_id, f"Hello {first_name}, your identity verification request has been APPROVED by the administrators. All portal features are now fully unlocked!"),
                    commit=True
                )
            flash("Verification approved successfully.", "success")
        except Exception as e:
            flash(f"Error approving verification: {e}", "danger")
            
    elif action == 'reject':
        rejection_reason = request.form.get('rejection_reason', 'Uploaded documents were unclear or invalid.')
        try:
            execute_query(
                "UPDATE citizen_verifications SET verification_status = 'Rejected', verified_by = %s, verified_date = %s, rejection_reason = %s WHERE verification_id = %s",
                (admin_user_id, now_str, rejection_reason, v_id), commit=True
            )
            citizen_data = execute_query(
                "SELECT c.user_id, c.first_name FROM citizen_verifications cv JOIN citizens c ON cv.citizen_id = c.id WHERE cv.verification_id = %s",
                (v_id,), fetchone=True
            )
            if citizen_data and citizen_data[0]:
                user_id = citizen_data[0]
                first_name = citizen_data[1]
                execute_query(
                    "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Alert')",
                    (user_id, f"Hello {first_name}, your identity verification request was REJECTED. Reason: {rejection_reason}. Please re-upload valid documents."),
                    commit=True
                )
            flash("Verification request rejected.", "info")
        except Exception as e:
            flash(f"Error rejecting verification: {e}", "danger")
            
    return redirect(url_for('admin.dashboard'))
