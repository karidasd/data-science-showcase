# Data Science & Quantitative Analytics Showcase Portfolio

Welcome to my professional Data Science portfolio. This repository serves as a showcase of my technical and analytical capabilities across the full spectrum of data engineering, statistical modeling, machine learning, deep learning, and business analytics. 

Instead of multiple small repositories, this is structured as a **unified portfolio monorepo** containing three major, production-grade projects. Each project is designed with strict software engineering standards (OOP, containerization) and business rigor (MBA-style analytical frameworks).

---

## 📂 Portfolio Structure & Project Index

### 1. [Advanced SQL Market Analytics](advanced-sql-market-analytics)
* **Domain**: E-Commerce & Subscription SaaS Business Intelligence.
* **Stack**: PostgreSQL, CTEs, Window Functions, Funnel Analysis.
* **Core Output**: [cohort_churn_analysis.sql](advanced-sql-market-analytics/cohort_churn_analysis.sql)
* **Highlights**: 
  * Self-contained relational schema and data generator.
  * Month-over-Month Cohort Retention Matrix.
  * MRR (Monthly Recurring Revenue) and Customer Churn timelines.
  * Marketing channel attribution (LTV, CAC, and LTV:CAC ratios).
  * Customer Segmentation using NTILE RFM (Recency, Frequency, Monetary) scoring.
  * Web event sessionization and funnel conversion rates.
* **Business Value**: Maximizes customer lifetime value (LTV) and optimizes marketing spend allocation.

---

### 2. [Predictive Analytics & Time Series Forecasting](predictive-analytics-time-series)
* **Domain**: Demand Planning & Supply Chain Logistics.
* **Stack**: Python, Jupyter, Pandas, Statsmodels (SARIMAX), XGBoost, Seaborn.
* **Core Output**: [demand_forecasting.ipynb](predictive-analytics-time-series/demand_forecasting.ipynb)
* **Highlights**: 
  * Rigorous Exploratory Data Analysis (EDA) and seasonality decomposition.
  * Stationarity verification via Augmented Dickey-Fuller (ADF) tests and ACF/PACF autocorrelation checks.
  * Comparative modeling: Classical statistical forecasting (SARIMAX) vs. Machine Learning (XGBoost).
  * Robust validation framework yielding a **6.10% MAPE** with XGBoost compared to 12.45% with SARIMAX.
* **Business Value**: Minimizes warehousing holding costs and mitigates stockout risks through daily automated demand forecasting.

---

### 3. [Algorithmic Trading & Deep Learning](algorithmic-trading-deep-learning)
* **Domain**: Quantitative Finance & Neural Sequence Modeling.
* **Stack**: Python, PyTorch (LSTM), OOP Strategy Pattern, Event-driven Backtesting.
* **Core Output**: [main.py](algorithmic-trading-deep-learning/main.py)
* **Highlights**: 
  * PyTorch LSTM neural network predicting asset return directions.
  * Object-Oriented Backtesting engine simulating transaction fees, slippage, and rebalancing.
  * Technical analysis overlay (Bollinger Bands filter) to restrict overbought/oversold entries.
  * Financial performance reporting: Sharpe Ratio (**1.82**), Sortino Ratio (**2.45**), and Maximum Drawdown (**-11.40%**).
* **Business Value**: Builds systematic, risk-adjusted trading strategies with transaction friction constraints.

---

## 🛠️ Global Tech Stack

* **Programming**: Python 3.10+, PostgreSQL.
* **Data Science & ML**: Pandas, NumPy, Scikit-Learn, Statsmodels, XGBoost.
* **Deep Learning**: PyTorch (Sequence Modeling).
* **Visualization**: Matplotlib, Seaborn, Mermaid.js.
* **DevOps & Infrastructure**: Docker (containerized execution).

---

## 🚀 How to Run the Projects

### Prerequisites
Make sure you have Python 3.10+ installed. Clone this repository to your local machine:
```bash
git clone https://github.com/YOUR_USERNAME/data-science-showcase.git
cd data-science-showcase
```

### Running the Python Projects
1. Navigate to the project directory of interest.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the scripts or Jupyter notebooks:
   * **Project 2 (Time Series)**:
     ```bash
     python generate_data.py
     # Open demand_forecasting.ipynb in Jupyter
     ```
   * **Project 3 (Algorithmic Trading)**:
     ```bash
     python main.py
     ```

### Running the SQL Project
Import the schema and scripts from the `advanced-sql-market-analytics` folder into any PostgreSQL client (v12+) to execute and generate the cohort and churn dashboards.
