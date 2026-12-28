# User Stories

**Project:** Olist Delivery & Customer Satisfaction Analysis  
**Reference:** [BRD.md](./BRD.md) | [findings.md](./findings.md)

---

## US1 — Monitor Regional Delivery Delays (Operations & Logistics Team)
**As an** Operations & Logistics Manager,  
**I want** to filter late delivery rate, average days late, and stage durations by customer state and month in Power BI,  
**So that** I can prioritize carrier and transit improvements in high-impact states such as `RJ` (11.92% late rate, 1,456 late orders).

**Acceptance Criteria:**
- **AC1:** The Power BI **State & Category** page displays `Late Delivery Rate`, `Late Orders`, and `Review Score Gap` by `Dim_State[customer_state]`.
- **AC2:** Shared `Dim_Date` and `Dim_State` slicers filter both `v_orders` and `v_order_category` visuals consistently.
- **AC3:** Late orders are defined consistently as `DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)`.
- **AC4:** The **Root Cause** page displays the `stage_timing` comparison showing **Carrier to Customer** (mean 27.88 days for late orders vs. 8.00 days for on-time orders).

---

## US2 — Track Seller Dispatch Delays (Seller Management Team)
**As a** Seller Management Lead,  
**I want** a ranked table of single-seller orders with late delivery counts, late rates, and priority scores,  
**So that** I can address sellers with high dispatch delays (`order_delivered_carrier_date > shipping_limit_date`, 27.79% among late single-seller orders vs. 7.72% among on-time orders).

**Acceptance Criteria:**
- **AC1:** The `priority_sellers` table ranks sellers with at least 50 single-seller reviewed orders using `priority = late_orders * (on_time_avg - late_avg)`.
- **AC2:** Multi-seller orders (1,275 delivered orders) are excluded from seller-level attribution so seller metrics are unambiguous.
- **AC3:** The top-ranked seller (`4a3ca9315b744ce9f8e9374361493884`: 166 late orders, 10.03% late rate, 305.6 priority) appears at the top of the Seller Priority table on the **Root Cause** page.

---

## US3 — Quantify Satisfaction Impact of Late Deliveries (Customer Experience Team)
**As a** Customer Experience Analyst,  
**I want** to compare average review scores and 1–2 star review rates across on-time and late delay buckets,  
**So that** I can communicate the relationship between delivery delays and customer satisfaction using verified historical metrics.

**Acceptance Criteria:**
- **AC1:** The **Overview** page shows `On-Time Avg Review` (4.29; 9.27% 1–2 star) vs. `Late Avg Review` (2.27; 62.40% 1–2 star).
- **AC2:** Review scores are broken down by delay bucket (`On Time`: 4.29, `1-3 days`: 3.29, `4-7 days`: 2.10, `8+ days`: 1.70).
- **AC3:** `Average Review Score` uses only the latest review per order (via `ROW_NUMBER()`) and excludes delivered orders missing a review score (646 excluded out of 96,470).

---

## US4 — Prioritize Operational Investments (Executive Leadership)
**As an** Executive Stakeholder,  
**I want** an executive summary of `Delivered Sales`, `Late Delivery Rate`, and the top priority states, categories, and sellers,  
**So that** I can allocate improvement budget to the bottlenecks with the largest customer satisfaction impact.

**Acceptance Criteria:**
- **AC1:** The **Overview** page displays KPI cards for `Delivered Orders`, `Delivered Sales`, `Late Delivery Rate`, `Average Review Score`, and `Avg Days Late`.
- **AC2:** Priority tables separately rank states, categories, and sellers with at least 50 reviewed orders, highlighting `RJ` (priority 3,391.0), `health_beauty` (priority 1,289.2), and `4a3ca9315b744ce9f8e9374361493884` (priority 305.6).
- **AC3:** All findings and recommendations clearly state that historical results reflect statistical association rather than proven causation, with proposed (not guaranteed) targets.
