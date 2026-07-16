# numpy and sklearn are imported lazily inside functions to prevent import-time errors.

def calculate_vdi_score(infra, edu, water, elec, road, health):
    """
    Calculate composite Village Development Index (VDI) score.
    Weights:
      Infrastructure: 20%
      Education: 15%
      Water: 20%
      Electricity: 15%
      Roads: 15%
      Health: 15%
    """
    score = (
        0.20 * float(infra) +
        0.15 * float(edu) +
        0.20 * float(water) +
        0.15 * float(elec) +
        0.15 * float(road) +
        0.15 * float(health)
    )
    return round(score, 2)

def forecast_vdi_trends(historical_years, historical_scores, future_years=[2027, 2028]):
    """
    Forecast VDI scores for future years using a linear regression model
    trained on historical ward score history.
    """
    if not historical_years or not historical_scores:
        return {}
    if len(historical_years) < 2:
        # Not enough points for linear trend, return static baseline extension
        baseline = historical_scores[-1]
        return {yr: baseline for yr in future_years}
        
    try:
        import numpy as np
        from sklearn.linear_model import LinearRegression
    except ImportError:
        print("numpy or sklearn not installed, falling back to static baseline forecasting.")
        baseline = historical_scores[-1]
        return {yr: baseline for yr in future_years}
        
    # Format data for training
    X = np.array(historical_years).reshape(-1, 1)
    y = np.array(historical_scores)
    
    # Train Linear Regression model
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict future years
    future_X = np.array(future_years).reshape(-1, 1)
    predictions = model.predict(future_X)
    
    # Cap between 0 and 100
    predictions = np.clip(predictions, 0, 100)
    
    # Return mapping of year -> score
    return {yr: round(float(pred), 2) for yr, pred in zip(future_years, predictions)}


if __name__ == "__main__":
    # Test execution
    test_years = [2024, 2025, 2026]
    test_scores = [65.50, 68.20, 71.20]
    
    print("Historical Scores: ", dict(zip(test_years, test_scores)))
    predictions = forecast_vdi_trends(test_years, test_scores)
    print("Forecasted Scores (2027-2028): ", predictions)
