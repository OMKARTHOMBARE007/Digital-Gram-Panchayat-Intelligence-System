from flask import Blueprint, render_template, session, redirect, url_for
from app.models import get_db_connection

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def index():
    # If user is logged in, redirect them to their respective dashboard
    if 'user' in session:
        role = session.get('role')
        if role == 'Admin':
            return redirect(url_for('admin.dashboard'))
        elif role == 'Sarpanch':
            return redirect(url_for('sarpanch.dashboard'))
        elif role == 'Gramsevak':
            return redirect(url_for('gramsevak.dashboard'))
        elif role == 'Citizen':
            return redirect(url_for('citizen.dashboard'))
            
    # Fetch general public statistics and recent notifications
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {
        'total_citizens': 0,
        'total_wards': 0,
        'resolved_complaints': 0,
        'active_schemes': 0,
        'average_vdi': 0.0
    }
    notifications = []
    
    try:
        # Citizens
        cursor.execute("SELECT COUNT(*) FROM citizens")
        stats['total_citizens'] = cursor.fetchone()[0]
        
        # Wards
        cursor.execute("SELECT COUNT(*) FROM wards")
        stats['total_wards'] = cursor.fetchone()[0]
        
        # Complaints
        cursor.execute("SELECT COUNT(*) FROM complaints WHERE status = 'Resolved'")
        stats['resolved_complaints'] = cursor.fetchone()[0]
        
        # Schemes
        cursor.execute("SELECT COUNT(*) FROM schemes")
        stats['active_schemes'] = cursor.fetchone()[0]
        
        # Average VDI (Latest year)
        cursor.execute("SELECT AVG(vdi_score) FROM village_index WHERE year = (SELECT MAX(year) FROM village_index)")
        row = cursor.fetchone()
        if row and row[0] is not None:
            stats['average_vdi'] = round(float(row[0]), 2)
        else:
            stats['average_vdi'] = 0.0
            
        # Recent notifications
        cursor.execute("SELECT message, created_at, notification_type FROM notifications ORDER BY created_at DESC LIMIT 3")
        rows = cursor.fetchall()
        for r in rows:
            # Extract date part
            dt_str = str(r[1]).split(' ')[0] if r[1] else ''
            notifications.append({
                'message': r[0],
                'created_at': dt_str,
                'type': r[2]
            })
            
    except Exception as e:
        print(f"Error fetching landing stats/notifications: {e}")
        # Return 0 / 0.0 fallbacks on exception, no fake values
        stats = {
            'total_citizens': 0,
            'total_wards': 0,
            'resolved_complaints': 0,
            'active_schemes': 0,
            'average_vdi': 0.0
        }
    finally:
        conn.close()
        
    return render_template('index.html', stats=stats, notifications=notifications)

@public_bp.route('/digital_twin')
def digital_twin():
    return render_template('digital_twin.html')
