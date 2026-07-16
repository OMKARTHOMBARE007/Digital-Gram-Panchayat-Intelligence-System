import os
from ml_models.train_vdi import forecast_vdi_trends, calculate_vdi_score

# Paths to model files
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIORITY_MODEL_PATH = os.path.join(BASE_DIR, 'ml_models', 'priority_model.pkl')
WATER_MODEL_PATH = os.path.join(BASE_DIR, 'ml_models', 'water_model.pkl')

def predict_complaint_priority(description):
    """
    Predict complaint priority (Low, Medium, High) using the trained XGBoost/RF model.
    Includes a rule-based fallback if the model file is not available.
    """
    desc_lower = description.lower()
    
    # Heuristic Keyword Fallback
    high_keywords = ['burst', 'flood', 'hang', 'danger', 'spark', 'shock', 'accident', 'dead', 'collapse', 'leak', 'severe', 'hazard', 'wire', 'transformer', 'overflow']
    medium_keywords = ['flicker', 'pothole', 'smell', 'pressure', 'garbage', 'trash', 'clog', 'block', 'broken', 'repair']
    
    fallback_priority = "Low"
    if any(keyword in desc_lower for keyword in high_keywords):
        fallback_priority = "High"
    elif any(keyword in desc_lower for keyword in medium_keywords):
        fallback_priority = "Medium"
        
    try:
        import joblib
    except ImportError:
        print("joblib not installed. Using heuristic fallback.")
        return fallback_priority

    if not os.path.exists(PRIORITY_MODEL_PATH):
        print("Model file priority_model.pkl not found. Using heuristic fallback.")
        return fallback_priority
        
    try:
        model = joblib.load(PRIORITY_MODEL_PATH)
        prediction = model.predict([description])[0]
        
        # If XGBoost model was used, decode prediction index
        if hasattr(model, 'classes_'):
            classes = model.classes_
            predicted_priority = classes[prediction]
        else:
            predicted_priority = prediction
            
        return str(predicted_priority)
    except Exception as e:
        print(f"Error executing priority ML model: {e}. Falling back to rules.")
        return fallback_priority

def predict_water_shortage(ward_id, tank_capacity, current_level, supply_duration, population, temperature, water_quality):
    """
    Predict water shortage risk (0: Low, 1: High) using the trained Random Forest model.
    Includes a heuristic fallback if the model file is not available.
    """
    # Heuristic Fallback
    fill_percent = (float(current_level) / float(tank_capacity)) * 100.0 if tank_capacity > 0 else 0.0
    fallback_risk = 0
    if fill_percent < 25.0:
        fallback_risk = 1
    elif float(supply_duration) < 1.5 and float(temperature) > 35.0:
        fallback_risk = 1
    elif float(supply_duration) < 1.2 and int(population) > 1100:
        fallback_risk = 1
        
    try:
        import joblib
        import pandas as pd
    except ImportError:
        print("joblib or pandas not installed. Using heuristic fallback.")
        return fallback_risk

    if not os.path.exists(WATER_MODEL_PATH):
        print("Model file water_model.pkl not found. Using heuristic fallback.")
        return fallback_risk
        
    try:
        model = joblib.load(WATER_MODEL_PATH)
        # Prepare feature DataFrame
        features_df = pd.DataFrame([{
            'ward_id': int(ward_id),
            'tank_capacity': int(tank_capacity),
            'current_level': float(current_level),
            'fill_percent': fill_percent,
            'supply_duration': float(supply_duration),
            'population': int(population),
            'temperature': float(temperature),
            'water_quality_index': int(water_quality)
        }])
        
        prediction = model.predict(features_df)[0]
        return int(prediction)
    except Exception as e:
        print(f"Error executing water ML model: {e}. Falling back to rules.")
        return fallback_risk


def predict_vdi_forecast(historical_years, historical_scores):
    """
    Extrapolate VDI scores for future years using linear regression.
    """
    if not historical_years or not historical_scores:
        return {}
    try:
        return forecast_vdi_trends(historical_years, historical_scores)
    except Exception as e:
        print(f"Error predicting VDI trend: {e}")
        # Default simple extension
        last_score = historical_scores[-1] if historical_scores else None
        if last_score is None:
            return {}
        return {2027: round(last_score + 1.5, 2), 2028: round(last_score + 2.8, 2)}
