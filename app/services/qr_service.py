import urllib.parse
from flask import url_for, request
from app.models import execute_query

def generate_citizen_qr_url(citizen_id):
    """
    Generate a secure verification link for the citizen QR ID card.
    Saves verification tokens to the database.
    """
    # Check if token already exists
    existing = execute_query("SELECT qr_token FROM citizen_qr_tokens WHERE citizen_id = %s", (citizen_id,), fetchone=True)
    
    if existing:
        token = existing[0]
    else:
        # Create a unique verification hash token
        import hashlib
        import time
        token = hashlib.sha256(f"cit_{citizen_id}_{time.time()}".encode()).hexdigest()[:16]
        
        try:
            execute_query(
                "INSERT INTO citizen_qr_tokens (citizen_id, qr_token) VALUES (%s, %s)",
                (citizen_id, token), commit=True
            )
        except Exception as e:
            print(f"QR Token creation error: {e}")
            
    # Construct complete verification URL pointing to the verification API
    # Fallback to local URL path if request context is not fully loaded
    try:
        base_url = request.host_url
    except Exception:
        base_url = "http://localhost:5000/"
        
    verify_url = f"{base_url}api/citizen/verify/{token}"
    
    # Return QR code rendering API URL using public qr server
    encoded_url = urllib.parse.quote_plus(verify_url)
    qr_image_url = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={encoded_url}"
    
    return verify_url, qr_image_url
