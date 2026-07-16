from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from app.models import execute_query

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if session.get('role') not in roles:
                flash('Unauthorized access! You do not have permission to view this page.', 'danger')
                # Redirect to respective dashboard
                role = session.get('role')
                if role == 'Admin':
                    return redirect(url_for('admin.dashboard'))
                elif role == 'Sarpanch':
                    return redirect(url_for('sarpanch.dashboard'))
                elif role == 'Gramsevak':
                    return redirect(url_for('gramsevak.dashboard'))
                else:
                    return redirect(url_for('citizen.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('public.index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = execute_query(
            "SELECT id, username, password_hash, email, role FROM users WHERE username = %s",
            (username,), fetchone=True
        )
        
        if user and check_password_hash(user[2], password):
            session['user'] = user[0]
            session['username'] = user[1]
            session['role'] = user[4]
            session['email'] = user[3]
            
            # If citizen, fetch citizen_id and store in session
            if user[4] == 'Citizen':
                citizen = execute_query(
                    "SELECT id, first_name, last_name, ward_id FROM citizens WHERE user_id = %s",
                    (user[0],), fetchone=True
                )
                if citizen:
                    session['citizen_id'] = citizen[0]
                    session['citizen_name'] = f"{citizen[1]} {citizen[2]}"
                    session['ward_id'] = citizen[3]
                else:
                    session['citizen_id'] = None
                    session['ward_id'] = None
                    
            flash(f"Welcome back, {user[1]}! Logged in as {user[4]}.", 'success')
            
            # Redirect to respective dashboard
            if user[4] == 'Admin':
                return redirect(url_for('admin.dashboard'))
            elif user[4] == 'Sarpanch':
                return redirect(url_for('sarpanch.dashboard'))
            elif user[4] == 'Gramsevak':
                return redirect(url_for('gramsevak.dashboard'))
            else:
                return redirect(url_for('citizen.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect(url_for('public.index'))
        
    # Fetch wards list for registration form
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True)
    if not wards:
        # Fallback if db not seeded
        wards = []
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        gender = request.form.get('gender')
        dob = request.form.get('dob')
        phone = request.form.get('phone')
        address = request.form.get('address')
        ward_id = request.form.get('ward_id')
        income_level = request.form.get('income_level', 'APL')
        education = request.form.get('education', 'None')
        occupation = request.form.get('occupation', 'Agriculture')
        
        # Validation checks
        existing_user = execute_query("SELECT id FROM users WHERE username = %s OR email = %s", (username, email), fetchone=True)
        if existing_user:
            flash('Username or Email already registered.', 'danger')
            return render_template('login.html', active_tab='register', wards=wards)
            
        try:
            # Create user login entry
            hashed_pwd = generate_password_hash(password)
            user_id = execute_query(
                "INSERT INTO users (username, password_hash, email, role) VALUES (%s, %s, %s, 'Citizen')",
                (username, hashed_pwd, email), commit=True
            )
            
            # Create citizen profile
            citizen_id = execute_query(
                "INSERT INTO citizens (user_id, first_name, last_name, gender, dob, phone, email, address, ward_id, income_level, education, occupation) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (user_id, first_name, last_name, gender, dob, phone, email, address, ward_id, income_level, education, occupation), commit=True
            )
            
            # Auto set family head as self for new self-registered citizens
            execute_query(
                "UPDATE citizens SET family_head_id = %s WHERE id = %s",
                (citizen_id, citizen_id), commit=True
            )
            
            # System notification for registration
            execute_query(
                "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
                (user_id, f"Welcome to DGPIS, {first_name}! Your citizen profile is successfully set up.", 'Normal'),
                commit=True
            )
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            flash(f"Error during registration: {e}", 'danger')
            
    return render_template('login.html', active_tab='register', wards=wards)

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('public.index'))
