import pandas as pd
import streamlit as st
from src.db_util import execute_query

@st.cache_resource
def load_data():
    return execute_query("SELECT * FROM EngineeredSummary")


def cal_7d_avg(stat_type):
    try:
        df = load_data()
        # Sort by date (latest first)
        df = df.sort_values(by="date", ascending=False)

        # Take the latest 7 rows
        latest_7_days = df.head(7)

        # Compute averages to 2 decimal places
        avg = round(latest_7_days[stat_type].mean(), 2)

        return avg
    except:
        return None

    
def get_activity_level(avg_active_energy):
    if avg_active_energy < 100:
        return "Sedentary"
    elif avg_active_energy < 160:
        return "Lightly Active"
    elif avg_active_energy < 470:
        return "Moderately Active"
    elif avg_active_energy < 1150:
        return "Very Active"
    else:
        return "Extra Active"

def calculate_bmi(weight_kg, height_cm):
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)

def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 24.9:
        return "Normal weight"
    elif 25 <= bmi < 29.9:
        return "Overweight"
    else:
        return "Obesity"