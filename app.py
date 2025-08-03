import streamlit as st
import pandas as pd
from auth import init_session_state, login, logout
from app_tabs import homepage, dashboard, ask_ai, weight_planner

init_session_state()

# User authentication page
if not st.session_state.logged_in:    # not logged in
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        login(username, password)
else:   # logged in and authenticated
    st.set_page_config(
        
        layout="wide"
    )
    
    st.sidebar.title("Personal Health Assistant")
    st.sidebar.write(f"Welcome, {st.session_state.username}")
    st.sidebar.button("Logout", on_click=logout)
    
    
    # three options available: health data analysis, Ask AI, target weight planner
    tab0, tab1, tab2, tab3 = st.tabs(["Home","Health Data Analysis","Ask AI", "Target Weight Planner"])
    with tab0:
        homepage()

    with tab1:
        dashboard()

    with tab2:
        ask_ai()

    with tab3:
        weight_planner()



