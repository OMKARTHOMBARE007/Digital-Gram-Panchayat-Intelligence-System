import os
import sys
import random
from datetime import datetime, timedelta

# Add parent directory to path so app can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import get_db_connection, current_db_type
from werkzeug.security import generate_password_hash

def run_seeder():
    app = create_app()
    with app.app_context():
        conn = get_db_connection()
        cursor = conn.cursor()
        db_type = current_db_type()
        
        print(f"Beginning 1000-Citizen seeding process on {db_type.upper()}...")
        
        # Verify that wards exist (seed them if database is completely blank)
        cursor.execute("SELECT COUNT(*) FROM wards")
        if cursor.fetchone()[0] == 0:
            print("Wards not found. Seeding base wards first...")
            wards_sql = [
                (1, 1, 'Ganesh Nagar', 1200, 1.25, '{"type":"Polygon","coordinates":[[[72.825,18.960],[72.830,18.960],[72.830,18.965],[72.825,18.965],[72.825,18.960]]]}'),
                (2, 2, 'Shivaji Chowk', 1500, 1.50, '{"type":"Polygon","coordinates":[[[72.830,18.963],[72.835,18.963],[72.835,18.968],[72.830,18.968],[72.830,18.963]]]}'),
                (3, 3, 'Ambedkar Nagar', 980, 0.95, '{"type":"Polygon","coordinates":[[[72.820,18.958],[72.825,18.958],[72.825,18.963],[72.820,18.963],[72.820,18.958]]]}'),
                (4, 4, 'Hanuman Wadi', 1100, 1.10, '{"type":"Polygon","coordinates":[[[72.832,18.966],[72.837,18.966],[72.837,18.971],[72.832,18.971],[72.832,18.966]]]}'),
                (5, 5, 'Shanti Nagar', 850, 0.85, '{"type":"Polygon","coordinates":[[[72.818,18.956],[72.823,18.956],[72.823,18.961],[72.818,18.961],[72.818,18.956]]]}')
            ]
            # Replace placeholder for SQLite compatibility
            p = '?' if db_type == 'sqlite' else '%s'
            cursor.executemany(f"INSERT INTO wards (id, ward_number, ward_name, population, area_sq_km, boundary_geojson) VALUES ({p}, {p}, {p}, {p}, {p}, {p})", wards_sql)
            conn.commit()

        # Fetch ward IDs
        cursor.execute("SELECT id FROM wards")
        ward_ids = [row[0] for row in cursor.fetchall()]
        
        # Name bank
        first_names_male = ['Sanjay', 'Sunil', 'Rajesh', 'Vijay', 'Dilip', 'Rahul', 'Sachin', 'Nitin', 'Mahesh', 'Onkar', 'Vivek', 'Shubham', 'Ajay', 'Kishor', 'Anil', 'Gopal', 'Harish', 'Milind', 'Prakash', 'Sandip', 'Tushar', 'Umesh', 'Vikas', 'Yogesh', 'Prasad', 'Rohan', 'Abhay', 'Chetan', 'Ganesh', 'Kiran']
        first_names_female = ['Anita', 'Deepa', 'Kavita', 'Priya', 'Geeta', 'Asha', 'Jyoti', 'Swati', 'Savita', 'Rekha', 'Sneha', 'Lata', 'Usha', 'Ashwini', 'Manisha', 'Poonam', 'Rupali', 'Seema', 'Sheetal', 'Sonali', 'Varsha', 'Anjali', 'Komal', 'Neha', 'Pooja', 'Prachi', 'Priyanka', 'Shubhangi', 'Suvarna', 'Trupti']
        last_names = ['Kumar', 'Patil', 'Joshi', 'Shinde', 'Kulkarni', 'Deshmukh', 'More', 'Chavan', 'Pawar', 'Bhosale', 'Jadhav', 'Gaikwad', 'Tambe', 'Wagh', 'Kale', 'Sutar', 'Gite', 'Phadke', 'Kamble', 'Kadam', 'Nikam', 'Salunkhe', 'Sawant', 'Suryavanshi', 'Thorat', 'Babar', 'Mulay', 'Zende', 'Lokhande', 'Raut']
        
        occupations = ['Agriculture', 'Business', 'Laborer', 'Teacher', 'Housewife', 'Unemployed', 'Student']
        educations = ['None', '8th Pass', '10th Pass', '12th Pass', 'Graduate', 'Post Graduate']
        income_levels = ['APL', 'BPL']
        
        # Pre-create a shared citizen account password hash to save computation speed
        shared_password_hash = generate_password_hash("Citizen@123")
        
        # We will generate 1000 citizens in family units
        # Let's say family size is random 3 to 5 members
        count = 0
        family_head_id = None
        current_ward = None
        current_last_name = None
        
        # Keep list of created citizen IDs for families head updates
        citizens_batch = []
        users_batch = []
        
        # Start transaction block
        try:
            p_placeholder = '?' if db_type == 'sqlite' else '%s'
            
            for i in range(1000):
                # If starting a new family group
                if count == 0:
                    family_size = random.randint(3, 5)
                    current_ward = random.choice(ward_ids)
                    current_last_name = random.choice(last_names)
                    gender = 'Male' # Head is typically male (for mock data layout rules)
                    first_name = random.choice(first_names_male)
                    dob = (datetime.now() - timedelta(days=random.randint(14000, 22000))).date() # 38 to 60 yrs old
                    occupation = random.choice(['Agriculture', 'Business', 'Laborer', 'Teacher'])
                    education = random.choice(['10th Pass', '12th Pass', 'Graduate'])
                    income = random.choice(income_levels)
                    count = family_size - 1
                else:
                    # Family member
                    gender = random.choice(['Male', 'Female'])
                    first_name = random.choice(first_names_female) if gender == 'Female' else random.choice(first_names_male)
                    
                    # Age distribution relative to head
                    if count == 1 or count == 2: # Kids
                        dob = (datetime.now() - timedelta(days=random.randint(1800, 9000))).date() # 5 to 24 yrs old
                        occupation = 'Student' if dob.year > 2005 else random.choice(occupations)
                        education = 'None' if dob.year > 2018 else random.choice(educations)
                    else: # Spouse
                        dob = (datetime.now() - timedelta(days=random.randint(12000, 20000))).date()
                        gender = 'Female'
                        first_name = random.choice(first_names_female)
                        occupation = 'Housewife' if random.random() < 0.6 else random.choice(occupations)
                        education = random.choice(educations)
                        
                    income = citizens_batch[-1][11] if citizens_batch else 'APL' # Shared family income tier
                    count -= 1
                
                # Citizen info values
                phone = f"9876{i:06d}"
                email = f"{first_name.lower()}.{current_last_name.lower()}{i}@gmail.com"
                address = f"House No. {random.randint(1, 400)}, Ward Name: {current_ward}, Gram Panchayat Area"
                
                # Check user account linkage (roughly 15% of citizens will have portals)
                user_id = "NULL"
                if random.random() < 0.15:
                    username = f"citizen_{first_name.lower()}_{i}"
                    # Create user record immediately
                    cursor.execute(
                        f"INSERT INTO users (username, password_hash, email, role, email_verified) VALUES ({p_placeholder}, {p_placeholder}, {p_placeholder}, 'Citizen', 1)",
                        (username, shared_password_hash, email)
                    )
                    if db_type == 'sqlite':
                        user_id = cursor.lastrowid
                    else:
                        cursor.execute("SELECT LAST_INSERT_ID()")
                        user_id = cursor.fetchone()[0]
                
                # Insert Citizen
                cursor.execute(
                    f"INSERT INTO citizens (user_id, first_name, last_name, gender, dob, phone, email, address, ward_id, family_head_id, income_level, education, occupation) "
                    f"VALUES ({p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, NULL, {p_placeholder}, {p_placeholder}, {p_placeholder})",
                    (None if user_id == "NULL" else user_id, first_name, current_last_name, gender, dob.strftime('%Y-%m-%d'), phone, email, address, current_ward, income, education, occupation)
                )
                
                if db_type == 'sqlite':
                    cit_id = cursor.lastrowid
                else:
                    cursor.execute("SELECT LAST_INSERT_ID()")
                    cit_id = cursor.fetchone()[0]
                
                # If we were starting a family, this citizen is the head
                if count == family_size - 1 or family_head_id is None:
                    family_head_id = cit_id
                
                # Update family head ID
                cursor.execute(
                    f"UPDATE citizens SET family_head_id = {p_placeholder} WHERE id = {p_placeholder}",
                    (family_head_id, cit_id)
                )
                
                # Add asset simulation seed (seed some assets along the way)
                if i < 20: # Create 20 major assets
                    categories = ['Water Tank', 'School', 'Hospital', 'Community Hall']
                    cat = categories[i % len(categories)]
                    asset_name = f"Village {cat} #{i+1}"
                    lat = 18.960 + random.uniform(-0.01, 0.01)
                    lng = 72.820 + random.uniform(-0.01, 0.01)
                    inst_date = (datetime.now() - timedelta(days=random.randint(365, 3650))).date().strftime('%Y-%m-%d')
                    maint_date = (datetime.now() + timedelta(days=random.randint(30, 365))).date().strftime('%Y-%m-%d')
                    cursor.execute(
                        f"INSERT INTO assets (asset_name, category, ward_id, latitude, longitude, condition_score, installation_date, cost_estimate, next_maintenance_date) "
                        f"VALUES ({p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder}, {p_placeholder})",
                        (asset_name, cat, current_ward, lat, lng, random.randint(5, 10), inst_date, random.uniform(50000, 500000), maint_date)
                    )
                
                # Seed some mock CCTV cameras
                if i < 8:
                    cam_name = f"CCTV CCTV Cam #{i+1}"
                    lat = 18.960 + random.uniform(-0.008, 0.008)
                    lng = 72.820 + random.uniform(-0.008, 0.008)
                    ip = f"192.168.1.{100 + i}"
                    cursor.execute(
                        f"INSERT INTO cctv_cameras (camera_name, latitude, longitude, status, ip_address, latest_alert_type, latest_alert_timestamp) "
                        f"VALUES ({p_placeholder}, {p_placeholder}, {p_placeholder}, 'Active', {p_placeholder}, 'None', NULL)",
                        (cam_name, lat, lng, ip)
                    )
            
            conn.commit()
            print("Successfully generated and seeded 1000 citizens in families, 20 assets, and 8 CCTV cameras.")
        except Exception as e:
            conn.rollback()
            print(f"Error during large citizen seeding operation: {e}")
            raise e
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    run_seeder()
