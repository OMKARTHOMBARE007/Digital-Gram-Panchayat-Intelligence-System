import os
from flask import Flask, session, g

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.dirname(app.config['SQLITE_DB_PATH']), exist_ok=True)
    
    # Context processor to make logged in user details available to templates
    @app.context_processor
    def inject_user():
        return dict(
            current_user=session.get('user'),
            current_role=session.get('role'),
            current_username=session.get('username')
        )
    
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
