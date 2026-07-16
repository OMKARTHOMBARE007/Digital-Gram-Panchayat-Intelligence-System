from app.models import execute_query

def get_active_weather_alerts():
    """
    Fetch all active disaster warnings to render on dashboards.
    """
    try:
        alerts = execute_query(
            "SELECT id, alert_type, severity, message, broadcasted_at "
            "FROM weather_alerts WHERE active = 1 ORDER BY broadcasted_at DESC",
            fetchall=True
        )
        return [{
            'id': row[0],
            'type': row[1],
            'severity': row[2],
            'message': row[3],
            'time': row[4]
        } for row in alerts]
    except Exception as e:
        print(f"Error fetching weather alerts: {e}")
        return []

def broadcast_disaster_alert(alert_type, severity, message):
    """
    Log a disaster alert and broadcast emergency notification to all users.
    """
    try:
        # 1. Insert alert
        alert_id = execute_query(
            "INSERT INTO weather_alerts (alert_type, severity, message, active) VALUES (%s, %s, %s, 1)",
            (alert_type, severity, message), commit=True
        )
        
        # 2. Query all user IDs to send notifications
        users = execute_query("SELECT id FROM users", fetchall=True)
        
        # Compile alert message
        alert_title = f"DISASTER ALERT - {severity.upper()} {alert_type.upper()}"
        full_msg = f"{alert_title}: {message}"
        
        # 3. Batch insert notifications
        p = '?' if current_db_type_helper() == 'sqlite' else '%s'
        notif_vals = [(u[0], full_msg) for u in users]
        
        conn = get_db_connection_helper()
        cursor = conn.cursor()
        
        # Convert placeholder
        cursor.executemany(
            f"INSERT INTO notifications (user_id, message, notification_type) VALUES ({p}, {p}, 'Disaster')",
            notif_vals
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return alert_id
    except Exception as e:
        print(f"Error broadcasting disaster: {e}")
        return None

def clear_active_alerts():
    """
    Clear all current weather warning flags.
    """
    execute_query("UPDATE weather_alerts SET active = 0", commit=True)
    return True

# Database helper wrappers to avoid import loops
def current_db_type_helper():
    from flask import current_app
    return current_app.config.get('DB_TYPE', 'mysql').lower()

def get_db_connection_helper():
    from app.models import get_db_connection
    return get_db_connection()
