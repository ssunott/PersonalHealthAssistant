<<<<<<< HEAD
# PersonalHealthAssistant
=======
# Personal Health Assistant

A personalized health and fitness dashboard built using **Streamlit**, designed to help users monitor and plan their wellness journey. The app integrates **Apple Health data**, performs advanced feature engineering and predictive modeling, and includes an **AI assistant** powered by a large language model (LLM).

## Features

- 📊 **Health Data Analysis Dashboard**  
  Visualize trends in calories, weight, activity, and workouts from Apple Health exports.

- ⚖️ **Target Weight Planner**  
  Generate a personalized caloric and exercise plan based on target weight and timeline.

- 🤖 **AI Assistant**  
  Ask questions about your fitness patterns and receive intelligent, data-driven responses using a hosted LLM.

- 🧠 **Machine Learning Model**  
  Linear regression model predicts future weight based on historical trends.

## Project Structure

```
📦project-root
 ┣ 📄app.py                   # Streamlit main entrypoint
 ┣ 📄app_tabs.py              # UI logic and layout for each tab
 ┣ 📄extract_data.py          # Parses Apple Health XML and stores in SQL Server
 ┣ 📄data_prep.py             # Executes daily summary stored procedure
 ┣ 📄feature_eng.py           # Executes feature engineering procedure
 ┣ 📄train_model.py           # Trains and evaluates regression model
 ┣ 📄llm.py                   # API integration with LLM service
 ┣ 📄db_util.py               # SQL Server database utility functions
 ┣ 📄.env                     # Environment variables for DB and API credentials
```

## Setup Instructions

### 1. Requirements

- Python 3.9+
- SQL Server (local or remote)
- [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- [Streamlit](https://streamlit.io/)
- `requirements.txt` packages:
  ```bash
  pip install pandas numpy scikit-learn python-dotenv sqlalchemy pyodbc streamlit
  ```

### 2. Configure Environment

Create a `.env` file in the root directory:

```env
DB_SERVER=your_server
DB_DATABASE=your_database
DB_USERNAME=your_username
DB_PASSWORD=your_password
DB_DRIVER=ODBC Driver 17 for SQL Server

API_KEY=your_llm_api_key
BASE_URL=https://your-llm-provider
COMPLETIONS_URL=https://your-llm-provider/v1/chat/completions
```

### 3. Prepare Database

- Create the necessary tables: `HealthRecords`, `WorkoutRecords`, `FoodRecords`, `DailySummary`, `EngineeredSummary`.
- Implement the stored procedures:
  - `sp_GenerateDailySummary`
  - `sp_FeatureEngineerDailySummary`

### 4. Extract & Load Data

```python
from extract_data import extract_data
extract_data("path_to_export.xml")
```

### 5. Run Feature Engineering and Modeling

```python
from data_prep import data_prep
from feature_eng import feature_engineering
from train_model import train_model

data_prep()
feature_engineering()
train_model()
```

### 6. Launch the App

```bash
streamlit run app.py
```

## Future Improvements

- Implement delta-based ingestion (not overwrite tables each run)
- Add support for multiple users with dynamic authentication
- Enable user uploads of new Apple Health extracts
- Deploy via Streamlit Cloud or custom backend with REST API
- Add alert system (e.g., abnormal heart rate or calorie intake)
- Expand data schema to support a star schema model for scalability

## License

MIT License
>>>>>>> 1d8e3b7 (initial)
