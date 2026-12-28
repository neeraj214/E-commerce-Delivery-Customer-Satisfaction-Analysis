# Prioritized Recommendations

**Project:** Olist Delivery & Customer Satisfaction Analysis  
**Reference:** [BRD.md](./BRD.md) | [findings.md](./findings.md)

> **Note:** All findings below reflect historical statistical **association** in Olist data, not proven causation. All targets are **proposed** operational goals and do not represent guaranteed impact.

---

## Rank 1 — Fix Carrier-to-Customer Transit Bottlenecks in High-Priority States (Starting with `RJ`)
- **Finding:** **Carrier to Customer** transit is the largest operational bottleneck, averaging **27.88** days for late orders compared to **8.00** days for on-time orders (**+19.87** mean days; **+19.24** median days). Across customer states, **`RJ`** has the highest priority score (**3,391.0**), with **1,456** late orders (**11.92%** late rate across 12,211 reviewed orders) and a **2.33-point** review score gap (`4.24` on-time vs. `1.91` late).
- **Action:** Audit carrier transit SLAs and hub handoffs on routes into `RJ` (and next highest-priority states `SP` [priority 3,171.6] and `MG` [priority 968.4]), rebalance volume toward faster regional carriers, and recalibrate customer-facing `order_estimated_delivery_date` buffers where transit times consistently exceed estimates.
- **Owner:** Operations & Logistics Team
- **KPI:** `Late Delivery Rate` and `Carrier to Customer` mean/median days (overall and in `RJ`)
- **Proposed Target:** Reduce `RJ` `Late Delivery Rate` from **11.92%** to **≤ 8.0%** and reduce `Carrier to Customer` mean transit time for delayed shipments from **27.88 days** toward **≤ 18.0 days** within two quarters *(proposed target; impact not guaranteed)*.

---

## Rank 2 — Enforce Seller Dispatch SLAs (`shipping_limit_date`) on Top-Volume Sellers
- **Finding:** **Approval to Carrier** is the second-largest delay stage (**5.57** mean days for late orders vs. **2.65** days for on-time orders; **+2.92** days). Among single-seller orders, **27.79%** of late orders (1,812 of 6,520) missed `shipping_limit_date`, compared to **7.72%** of on-time orders. The top seller bottleneck, **`4a3ca9315b744ce9f8e9374361493884`**, generated **166** late orders (**10.03%** late rate across 1,655 orders, **305.6** priority), followed by **`4869f7a5dfa277a7dca6462dcf3b52b2`** (**116** late orders, **275.6** priority) and **`1f50f920176fa81dab994f9023523100`** (**121** late orders, **253.6** priority).
- **Action:** Introduce automated seller dispatch alerts 24 hours before `shipping_limit_date`, conduct SLA reviews with the top 10 priority sellers, and tie marketplace visibility or fulfillment support (e.g., pre-scheduled carrier pickups) to on-time dispatch compliance.
- **Owner:** Seller Management Team
- **KPI:** Seller Dispatch Delay Rate (`order_delivered_carrier_date > shipping_limit_date`) and `Late Delivery Rate` for top-10 priority sellers
- **Proposed Target:** Reduce the overall single-seller dispatch delay rate from **9.10%** to **≤ 6.0%** and reduce the dispatch delay rate among late orders from **27.79%** to **≤ 15.0%** *(proposed target; impact not guaranteed)*.

---

## Rank 3 — Address Category-Specific Fulfillment & Packaging Delays in Top Priority Categories
- **Finding:** The positive review score gap between on-time and late deliveries holds across **29 of 29** qualifying categories, with **`health_beauty`** ranking #1 by priority (**1,289.2**; **633** late orders, **7.36%** late rate, `4.38` on-time vs. `2.34` late, **2.04-point** gap), followed closely by **`bed_bath_table`** (**1,271.6** priority; **668** late orders, **7.28%** late rate) and **`sports_leisure`** (**1,072.5** priority; **487** late orders, **6.51%** late rate). Overall, late deliveries of **8+ days** are associated with an average review score of **1.70** and **79.29%** 1–2 star reviews.
- **Action:** Partner with top sellers in `health_beauty`, `bed_bath_table`, and `sports_leisure` to identify category-specific dispatch or handling bottlenecks (e.g., fragile/oversized packaging or stockout backorders) and implement proactive customer delay notifications for orders at risk of exceeding `order_estimated_delivery_date`.
- **Owner:** Seller Management Team & Customer Experience Team
- **KPI:** `Late Delivery Rate` and `Average Review Score` for `health_beauty`, `bed_bath_table`, and `sports_leisure`
- **Proposed Target:** Reduce `Late Delivery Rate` in the top 3 priority categories from **6.51%–7.36%** to **≤ 5.0%** and reduce the share of **8+ days** late orders *(proposed target; impact not guaranteed)*.
