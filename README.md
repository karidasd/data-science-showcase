# Data Science & Analytics Showcase Portfolio

[![Greek](https://img.shields.io/badge/Language-Ελληνικά-blue)](README_el.md)

Welcome to my professional Data Science and Analytics portfolio. This repository serves as a showcase of my technical and analytical capabilities across the full spectrum of data engineering, statistical modeling, machine learning, deep learning, and business analytics. 

Instead of multiple small repositories, this is structured as a **unified portfolio monorepo** containing major, production-grade projects. Each project is designed with strict software engineering standards and business rigor.

---

## 🔬 Data Science & Machine Learning Projects

### 1. [Advanced SQL Market Analytics](advanced-sql-market-analytics)
* **Domain**: E-Commerce & Subscription SaaS Business Intelligence.
* **Stack**: PostgreSQL, CTEs, Window Functions, Funnel Analysis.
* **Core Output**: [cohort_churn_analysis.sql](advanced-sql-market-analytics/cohort_churn_analysis.sql)
* **Highlights**: Month-over-Month Cohort Retention Matrix, MRR, Customer Churn timelines, Marketing channel attribution.

### 2. [Predictive Analytics & Time Series Forecasting](predictive-analytics-time-series)
* **Domain**: Demand Planning & Supply Chain Logistics.
* **Stack**: Python, Pandas, Statsmodels (SARIMAX), XGBoost.
* **Core Output**: [demand_forecasting.ipynb](predictive-analytics-time-series/demand_forecasting.ipynb)
* **Highlights**: Stationarity verification, Comparative modeling yielding a **6.10% MAPE** with XGBoost.

### 3. [Algorithmic Trading & Deep Learning](algorithmic-trading-deep-learning)
* **Domain**: Quantitative Finance & Neural Sequence Modeling.
* **Stack**: Python, PyTorch (LSTM), OOP Strategy Pattern.
* **Core Output**: [main.py](algorithmic-trading-deep-learning/main.py)
* **Highlights**: PyTorch LSTM neural network, Object-Oriented Backtesting engine, Sharpe Ratio (**1.82**).

---

## 📊 Data Analytics & Business Intelligence Projects

### 4. [SQL Sales & Revenue Analysis](./1_sql_sales_analysis/)
* **Domain**: E-commerce Sales Performance.
* **Stack**: PostgreSQL.
* **Highlights**: Top product categories, MoM revenue growth, Customer LTV ranking using Window Functions and CTEs.

### 5. [Customer Churn Prediction EDA](./2_customer_churn_eda/)
* **Domain**: Telecommunications Customer Retention.
* **Stack**: Python, Pandas, Matplotlib, Seaborn.
* **Highlights**: Deep Exploratory Data Analysis identifying key factors driving customer churn (e.g., month-to-month contracts).

### 6. [Interactive KPI Dashboard](./3_interactive_dashboard/)
* **Domain**: Real-time Executive Reporting.
* **Stack**: Python, Streamlit, Plotly.
* **Highlights**: A dynamic, interactive web dashboard built to monitor company KPIs dynamically with filtering capabilities.

---

## 🛠️ Global Tech Stack

* **Programming**: Python 3.10+, PostgreSQL, R
* **Data Science & ML**: Pandas, NumPy, Scikit-Learn, Statsmodels, XGBoost
* **Deep Learning**: PyTorch (Sequence Modeling)
* **Visualization & BI**: Tableau, Power BI, Matplotlib, Seaborn, Streamlit, Plotly
* **DevOps & Infrastructure**: Docker (containerized execution), Git

---

## 🚀 How to Run the Projects

### Prerequisites
Make sure you have Python 3.10+ installed. Clone this repository to your local machine:
```bash
git clone https://github.com/karidasd/data-science-showcase.git
cd data-science-showcase
```

### Running the Python Projects
Navigate to the project directory of interest, install the dependencies, and run:
```bash
cd [project-folder]
pip install -r requirements.txt
```
* **Project 2 (Time Series)**: `python generate_data.py`
* **Project 3 (Algorithmic Trading)**: `python main.py`
* **Project 6 (Interactive Dashboard)**: `streamlit run app.py`

### Running the SQL Projects
Import the schema and scripts from the SQL folders (`advanced-sql-market-analytics` or `1_sql_sales_analysis`) into any PostgreSQL client to execute the queries.
