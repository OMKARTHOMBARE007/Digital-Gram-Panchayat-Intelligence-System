import os
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split

# Try importing XGBoost, fallback to RandomForest if not available
try:
    from xgboost import XGBClassifier
    use_xgboost = True
    print("Using XGBoost Classifier for complaint priority model.")
except ImportError:
    from sklearn.ensemble import RandomForestClassifier
    use_xgboost = False
    print("XGBoost not installed. Falling back to RandomForestClassifier.")

def generate_synthetic_data():
    # 1: Low Priority, 2: Medium Priority, 3: High Priority
    data = [
        # Low Priority
        ("minor littering in park", "Low"),
        ("few dry leaves on walkway", "Low"),
        ("park grass needs mowing", "Low"),
        ("small pile of dry leaves on street side", "Low"),
        ("street dog roaming near bazaar, friendly", "Low"),
        ("dustbin in ward 2 is half full", "Low"),
        ("slight paint peeling on public wall", "Low"),
        ("flower beds need watering in square", "Low"),
        ("minor garbage scattering on corner", "Low"),
        ("street light cover is slightly loose", "Low"),
        
        # Medium Priority
        ("street light SL-102 is flickering and off", "Medium"),
        ("low water supply pressure in morning hours", "Medium"),
        ("minor cracks observed on bypass road", "Medium"),
        ("garbage heap piled up near dump box", "Medium"),
        ("street water tap is dripping slowly", "Medium"),
        ("pothole of moderate size on side street", "Medium"),
        ("drainage water flowing slow in ditch", "Medium"),
        ("street light not glowing for two days", "Medium"),
        ("stray cattle blocking bazaar traffic flow", "Medium"),
        ("drain cover cracked but stable", "Medium"),
        
        # High Priority
        ("main water supply pipeline burst water flooding road", "High"),
        ("live electrical wire hanging loose from pole danger", "High"),
        ("deep open drain on main street accident risk for kids", "High"),
        ("severe water shortage, no supply for past 3 days", "High"),
        ("bridge column has developed massive cracks risk of collapse", "High"),
        ("open manhole in middle of main road with no warning signs", "High"),
        ("sewage backup flooding residential houses in ward 3", "High"),
        ("electric transformer emitting sparks and smoking", "High"),
        ("massive road cave-in on ganesh marg blocking traffic", "High"),
        ("drinking water smells contaminated and yellowish color", "High")
    ]
    
    # Expand data to 150 rows by adding variations
    expanded_data = []
    import random
    random.seed(42)
    
    categories = {
        "Low": [
            "littering", "dry leaves", "grass cut", "dustbin half full", 
            "minor wall paint", "gardening in ward", "street sweeping needed", "minor dirt"
        ],
        "Medium": [
            "street light SL-{} is not working", "low pressure water supply", 
            "hairline cracks on lane", "garbage heap uncleared", "dripping tap in chowk", 
            "pothole on lane road", "clogged small drain", "stray dogs barking at night"
        ],
        "High": [
            "main pipeline burst flooding", "live electric wire fallen down", 
            "open septic tank cover danger", "no water supply since {} days", 
            "sewage overflow on primary school road", "transformer fire sparks", 
            "bridge collapsed", "road completely broken down accident risk"
        ]
    }
    
    for label, phrases in categories.items():
        for phrase in phrases:
            for i in range(10):
                formatted = phrase.format(random.randint(3, 9))
                expanded_data.append((formatted, label))
                
    # Include original manual examples
    for text, label in data:
        expanded_data.extend([(text, label)] * 3)
        
    df = pd.DataFrame(expanded_data, columns=["description", "priority"])
    return df

def train_and_save():
    df = generate_synthetic_data()
    X = df["description"]
    y = df["priority"]
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Define classifier
    if use_xgboost:
        # XGBoost requires label encoding
        from sklearn.preprocessing import LabelEncoder
        le = LabelEncoder()
        y_train_encoded = le.fit_transform(y_train)
        y_test_encoded = le.transform(y_test)
        
        # Priority mapping helper
        # Low=0, Medium=1, High=2
        # Tfidf + XGBoost
        model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1,2))),
            ('xgb', XGBClassifier(
                n_estimators=100, 
                max_depth=4, 
                learning_rate=0.1, 
                random_state=42
            ))
        ])
        model.fit(X_train, y_train_encoded)
        # We attach the label encoder classes to the pipeline object for convenience
        model.classes_ = le.classes_
    else:
        # Standard Random Forest doesn't require manual label encoding for fitting
        model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1,2))),
            ('rf', RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42))
        ])
        model.fit(X_train, y_train)
        
    # Test accuracy
    if use_xgboost:
        preds = model.predict(X_test)
        acc = np.mean(preds == le.transform(y_test))
    else:
        acc = model.score(X_test, y_test)
        
    print(f"Priority Model trained successfully. Test Accuracy: {acc:.2f}")
    
    # Save model
    model_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'priority_model.pkl')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_and_save()
