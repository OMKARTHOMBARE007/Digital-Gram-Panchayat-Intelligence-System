import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

def generate_water_data():
    np.random.seed(42)
    n_samples = 600
    
    # Generate random features
    ward_id = np.random.randint(1, 6, n_samples)
    
    # Map ward properties
    ward_pop = {1: 1200, 2: 1500, 3: 980, 4: 1100, 5: 850}
    ward_cap = {1: 50000, 2: 80000, 3: 40000, 4: 60000, 5: 30000}
    
    population = np.array([ward_pop[w] for w in ward_id])
    tank_capacity = np.array([ward_cap[w] for w in ward_id])
    
    # Level: 10% to 95% of capacity
    fill_percent = np.random.uniform(0.1, 0.95, n_samples)
    current_level = tank_capacity * fill_percent
    
    # Supply duration: 0.5 to 4.0 hours
    supply_duration = np.random.uniform(0.5, 4.0, n_samples)
    
    # Temperature: 18C to 45C
    temp = np.random.uniform(18, 45, n_samples)
    
    # Water quality: 60 to 100
    quality = np.random.randint(60, 101, n_samples)
    
    # Target: Shortage Risk (0: Low, 1: High)
    # Define rules for high risk:
    # 1. Fill percentage is very low (< 25%)
    # 2. Supply duration is low (< 1.5 hrs) AND temperature is very high (> 35 C)
    # 3. Supply duration is low (< 1.0 hr) AND population density is high (> 1100)
    
    shortage_risk = []
    for i in range(n_samples):
        risk = 0
        if fill_percent[i] < 0.25:
            risk = 1
        elif supply_duration[i] < 1.5 and temp[i] > 35.0:
            risk = 1
        elif supply_duration[i] < 1.2 and population[i] > 1100:
            risk = 1
        elif fill_percent[i] < 0.40 and temp[i] > 40.0:
            risk = 1
        
        # Add slight noise (5% chance of toggle)
        if np.random.rand() < 0.05:
            risk = 1 - risk
            
        shortage_risk.append(risk)
        
    df = pd.DataFrame({
        'ward_id': ward_id,
        'tank_capacity': tank_capacity,
        'current_level': current_level,
        'fill_percent': fill_percent * 100.0, # percentage units
        'supply_duration': supply_duration,
        'population': population,
        'temperature': temp,
        'water_quality_index': quality,
        'shortage_risk': shortage_risk
    })
    
    return df

def train_and_save():
    df = generate_water_data()
    
    features = ['ward_id', 'tank_capacity', 'current_level', 'fill_percent', 'supply_duration', 'population', 'temperature', 'water_quality_index']
    X = df[features]
    y = df['shortage_risk']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    model.fit(X_train, y_train)
    
    acc = model.score(X_test, y_test)
    print(f"Water Shortage Risk Model trained successfully. Test Accuracy: {acc:.2f}")
    
    # Save model
    model_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(model_dir, 'water_model.pkl')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_and_save()
