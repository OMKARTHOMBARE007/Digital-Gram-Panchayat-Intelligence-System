from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
from app.models import execute_query
from app.services.email_service import (
    generate_otp, send_otp_email, generate_reset_token,
    verify_reset_token, send_password_reset_email
)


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
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = execute_query(
            "SELECT id, username, password_hash, email, role, email_verified FROM users WHERE email = %s",
            (email,), fetchone=True
        )
        
        if user and check_password_hash(user[2], password):
            if not user[5]:  # email_verified == 0
                # Invalidate older OTPs first
                execute_query(
                    "UPDATE email_otps SET is_verified = 1 WHERE user_id = %s AND is_verified = 0",
                    (user[0],), commit=True
                )
                
                # Generate new OTP, save it and redirect to verify-otp
                otp_code = generate_otp()
                expires_at = (datetime.utcnow() + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
                execute_query(
                    "INSERT INTO email_otps (user_id, email, otp_code, expires_at) VALUES (%s, %s, %s, %s)",
                    (user[0], user[3], otp_code, expires_at), commit=True
                )
                
                # Debug Logging
                print(f"[OTP DEBUG] Generated OTP: {otp_code} for user_id: {user[0]}")
                print(f"[OTP DEBUG] Created Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
                print(f"[OTP DEBUG] Expiry Time: {expires_at} UTC")
                
                send_otp_email(user[3], otp_code)
                
                session['pending_otp_user_id'] = user[0]
                session['pending_otp_email'] = user[3]
                
                flash('Email Verification Required. We have sent a new verification code to your email.', 'warning')
                return redirect(url_for('auth.verify_otp'))
                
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
            flash('Invalid email or password.', 'danger')
            
    # Fetch wards list for registration form in case they switch tabs
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
    return render_template('login.html', wards=wards)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect(url_for('public.index'))
        
    # Fetch wards list for registration form
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True)
    if not wards:
        wards = []
        
    if request.method == 'POST':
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
        existing_user = execute_query("SELECT id FROM users WHERE email = %s", (email,), fetchone=True)
        if existing_user:
            flash('Email already registered.', 'danger')
            return render_template('login.html', active_tab='register', wards=wards)
            
        try:
            # Generate unique username from email
            base_username = email.split('@')[0]
            username = base_username
            counter = 1
            while True:
                existing_uname = execute_query("SELECT id FROM users WHERE username = %s", (username,), fetchone=True)
                if not existing_uname:
                    break
                username = f"{base_username}_{counter}"
                counter += 1

            # Create user login entry (email_verified defaults to 0)
            hashed_pwd = generate_password_hash(password)
            user_id = execute_query(
                "INSERT INTO users (username, password_hash, email, role, email_verified) VALUES (%s, %s, %s, 'Citizen', 0)",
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
                (user_id, f"Welcome to DGPIS, {first_name}! Your citizen profile is successfully set up."),
                commit=True
            )
            
            # Generate and send verification OTP
            otp_code = generate_otp()
            expires_at = (datetime.utcnow() + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
            
            # Invalidate older OTPs first
            execute_query(
                "UPDATE email_otps SET is_verified = 1 WHERE user_id = %s AND is_verified = 0",
                (user_id,), commit=True
            )
            
            execute_query(
                "INSERT INTO email_otps (user_id, email, otp_code, expires_at) VALUES (%s, %s, %s, %s)",
                (user_id, email, otp_code, expires_at), commit=True
            )
            
            # Debug Logging
            print(f"[OTP DEBUG] Generated OTP: {otp_code} for user_id: {user_id}")
            print(f"[OTP DEBUG] Created Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
            print(f"[OTP DEBUG] Expiry Time: {expires_at} UTC")
            
            send_otp_email(email, otp_code)
            
            # Store in session for OTP verification screen access
            session['pending_otp_user_id'] = user_id
            session['pending_otp_email'] = email
            
            flash('Registration successful! Please enter the 6-digit OTP code sent to your email to verify your account.', 'info')
            return redirect(url_for('auth.verify_otp'))
            
        except Exception as e:
            flash(f"Error during registration: {e}", 'danger')
            
    return render_template('login.html', active_tab='register', wards=wards)

@auth_bp.route('/verify-email/<int:user_id>')
def verify_email(user_id):
    user = execute_query("SELECT id FROM users WHERE id = %s", (user_id,), fetchone=True)
    if not user:
        flash("Invalid or expired verification link.", "danger")
        return redirect(url_for('auth.login'))
        
    execute_query("UPDATE users SET email_verified = 1 WHERE id = %s", (user_id,), commit=True)
    execute_query("UPDATE email_otps SET is_verified = 1 WHERE user_id = %s", (user_id,), commit=True)
    
    execute_query(
        "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
        (user_id, "Your email address has been successfully verified."),
        commit=True
    )
    
    flash("Email verified successfully! You can now log in.", "success")
    return redirect(url_for('auth.login'))

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = execute_query("SELECT id, email FROM users WHERE email = %s", (email,), fetchone=True)
        if user:
            token = generate_reset_token(user[1])
            reset_link = url_for('auth.reset_password', token=token, _external=True)
            send_password_reset_email(user[1], reset_link)
        
        flash("If the email exists, a password reset link has been sent to the registered email address.", "success")
        return redirect(url_for('auth.login'))
        
    # Fetch wards list just in case needed by template
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
    return render_template('login.html', active_tab='forgot_password', wards=wards)

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = verify_reset_token(token, expiration=900)  # 15 minutes is 900 seconds
    if not email:
        flash("The password reset link is invalid or has expired.", "danger")
        return redirect(url_for('auth.login'))
        
    user = execute_query("SELECT id FROM users WHERE email = %s", (email,), fetchone=True)
    if not user:
        flash("User does not exist.", "danger")
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not new_password or not confirm_password:
            flash("Please fill in all fields.", "danger")
            wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
            return render_template('login.html', active_tab='reset_password', token=token, wards=wards)
            
        if new_password != confirm_password:
            flash("Passwords do not match.", "danger")
            wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
            return render_template('login.html', active_tab='reset_password', token=token, wards=wards)
            
        hashed_pwd = generate_password_hash(new_password)
        execute_query("UPDATE users SET password_hash = %s WHERE id = %s", (hashed_pwd, user[0]), commit=True)
        flash("Password reset successful! Please login with your new password.", "success")
        return redirect(url_for('auth.login'))
        
    # Fetch wards list just in case needed by template
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
    return render_template('login.html', active_tab='reset_password', token=token, wards=wards)


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('public.index'))

@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'user' in session:
        return redirect(url_for('public.index'))
        
    pending_user_id = session.get('pending_otp_user_id')
    pending_email = session.get('pending_otp_email')
    
    if not pending_user_id or not pending_email:
        flash('No pending OTP verification session found. Please log in or register.', 'warning')
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        entered_otp = request.form.get('otp_code')
        if not entered_otp:
            flash('Please enter the 6-digit verification code.', 'danger')
            return redirect(url_for('auth.verify_otp'))
            
        # Retrieve the latest unverified OTP code
        otp_record = execute_query(
            "SELECT otp_id, otp_code, expires_at, attempts, is_verified FROM email_otps "
            "WHERE user_id = %s AND is_verified = 0 ORDER BY otp_id DESC LIMIT 1",
            (pending_user_id,), fetchone=True
        )
        
        if not otp_record:
            flash('No active OTP found. Please click resend to generate a new verification code.', 'danger')
            return redirect(url_for('auth.verify_otp'))
            
        otp_id, actual_code, expires_at_str, attempts, is_verified = otp_record
        
        # Check attempts
        if attempts >= 3:
            flash('Maximum verification attempts (3) exceeded. Please generate a new code.', 'danger')
            return redirect(url_for('auth.verify_otp'))
            
        # Parse and compare expiry time
        try:
            if isinstance(expires_at_str, str):
                expires_at = datetime.strptime(expires_at_str, '%Y-%m-%d %H:%M:%S')
            else:
                expires_at = expires_at_str
        except Exception:
            expires_at = datetime.utcnow() + timedelta(minutes=5)
            
        print("Current Time:", datetime.utcnow())
        print("OTP Expiry:", expires_at)
        
        otp_expired = datetime.utcnow() > expires_at
        
        # Additional verbose debug logging
        print(f"[OTP DEBUG] Verification attempt details:")
        print(f"  - Entered OTP: '{entered_otp}', Actual OTP: '{actual_code}'")
        print(f"  - Expiry status: {otp_expired}")
        print(f"  - Attempt number: {attempts + 1}/3")
        
        if otp_expired:
            print("[OTP DEBUG] Status: Verification Failed - Code expired.")
            flash('The verification code has expired. Please click resend for a new code.', 'danger')
            return redirect(url_for('auth.verify_otp'))
            
        # Verify match
        if entered_otp.strip() == actual_code:
            print("[OTP DEBUG] Status: Verification Success.")
            # Update verification status in DB
            execute_query(
                "UPDATE email_otps SET is_verified = 1 WHERE otp_id = %s",
                (otp_id,), commit=True
            )
            execute_query(
                "UPDATE users SET email_verified = 1 WHERE id = %s",
                (pending_user_id,), commit=True
            )
            
            # Add notification
            execute_query(
                "INSERT INTO notifications (user_id, message, notification_type) VALUES (%s, %s, 'Normal')",
                (pending_user_id, "Your email address has been successfully verified using OTP."),
                commit=True
            )
            
            # Clear pending context from session
            session.pop('pending_otp_user_id', None)
            session.pop('pending_otp_email', None)
            
            flash('Email verified successfully! You can now log in to the portal.', 'success')
            return redirect(url_for('auth.login'))
        else:
            new_attempts = attempts + 1
            execute_query(
                "UPDATE email_otps SET attempts = %s WHERE otp_id = %s",
                (new_attempts, otp_id), commit=True
            )
            
            remaining = 3 - new_attempts
            print(f"[OTP DEBUG] Status: Verification Failed - Incorrect code. Remaining attempts: {remaining}")
            if remaining <= 0:
                flash('Incorrect code. Maximum attempts exceeded. Please request a new code.', 'danger')
            else:
                flash(f'Incorrect verification code. You have {remaining} attempts remaining.', 'danger')
                
            return redirect(url_for('auth.verify_otp'))
            
    # GET Request: Fetch remaining seconds for timer
    remaining_seconds = 0
    otp_record = execute_query(
        "SELECT expires_at FROM email_otps "
        "WHERE user_id = %s AND is_verified = 0 ORDER BY otp_id DESC LIMIT 1",
        (pending_user_id,), fetchone=True
    )
    if otp_record:
        expires_at_str = otp_record[0]
        try:
            if isinstance(expires_at_str, str):
                expires_at = datetime.strptime(expires_at_str, '%Y-%m-%d %H:%M:%S')
            else:
                expires_at = expires_at_str
            now = datetime.utcnow()
            remaining_seconds = max(0, int((expires_at - now).total_seconds()))
        except Exception as e:
            print(f"[OTP DEBUG] Error calculating remaining seconds: {e}")
            remaining_seconds = 300
            
    # Fetch wards list just in case needed by the base template configuration
    wards = execute_query("SELECT id, ward_number, ward_name FROM wards", fetchall=True) or []
    return render_template('login.html', active_tab='verify_otp', pending_email=pending_email, wards=wards, remaining_seconds=remaining_seconds)

@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    pending_user_id = session.get('pending_otp_user_id')
    pending_email = session.get('pending_otp_email')
    
    if not pending_user_id or not pending_email:
        flash('Session expired. Please log in or register again.', 'warning')
        return redirect(url_for('auth.login'))
        
    # Invalidate older OTPs first
    execute_query(
        "UPDATE email_otps SET is_verified = 1 WHERE user_id = %s AND is_verified = 0",
        (pending_user_id,), commit=True
    )
    
    # Generate new OTP code
    otp_code = generate_otp()
    expires_at = (datetime.utcnow() + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
    
    # Store new code
    execute_query(
        "INSERT INTO email_otps (user_id, email, otp_code, expires_at) VALUES (%s, %s, %s, %s)",
        (pending_user_id, pending_email, otp_code, expires_at), commit=True
    )
    
    # Debug Logging
    print(f"[OTP DEBUG] Generated Resend OTP: {otp_code} for user_id: {pending_user_id}")
    print(f"[OTP DEBUG] Created Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"[OTP DEBUG] Expiry Time: {expires_at} UTC")
    
    # Send mail
    send_otp_email(pending_email, otp_code)
    
    flash('A new 6-digit verification code has been sent to your email.', 'info')
    return redirect(url_for('auth.verify_otp'))
