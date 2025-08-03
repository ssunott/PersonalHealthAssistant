import xml.etree.ElementTree as ET
from datetime import datetime
import pandas as pd
from db.util import execute_query

def extract_basic_data(root):
    print("Extracting basic health data.")
    recordtype = ['HKQuantityTypeIdentifierStepCount',
            'HKQuantityTypeIdentifierActiveEnergyBurned',
            'HKQuantityTypeIdentifierBasalEnergyBurned',
            'HKQuantityTypeIdentifierDistanceWalkingRunning',
            'HKQuantityTypeIdentifierHeartRate',
            'HKQuantityTypeIdentifierBodyMass']
    # Extract records
    rows = []
    for rec in root.findall('Record'):
        r_type = rec.get('type')
        if r_type not in recordtype:
            continue
        # Parse value
        raw_value = rec.get('value')
        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            continue
        # Parse start and end timestamps
        start_str = rec.get('startDate')
        end_str = rec.get('endDate')
        # Clean timezone for Python
        start_str = start_str.replace(' +0000', '')
        end_str = end_str.replace(' +0000', '')
        try:
            start_time = datetime.fromisoformat(start_str)
            end_time = datetime.fromisoformat(end_str)
        except ValueError:
            # Fallback parse with timezone
            start_time = datetime.strptime(start_str, '%Y-%m-%d %H:%M:%S %z')
            end_time = datetime.strptime(end_str, '%Y-%m-%d %H:%M:%S %z')
        # Calculate duration in minutes
        duration = (end_time - start_time).total_seconds()/60

        rows.append({
            'record_type': r_type.replace('HKQuantityTypeIdentifier', ''),
            'value': value,
            'start_time': start_time,
            'end_time': end_time,
            'duration_sec': duration
        })
        
    df = pd.DataFrame(rows)
    return df


def extract_workouts(root):
    print("Extracting workout data.")
    workouts = []  
    for wk in root.findall('Workout'):
        raw_type = wk.get('workoutActivityType', '')
        # strip the HKWorkoutActivityType prefix
        workout_type = raw_type.replace('HKWorkoutActivityType', '')
        start_time = datetime.fromisoformat(wk.get('startDate'))
        end_time   = datetime.fromisoformat(wk.get('endDate'))
        duration_min = float(wk.get('duration'))

        active_energy = None
        avg_hr = None
        for stat in wk.findall('WorkoutStatistics'):
            t = stat.get('type')
            if t == 'HKQuantityTypeIdentifierActiveEnergyBurned':
                active_energy = float(stat.get('sum'))
            elif t == 'HKQuantityTypeIdentifierHeartRate':
                avg_hr = float(stat.get('average'))

        workouts.append({
            'workout_type': workout_type,
            'start_time':    start_time,
            'end_time':      end_time,
            'duration_min':  duration_min,
            'active_energy_Cal': active_energy,
            'avg_heart_rate':    avg_hr
        })

    wk_df = pd.DataFrame(workouts)
    return wk_df


def extract_food_data(root):
    print("Extracting food data.")
    records = []
    # Extract records
    for r in root.findall('Record'):
        if r.get('type') != 'HKQuantityTypeIdentifierDietaryEnergyConsumed':
            continue

        # Parse the startDate into a date
        start_dt = datetime.fromisoformat(r.get('startDate'))

        # Get the calorie value
        calories = float(r.get('value'))

        # Find the HKFoodType metadata entry
        food_type = None
        for md in r.findall('MetadataEntry'):
            if md.get('key') == 'HKFoodType':
                food_type = md.get('value')
                break

        records.append({
            'date':        start_dt,
            'calories':    calories,
            'food_type':   food_type
        })

    food_df = pd.DataFrame(records)
    return food_df

def save_to_db(health_csv,workout_csv,food_csv):
    # 1. Delete existing records
    execute_query("DELETE FROM HealthRecords")
    execute_query("DELETE FROM WorkoutRecords")
    execute_query("DELETE FROM FoodRecords")
    print("Existing data deleted.")

    # 2. Bulk insert CSVs into tables

    # Bulk insert HealthRecords
    execute_query(f"""
        BULK INSERT HealthRecords
        FROM '{health_csv}'
        WITH (
            FORMAT='CSV',
            FIRSTROW=2,
            FIELDTERMINATOR = ',',
            ROWTERMINATOR = '\\n',
            TABLOCK
        )
    """)
    print("HealthRecords populated.")

    # Bulk insert WorkoutRecords
    execute_query(f"""
        BULK INSERT WorkoutRecords
        FROM '{workout_csv}'
        WITH (
            FORMAT='CSV',
            FIRSTROW=2,
            FIELDTERMINATOR = ',',
            ROWTERMINATOR = '\\n',
            TABLOCK
        )
    """)
    print("WorkoutRecords populated.")

    # Bulk insert FoodRecords
    execute_query(f"""
        BULK INSERT FoodRecords
        FROM '{food_csv}'
        WITH (
            CODEPAGE = '65001',
            FORMAT='CSV',
            FIRSTROW=2,
            FIELDTERMINATOR = ',',
            ROWTERMINATOR = '\\n',
            TABLOCK
        )
    """)
    print("FoodRecords populated.")

    print("All tables updated successfully.")

def extract_data(file_path="export/apple_health_export/export.xml"):
    """
    Extracts data from Apple Health export XML file and saves it to CSV files.
    """
    # Parse the XML file
    print('Parsing input file.')
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Extract data
    basic_df = extract_basic_data(root)
    wk_df = extract_workouts(root)
    food_df = extract_food_data(root)
    
    # Save to CSV files for bulk insert
    food_df.to_csv('apple_food_data.csv', index=False)
    wk_df.to_csv('apple_workout_data.csv', index=False)
    basic_df.to_csv('apple_health_data.csv', index=False)
    
    # Bulk insert data to database using csv files
    save_to_db(r'C:\Users\yasun\Documents\BISI 2025\BI Programming 2\Project\CST2213 Project Code\apple_health_data.csv',
           r'C:\Users\yasun\Documents\BISI 2025\BI Programming 2\Project\CST2213 Project Code\apple_workout_data.csv',
           r'C:\Users\yasun\Documents\BISI 2025\BI Programming 2\Project\CST2213 Project Code\apple_food_data.csv')

    return basic_df, wk_df, food_df
