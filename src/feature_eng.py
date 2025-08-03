from .db_util import execute_stored_procedure


def feature_engineering():
    """
    Perform feature engineering on the input DataFrame.
    Execute Stored Procedure sp_FeatureEngineerDailySummary in MSSQL
    """
    engineered_df = execute_stored_procedure("sp_FeatureEngineerDailySummary")
    
    return engineered_df