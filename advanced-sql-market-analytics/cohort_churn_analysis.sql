-- ============================================================================
-- PROJECT: Enterprise Customer Cohort & Churn Analytics
-- DATABASE COMPATIBILITY: PostgreSQL 12+
-- CONCEPT: Customer Retention, Churn Analysis, LTV, RFM, & Funnel Tracking
-- ============================================================================

-- ----------------------------------------------------------------------------
-- SCHEMA CREATION & SCHEMA DESIGN
-- ----------------------------------------------------------------------------

DROP TABLE IF EXISTS marketing_spend CASCADE;
DROP TABLE IF EXISTS web_events CASCADE;
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS subscriptions CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- 1. Users Table (Core customer directory)
CREATE TABLE users (
    user_id VARCHAR(50) PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    signup_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    signup_channel VARCHAR(50) NOT NULL,
    country VARCHAR(50) NOT NULL
);

-- 2. Subscriptions Table (SaaS/Subscription tracking)
CREATE TABLE subscriptions (
    subscription_id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50) REFERENCES users(user_id),
    plan_name VARCHAR(50) NOT NULL,            -- 'Basic', 'Pro', 'Enterprise'
    status VARCHAR(20) NOT NULL,               -- 'active', 'cancelled', 'expired'
    billing_period VARCHAR(20) NOT NULL,       -- 'monthly', 'annual'
    monthly_price NUMERIC(10, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE                              -- NULL if active
);

-- 3. Transactions Table (Revenue ledger)
CREATE TABLE transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    subscription_id VARCHAR(50) REFERENCES subscriptions(subscription_id),
    user_id VARCHAR(50) REFERENCES users(user_id),
    payment_date TIMESTAMP WITH TIME ZONE NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL        -- 'success', 'refunded', 'failed'
);

-- 4. Web Events (User behavioral events for funnel/sessionization)
CREATE TABLE web_events (
    event_id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) REFERENCES users(user_id),
    event_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    event_type VARCHAR(50) NOT NULL,           -- 'page_view', 'add_to_cart', 'checkout', 'subscribe'
    page_url VARCHAR(255) NOT NULL
);

-- 5. Marketing Spend (For CAC calculation)
CREATE TABLE marketing_spend (
    campaign_date DATE NOT NULL,
    channel VARCHAR(50) NOT NULL,
    spend NUMERIC(10, 2) NOT NULL,
    PRIMARY KEY (campaign_date, channel)
);


-- ----------------------------------------------------------------------------
-- SELF-CONTAINED MOCK DATA GENERATOR (Pure SQL CTEs & series generation)
-- ----------------------------------------------------------------------------

-- Seed users, marketing spend, subscriptions, transactions and web logs for a 12-month period (2025-01-01 to 2025-12-31)
INSERT INTO marketing_spend (campaign_date, channel, spend)
SELECT 
    gs::date as campaign_date,
    channel,
    CASE 
        WHEN channel = 'Google Ads' THEN ROUND((RANDOM() * 200 + 100)::numeric, 2)
        WHEN channel = 'Meta Ads' THEN ROUND((RANDOM() * 300 + 150)::numeric, 2)
        WHEN channel = 'Organic Search' THEN 0.00
        ELSE ROUND((RANDOM() * 100 + 50)::numeric, 2)
    END as spend
FROM generate_series('2025-01-01'::date, '2025-12-31'::date, '1 day'::interval) gs
CROSS JOIN (
    SELECT unnest(ARRAY['Google Ads', 'Meta Ads', 'Organic Search', 'Referral']) as channel
) c;

-- Insert Mock Users
INSERT INTO users (user_id, email, signup_timestamp, signup_channel, country)
SELECT 
    'USR_' || LPAD(gs::text, 5, '0') as user_id,
    'user_' || gs || '@example.com' as email,
    '2025-01-01'::timestamp with time zone + (gs * interval '8.7 hours') as signup_timestamp,
    (ARRAY['Google Ads', 'Meta Ads', 'Organic Search', 'Referral'])[mod(gs, 4) + 1] as signup_channel,
    (ARRAY['USA', 'UK', 'Germany', 'France', 'Canada'])[mod(gs, 5) + 1] as country
