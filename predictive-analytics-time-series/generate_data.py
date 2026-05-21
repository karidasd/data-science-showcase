import os
import numpy as np
import pandas as pd

def generate_demand_data(start_date="2022-01-01", end_date="2025-12-31", random_seed=42):
    """
    Generates a realistic synthetic time series dataset representing daily product sales/demand.
    Includes linear trend, weekly seasonality, annual seasonality, promotional shocks, holiday effects, and noise.
    """
    np.random.seed(random_seed)
    
    # Generate date range
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    n_days = len(dates)
    
    # 1. Base Demand and Linear Trend
    # Starts at 150 units, growing to ~250 units over 4 years
    base_demand = 150
    trend = 0.07 * np.arange(n_days)
    
    # 2. Weekly Seasonality (Higher demand on Friday/Saturday/Sunday)
    # Weekdays: Monday=0, ..., Sunday=6
    weekday_factors = {0: 1.0, 1: 0.95, 2: 0.98, 3: 1.05, 4: 1.25, 5: 1.40, 6: 1.20}
    weekly_seasonality = np.array([weekday_factors[day] for day in dates.weekday])
    
    # 3. Annual Seasonality (Sine wave + specific holiday peaks)
    # Seasonal peak around mid-summer (July) and winter holidays (December)
    day_of_year = dates.dayofyear
    annual_seasonality = 1.0 + 0.20 * np.sin(2 * np.pi * day_of_year / 365.25) + \
                          0.10 * np.cos(4 * np.pi * day_of_year / 365.25)
    
    # 4. Holiday & Promotional Shocks (e.g., Black Friday in late November, Christmas peak)
    holiday_effect = np.ones(n_days)
    for i, date in enumerate(dates):
        # Black Friday (fourth Friday of November) - huge spike
        if date.month == 11 and date.weekday() == 4 and 22 <= date.day <= 28:
            holiday_effect[i] = 2.5  # 150% increase
        # Pre-Christmas shopping rush (Dec 15 - Dec 23)
        elif date.month == 12 and 15 <= date.day <= 23:
            holiday_effect[i] = 1.6  # 60% increase
        # Post-holiday slump (Jan 1 - Jan 10)
        elif date.month == 1 and 1 <= date.day <= 10:
            holiday_effect[i] = 0.7  # 30% decrease
            
    # 5. Random Noise (Gaussian noise + multiplicative noise)
    noise = np.random.normal(loc=0, scale=12, size=n_days)
    
    # Combine signals to calculate target demand
    demand = (base_demand + trend) * weekly_seasonality * annual_seasonality * holiday_effect + noise
    
    # Ensure no negative sales
    demand = np.clip(demand, a_min=10, a_max=None)
    
    # Create DataFrame
    df = pd.DataFrame({
        "date": dates,
        "demand": demand.astype(int),
        "is_promotion": (holiday_effect > 1.2).astype(int)
    })
    
    return df

if __name__ == "__main__":
    print("Generating high-fidelity demand forecasting dataset...")
    df = generate_demand_data()
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    
    # Save to CSV
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data.csv")
    df.to_csv(csv_path, index=False)
    
    try:
        print(f"Dataset successfully created and saved to: {csv_path}")
    except Exception:
        print("Dataset successfully created and saved to sales_data.csv")
    print(df.head())
    print("\nDataset Summary Stats:")
    print(df.describe())
