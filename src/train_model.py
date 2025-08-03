from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import root_mean_squared_error, r2_score
import pickle
from .db_util import execute_query


def train_model():
    # retrieve data from DB
    summary_df = execute_query("SELECT * FROM EngineeredSummary")
    
    # Exclude weight-related columns
    excluded_cols = ['weight', 'weight_prev_day','avg_heart_rate', 'distance_km','net_energy_balance_kcal']

    # Select all numeric columns except excluded ones
    numeric_features = summary_df.select_dtypes(include='number').columns
    features = [col for col in numeric_features if col not in excluded_cols]

    print("Features used:", features)

    target = 'weight'

    # Drop rows where any feature or target is missing
    model_df = summary_df.dropna(subset=features + [target]).copy()

    X = model_df[features]
    y = model_df[target]
    
    # Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = LinearRegression()
    model.fit(X_train, y_train)

    # Save to a pickle file
    with open("model.pkl", "wb") as f:
        pickle.dump(model, f)
    
    y_pred = model.predict(X_test)

    rmse = root_mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f'RMSE: {rmse:.3f} lb')
    print(f'R²: {r2:.3f}')

