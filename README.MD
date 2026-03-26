# 📊 Smart Sales Dashboard

An end-to-end data analytics and forecasting application that transforms raw sales data into actionable business insights. The project includes a complete ETL pipeline, machine learning forecasting model, and an interactive dashboard.

## ✨ Features
- **ETL Pipeline**: Extracts raw CSV data, transforms it into a clean star-schema model, and loads it into a SQLite database
- **ML Forecasting**: Linear regression model with lag variables, rolling averages, and seasonality to predict sales for the next 3 months
- **Interactive Dashboard**: Streamlit dashboard with dynamic filters, KPI cards, time-series charts, forecast visualization with confidence bands, and category/region breakdowns

## 🛠️ Tech Stack
- **Language**: Python 3.9+
- **Data Processing**: Pandas, NumPy
- **Database**: SQLite (SQLAlchemy)
- **Machine Learning**: Scikit-learn
- **Dashboard**: Streamlit, Plotly

## 📁 Project Structure
sales-dashboard/
├── data/
│ ├── Sample - Superstore.csv
│ └── sales_dashboard.db
├── notebooks/
│ ├── 01_etl.ipynb
│ └── 02_forecasting.ipynb
├── app.py
├── .env
└── README.md


## 🚀 Quick Start
```bash
# Clone and setup
git clone https://github.com/yourusername/sales-dashboard.git
cd sales-dashboard
python -m venv venv
venv\Scripts\activate  # On Windows: venv\Scripts\activate
pip install pandas numpy sqlalchemy scikit-learn streamlit plotly python-dotenv jupyter

# Create .env file
echo "DATABASE_URL=sqlite:///data/sales_dashboard.db" > .env
echo "CSV_PATH=data/Sample - Superstore.csv" >> .env

# Run ETL pipeline
jupyter notebook notebooks/01_etl.ipynb

# Generate forecast
jupyter notebook notebooks/02_forecasting.ipynb

# Launch dashboard
streamlit run app.py

📊 Dashboard Overview
Filters: Region, Category, and Year selectors

KPIs: Total revenue, profit, orders, and average discount

Monthly Trends: Time-series chart of revenue and profit

Forecast: ML predictions for next 3 months with confidence bands

Analysis: Revenue and profit breakdown by region and category

🤖 ML Model Details
Model: Linear Regression with lag features (1,2,3 months), rolling averages, and cyclical month encoding

Performance: MAE: $10,169 | RMSE: $13,536 | MAPE: 25.7%

🔧 Troubleshooting
Database error: Run ETL notebook first to create the database

Missing CSV: Ensure Sample - Superstore.csv exists in the data/ folder

Import errors: Verify all dependencies are installed with pip list

📝 License
This project is for educational purposes. Dataset from Kaggle Superstore Sales.

👤 Author
Edna212

🙏 Acknowledgments
Kaggle, Streamlit, and Scikit-learn for their excellent tools.
