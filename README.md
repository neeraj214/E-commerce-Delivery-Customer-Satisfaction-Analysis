# 📦 E-commerce Delivery & Customer Satisfaction Analysis

![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Dataset](https://img.shields.io/badge/Kaggle-Olist%20E--Commerce-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)
![Status](https://img.shields.io/badge/Status-Analysis%20Complete-2EA44F?style=for-the-badge)

## 🎯 Business Question
**Do late deliveries lower review scores, and what should the company fix first?**

---

## 📊 Executive Summary
An end-to-end analysis of **96,470** delivered orders from the **Olist Brazilian E-Commerce** dataset shows a strong statistical association between late deliveries and lower customer review scores *(historical association, not proven causation)*:

- 📉 **Score drop on late deliveries:** On-time orders average **4.29 / 5.00** (**9.27%** 1–2 star reviews), while late orders average **2.27 / 5.00** (**62.40%** 1–2 star reviews) across **95,824** reviewed delivered orders (`89,443` on-time; `6,381` late; `646` excluded for missing reviews).
- ⏳ **Worse with longer delays:** Average review scores fall from **4.29** (`On Time`) to **3.29** (`1–3 days`), **2.10** (`4–7 days`), and **1.70** (`8+ days`, where **79.29%** of reviews are 1–2 stars).
- 🧪 **Statistically significant:** One-sided Mann-Whitney U test confirms on-time orders have higher review scores than late orders (`U = 467,370,637.5`, `p < 0.001`, rank-biserial correlation `r = 0.6378`, probability of superiority `0.8189`).
- 🗺️ **Consistent across segments:** The positive score gap holds in **21 of 21** qualifying customer states and **29 of 29** qualifying product categories (minimum 30 on-time and 30 late orders).
- 🚚 **Primary bottleneck — Carrier Transit:** **Carrier to Customer** transit averages **27.88 days** for late orders vs. **8.00 days** for on-time orders (**+19.87** mean days).
- 🏪 **Secondary bottleneck — Seller Dispatch:** Among single-seller orders (`95,194` evaluated), **27.79%** of late orders missed `shipping_limit_date`, compared to **7.72%** of on-time orders.

---

## 📈 Key Charts

| ⭐ Average Review Score by Delay | ⚠️ Share of 1–2 Star Reviews by Delay |
| :---: | :---: |
| ![Average Review Score by Delay](images/review_score_by_delay.png) | ![Share of 1-2 Star Reviews by Delay](images/low_star_rate_by_delay.png) |

---

## 🏆 Top Operational Priorities (`priority = late_orders × (on_time_avg - late_avg)`)
*Groups with fewer than 50 orders are excluded; seller ranking uses single-seller orders only.*

| Dimension | Top Priority | Total Orders | Late Orders | Late Rate | On-Time Avg | Late Avg | Score Gap | Priority Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 📍 **Customer State** | `RJ` | 12,211 | 1,456 | 11.92% | 4.24 | 1.91 | 2.33 | **3,391.0** |
| 🛍️ **Product Category** | `health_beauty` | 8,601 | 633 | 7.36% | 4.38 | 2.34 | 2.04 | **1,289.2** |
| 🏪 **Seller (Single-Seller)** | `4a3ca9315b744ce9f8e9374361493884` | 1,655 | 166 | 10.03% | 4.09 | 2.25 | 1.84 | **305.6** |

### ⏱️ Stage Timing Comparison (Mean & Median Days)
*Excludes 1,363 on-time and 25 late orders with missing timestamps or impossible date sequences.*

| Stage | On-Time Mean | Late Mean | Mean Diff | On-Time Median | Late Median | Median Diff |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 💳 **Purchase to Approval** | 0.39 | 0.50 | +0.11 | 0.01 | 0.02 | +0.00 |
| 📦 **Approval to Carrier** | 2.65 | 5.57 | +2.92 | 1.79 | 3.07 | +1.27 |
| 🚚 **Carrier to Customer** | 8.00 | 27.88 | +19.87 | 6.96 | 26.20 | +19.24 |

---

## 🛠️ Tech Stack & KPI Definitions
- 🗄️ **Database:** MySQL 8.0 & MySQL Workbench
- 🐍 **Analysis:** Python (`pandas`, `numpy`, `scipy`, `matplotlib`, `pymysql`, `python-dotenv`)
- 📊 **BI & Visualization:** Power BI Desktop
- 📝 **Documentation & Version Control:** Markdown, Mermaid, GitHub

### 📐 KPI Formulas (from [docs/BRD.md](docs/BRD.md))
- **Late Order:** `DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)`
- **Delivered Sales:** `SUM(price + freight_value)`
- **Late Delivery Rate:** `(Count of Late Delivered Orders / Total Delivered Orders) × 100%`
- **Average Review Score:** `SUM(review_score) / Count of Reviewed Orders` *(latest review per order via `ROW_NUMBER()`)*
- **Days Late:** `DATEDIFF(DATE(order_delivered_customer_date), DATE(order_estimated_delivery_date))`

---

## 📁 Project Structure
```text
├── analysis/
│   ├── 05_review_impact.py       # Hypothesis test, delay buckets, subgroup checks, charts
│   ├── 06_priorities.py          # Stage timing, seller dispatch delay, priority rankings
│   └── 07_export.py              # Exports Power BI summary CSVs to dashboard/exports/
├── dashboard/
│   ├── BUILD_GUIDE.md            # MySQL connection, Star-schema slicers, DAX, 3-page layout
│   └── exports/                  # stage_timing.csv, priority_states/categories/sellers.csv
├── data/                         # Raw Kaggle CSVs (excluded from Git via .gitignore)
├── docs/
│   ├── BRD.md                    # Business Requirements Document
│   ├── findings.md               # Full statistical & operational findings
│   ├── process_flow.md           # Mermaid order-to-delivery flow with delay points
│   ├── recommendations.md        # 3 ranked recommendations with proposed targets
│   └── user_stories.md           # 4 stakeholder user stories with acceptance criteria
├── images/
│   ├── review_score_by_delay.png
│   └── low_star_rate_by_delay.png
└── sql/
    ├── 00_create_database.sql    # Creates olist_analysis (utf8mb4)
    ├── 01_create_tables.sql      # Creates 7 Olist tables
    ├── 02_load_data.sql          # Loads CSVs via LOAD DATA LOCAL INFILE
    ├── 03_data_quality.sql       # Nulls, duplicates, statuses, impossible date checks
    └── 04_views.sql              # Analysis views: v_orders and v_order_category
```

---

## 🚀 How to Reproduce

### 1. 🗄️ Database Setup & Data Load (MySQL 8.0)
1. Download the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle and extract the CSVs into `data/`.
2. Enable `local_infile` on MySQL server (`SET GLOBAL local_infile = 1;`) and client (`--local-infile=1` or Workbench `OPT_LOCAL_INFILE=1`).
3. Run the SQL scripts in order:
   - `sql/00_create_database.sql`
   - `sql/01_create_tables.sql`
   - `sql/02_load_data.sql` *(loads `orders` 99,441; `order_items` 112,650; `order_reviews` 99,224; `customers` 99,441; `products` 32,951; `sellers` 3,095; `category_translation` 71)*
   - `sql/03_data_quality.sql`
   - `sql/04_views.sql` *(creates `v_orders` and `v_order_category`)*

### 2. 🐍 Python Analysis & Exports
1. Create a `.env` file in the project root (ignored by Git):
   ```env
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DATABASE=olist_analysis
   ```
2. Install dependencies and run the scripts:
   ```bash
   pip install pandas numpy scipy matplotlib pymysql python-dotenv
   python analysis/05_review_impact.py
   python analysis/06_priorities.py
   python analysis/07_export.py
   ```

### 3. 📊 Power BI Dashboard
Follow [dashboard/BUILD_GUIDE.md](dashboard/BUILD_GUIDE.md) to connect Power BI Desktop to `v_orders` and `v_order_category` in MySQL, import the CSVs in `dashboard/exports/`, build the shared `Dim_Date` and `Dim_State` slicer model, and create the **Overview**, **State & Category**, and **Root Cause** pages.

---

## 📚 Documentation
- 📋 [Business Requirements Document](docs/BRD.md)
- 🔬 [Findings Report](docs/findings.md)
- 🔄 [Order-to-Delivery Process Flow](docs/process_flow.md)
- 🎯 [Prioritized Recommendations](docs/recommendations.md)
- 👥 [User Stories](docs/user_stories.md)
