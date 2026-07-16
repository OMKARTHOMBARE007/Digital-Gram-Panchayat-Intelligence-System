import os

class Config:
    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dgpis_super_secret_key_123!#@')
    
    # DB configuration: Default to MySQL, fallback to SQLite for easy execution/exhibition fallback
    DB_TYPE = os.environ.get('DB_TYPE', 'mysql') # 'mysql' or 'sqlite'
    
    # MySQL configurations
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '') # Default blank for local MySQL installations
    MYSQL_DB = os.environ.get('MYSQL_DB', 'dgpis_db')
    
    # SQLite fallback file path (stored in project root)
    SQLITE_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database', 'dgpis.db')
    
    # File Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # SMTP Email Configuration for alerts
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'thombareomkar191@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'dmaw kqzh kqcg yxid')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'dgpis@village.gov.in')