FROM generate_series(1, 1000) gs;

-- Insert Mock Subscriptions (Basic, Pro, Enterprise)
INSERT INTO subscriptions (subscription_id, user_id, plan_name, status, billing_period, monthly_price, start_date, end_date)
SELECT 
    'SUB_' || LPAD(gs::text, 5, '0') as subscription_id,
    'USR_' || LPAD(gs::text, 5, '0') as user_id,
    plan_name,
    CASE 
        WHEN churn_factor < 0.35 THEN 'cancelled'
        ELSE 'active'
    END as status,
    billing_period,
    CASE 
        WHEN plan_name = 'Basic' THEN 19.99
        WHEN plan_name = 'Pro' THEN 49.99
        ELSE 149.99
    END as monthly_price,
    start_date,
    CASE 
        WHEN churn_factor < 0.35 THEN (start_date + (churn_months * interval '1 month'))::date
        ELSE NULL
    END as end_date
FROM (
    SELECT 
        gs,
        (ARRAY['Basic', 'Pro', 'Enterprise'])[mod(gs, 3) + 1] as plan_name,
        (ARRAY['monthly', 'annual'])[mod(gs, 2) + 1] as billing_period,
        ('2025-01-01'::date + (gs * interval '8.7 hours')::interval)::date as start_date,
        random() as churn_factor,
        mod(gs, 6) + 1 as churn_months
    FROM generate_series(1, 1000) gs
) sub_gen;

-- Insert Mock Transactions based on subscriptions
INSERT INTO transactions (transaction_id, subscription_id, user_id, payment_date, amount, payment_status)
SELECT 
    'TXN_' || LPAD((sub.gs * 100 + months.m)::text, 7, '0') as transaction_id,
    sub.subscription_id,
    sub.user_id,
    (sub.start_date + (months.m * interval '1 month') + random() * interval '12 hours')::timestamp with time zone as payment_date,
    CASE 
        WHEN sub.billing_period = 'annual' THEN sub.monthly_price * 10.0 -- discounted
        ELSE sub.monthly_price
    END as amount,
    'success' as payment_status
FROM (
    SELECT 
        subscription_id, 
        user_id, 
        start_date, 
        end_date, 
        monthly_price, 
        billing_period, 
        status,
        ROW_NUMBER() OVER(ORDER BY subscription_id) as gs
    FROM subscriptions
) sub
CROSS JOIN generate_series(0, 11) months(m)
WHERE 
    sub.start_date + (months.m * interval '1 month') <= COALESCE(sub.end_date, '2025-12-31'::date)
    AND (
        sub.billing_period = 'monthly' 
        OR (sub.billing_period = 'annual' AND months.m = 0)
    );

-- Insert Mock Web Events (Funnel generation)
INSERT INTO web_events (user_id, event_timestamp, event_type, page_url)
SELECT 
    u.user_id,
    u.signup_timestamp - (random() * interval '2 hours') as event_timestamp,
    'page_view' as event_type,
    '/home' as page_url
FROM users u
UNION ALL
SELECT 
    u.user_id,
    u.signup_timestamp - (random() * interval '1 hour') as event_timestamp,
    'add_to_cart' as event_type,
    '/pricing' as page_url
FROM users u WHERE mod(u.signup_timestamp::timestamp::date - '2025-01-01'::date, 5) IN (0, 1, 2, 3)
UNION ALL
SELECT 
    u.user_id,
    u.signup_timestamp - (random() * interval '10 minutes') as event_timestamp,
    'checkout' as event_type,
    '/checkout' as page_url
FROM users u WHERE mod(u.signup_timestamp::timestamp::date - '2025-01-01'::date, 5) IN (0, 1, 2)
UNION ALL
SELECT 
    u.user_id,
    u.signup_timestamp as event_timestamp,
    'subscribe' as event_type,
    '/success' as page_url
FROM users u WHERE mod(u.signup_timestamp::timestamp::date - '2025-01-01'::date, 5) IN (0, 1);


-- ============================================================================
-- BUSINESS METRICS PIPELINES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- ANALYSIS 1: Customer Cohort Retention Matrix (Month-over-Month)
-- ----------------------------------------------------------------------------

