import pyodbc
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

# Load .env from current directory
load_dotenv()

DB_CONFIG = {
    "server": os.getenv("DB_SERVER"),
    "database": os.getenv("DB_DATABASE"),
    "username": os.getenv("DB_USERNAME"),
    "password": os.getenv("DB_PASSWORD"),
    "driver": os.getenv("DB_DRIVER")
}


def get_pyodbc_connection():
    """
    Returns a pyodbc connection object.
    """
    conn_str = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['username']};"
        f"PWD={DB_CONFIG['password']}"
    )
    return pyodbc.connect(conn_str)


def get_sqlalchemy_engine():
    """
    Returns a SQLAlchemy engine object for connecting to SQL Server.
    """
    connection_string = (
        f"mssql+pyodbc://{DB_CONFIG['username']}:{DB_CONFIG['password']}"
        f"@{DB_CONFIG['server']}/{DB_CONFIG['database']}?"
        f"driver={DB_CONFIG['driver'].replace(' ', '+')}"
    )
    return create_engine(connection_string)


def execute_query(query, params=None):
    """
    Executes a SQL query using SQLAlchemy and returns a Pandas DataFrame.
    """
    engine = get_sqlalchemy_engine()
    with engine.begin() as connection:
        df = pd.read_sql(query, connection, params=params)
    return df


def execute_stored_procedure(proc_name, params=None):
    """
    Executes a stored procedure and returns a Pandas DataFrame.
    """
    conn = get_pyodbc_connection()
    cursor = conn.cursor()

    # Prepare parameters string if provided
    param_str = ""
    if params:
        param_str = ", ".join(
            [f"'{p}'" if isinstance(p, str) else str(p) for p in params]
        )

    sql = f"EXEC {proc_name} {param_str};"
    print(f"Running: {sql}")  # Optional: Debug

    cursor.execute(sql)
    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()
    df = pd.DataFrame.from_records(rows, columns=columns)

    cursor.close()
    conn.close()
    return df
