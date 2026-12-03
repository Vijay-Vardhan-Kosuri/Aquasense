from sklearn.ensemble import RandomForestRegressor
def train_rf_forecaster(X, y):
    model = RandomForestRegressor(n_estimators=80, random_state=42)
    model.fit(X, y)
    return model
