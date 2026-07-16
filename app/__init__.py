import os
import secrets
from flask import Flask, session, request, abort, render_template
from datetime import timedelta

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    
    # Enforce session timeout params (20 minutes)
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=20)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.dirname(app.config['SQLITE_DB_PATH']), exist_ok=True)
    
    # Context processor to inject user details and CSRF token helper
    @app.context_processor
    def inject_user():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(32)
            
        def csrf_token():
            return session.get('csrf_token', '')
            
        return dict(
            current_user=session.get('user'),
            current_role=session.get('role'),
            current_username=session.get('username'),
            csrf_token=csrf_token
        )
    
    # Validate CSRF on all POST requests unless exempt
    @app.before_request
    def validate_csrf():
        # Exempt programmatic webhook and analytical APIs from CSRF
        csrf_exempt_routes = [
            'api.predict_priority',
            'api.get_water_shortage_risk',
            'api.get_gis_infrastructure',
            'api.get_vdi_data',
            'api.verify_citizen_qr',
            'whatsapp.webhook'
        ]
        
        if request.method == "POST":
            # If route matches exempt list, skip check
            if request.endpoint in csrf_exempt_routes:
                return
                
            # Retrieve token from form, header, or JSON body
            token = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token')
            
            if not token and request.is_json:
                data = request.get_json() or {}
                token = data.get('csrf_token')
                
            session_token = session.get('csrf_token')
            
            if not session_token or not token or session_token != token:
                print(f"[CSRF DEBUG] Alert: Token validation failed for endpoint: '{request.endpoint}'")
                print(f"[CSRF DEBUG]   - Session Token: {session_token}")
                print(f"[CSRF DEBUG]   - Submitted Token: {token}")
                print(f"[CSRF DEBUG]   - Request Method: {request.method}")
                print(f"[CSRF DEBUG]   - Session Keys: {list(session.keys())}")
                abort(400, "CSRF validation failed: Invalid or missing token.")
                
        # Set session as permanent during requests to enforce lifetime limits
        if 'user' in session:
            session.permanent = True
            
    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500
    
    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.sarpanch import sarpanch_bp
    from app.routes.citizen import citizen_bp
    from app.routes.api import api_bp
    from app.routes.gramsevak import gramsevak_bp
    from app.routes.cctv import cctv_bp
    from app.routes.chat import chat_bp
    from app.routes.whatsapp import whatsapp_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(sarpanch_bp, url_prefix='/sarpanch')
    app.register_blueprint(citizen_bp, url_prefix='/citizen')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(gramsevak_bp, url_prefix='/gramsevak')
    app.register_blueprint(cctv_bp, url_prefix='/cctv')
    app.register_blueprint(chat_bp, url_prefix='/chat')
    app.register_blueprint(whatsapp_bp, url_prefix='/whatsapp')
    
    # Public route / home page
    from app.routes.public import public_bp
    app.register_blueprint(public_bp)
    
    # Initialize database tables on startup
    with app.app_context():
        from app.models import init_db
        try:
            init_db()
            print("Database initialized successfully.")
        except Exception as e:
            print(f"Error initializing database: {e}")
            
    return app
