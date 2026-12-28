# Business Requirements Document (BRD)

**Project:** Olist Delivery & Customer Satisfaction Analysis  
**Business Question:** Do late deliveries lower review scores, and what should the company fix first?

---

## 1. Problem Statement
Customer satisfaction is critical for repeat purchases and brand trust in e-commerce. Olist needs to understand whether late deliveries directly reduce customer review scores and identify which operational areas—such as specific regions, product categories, or sellers—contribute most to delivery delays so leadership can prioritize improvements.

## 2. Objectives
Every objective directly supports answering the core business question:
1. **Measure delivery impact on satisfaction:** Quantify how review scores differ between on-time and late deliveries to determine if late deliveries lower review scores.
2. **Identify delay drivers:** Pinpoint the regions, product categories, and sellers with the highest late delivery rates and longest delays to determine what the company should fix first.
3. **Deliver decision-ready reporting:** Provide a repeatable MySQL analysis, an interactive Power BI dashboard, BA documentation, and a GitHub repository to share clear recommendations with stakeholders.

## 3. Stakeholders
- **Operations & Logistics Team:** Uses delay insights to improve carrier performance, shipping estimates, and regional fulfillment.
- **Seller Management Team:** Monitors seller-level dispatch and delivery performance to address underperforming merchants.
- **Customer Experience Team:** Tracks how delivery timeliness affects customer review scores and satisfaction.
- **Executive Leadership:** Reviews high-level KPIs and prioritized action items to allocate resources.

## 4. Scope and Out of Scope

**In Scope:**
- Analyzing historical Olist order, customer, seller, product, payment/order item, and review datasets in MySQL 8.0.
- Evaluating delivery timeliness (`DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)`), review scores, and sales volume across time, states, and categories.
- Producing MySQL scripts, Python exploratory analysis, a Power BI Desktop dashboard, BA documents, and a GitHub project page.

**Out of Scope:**
- Real-time order tracking or live ERP/carrier API integrations.
- Predictive machine learning models for future delivery times or churn.
- Financial cost-benefit modeling of carrier contract changes.
- Modifying source transaction records in production systems.

## 5. Key Performance Indicators (KPIs)

A **late order** is defined as `DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)`.

| KPI | Definition | Formula |
| :--- | :--- | :--- |
| **Sales** | Total monetary value of order items (price plus freight) | $\text{Sales} = \sum (\text{price} + \text{freight\_value})$ |
| **Late Delivery Rate** | Percentage of delivered orders where `DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)` | $\text{Late Delivery Rate} = \frac{\text{Count of Late Delivered Orders}}{\text{Total Delivered Orders}} \times 100\%$ |
| **Average Review Score** | Mean customer satisfaction rating (1 to 5 scale), using only the latest review per order | $\text{Average Review Score} = \frac{\sum \text{review\_score (latest per order)}}{\text{Count of Reviewed Orders}}$ |
| **Days Late** | Number of days an order arrived after its estimated delivery date (for late orders) | $\text{Days Late} = \text{DATEDIFF}(\text{DATE}(\text{order\_delivered\_customer\_date}), \text{DATE}(\text{order\_estimated\_delivery\_date}))$ |

## 6. Functional Requirements
1. **FR1 – Database Setup:** Store and structure the Olist CSV datasets in a MySQL 8.0 database (`olist_analysis`) with `utf8mb4` encoding.
2. **FR2 – Data Cleaning & Validation:** Handle missing delivery dates, exclude or flag non-delivered orders when calculating delivery KPIs, and standardize date formats.
3. **FR3 – Delivery & Review Analysis:** Calculate all defined KPIs in MySQL and Python, comparing review scores for on-time versus late orders and across delay duration buckets.
4. **FR4 – Root-Cause Segmentation:** Break down late delivery rate, days late, sales, and average review score by customer state, seller state, product category, and time period.
5. **FR5 – Interactive Dashboard:** Build a Power BI Desktop dashboard displaying executive KPIs, on-time vs. late review comparisons, geographic hotspots, and category/seller filters.
6. **FR6 – Documentation & Publishing:** Publish clean SQL scripts, analysis outputs, BA documents, and dashboard screenshots to GitHub.

## 7. Assumptions, Limitations, and Success Criteria

**Assumptions:**
- Olist Kaggle CSV files are complete and accurate representations of historical orders and reviews.
- Delivery timeliness is measured using the customer-facing estimated delivery date as the promised benchmark.

**Limitations:**
- Historical dataset only; results reflect past performance and cannot capture current carrier operations.
- Cancelled, unavailable, or undelivered orders lack a delivered timestamp and are excluded from late delivery rate calculations.
- Review scores may also be influenced by non-delivery factors (e.g., product quality) not isolated in delivery timestamps.

**Success Criteria:**
- All MySQL scripts execute without errors and produce consistent KPI totals.
- The Power BI dashboard accurately reflects the SQL/Python metrics and enables filtering by region and category.
- The analysis clearly answers whether late deliveries lower review scores and provides a prioritized list of operational areas to fix first.
