import os
import sqlite3
import pymysql
from dotenv import load_dotenv

# Load env variables if present
load_dotenv()

def get_db_connection():
    # Attempt to read config parameters
    db_type = os.environ.get('DB_TYPE', 'sqlite').lower()
    
    if db_type == 'mysql':
        try:
            conn = pymysql.connect(
                host=os.environ.get('MYSQL_HOST', 'localhost'),
                port=int(os.environ.get('MYSQL_PORT', 3306)),
                user=os.environ.get('MYSQL_USER', 'root'),
                password=os.environ.get('MYSQL_PASSWORD', ''),
                database=os.environ.get('MYSQL_DB', 'dgpis_db'),
                autocommit=True
            )
            return conn, 'mysql'
        except Exception as e:
            print(f"Warning: Failed to connect to MySQL ({e}). Falling back to SQLite.")
            
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database', 'dgpis.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    return conn, 'sqlite'

def migrate():
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    print(f"Migrating {db_type.upper()} database schema...")
    
    # 1. Update citizens table with latitude and longitude if missing
    columns_exist = False
    if db_type == 'mysql':
        cursor.execute("SHOW COLUMNS FROM citizens LIKE 'latitude'")
        columns_exist = cursor.fetchone() is not None
    else:
        cursor.execute("PRAGMA table_info(citizens)")
        columns = [row[1] for row in cursor.fetchall()]
        columns_exist = 'latitude' in columns
        
    if not columns_exist:
        print("Adding coordinates columns to citizens table...")
        if db_type == 'mysql':
            cursor.execute("ALTER TABLE citizens ADD COLUMN latitude DECIMAL(10,8) NULL")
            cursor.execute("ALTER TABLE citizens ADD COLUMN longitude DECIMAL(11,8) NULL")
        else:
            cursor.execute("ALTER TABLE citizens ADD COLUMN latitude REAL NULL")
            cursor.execute("ALTER TABLE citizens ADD COLUMN longitude REAL NULL")
        print("Coordinates columns added successfully.")
    else:
        print("Citizens table already has coordinates columns. Skipping.")
        
    # 2. Create houses table
    print("Checking houses table...")
    if db_type == 'mysql':
        cursor.execute("SHOW TABLES LIKE 'houses'")
        houses_exist = cursor.fetchone() is not None
    else:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='houses'")
        houses_exist = cursor.fetchone() is not None
        
    if not houses_exist:
        print("Creating houses table...")
        if db_type == 'mysql':
            cursor.execute("""
                CREATE TABLE houses (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    house_number VARCHAR(50) NOT NULL,
                    ward_id INT NOT NULL,
                    latitude DECIMAL(10,8) NOT NULL,
                    longitude DECIMAL(11,8) NOT NULL,
                    owner_name VARCHAR(150) NULL,
                    status VARCHAR(20) DEFAULT 'Active',
                    condition_score INT DEFAULT 10,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
                )
            """)
        else:
            cursor.execute("""
                CREATE TABLE houses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    house_number TEXT NOT NULL,
                    ward_id INTEGER NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    owner_name TEXT NULL,
                    status TEXT DEFAULT 'Active',
                    condition_score INTEGER DEFAULT 10,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (ward_id) REFERENCES wards(id) ON DELETE CASCADE
                )
            """)
        print("Houses table created successfully.")
    else:
        print("Houses table already exists. Skipping.")
        
    # Commit changes
    if db_type == 'sqlite':
        conn.commit()
    cursor.close()
    conn.close()
    print("Database migration completed successfully.")

if __name__ == '__main__':
    migrate()
