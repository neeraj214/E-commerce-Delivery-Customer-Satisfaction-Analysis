# Power BI Dashboard Build Guide

**Project:** Olist Delivery & Customer Satisfaction Analysis  
**Business Question:** Do late deliveries lower review scores, and what should the company fix first?

---

## 1. MySQL Connection & Data Sources

### 1.1 Connect Power BI Desktop to MySQL 8.0
1. Open **Power BI Desktop**.
2. Go to **Home → Get data → More... → Database → MySQL database** → **Connect**.
   *(If prompted for the MySQL Connector/NET, install the official Oracle MySQL Connector/NET and restart Power BI Desktop.)*
3. Enter:
   - **Server:** `localhost` (or `localhost:3306`)
   - **Database:** `olist_analysis`
4. Select **Database** authentication, enter your MySQL username (`root`) and password, and click **Connect**.
5. In the **Navigator**, select **only** these two views (do not load raw tables):
   - `v_orders`
   - `v_order_category`
6. Click **Load** (Import mode).

### 1.2 Load Exported Summary Tables
1. Go to **Home → Get data → Text/CSV** and load all four files from `dashboard/exports/`:
   - `stage_timing.csv`
   - `priority_states.csv`
   - `priority_categories.csv`
   - `priority_sellers.csv`

---

## 2. Data Model (Shared Slicers)

Create two shared dimension tables in **Modeling → New table** so slicers filter both `v_orders` and `v_order_category` consistently without many-to-many relationships:

### 2.1 Shared Date Table (`Dim_Date`)
```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR (
        MIN ( v_orders[order_date] ),
        MAX ( v_orders[order_date] )
    ),
    "Year", YEAR ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month Name", FORMAT ( [Date], "MMM YYYY" ),
    "Year-Month", FORMAT ( [Date], "YYYY-MM" )
)
```
*Mark `Dim_Date` as a Date Table (`Dim_Date[Date]`) and sort `Month Name` by `Year-Month`.*

### 2.2 Shared State Table (`Dim_State`)
```dax
Dim_State =
DISTINCT (
    UNION (
        SELECTCOLUMNS ( v_orders, "customer_state", v_orders[customer_state] ),
        SELECTCOLUMNS ( v_order_category, "customer_state", v_order_category[customer_state] )
    )
)
```

### 2.3 Relationships (Model View)
| From (One) | To (Many) | Cardinality | Cross-filter Direction |
| :--- | :--- | :--- | :--- |
| `Dim_Date[Date]` | `v_orders[order_date]` | `1:*` | Single |
| `Dim_Date[Date]` | `v_order_category[order_date]` | `1:*` | Single |
| `Dim_State[customer_state]` | `v_orders[customer_state]` | `1:*` | Single |
| `Dim_State[customer_state]` | `v_order_category[customer_state]` | `1:*` | Single |

Keep `stage_timing`, `priority_states`, `priority_categories`, and `priority_sellers` as standalone tables for the Root Cause visuals.

---

## 3. DAX Measures

Create a dedicated `_Measures` table (**Home → Enter data**) and add these measures:

```dax
Delivered Orders = COUNTROWS ( v_orders )

Delivered Sales = SUM ( v_orders[sales] )

Delivered Sales (Category) = SUM ( v_order_category[sales] )

Late Orders =
CALCULATE (
    COUNTROWS ( v_orders ),
    v_orders[is_late] = 1
)

Late Delivery Rate =
DIVIDE ( [Late Orders], [Delivered Orders], 0 )

Average Review Score =
AVERAGE ( v_orders[review_score] )

On-Time Avg Review =
CALCULATE (
    AVERAGE ( v_orders[review_score] ),
    v_orders[is_late] = 0
)

Late Avg Review =
CALCULATE (
    AVERAGE ( v_orders[review_score] ),
    v_orders[is_late] = 1
)

Review Score Gap = [On-Time Avg Review] - [Late Avg Review]

Avg Days Late =
CALCULATE (
    AVERAGE ( v_orders[days_late] ),
    v_orders[is_late] = 1
)
```

Format **Delivered Sales** and **Delivered Sales (Category)** as currency (`R$ #,##0.00` or `$#,##0.00`), **Late Delivery Rate** as `0.0%`, and review/day measures as `0.00`.

---

## 4. Visual Layout (3 Pages)

Add the **Shared Slicers** (`Dim_Date[Year-Month]` and `Dim_State[customer_state]`) to Pages 1 and 2 and sync them across both pages (**View → Sync slicers**).

### Page 1: Overview
- **Top KPI Cards (5 cards):**
  - `Delivered Orders`
  - `Delivered Sales`
  - `Late Delivery Rate`
  - `Average Review Score`
  - `Avg Days Late`
- **Middle Left — Clustered Bar/Column Chart:** `On-Time Avg Review` vs. `Late Avg Review` (showing the review score drop).
- **Middle Right — Line & Clustered Column Chart:** Monthly trend by `Dim_Date[Year-Month]` with `Delivered Orders` (bars) and `Late Delivery Rate` (line).
- **Bottom — Stacked Bar / Column Chart:** Delay buckets (`On Time`, `1-3 days`, `4-7 days`, `8+ days` via a calculated column on `v_orders[days_late]`) vs. `Average Review Score`.

### Page 2: State & Category
- **Left — Filled Map or Horizontal Bar Chart:** `Dim_State[customer_state]` by `Late Delivery Rate` and `Late Orders` (tooltip: `Delivered Sales`, `Review Score Gap`).
- **Right — Horizontal Bar Chart:** `v_order_category[category_english]` by `Delivered Sales (Category)` and `Late Delivery Rate` (Top 15 categories by `Late Orders`).
- **Bottom — Matrix:** `v_order_category[category_english]` with `Delivered Sales (Category)`, `On-Time Avg Review`, `Late Avg Review`, and `Review Score Gap`.

### Page 3: Root Cause
- **Top Left — Clustered Bar Chart (`stage_timing`):** `stage` on Y-axis, comparing `on_time_mean_days` vs. `late_mean_days` (with `mean_diff_days` in tooltips) to highlight **Carrier to Customer** as the primary delay stage.
- **Top Right — Table (`priority_states`):** Top 10 states sorted by `priority` descending (`customer_state`, `total_orders`, `late_orders`, `late_rate_pct`, `score_gap`, `priority`).
- **Bottom Left — Table (`priority_categories`):** Top 10 categories sorted by `priority` descending.
- **Bottom Right — Table (`priority_sellers`):** Top 10 single-seller IDs sorted by `priority` descending.
