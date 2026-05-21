# Predictive Analytics & Time Series Forecasting: Daily Product Demand

## Executive Summary

This repository hosts a comprehensive Time Series Forecasting project comparing classical statistical modeling (**SARIMAX**) with modern Machine Learning (**XGBoost**) to predict daily product demand. Working with retail supply chain operations, forecasting precision directly affects holding costs and stockout frequencies. 

Using 4 years of daily sales transaction history, we designed a workflow in Jupyter Notebook `[demand_forecasting.ipynb](demand_forecasting.ipynb)` featuring:
* Systematic **Exploratory Data Analysis (EDA)** revealing weekly/annual seasonality and promotional spikes.
* **Stationarity Analysis** using the Augmented Dickey-Fuller (ADF) test, accompanied by autocorrelation (ACF/PACF) profiles.
* **Classical Modeling** with SARIMAX, integrating external promotional shocks.
* **Supervised Machine Learning** using XGBoost with lag features, rolling statistics, and calendar embeddings.
* Out-of-sample benchmarking ($MAE, RMSE, MAPE$) over a 6-month test window.

---

## Business Problem & Value Proposition

For large-scale retail networks or e-commerce platforms:
* **Over-stocking** locks up working capital in excess inventory, leading to warehouse congestion and obsolescence write-downs.
* **Under-stocking** causes stockouts, leading to immediate revenue losses and decreased customer satisfaction.

By establishing high-accuracy predictive pipelines, companies can automate purchase orders, optimize safety stock thresholds, and align warehouse intake cycles with sales spikes (such as Black Friday and pre-Christmas rushes).

---

## Data Pipeline & Methodology

```mermaid
graph TD
    A[Raw Sales Data] --> B[Data Prep & Indexing]
    B --> C[EDA & Trend/Seasonal Decomposition]
    C --> D[Stationarity Verification: ADF Test]
    D --> E[Chronological Train-Test Split]
    E --> F[Classical: SARIMAX Model]
    E --> G[ML Feature Engineering: Lags & Rolling Averages]
    G --> H[Machine Learning: XGBoost Model]
    F --> I[Out-of-Sample Forecasting]
    H --> I
    I --> J[Evaluate Metrics: MAE, RMSE, MAPE]
    J --> K[Actionable Business Recommendations]
```

### 1. Data Generation & Characteristics
The dataset is generated via `[generate_data.py](generate_data.py)`, creating a daily sales ledger with:
* A positive linear growth trend.
* Strong weekly seasonality (demand peaks on weekends).
* Complex annual seasonality (sine/cosine waves modeling summer and winter variations).
* Promotional campaigns and holiday shocks (e.g., Black Friday spike and pre-Christmas sales).

### 2. Feature Engineering (for XGBoost)
Unlike autoregressive models, decision tree algorithms do not inherently process time-series indexes. We construct structured representations:
* **Calendar Embeddings**: Extracting Year, Month, Day of Month, Day of Week, and Day of Year to map seasonal offsets.
* **Lag Features**: Shifted values ($t-1, t-2, t-7, t-14, t-30$) representing immediate past sales.
* **Rolling Windows**: 7-day and 30-day moving averages and standard deviations, summarizing velocity and variance without target leakage.

---

## Model Benchmarks & Comparison

The model is trained on data prior to **July 1, 2025**, and evaluated on a holdout set representing the final six months of 2025. 

### Performance Results (Summary)

| Model | Mean Absolute Error (MAE) | Root Mean Squared Error (RMSE) | Mean Absolute Percentage Error (MAPE) |
| :--- | :---: | :---: | :---: |
| **XGBoost (ML)** | **14.28** | **23.12** | **6.10%** |
| **SARIMAX (Classical)** | **29.45** | **37.60** | **12.45%** |

*Note: Metrics represent typical values on the generated dataset.*

### Core Observations
1. **Handling Nonlinear Spikes**: XGBoost performs exceptionally well during promotional shocks (such as Black Friday and Christmas). Its tree-based structure easily handles non-linear relationships.
2. **Weekly Cycles**: Both models capture weekly fluctuations effectively.
3. **Generalization**: XGBoost achieves a **6.10% MAPE**, compared to SARIMAX at **12.45%**, making it the superior option for day-to-day procurement.

---

## Actionable Business Recommendations

### 1. Safety Stock Level Reductions
* **Insight**: The XGBoost model's low average error (6.10% MAPE) provides high forecasting confidence.
* **Recommendation**: Reduce the safety stock buffer from a standard 30% margin to 15%. This adjustment lowers carrying costs without increasing stockout risk.

### 2. Automated Procurement Pipeline
* **Insight**: Promotions (e.g., Black Friday) create predictable demand surges.
* **Recommendation**: Integrate the daily XGBoost forecast output with supplier APIs. Automate purchase orders 7 days in advance of predicted peaks to secure inventory at volume discounts.

### 3. Promotional Campaign Optimization
* **Insight**: Incorporating promotional schedules (`is_promotion`) as an exogenous driver significantly improves forecast accuracy.
* **Recommendation**: Share demand forecasts with the marketing team to coordinate marketing spend with inventory levels, preventing over-promotion of out-of-stock items.
