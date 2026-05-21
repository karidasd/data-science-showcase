# Advanced SQL Market Analytics: Cohort Retention, Churn, LTV & Customer Segmentation

## Executive Summary

This repository demonstrates enterprise-grade SQL capabilities applied to digital SaaS and e-commerce growth metrics. In subscription models, profitability depends on the balance between Customer Acquisition Cost (CAC) and Customer Lifetime Value (LTV). Unchecked customer churn or inefficient marketing funnel conversions can lead to high cash burn and negative unit economics.

Using PostgreSQL, this project establishes a self-contained analytics database schema, generates historical customer activity data, and runs analytical pipelines to evaluate:
1. **User Retention**: Month-over-Month (MoM) Cohort Matrix.
2. **Subscription Health**: Monthly Recurring Revenue (MRR), Customer Churn, and Revenue Churn.
3. **Acquisition Efficiency**: Channel-specific LTV, CAC, and LTV:CAC ratios.
4. **Behavioral Segmentation**: Recency, Frequency, Monetary (RFM) classification.
5. **Funnel Conversions**: Step-by-step user conversion rates from sessionized web logs.

---

## Business Problem & Value Proposition

To scale a SaaS platform, executive teams must understand:
* **Where is customer leakage occurring?** Is it in the initial acquisition funnel, or are customers churning after Month 1, 2, or 3?
* **Which acquisition channels deliver high-quality, high-LTV customers?** Channels with low acquisition costs might attract low-value customers who churn quickly, leading to a poor LTV:CAC ratio.
* **Who are the highest-value users?** How can we segment them for targeted retention campaigns?

This SQL framework provides answers directly from transactional and behavioral data tables, enabling business stakeholders to optimize marketing budgets, improve product onboarding, and deploy personalized retention offers.

---

## Data Pipeline & Schema Architecture

The relational schema represents a classic digital subscription business consisting of five core tables:

```mermaid
erDiagram
    users ||--o{ subscriptions : "has"
    users ||--o{ transactions : "performs"
    users ||--o{ web_events : "logs activity"
    subscriptions ||--o{ transactions : "bills"
    marketing_spend }o--|| users : "acquires (via channel)"

    users {
        VARCHAR user_id PK
        VARCHAR email
        TIMESTAMP signup_timestamp
        VARCHAR signup_channel
        VARCHAR country
    }
    subscriptions {
        VARCHAR subscription_id PK
        VARCHAR user_id FK
        VARCHAR plan_name
        VARCHAR status
        VARCHAR billing_period
        NUMERIC monthly_price
        DATE start_date
        DATE end_date
    }
    transactions {
        VARCHAR transaction_id PK
        VARCHAR subscription_id FK
        VARCHAR user_id FK
        TIMESTAMP payment_date
        NUMERIC amount
        VARCHAR payment_status
    }
    web_events {
        INT event_id PK
        VARCHAR user_id FK
        TIMESTAMP event_timestamp
        VARCHAR event_type
        VARCHAR page_url
    }
    marketing_spend {
        DATE campaign_date PK
        VARCHAR channel PK
        NUMERIC spend
    }
```

* **`users`**: Customer directory tracking signup date, channel, and geography.
* **`subscriptions`**: Record of subscriptions, plans (Basic, Pro, Enterprise), monthly rates, and status.
* **`transactions`**: Transaction history for billing validation.
* **`web_events`**: Clickstream data capturing page visits, shopping cart interactions, and checkouts.
* **`marketing_spend`**: Marketing cost ledger recorded daily per channel for attribution.

---

## SQL Analytics Architecture & Methodology

All calculations are encapsulated in a single, robust script: `[cohort_churn_analysis.sql](cohort_churn_analysis.sql)`.

### 1. Cohort Retention Matrix (Month-over-Month)
* **Objective**: Measure the percentage of users who remain active (paying) in each month following their initial signup.
* **SQL Techniques**: Uses stacked Common Table Expressions (CTEs), timestamp manipulation (`DATE_TRUNC`, `EXTRACT`), and conditional aggregation (`CASE WHEN` pivot) to generate a traditional MoM retention grid.

### 2. Churn Events & MRR Analysis
* **Objective**: Calculate active subscriber counts, Monthly Recurring Revenue (MRR), subscriber churn rates, and revenue churn rates over time.
* **SQL Techniques**: Employs analytic window functions (`LEAD` with partition by subscription ID) to check next-month active flags, identifying subscription status changes and calculating monthly MRR losses.

### 3. Customer Acquisition Cost (CAC) vs. Customer Lifetime Value (LTV)
* **Objective**: Evaluate unit economics by calculating LTV and comparing it to marketing acquisition costs per channel.
* **SQL Techniques**: Integrates transactional aggregates (`SUM`, `AVG`) with marketing cost tables to determine channel CAC, average LTV, and the LTV:CAC ratio.

### 4. RFM Customer Segmentation
* **Objective**: Segment the customer base into actionable cohorts based on Recency (R), Frequency (F), and Monetary value (M).
* **SQL Techniques**: Employs the `NTILE(5)` window function to assign scores (1 to 5) to customers. High-scoring customers represent "Champions," while low-scoring users indicate "Churned" or "At Risk" segments.

### 5. Web Event Sessionization & Funnel Conversion
* **Objective**: Group raw clickstream events into sessions and compute funnel conversion rates.
* **SQL Techniques**: Implements sessionization via a 30-minute inactivity boundary using `LAG(event_timestamp) OVER(...)`. Session IDs are constructed by taking a running sum of boundary breaches, followed by funnel conversion rate aggregations.

---

## Key Insights & Actionable Recommendations

### 1. Retention Cohorts: Identify Month 1 Drop-offs
* **Observation**: If Month 1 retention drops below 75% for certain cohorts (e.g., Summer signups), it suggests an issue with the product onboarding flow or a mismatch in initial user expectations.
* **Recommendation**: Implement post-signup onboarding guides, product tours, and trigger automated emails in the first week to guide users to their "Aha!" moment.

### 2. LTV:CAC Ratio Analysis: Double Down on Organic and Meta Ads
* **Observation**: Suppose organic channels yield a high LTV:CAC ratio (e.g., > 6.0) due to zero acquisition cost, while referral campaigns deliver low ratios (e.g., < 1.5) due to high referral payouts and fast user churn.
* **Recommendation**: Shift marketing budget away from high-churn referral programs and reinvest in Search Engine Optimization (SEO) and targeted Meta Ads campaigns which demonstrate stronger retention profiles.

### 3. RFM Classification: Re-engage "At Risk / Slipping" Segments
* **Observation**: Customers flagged in the "At Risk" segment (high purchase frequency and monetary value historically, but high recency days) represent valuable accounts that are losing interest.
* **Recommendation**: Trigger a win-back discount campaign or have account managers reach out directly to offer personalized support, preventing them from churning.

### 6. Conversion Funnel: Optimize Cart-to-Checkout Conversions
* **Observation**: Funnel analysis reveals a significant conversion drop-off between "add_to_cart" and "checkout" (e.g., only a 40% conversion rate).
* **Recommendation**: Audit the checkout page layout. Remove unnecessary checkout fields, offer guest checkouts, display trust badges, and add real-time support chat to reduce transaction friction.
