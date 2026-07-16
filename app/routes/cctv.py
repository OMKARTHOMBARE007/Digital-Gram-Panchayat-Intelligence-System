import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import execute_query
from app.routes.auth import login_required, role_required
from app.services.cctv_service import analyze_cctv_frame

cctv_bp = Blueprint('cctv', __name__)

@cctv_bp.route('/dashboard')
@login_required
@role_required(['Sarpanch', 'Gramsevak', 'Admin'])
def dashboard():
    # Fetch all cameras
    cameras = execute_query(
        "SELECT id, camera_name, latitude, longitude, status, ip_address, latest_alert_type, latest_alert_timestamp, detection_image_path "
        "FROM cctv_cameras ORDER BY id", fetchall=True
    )
    
    # Render view
    return render_template('cctv_dashboard.html', cameras=cameras)

@cctv_bp.route('/camera/simulate/<int:cam_id>', methods=['POST'])
@login_required
@role_required(['Sarpanch', 'Gramsevak', 'Admin'])
def simulate_camera_feed(cam_id):
    """
    Simulates a YOLOv8 detection event by sending a mock image frame:
    - garbage_dump.jpg
    - road_potholes.jpg
    - water_pipe_leak.jpg
    - clear_street.jpg
    """
    feed_type = request.form.get('feed_type', 'clear_street')
    
    # Save simulated frame details
    static_cctv_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'mock_cctv')
    os.makedirs(static_cctv_dir, exist_ok=True)
    
    # Construct filename based on selected feed
    frame_name = f"cam_{cam_id}_{feed_type}.jpg"
    frame_path = os.path.join(static_cctv_dir, frame_name)
    
    # Create empty mock file if not exists to let YOLO compiler path assertion pass
    with open(frame_path, 'w') as f:
        f.write('mock_jpeg_binary_stream')
        
    try:
        # Run YOLOv8 compiler logic
        report = analyze_cctv_frame(cam_id, frame_path)
        
        # Display feedback message
        if report['alert_type'] != 'None':
            flash(f"YOLOv8 Detected: {report['alert_type']} on Camera ID {cam_id}! Created automated complaint.", "danger")
        else:
            flash(f"CCTV Camera ID {cam_id} analyzed: No municipal anomalies detected.", "success")
            
    except Exception as e:
        flash(f"Simulation run failed: {e}", "danger")
        
    return redirect(url_for('cctv.dashboard'))
