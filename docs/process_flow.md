# Order-to-Delivery Process Flow

**Project:** Olist Delivery & Customer Satisfaction Analysis  
**Reference:** [findings.md](./findings.md)

The diagram below maps the historical Olist order-to-delivery lifecycle across 96,470 delivered orders (excluding 1,363 on-time and 25 late orders with missing timestamps or impossible date sequences from stage timing) and highlights the primary delay points.

```mermaid
flowchart LR
    A["1. Order Purchased (order_purchase_timestamp)"] --> B["2. Payment Approved (order_approved_at)"]
    B --> C["3. Handed to Carrier (order_delivered_carrier_date)"]
    C --> D["4. Delivered to Customer (order_delivered_customer_date)"]
    D --> E["5. Customer Review (latest review_score)"]

    B -. "Stage 1: Purchase to Approval | On-Time: 0.39d mean | Late: 0.50d mean (+0.11d)" .-> B1["Low Delay Impact"]
    C -. "Stage 2: Approval to Carrier | On-Time: 2.65d mean | Late: 5.57d mean (+2.92d) | Seller Delay > shipping_limit_date: 27.79% of late vs 7.72% of on-time" .-> C1["Delay Point 2: Seller Dispatch"]
    D -. "Stage 3: Carrier to Customer | On-Time: 8.00d mean | Late: 27.88d mean (+19.87d)" .-> D1["Primary Delay Point: Last-Mile / Linehaul Transit"]
    E -. "On-Time: 4.29 avg (9.27% 1-2 star) | Late: 2.27 avg (62.40% 1-2 star)" .-> E1["Satisfaction Drop Associated with Delays"]
```

## Summary of Observed Delay Points
1. **Primary Delay Point — Carrier to Customer (Transit):** Accounts for the largest gap between on-time and late deliveries (**27.88** mean days late vs. **8.00** mean days on-time, a **+19.87-day** difference; median **26.20** vs. **6.96** days).
2. **Secondary Delay Point — Approval to Carrier (Seller Dispatch):** Late orders average **5.57** days vs. **2.65** days for on-time orders (**+2.92** mean days). Among single-seller orders, **27.79%** of late orders (1,812 of 6,520) missed `shipping_limit_date`, compared to **7.72%** of on-time orders.
3. **Minimal Delay Point — Purchase to Approval:** Averages **0.50** days for late orders vs. **0.39** days for on-time orders (**+0.11** mean days).
