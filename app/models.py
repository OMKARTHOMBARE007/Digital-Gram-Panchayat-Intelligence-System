import os
import sqlite3
import pymysql
from flask import current_app

def current_db_type():
    """Determine database type from configuration."""
    return current_app.config.get('DB_TYPE', 'mysql').lower()

def get_db_connection():
    """Establish and return database connection based on config."""
    db_type = current_app.config.get('DB_TYPE', 'mysql').lower()
    
    if db_type == 'mysql':
        try:
            conn = pymysql.connect(
                host=current_app.config['MYSQL_HOST'],
                port=current_app.config['MYSQL_PORT'],
                user=current_app.config['MYSQL_USER'],
                password=current_app.config['MYSQL_PASSWORD'],
                database=current_app.config['MYSQL_DB'],
                autocommit=True
            )
            return conn
        except Exception as e:
            print(f"Warning: Failed to connect to MySQL ({e}). Falling back to SQLite.")
            # Dynamically override the configuration type to sqlite for subsequent calls
            current_app.config['DB_TYPE'] = 'sqlite'
            return get_db_connection()
            
    # SQLite Fallback
    db_path = current_app.config['SQLITE_DB_PATH']
    # Ensure directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    # Return cursor results as dictionaries or accessible rows
    return conn

def execute_query(query, params=(), fetchall=False, fetchone=False, commit=False):
    """Execute SQL query, dynamically converting placeholder syntax between MySQL and SQLite."""
    conn = get_db_connection()
    db_type = current_app.config.get('DB_TYPE', 'mysql').lower()
    
    # Convert %s (MySQL) to ? (SQLite) if running on SQLite
    if db_type == 'sqlite':
        query = query.replace('%s', '?')
        
    cursor = conn.cursor()
    result = None
    
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
            if "INSERT" in query.upper():
                if db_type == 'sqlite':
                    result = cursor.lastrowid
                else:
                    # For PyMySQL, lastrowid is on the cursor object
                    result = cursor.lastrowid
            else:
                result = True
        elif fetchall:
            result = cursor.fetchall()
        elif fetchone:
            result = cursor.fetchone()
    except Exception as e:
        print(f"Database Query Error: {e}\nQuery: {query}\nParams: {params}")
        if commit:
            conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
        
    return result

def init_db():
    """Initialize database schema and seed data on app startup."""
    conn = get_db_connection()
    db_type = current_app.config.get('DB_TYPE', 'mysql').lower()
    cursor = conn.cursor()
    
    # Read schema SQL file
    schema_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database', 'schema.sql')
    seed_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database', 'seed_data.sql')
    
    if not os.path.exists(schema_path):
        print(f"Error: schema.sql not found at {schema_path}")
        return

    # Check if tables already exist (e.g. check for 'users' table)
    tables_exist = False
    try:
        if db_type == 'mysql':
            cursor.execute("SHOW TABLES LIKE 'users'")
            tables_exist = cursor.fetchone() is not None
        else:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            tables_exist = cursor.fetchone() is not None
    except Exception as e:
        print(f"Checking tables error: {e}")
        
    if tables_exist:
        print("Database tables already exist. Skipping initialization.")
        cursor.close()
        conn.close()
        return

    print(f"Initializing {db_type.upper()} database tables...")
    
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    if db_type == 'sqlite':
        # Convert MySQL syntax in schema.sql to SQLite syntax
        schema_sql = schema_sql.replace('AUTO_INCREMENT PRIMARY KEY', 'PRIMARY KEY AUTOINCREMENT')
        schema_sql = schema_sql.replace('INT ', 'INTEGER ')
        schema_sql = schema_sql.replace('BIGINT', 'INTEGER')
        schema_sql = schema_sql.replace('VARCHAR', 'TEXT')
        schema_sql = schema_sql.replace('DATETIME', 'TEXT')
        schema_sql = schema_sql.replace(' TIMESTAMP', ' TEXT')
        schema_sql = schema_sql.replace('CURRENT_TEXT', 'CURRENT_TIMESTAMP')
        schema_sql = schema_sql.replace('DECIMAL(10,2)', 'REAL')
        schema_sql = schema_sql.replace('DECIMAL(5,2)', 'REAL')
        schema_sql = schema_sql.replace('DOUBLE', 'REAL')
        schema_sql = schema_sql.replace('JSON', 'TEXT')
        # Remove engine options
        schema_sql = '\n'.join([line for line in schema_sql.split('\n') if not ('ENGINE=' in line or 'DEFAULT CHARSET=' in line)])
        # Split script by semicolon
        queries = schema_sql.split(';')
        for q in queries:
            q_clean = q.strip()
            if q_clean:
                cursor.execute(q_clean)
        conn.commit()
    else:
        # For MySQL, run query by query
        # Split script by semicolon
        queries = schema_sql.split(';')
        for q in queries:
            q_clean = q.strip()
            if q_clean:
                cursor.execute(q_clean)
        conn.commit()

    # Seed data
    if os.path.exists(seed_path):
        print("Seeding database...")
        with open(seed_path, 'r', encoding='utf-8') as f:
            seed_sql = f.read()
        
        if db_type == 'sqlite':
            seed_sql = seed_sql.replace('NOW()', "datetime('now')")
            # Replace True/False for SQLite compatible format if needed (though 1/0 is better)
            queries = seed_sql.split(';')
            for q in queries:
                q_clean = q.strip()
                if q_clean:
                    cursor.execute(q_clean)
            conn.commit()
        else:
            queries = seed_sql.split(';')
            for q in queries:
                q_clean = q.strip()
                if q_clean:
                    cursor.execute(q_clean)
            conn.commit()
            
    cursor.close()
    conn.close()
    print("Database initialization complete.")
