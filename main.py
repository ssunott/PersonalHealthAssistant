from src.extract_data import extract_data
from src.data_prep import data_prep
from src.feature_eng import feature_engineering
from src.train_model import train_model


if __name__ == "__main__":
    # Load and preprocess the data
    data_path = r"C:/Users/yasun/Documents/BISI 2025/BI Programming 2/Project/export/apple_health_export/export.xml"
    basic_df, wk_df, food_df = extract_data(data_path)
    data_prep()
    feature_engineering()
           
    # # Train model to predict weight - FEATURE REMOVED DUE TO MODEL PERFORMANCE #
    # # train_model()