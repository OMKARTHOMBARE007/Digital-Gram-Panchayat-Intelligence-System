import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
from itsdangerous import URLSafeTimedSerializer

def generate_otp():
    """Generate a random 6-digit numeric OTP code."""
    return f"{random.randint(100000, 999999)}"

def send_otp_email(to_email, otp_code):
    """Format and send the OTP verification email via SMTP with console log fallback."""
    server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    port = current_app.config.get('MAIL_PORT', 587)
    username = current_app.config.get('MAIL_USERNAME')
    password = current_app.config.get('MAIL_PASSWORD')
    sender = current_app.config.get('MAIL_DEFAULT_SENDER', 'dgpis@village.gov.in')
    use_tls = current_app.config.get('MAIL_USE_TLS', True)

    body = f"""Dear User,

Your verification code is:

{otp_code}

This code is valid for 5 minutes.

Digital Gram Panchayat Intelligence System (DGPIS)"""

    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = to_email
    msg['Subject'] = "DGPIS Email Verification"
    msg.attach(MIMEText(body, 'plain'))

    # Output to console log for simulated verification auditing
    print("\n" + "="*60)
    print(f"[SIMULATED EMAIL] To: {to_email}")
    print(f"[SIMULATED EMAIL] Subject: DGPIS Email Verification")
    print(f"[SIMULATED EMAIL] Body:\n{body}")
    print("="*60 + "\n")

    try:
        # Check if default credentials have been overwritten with real credentials
        if username and password and "dgpis_mail_app_password" not in password and username != 'notifications.dgpis@gmail.com':
            smtp = smtplib.SMTP(server, port, timeout=5)
            if use_tls:
                smtp.starttls()
            smtp.login(username, password)
            smtp.sendmail(sender, to_email, msg.as_string())
            smtp.quit()
            print(f"SMTP: Verification code successfully sent to {to_email}")
            return True
        else:
            print("SMTP: Using console simulation fallback (credentials not configured).")
            return True
    except Exception as e:
        print(f"SMTP Error: Failed to send email via SMTP ({e}). Fallback to console log successful.")
        return False

def generate_reset_token(email):
    """Generate a secure cryptographically timed password reset token."""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='password-reset-salt')

def verify_reset_token(token, expiration=900):
    """Verify the secure password reset token. Returns the email if valid, else None."""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt='password-reset-salt',
            max_age=expiration
        )
        return email
    except Exception:
        return None

def send_password_reset_email(to_email, reset_link):
    """Format and send the password reset email via SMTP using Gmail."""
    server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    port = current_app.config.get('MAIL_PORT', 587)
    username = current_app.config.get('MAIL_USERNAME')
    password = current_app.config.get('MAIL_PASSWORD')
    sender = current_app.config.get('MAIL_DEFAULT_SENDER', 'dgpis@village.gov.in')
    use_tls = current_app.config.get('MAIL_USE_TLS', True)

    body = f"""Hello User,

A password reset request was received for your account.

Click the link below to reset your password:

{reset_link}

This link expires in 15 minutes.

If you did not request a password reset, ignore this email."""

    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = to_email
    msg['Subject'] = "DGPIS Password Reset Request"
    msg.attach(MIMEText(body, 'plain'))

    try:
        if username and password:
            smtp = smtplib.SMTP(server, port, timeout=5)
            if use_tls:
                smtp.starttls()
            smtp.login(username, password)
            smtp.sendmail(sender, to_email, msg.as_string())
            smtp.quit()
            print(f"SMTP: Password reset email successfully sent to {to_email}")
            return True
        else:
            print("SMTP Error: SMTP credentials not configured.")
            return False
    except Exception as e:
        print(f"SMTP Error: Failed to send password reset email via SMTP ({e})")
        return False

