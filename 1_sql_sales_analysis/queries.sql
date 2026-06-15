-- ==============================================================================
-- PROJECT: E-Commerce Sales & Revenue Analysis
-- ==============================================================================

/*
Note: This script assumes the tables 'orders', 'order_items', 'customers', 
and 'products' already exist. 
*/

-- ------------------------------------------------------------------------------
-- 1. What are the top 5 product categories by total revenue?
-- Demonstrates: JOINs, GROUP BY, ORDER BY, Aggregations
-- ------------------------------------------------------------------------------
SELECT 
    p.category_id,
    SUM(oi.quantity * oi.price) AS total_revenue,
    COUNT(DISTINCT oi.order_id) AS total_orders
FROM 
    order_items oi
JOIN 
    products p ON oi.product_id = p.product_id
GROUP BY 
    p.category_id
ORDER BY 
    total_revenue DESC
LIMIT 5;


-- ------------------------------------------------------------------------------
-- 2. What is the Month-over-Month (MoM) revenue growth?
-- Demonstrates: CTEs (Common Table Expressions), Window Functions (LAG), Date functions
-- ------------------------------------------------------------------------------
WITH MonthlyRevenue AS (
    SELECT 
        DATE_TRUNC('month', order_date) AS order_month,
        SUM(total_amount) AS revenue
    FROM 
        orders
    GROUP BY 
        DATE_TRUNC('month', order_date)
)
SELECT 
    order_month,
    revenue,
    LAG(revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY order_month)) / 
        NULLIF(LAG(revenue) OVER (ORDER BY order_month), 0) * 100, 
    2) AS mom_growth_percentage
FROM 
    MonthlyRevenue
ORDER BY 
    order_month;


-- ------------------------------------------------------------------------------
-- 3. Which customers are in our top 10% based on lifetime value (LTV)?
-- Demonstrates: Percent_Rank Window Function, Subqueries, Aggregations
-- ------------------------------------------------------------------------------
WITH CustomerLTV AS (
    SELECT 
        c.customer_id,
        c.first_name,
        c.last_name,
        SUM(o.total_amount) AS lifetime_value
    FROM 
        customers c
    JOIN 
        orders o ON c.customer_id = o.customer_id
    GROUP BY 
        c.customer_id, c.first_name, c.last_name
),
RankedCustomers AS (
    SELECT 
        customer_id,
        first_name,
        last_name,
        lifetime_value,
        PERCENT_RANK() OVER (ORDER BY lifetime_value DESC) AS pct_rank
    FROM 
        CustomerLTV
)
SELECT 
    customer_id,
    first_name,
    last_name,
    lifetime_value
FROM 
    RankedCustomers
WHERE 
    pct_rank <= 0.10
ORDER BY 
    lifetime_value DESC;
