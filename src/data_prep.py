
from .db_util import execute_stored_procedure


def data_prep():
    """
    Calls stored procedure in DB to aggregate data into daily summary
"""
    # Aggregate data into daily summaries
    daily_summary_df = execute_stored_procedure("sp_GenerateDailySummary")
    
    return daily_summary_df
    