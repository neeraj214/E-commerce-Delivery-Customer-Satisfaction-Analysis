# Delivery Timeliness & Customer Review Score Findings

> **Note:** These results describe statistical **association** in historical Olist data, not proven causation.

## 1. Sample Summary
- **Total delivered orders (with delivery date):** 96,470
- **Excluded (missing `review_score`):** 646
- **Reviewed delivered orders analyzed:** 95,824
  - **On Time:** 89,443
  - **Late:** 6,381
  - **Verification (`On Time + Late == Reviewed`):** 95,824 == 95,824

## 2. On-Time vs. Late Delivery Comparison
| timeliness | order_count | avg_review_score | pct_1_2_star |
| --- | --- | --- | --- |
| On Time | 89443 | 4.29 | 9.27% |
| Late | 6381 | 2.27 | 62.40% |

## 3. Review Scores by Delay Duration
| delay_bucket | order_count | avg_review_score | pct_1_2_star |
| --- | --- | --- | --- |
| On Time | 89443 | 4.29 | 9.27% |
| 1-3 days | 1852 | 3.29 | 32.13% |
| 4-7 days | 1748 | 2.10 | 67.62% |
| 8+ days | 2781 | 1.70 | 79.29% |

![Average Review Score by Delay](../images/review_score_by_delay.png)

![Share of 1-2 Star Reviews by Delay](../images/low_star_rate_by_delay.png)

## 4. Statistical Test (One-Sided Mann-Whitney U)
- **Hypothesis tested:** On-time orders are associated with higher review scores than late orders (`alternative="greater"`).
- **U statistic:** 467,370,637.5
- **p-value:** p < 0.001
- **Rank-biserial correlation ($r$):** 0.6378
- **Probability of superiority ($P(\text{on-time} > \text{late})$):** 0.8189

## 5. Subgroup Consistency (Minimum 30 On-Time and 30 Late Orders)
- **Customer states (`v_orders`):** The positive score gap (`on_time_avg - late_avg > 0`) holds in **21 of 21** qualifying states.
- **Product categories (`v_order_category`):** The positive score gap (`on_time_avg - late_avg > 0`) holds in **29 of 29** qualifying categories.

### Top 10 Qualifying States by Score Gap
| customer_state | on_time_count | late_count | on_time_avg | late_avg | score_gap_on_time_minus_late | gap_holds |
| --- | --- | --- | --- | --- | --- | --- |
| RN | 428 | 43 | 4.39 | 1.77 | 2.62 | True |
| RJ | 10755 | 1456 | 4.24 | 1.91 | 2.33 | True |
| SE | 284 | 50 | 4.25 | 1.94 | 2.31 | True |
| DF | 1952 | 118 | 4.26 | 1.97 | 2.29 | True |
| PE | 1430 | 149 | 4.30 | 2.03 | 2.26 | True |
| PA | 833 | 100 | 4.15 | 1.92 | 2.23 | True |
| CE | 1099 | 174 | 4.25 | 2.04 | 2.21 | True |
| AL | 312 | 82 | 4.30 | 2.13 | 2.16 | True |
| RS | 5005 | 321 | 4.31 | 2.21 | 2.11 | True |
| MS | 631 | 68 | 4.36 | 2.29 | 2.07 | True |

### Top 10 Qualifying Categories by Score Gap
| category_english | on_time_count | late_count | on_time_avg | late_avg | score_gap_on_time_minus_late | gap_holds |
| --- | --- | --- | --- | --- | --- | --- |
| musical_instruments | 559 | 46 | 4.43 | 1.91 | 2.51 | True |
| audio | 305 | 40 | 4.12 | 1.73 | 2.39 | True |
| toys | 3541 | 232 | 4.38 | 2.13 | 2.25 | True |
| sports_leisure | 6998 | 487 | 4.37 | 2.17 | 2.20 | True |
| baby | 2567 | 220 | 4.28 | 2.09 | 2.19 | True |
| fashion_bags_accessories | 1710 | 101 | 4.36 | 2.19 | 2.17 | True |
| pet_shop | 1596 | 84 | 4.38 | 2.25 | 2.13 | True |
| stationery | 2105 | 146 | 4.43 | 2.32 | 2.12 | True |
| perfumery | 2876 | 200 | 4.40 | 2.29 | 2.11 | True |
| construction_tools_construction | 679 | 52 | 4.28 | 2.17 | 2.10 | True |

## 6. Operational Priorities: What to Fix First

### 6.1 Delivery Stage Timing (On-Time vs. Late Orders)
- **On-time orders:** 89,936 total; excluded 1,363 (missing: 14; impossible sequence: 1,349); **88,573** included.
- **Late orders:** 6,534 total; excluded 25 (missing: 1; impossible sequence: 24); **6,509** included.

| stage | on_time_mean_days | late_mean_days | mean_diff_days | on_time_median_days | late_median_days | median_diff_days |
| --- | --- | --- | --- | --- | --- | --- |
| Purchase to Approval | 0.39 | 0.50 | +0.11 | 0.01 | 0.02 | +0.00 |
| Approval to Carrier | 2.65 | 5.57 | +2.92 | 1.79 | 3.07 | +1.27 |
| Carrier to Customer | 8.00 | 27.88 | +19.87 | 6.96 | 26.20 | +19.24 |

### 6.2 Seller Dispatch Delay (`order_delivered_carrier_date > shipping_limit_date`)
- **Excluded non-single-seller orders:** 1,275
- **Excluded single-seller orders missing carrier/shipping limit date:** 1
- **Single-seller orders evaluated:** 95,194
- **Seller delay rate (all single-seller orders):** 9.10%
- **Seller delay rate (on-time orders):** 7.72%
- **Seller delay rate (late orders):** 27.79% (1,812 of 6,520 late orders)

