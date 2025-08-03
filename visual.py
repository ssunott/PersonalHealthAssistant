import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from planner import cal_7d_avg, load_data
from src.db_util import execute_query
import calendar

@st.cache_resource
def load_data():
   
    # Get workout data
    workout_df = execute_query("SELECT * FROM WorkoutRecords")
    # Ensure start_time is timezone-naive
    workout_df['start_time'] = pd.to_datetime(workout_df['start_time']).dt.tz_localize(None)

    # Filter workout_df by selected date range
   
    # Get food data
    food_df = execute_query("SELECT date, food_type, calories FROM FoodRecords")
    
    # Get daily summary data
    summary_df = execute_query("SELECT * FROM EngineeredSummary")
    
    return workout_df, food_df, summary_df

def visual():
    
    # Load Apple Health data
    workout_df, food_df, summary_df = load_data()
    
    st.header("📅 Filter")
    min_date = pd.to_datetime(summary_df['date']).min()
    max_date = pd.to_datetime(summary_df['date']).max()
    default_start = max(min_date, max_date - pd.DateOffset(years=1))
    start_date = st.date_input("Start Date", default_start, min_value=min_date, max_value=max_date)
    end_date = st.date_input("End Date", max_date, min_value=min_date, max_value=max_date)

    # Filter DataFrames
    def filter_df(workout_df, food_df, summary_df):        
        workout_df['start_time'] = pd.to_datetime(workout_df['start_time']).dt.tz_localize(None)       
        filtered_workout_df = workout_df[
            (workout_df['start_time'].dt.date >= start_date) &
            (workout_df['start_time'].dt.date <= end_date)
        ]
        
        # Ensure date is timezone-naive
        food_df['date'] = pd.to_datetime(food_df['date']).dt.tz_localize(None)

        # Filter food_df by selected date range
        filtered_food_df = food_df[
            (food_df['date'].dt.date >= start_date) &
            (food_df['date'].dt.date <= end_date)
        ]
        
        # Ensure summary_df['date'] is date-only
        summary_df['date'] = pd.to_datetime(summary_df['date']).dt.date

        # Filter by selected range
        filtered_summary_df = summary_df[
            (summary_df['date'] >= start_date) &
            (summary_df['date'] <= end_date)
        ]
        return filtered_workout_df, filtered_food_df, filtered_summary_df

    # Filter DataFrames based on selected date range
    workout_df, filtered_food_df, summary_df = filter_df(workout_df, food_df, summary_df)

    # --- Create Visuals ---
    
    # Calculate calories per minute per workout type
    calories_per_min = (
        workout_df.groupby('workout_type').agg(
            total_calories=('active_energy_Cal', 'sum'),
            total_duration=('duration_min', 'sum')
        )
        .assign(calories_per_min=lambda df: df['total_calories'] / df['total_duration'])
        .sort_values('calories_per_min', ascending=False)
        .reset_index()
    )

    # Create bar chart
    fig_calories_per_min = px.bar(
        calories_per_min,
        x="workout_type",
        y="calories_per_min",
        title="Calories Burned Per Minute by Workout Type",
        labels={
            "workout_type": "Workout Type",
            "calories_per_min": "Calories per Minute"
        },
        color="calories_per_min",
        color_continuous_scale="Cividis"
    )
    fig_energy = px.line(summary_df, x="date",
                     y=["active_energy_7d_avg", "basal_energy_kcal", "cal_in_7d_avg"],
                     title="Energy Consumed vs Burned")
    
    # Get top 5 workout types by total duration
    top5_workouts = (
        workout_df.groupby("workout_type")["duration_min"]
        .sum()
        .nlargest(5)
        .reset_index()
    )
    fig_workout_pie = px.pie(
        top5_workouts, 
        names="workout_type", 
        values="duration_min",
        title="Top 5 Workout by Duration (minutes)",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    avg_hr_per_workout = (
        workout_df.groupby("workout_type")["avg_heart_rate"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )

    fig_avg_hr = px.bar(
        avg_hr_per_workout, 
        x="workout_type", 
        y="avg_heart_rate",
        title="Average Heart Rate per Workout Type",
        color="avg_heart_rate",
        color_continuous_scale="Reds",
        labels={
            "avg_heart_rate": "Avg Heart Rate (bpm)",
            "workout_type": "Workout Type"
        }
    )
    
      
    # Create text string of all food types (repeated per occurrence)
    food_text = " ".join(food_df['food_type'].dropna().tolist())
     # Generate word cloud
    wordcloud = WordCloud(
        font_path="C:/Windows/Fonts/simhei.ttf",  # Display Chinese characters
        width=800, 
        height=600,
        background_color="white",
        colormap="tab10",
        max_words=100
    ).generate(food_text)

    # Display in Streamlit
    fig_wc, ax = plt.subplots(figsize=(8, 6))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis("off")
    fig_wc.tight_layout()

    fig_net_energy = px.line(
        summary_df,
        x="date",
        y="net_energy_balance_kcal",
        title="Net Energy Balance Over Time",
        labels={
            "date": "Date",
            "net_energy_balance_kcal": "Net Energy (kcal)"
        }
    )
    # Add a horizontal line at y=0
    fig_net_energy.add_shape(
        type="line",
        x0=summary_df['date'].min(),
        x1=summary_df['date'].max(),
        y0=0,
        y1=0,
        line=dict(color="red", width=2, dash="dash"),  # Red dashed line
        xref="x",
        yref="y"
    )
    
    # Add day of week column
    summary_df['date'] = pd.to_datetime(summary_df['date'])
    summary_df['day_of_week'] = summary_df['date'].dt.day_name()
    activity_by_day = (
        summary_df.groupby('day_of_week')['active_energy_kcal']
        .mean()
        .reset_index()
        .rename(columns={'active_energy_kcal': 'avg_active_energy'})
    )

    # Ensure days are ordered Monday to Sunday
    day_order = list(calendar.day_name)  # ['Monday', 'Tuesday', ..., 'Sunday']
    activity_by_day['day_of_week'] = pd.Categorical(
        activity_by_day['day_of_week'],
        categories=day_order,
        ordered=True
    )
    activity_by_day.sort_values('day_of_week', inplace=True)

    # Create bar chart
    fig_activity_by_day = px.bar(
        activity_by_day,
        x="day_of_week",
        y="avg_active_energy",
        title="Average Active Energy Burned by Day of Week",
        labels={
            "day_of_week": "Day of Week",
            "avg_active_energy": "Avg Active Energy (kcal)"
        },
        color="avg_active_energy",
        color_continuous_scale="Turbo"
    )
    
    # --- Arrange Visuals in 2x3 Grid ---
    col1, col2, col3 = st.columns(3)
    with col1: st.plotly_chart(fig_calories_per_min, use_container_width=True)
    with col2: st.plotly_chart(fig_avg_hr, use_container_width=True)    
    with col3: st.plotly_chart(fig_workout_pie, use_container_width=True)

    col4, col5, col6 = st.columns(3)
    with col4: 
        st.markdown(
             """
            <p style='font-size:15px; margin:0; padding:10; font-family:Arial, sans-serif; font-weight:bold;'>
                Most Consumed Foods of All Times
            </p>
            """,
            unsafe_allow_html=True
        )
        st.pyplot(fig_wc, use_container_width=True)
    with col5: st.plotly_chart(fig_activity_by_day, use_container_width=True)
    with col6: st.plotly_chart(fig_net_energy, use_container_width=True)