import os
import sqlite3
import pymysql
from dotenv import load_dotenv

# Load env variables if present
load_dotenv()

def get_db_connection():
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

def seed():
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    print(f"Seeding dynamic GIS data to {db_type.upper()}...")
    
    # 1. Update citizen coordinates
    citizens_coords = [
        (18.9625, 72.8278, 1), # Ramesh Kumar
        (18.9648, 72.8305, 2), # Suresh Patil
        (18.9608, 72.8248, 3), # Anita Devi
        (18.9652, 72.8312, 4), # Kavita Patil
        (18.9680, 72.8340, 5), # Ganesh Shinde
    ]
    p = '?' if db_type == 'sqlite' else '%s'
    for lat, lng, cid in citizens_coords:
        cursor.execute(f"UPDATE citizens SET latitude = {p}, longitude = {p} WHERE id = {p}", (lat, lng, cid))
    print("Updated citizen coordinates.")
    
    # 2. Insert houses
    cursor.execute("DELETE FROM houses")
    houses = [
        ('HN-12', 1, 18.9625, 72.8278, 'Ramesh Kumar', 'Active', 9),
        ('HN-45', 2, 18.9648, 72.8305, 'Suresh Patil', 'Active', 10),
        ('HN-8', 3, 18.9608, 72.8248, 'Anita Devi', 'Maintenance Required', 6),
        ('HN-15', 4, 18.9680, 72.8340, 'Ganesh Shinde', 'Active', 8),
        ('HN-22', 5, 18.9582, 72.8212, 'Suhas Mane', 'Fault', 3),
    ]
    for hn, wid, lat, lng, owner, status, score in houses:
        cursor.execute(
            f"INSERT INTO houses (house_number, ward_id, latitude, longitude, owner_name, status, condition_score) "
            f"VALUES ({p}, {p}, {p}, {p}, {p}, {p}, {p})",
            (hn, wid, lat, lng, owner, status, score)
        )
    print("Seeded houses.")
    
    # 3. Seed assets
    cursor.execute("DELETE FROM assets")
    assets = [
        ('Ganesh Nagar Primary School', 'School', 1, 18.9628, 72.8270, 10, '2021-02-15'),
        ('Ambedkar Nagar School', 'School', 3, 18.9602, 72.8242, 4, '2019-06-10'),
        ('Hanuman Wadi High School', 'School', 4, 18.9682, 72.8338, 9, '2022-08-20'),
        ('Ward 2 Health Clinic', 'Hospital', 2, 18.9662, 72.8322, 7, '2020-11-05'),
        ('Gram Panchayat Headquarters', 'Gram Panchayat', 1, 18.9635, 72.8282, 9, '2015-01-01'),
        ('Shivaji Chowk Community Hall', 'Community Hall', 2, 18.9658, 72.8318, 5, '2018-05-12'),
        ('Ward 1 Main Water Reservoir', 'Water Tank', 1, 18.9622, 72.8289, 9, '2020-04-10'),
        ('Ward 3 Overhead Water Tank', 'Water Tank', 3, 18.9604, 72.8256, 3, '2017-03-15'),
        ('Ward 5 Storage Water Tank', 'Water Tank', 5, 18.9580, 72.8222, 6, '2019-09-01'),
    ]
    
    for name, cat, wid, lat, lng, score, inst_date in assets:
        cursor.execute(
            f"INSERT INTO assets (asset_name, category, ward_id, latitude, longitude, condition_score, installation_date) "
            f"VALUES ({p}, {p}, {p}, {p}, {p}, {p}, {p})",
            (name, cat, wid, lat, lng, score, inst_date)
        )
    print("Seeded municipal assets.")
    
    if db_type == 'sqlite':
        conn.commit()
    cursor.close()
    conn.close()
    print("GIS seeding completed.")

if __name__ == '__main__':
    seed()