### 6.3 Priority Rankings (`priority = late_orders * (on_time_avg - late_avg)`, min 50 orders)

#### Top 10 Customer States (excluded 1 states with < 50 orders or no late/on-time split)
| customer_state | total_orders | late_orders | late_rate_pct | on_time_avg | late_avg | score_gap | priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RJ | 12211 | 1456 | 11.92% | 4.24 | 1.91 | 2.33 | 3,391.0 |
| SP | 40266 | 1786 | 4.44% | 4.32 | 2.55 | 1.78 | 3,171.6 |
| MG | 11285 | 505 | 4.47% | 4.28 | 2.36 | 1.92 | 968.4 |
| BA | 3229 | 384 | 11.89% | 4.14 | 2.35 | 1.79 | 688.9 |
| RS | 5326 | 321 | 6.03% | 4.31 | 2.21 | 2.11 | 676.1 |
| SC | 3519 | 284 | 8.07% | 4.29 | 2.35 | 1.94 | 550.3 |
| CE | 1273 | 174 | 13.67% | 4.25 | 2.04 | 2.21 | 383.7 |
| ES | 1969 | 205 | 10.41% | 4.26 | 2.51 | 1.75 | 358.5 |
| PE | 1579 | 149 | 9.44% | 4.30 | 2.03 | 2.26 | 337.2 |
| PR | 4900 | 194 | 3.96% | 4.30 | 2.68 | 1.63 | 316.0 |

#### Top 10 Product Categories (excluded 15 categories with < 50 orders or no late/on-time split)
| category_english | total_orders | late_orders | late_rate_pct | on_time_avg | late_avg | score_gap | priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| health_beauty | 8601 | 633 | 7.36% | 4.38 | 2.34 | 2.04 | 1,289.2 |
| bed_bath_table | 9177 | 668 | 7.28% | 4.14 | 2.23 | 1.90 | 1,271.6 |
| sports_leisure | 7485 | 487 | 6.51% | 4.37 | 2.17 | 2.20 | 1,072.5 |
| furniture_decor | 6260 | 440 | 7.03% | 4.19 | 2.33 | 1.86 | 817.8 |
| watches_gifts | 5452 | 395 | 7.25% | 4.27 | 2.20 | 2.07 | 816.9 |
| computers_accessories | 6498 | 407 | 6.26% | 4.20 | 2.27 | 1.93 | 786.5 |
| housewares | 5709 | 300 | 5.25% | 4.30 | 2.26 | 2.04 | 612.1 |
| auto | 3791 | 273 | 7.20% | 4.29 | 2.31 | 1.98 | 539.5 |
| toys | 3773 | 232 | 6.15% | 4.38 | 2.13 | 2.25 | 521.1 |
| telephony | 4069 | 287 | 7.05% | 4.17 | 2.43 | 1.74 | 500.2 |

#### Top 10 Single-Seller Orders by Seller (excluded 2549 sellers with < 50 orders or no late/on-time split)
| seller_id | total_orders | late_orders | late_rate_pct | on_time_avg | late_avg | score_gap | priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4a3ca9315b744ce9f8e9374361493884 | 1655 | 166 | 10.03% | 4.09 | 2.25 | 1.84 | 305.6 |
| 4869f7a5dfa277a7dca6462dcf3b52b2 | 1103 | 116 | 10.52% | 4.43 | 2.05 | 2.38 | 275.6 |
| 1f50f920176fa81dab994f9023523100 | 1359 | 121 | 8.90% | 4.37 | 2.27 | 2.10 | 253.6 |
| cc419e0650a3c5ba77189a1882b7556a | 1642 | 87 | 5.30% | 4.26 | 2.25 | 2.01 | 174.8 |
| 8b321bb669392f5163d04c59e235e066 | 913 | 80 | 8.76% | 4.31 | 2.20 | 2.11 | 168.6 |
| 7d13fca15225358621be4086e1eb0964 | 545 | 64 | 11.74% | 4.38 | 1.80 | 2.58 | 165.2 |
| ea8482cd71df3c1969d7b9473ff13abc | 1110 | 95 | 8.56% | 4.20 | 2.52 | 1.68 | 159.8 |
| 6560211a19b47992c3666cc44a7e94c0 | 1774 | 94 | 5.30% | 4.09 | 2.39 | 1.70 | 159.5 |
| da8622b14eb17ae2831f4ac5b9dab84a | 1267 | 83 | 6.55% | 4.35 | 2.46 | 1.89 | 156.7 |
| 620c87c171fb2a6dd6e8bb4dec959fc6 | 711 | 61 | 8.58% | 4.53 | 2.08 | 2.45 | 149.2 |

### 6.4 Top 3 Problems to Fix First
1. **Top State Bottleneck — `RJ`:** 1,456 late orders (11.92% late rate) with a 2.33-point review drop (`4.24` on-time vs. `1.91` late), yielding the highest state priority score (**3,391.0**).
2. **Top Category Bottleneck — `health_beauty`:** 633 late orders (7.36% late rate) with a 2.04-point review drop (`4.38` on-time vs. `2.34` late), yielding the highest category priority score (**1,289.2**).
3. **Top Seller Bottleneck — `4a3ca9315b744ce9f8e9374361493884`:** 166 late orders (10.03% late rate) with a 1.84-point review drop (`4.09` on-time vs. `2.25` late), yielding the highest seller priority score (**305.6**).