WITH cohort_definition AS (
    -- Define the cohort for each user based on their signup month
    SELECT 
        user_id,
        DATE_TRUNC('month', signup_timestamp)::date AS cohort_month
    FROM users
),

active_users_by_month AS (
    -- Determine which month a user paid/interacted with the SaaS platform
    SELECT DISTINCT
        sub.user_id,
        DATE_TRUNC('month', tx.payment_date)::date AS activity_month
    FROM subscriptions sub
    JOIN transactions tx ON sub.subscription_id = tx.subscription_id
    WHERE tx.payment_status = 'success'
),

cohort_sizes AS (
    -- Get baseline user count per cohort
    SELECT 
        cohort_month,
        COUNT(DISTINCT user_id) AS cohort_size
    FROM cohort_definition
    GROUP BY cohort_month
),

cohort_retention AS (
    -- Calculate how many users from each cohort were active in subsequent months
    SELECT 
        c.cohort_month,
        a.activity_month,
        -- Calculate index of the month relative to cohort signup (0 = signup month, 1 = Month 1, etc.)
        EXTRACT(YEAR FROM age(a.activity_month, c.cohort_month)) * 12 + 
        EXTRACT(MONTH FROM age(a.activity_month, c.cohort_month)) AS period_index,
        COUNT(DISTINCT c.user_id) AS active_users
    FROM cohort_definition c
    JOIN active_users_by_month a ON c.user_id = a.user_id
    WHERE a.activity_month >= c.cohort_month
    GROUP BY c.cohort_month, a.activity_month
)

