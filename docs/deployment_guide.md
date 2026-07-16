# DGPIS Deployment and Installation Guide

This guide details the step-by-step instructions to set up, configure, and launch the **Digital Gram Panchayat Intelligence System (DGPIS)** on your local system for testing and project exhibition.

---

## 1. Prerequisites

Ensure your system has the following software installed:
1. **Python 3.10 or newer**: [Download Python](https://www.python.org/downloads/)
2. **MySQL Server (Community Edition)**: [Download MySQL](https://dev.mysql.com/downloads/installer/) (Optional, since the application has an automatic SQLite fallback).
3. **Power BI Desktop**: (Optional, to import views and create dashboard visuals).

---

## 2. Setting Up Python Virtual Environment

Navigate to the project root directory `c:/Users/Onkar/.gemini/antigravity/scratch/DGPIS/` in your terminal and follow these commands:

### On Windows (PowerShell/CMD)
```powershell
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
.\venv\Scripts\Activate.ps1
```

### Install Dependencies
Install all the required Python libraries using pip:
```powershell
pip install -r requirements.txt
```

---

## 3. Database Configuration

### Option A: Using MySQL (Recommended for Production/BI)
1. Open your MySQL command-line client or administration interface (like MySQL Workbench).
2. Create a new database named `dgpis_db`:
   ```sql
   CREATE DATABASE dgpis_db;
   ```
3. Open `app/config.py` and configure the MySQL server credentials:
   ```python
   MYSQL_HOST = 'localhost'
   MYSQL_PORT = 3306
   MYSQL_USER = 'root'
   MYSQL_PASSWORD = 'yourpassword' # Change to your local MySQL password
   MYSQL_DB = 'dgpis_db'
   ```
4. The application will automatically run the schema and seed data scripts on startup if the tables are empty.

### Option B: Standalone SQLite Fallback (Default/Zero-Config)
If you do not have a MySQL server running:
1. Open `app/config.py` and set the database type to `sqlite`:
   ```python
   DB_TYPE = 'sqlite'
   ```
2. The application will automatically initialize a local SQLite file (`database/dgpis.db`) and seed all base mock records, requiring no external database configurations.

---

## 4. Run Machine Learning Training & Large Seeder Scripts

Before launching the web portal, compile the machine learning models and populate the database with the 1,000 citizens dataset. Run:

```powershell
# 1. Train priority prediction model
python ml_models/train_priority.py

# 2. Train water shortage predictor model
python ml_models/train_water.py

# 3. Seed 1000 citizens & municipal assets
python database/generate_large_dataset.py
```
This will compile the model weights inside the `ml_models/` folder and insert the full testing records.

---

## 5. Launching the Web Server

Start the Flask development server:
```powershell
python run.py
```

Open your web browser and navigate to:
[http://localhost:5000/](http://localhost:5000/)

---

## 6. Access Credentials

Log in using these default credentials:
* **Admin Console**: username: `admin` | password: `admin123`
* **Sarpanch Panel**: username: `sarpanch` | password: `sarpanch123`
* **Gramsevak Console**: username: `gramsevak` | password: `gramsevak123`
* **Citizen Console**: username: `citizen` | password: `citizen123`
