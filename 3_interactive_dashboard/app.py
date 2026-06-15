import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Executive Dashboard", page_icon="📈", layout="wide")

# --- MOCK DATA GENERATION ---
@st.cache_data
def load_data():
    np.random.seed(42)
    dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq='D')
    categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports']
    
    data = []
    for date in dates:
        for cat in categories:
            sales = int(np.random.normal(loc=100, scale=20))
            revenue = sales * np.random.uniform(20.0, 150.0)
            data.append([date, cat, sales, revenue])
            
    df = pd.DataFrame(data, columns=['Date', 'Category', 'Sales', 'Revenue'])
    return df

df = load_data()

# --- SIDEBAR ---
st.sidebar.header("Filters ⚙️")
selected_category = st.sidebar.multiselect(
    "Select Product Categories:",
    options=df['Category'].unique(),
    default=df['Category'].unique()
)

# Apply filters
df_selection = df[df['Category'].isin(selected_category)]

# --- MAIN PAGE ---
st.title("📊 Executive Sales Dashboard")
st.markdown("##")

# --- TOP KPIs ---
total_revenue = int(df_selection['Revenue'].sum())
total_sales = int(df_selection['Sales'].sum())
avg_sale_value = round(total_revenue / total_sales, 2) if total_sales > 0 else 0

left_column, middle_column, right_column = st.columns(3)
with left_column:
    st.subheader("Total Revenue")
    st.subheader(f"US $ {total_revenue:,}")
with middle_column:
    st.subheader("Total Sales")
    st.subheader(f"{total_sales:,}")
with right_column:
    st.subheader("Average Order Value")
    st.subheader(f"US $ {avg_sale_value}")

st.markdown("---")

# --- CHARTS ---
col1, col2 = st.columns(2)

# Chart 1: Sales by Category (Bar Chart)
sales_by_category = df_selection.groupby('Category')['Sales'].sum().reset_index()
fig_sales = px.bar(
    sales_by_category, 
    x="Category", 
    y="Sales", 
    title="<b>Total Sales by Category</b>",
    color_discrete_sequence=["#0083B8"] * len(sales_by_category),
    template="plotly_white",
)
col1.plotly_chart(fig_sales, use_container_width=True)

# Chart 2: Revenue Over Time (Line Chart)
revenue_over_time = df_selection.groupby('Date')['Revenue'].sum().reset_index()
fig_revenue = px.line(
    revenue_over_time, 
    x="Date", 
    y="Revenue", 
    title="<b>Revenue Trend Over Time</b>",
    template="plotly_white"
)
col2.plotly_chart(fig_revenue, use_container_width=True)

# --- FOOTER ---
st.markdown("---")
st.markdown("*Dashboard built by [Your Name]* | *Data Analyst Portfolio*")