SELECT 
    cr.cohort_month,
    cs.cohort_size,
    MAX(CASE WHEN cr.period_index = 0 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_0,
    MAX(CASE WHEN cr.period_index = 1 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_1,
    MAX(CASE WHEN cr.period_index = 2 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_2,
    MAX(CASE WHEN cr.period_index = 3 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_3,
    MAX(CASE WHEN cr.period_index = 4 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_4,
    MAX(CASE WHEN cr.period_index = 5 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_5,
    MAX(CASE WHEN cr.period_index = 6 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_6,
    MAX(CASE WHEN cr.period_index = 7 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_7,
    MAX(CASE WHEN cr.period_index = 8 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_8,
    MAX(CASE WHEN cr.period_index = 9 THEN ROUND((cr.active_users::numeric / cs.cohort_size) * 100, 2) END) AS month_9
FROM cohort_retention cr
JOIN cohort_sizes cs ON cr.cohort_month = cs.cohort_month
GROUP BY cr.cohort_month, cs.cohort_size
ORDER BY cr.cohort_month;


-- ----------------------------------------------------------------------------
-- ANALYSIS 2: Subscription Transitions and Churn Event Tracking
-- ----------------------------------------------------------------------------

WITH sub_lifecycle AS (
    -- Capture the active lifetime of subscriptions per month using window functions
    SELECT 
        subscription_id,
        user_id,
        plan_name,
        monthly_price,
        start_date AS period_start,
        COALESCE(end_date, '2025-12-31'::date) AS period_end
    FROM subscriptions
),

monthly_active_flags AS (
    -- Expand to monthly view and identify active vs churned states using LAG/LEAD
    SELECT 
        months.month_date,
        s.subscription_id,
        s.user_id,
        s.plan_name,
        s.monthly_price,
        -- Check if subscription was active during the month
        CASE 
            WHEN s.period_start <= months.month_date AND s.period_end >= months.month_date THEN 1
            ELSE 0
        END as is_active,
        -- Next month active check to determine MoM churn
        LEAD(CASE WHEN s.period_start <= months.month_date AND s.period_end >= months.month_date THEN 1 ELSE 0 END, 1) 
            OVER(PARTITION BY s.subscription_id ORDER BY months.month_date) AS is_active_next_month
    FROM (
        SELECT generate_series('2025-01-01'::date, '2025-12-31'::date, '1 month'::interval)::date as month_date
    ) months
    JOIN sub_lifecycle s ON s.period_start <= months.month_date
),

monthly_aggregates AS (
    -- Sum active customers and active monthly revenue (MRR)
    SELECT 
        month_date,
        SUM(is_active) AS active_customers,
        SUM(CASE WHEN is_active = 1 THEN monthly_price ELSE 0 END) AS monthly_recurring_revenue,
        -- Churn event: Active this month, but not active next month
        SUM(CASE WHEN is_active = 1 AND COALESCE(is_active_next_month, 0) = 0 THEN 1 ELSE 0 END) AS churned_customers,
        SUM(CASE WHEN is_active = 1 AND COALESCE(is_active_next_month, 0) = 0 THEN monthly_price ELSE 0 END) AS churned_mrr
    FROM monthly_active_flags
    GROUP BY month_date
)

SELECT 
    month_date,
    active_customers,
    monthly_recurring_revenue AS mrr,
    churned_customers,
    churned_mrr,
    ROUND((churned_customers::numeric / NULLIF(active_customers, 0)) * 100, 2) AS customer_churn_rate,
    ROUND((churned_mrr::numeric / NULLIF(monthly_recurring_revenue, 0)) * 100, 2) AS revenue_churn_rate
FROM monthly_aggregates
ORDER BY month_date;


-- ----------------------------------------------------------------------------
-- ANALYSIS 3: Customer Acquisition Cost (CAC) vs. Customer Lifetime Value (LTV)
-- ----------------------------------------------------------------------------

WITH user_revenue AS (
    -- Calculate total lifetime spend per user
    SELECT 
        user_id,
        SUM(amount) AS lifetime_value
    FROM transactions
    WHERE payment_status = 'success'
    GROUP BY user_id
),

channel_performance AS (
    -- Aggregate marketing spend by channel
    SELECT 
        channel,
        SUM(spend) AS total_spend
    FROM marketing_spend
    GROUP BY channel
),

customer_metrics AS (
    -- Join users to their lifetime value and channel spend
    SELECT 
        u.signup_channel,
        COUNT(DISTINCT u.user_id) AS total_acquired_customers,
        AVG(ur.lifetime_value) AS average_user_ltv,
        SUM(ur.lifetime_value) AS total_channel_revenue
    FROM users u
    LEFT JOIN user_revenue ur ON u.user_id = ur.user_id
    GROUP BY u.signup_channel
)

SELECT 
    cm.signup_channel AS channel,
    cm.total_acquired_customers,
    ROUND(cm.average_user_ltv, 2) AS average_ltv,
    ROUND(COALESCE(cp.total_spend, 0.0), 2) AS total_marketing_spend,
    ROUND((COALESCE(cp.total_spend, 0.0) / NULLIF(cm.total_acquired_customers, 0)), 2) AS customer_acquisition_cost_cac,
    ROUND(cm.average_user_ltv / NULLIF((COALESCE(cp.total_spend, 0.0) / NULLIF(cm.total_acquired_customers, 0)), 0), 2) AS ltv_to_cac_ratio
FROM customer_metrics cm
LEFT JOIN channel_performance cp ON cm.signup_channel = cp.channel
ORDER BY ltv_to_cac_ratio DESC;


-- ----------------------------------------------------------------------------
-- ANALYSIS 4: RFM (Recency, Frequency, Monetary) Customer Segmentation
-- ----------------------------------------------------------------------------

WITH customer_txn_stats AS (
    -- Retrieve statistics for RFM scoring
    SELECT 
        user_id,
        -- Recency: Days since last transaction
        EXTRACT(DAY FROM ('2026-01-01'::timestamp with time zone - MAX(payment_date))) AS recency_days,
        -- Frequency: Count of purchase transactions
        COUNT(transaction_id) AS transaction_count,
        -- Monetary: Total revenue spent
        SUM(amount) AS total_spent
    FROM transactions
    WHERE payment_status = 'success'
    GROUP BY user_id
),

rfm_scoring AS (
    -- Rank customers based on RFM scores using NTILE window functions (1 = worst, 5 = best)
    SELECT 
        user_id,
        recency_days,
        transaction_count,
        total_spent,
        -- Low recency is better (recent purchase), so we reverse the ranking
        NTILE(5) OVER(ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER(ORDER BY transaction_count ASC) AS f_score,
        NTILE(5) OVER(ORDER BY total_spent ASC) AS m_score
    FROM customer_txn_stats
),

customer_segments AS (
    -- Map R, F, M scores to marketing segments
    SELECT 
        user_id,
        recency_days,
        transaction_count,
        total_spent,
        r_score,
        f_score,
        m_score,
        (r_score + f_score + m_score) / 3.0 AS aggregate_score,
        CASE 
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score < 2 THEN 'Recent Signups'
            WHEN r_score < 2 AND f_score >= 3 AND m_score >= 3 THEN 'At Risk / Slipping'
            WHEN r_score < 2 AND f_score < 2 THEN 'Churned'
            ELSE 'Potential Loyalists'
        END AS segments
    FROM rfm_scoring
)

SELECT 
    segments,
    COUNT(DISTINCT user_id) AS total_customers,
    ROUND(AVG(recency_days), 1) AS average_recency_days,
    ROUND(AVG(transaction_count), 2) AS average_transactions,
    ROUND(AVG(total_spent), 2) AS average_spend,
    ROUND((COUNT(DISTINCT user_id)::numeric / (SELECT COUNT(*) FROM users)) * 100, 2) AS customer_percentage
FROM customer_segments
GROUP BY segments
ORDER BY average_spend DESC;


-- ----------------------------------------------------------------------------
-- ANALYSIS 5: User Sessionization & Funnel Conversion Analysis
-- ----------------------------------------------------------------------------

WITH event_lag AS (
    -- Determine lag time between consecutive actions for session boundaries
    SELECT 
        user_id,
        event_timestamp,
        event_type,
        LAG(event_timestamp) OVER (PARTITION BY user_id ORDER BY event_timestamp) AS prev_event_time
    FROM web_events
),

session_boundaries AS (
    -- Identify the start of a new session if inactivity exceeds 30 minutes
    SELECT 
        user_id,
        event_timestamp,
        event_type,
        CASE 
            WHEN prev_event_time IS NULL OR EXTRACT(EPOCH FROM (event_timestamp - prev_event_time)) > 1800 THEN 1
            ELSE 0
        END AS new_session_start
    FROM event_lag
),

sessions AS (
    -- Accumulate new session indicators to define unique Session IDs
    SELECT 
        user_id,
        event_timestamp,
        event_type,
        SUM(new_session_start) OVER (PARTITION BY user_id ORDER BY event_timestamp ROWS UNBOUNDED PRECEDING) AS session_number
    FROM session_boundaries
),

funnel_stages AS (
    -- Map users who completed different events in the conversion pipeline
    SELECT 
        user_id,
        MAX(CASE WHEN event_type = 'page_view' THEN 1 ELSE 0 END) AS step_1_page_view,
        MAX(CASE WHEN event_type = 'add_to_cart' THEN 1 ELSE 0 END) AS step_2_add_to_cart,
        MAX(CASE WHEN event_type = 'checkout' THEN 1 ELSE 0 END) AS step_3_checkout,
        MAX(CASE WHEN event_type = 'subscribe' THEN 1 ELSE 0 END) AS step_4_subscribe
    FROM sessions
    GROUP BY user_id
)

-- Compute funnel drop-offs and overall conversion rates
SELECT 
    SUM(step_1_page_view) AS page_views,
    SUM(step_2_add_to_cart) AS cart_additions,
    SUM(step_3_checkout) AS checkout_visits,
    SUM(step_4_subscribe) AS subscriptions_completed,
    -- Step-over-step conversions
    ROUND((SUM(step_2_add_to_cart)::numeric / NULLIF(SUM(step_1_page_view), 0)) * 100, 2) AS page_to_cart_rate,
    ROUND((SUM(step_3_checkout)::numeric / NULLIF(SUM(step_2_add_to_cart), 0)) * 100, 2) AS cart_to_checkout_rate,
    ROUND((SUM(step_4_subscribe)::numeric / NULLIF(SUM(step_3_checkout), 0)) * 100, 2) AS checkout_to_sub_rate,
    -- Absolute conversion rate (Funnel Efficiency)
    ROUND((SUM(step_4_subscribe)::numeric / NULLIF(SUM(step_1_page_view), 0)) * 100, 2) AS overall_conversion_rate
FROM funnel_stages;
