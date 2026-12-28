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
- **p-value:** 0.0000e+00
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
