"""Export stage timing and priority tables to dashboard/exports/ for Power BI."""

import importlib.util
from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXPORTS_DIR = PROJECT_ROOT / "dashboard" / "exports"


def load_priorities_module():
    """Load analysis/06_priorities.py dynamically to reuse its query and ranking logic."""
    module_path = PROJECT_ROOT / "analysis" / "06_priorities.py"
    spec = importlib.util.spec_from_file_location("priorities_mod", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    mod = load_priorities_module()
    conn = mod.get_db_connection()
    try:
        orders_query = """
            WITH latest_reviews AS (
                SELECT order_id, review_score
                FROM (
                    SELECT
                        order_id,
                        review_score,
                        ROW_NUMBER() OVER (
                            PARTITION BY order_id
                            ORDER BY review_creation_date DESC, review_answer_timestamp DESC, review_id DESC
                        ) AS rn
                    FROM order_reviews
                ) r
                WHERE rn = 1
            ),
            order_sellers AS (
                SELECT
                    order_id,
                    COUNT(DISTINCT seller_id) AS seller_count,
                    MIN(seller_id) AS seller_id
                FROM order_items
                GROUP BY order_id
            )
            SELECT
                o.order_id,
                o.order_purchase_timestamp,
                o.order_approved_at,
                o.order_delivered_carrier_date,
                o.order_delivered_customer_date,
                o.order_estimated_delivery_date,
                c.customer_state,
                lr.review_score,
                os.seller_count,
                os.seller_id,
                CASE
                    WHEN DATE(o.order_delivered_customer_date) > DATE(o.order_estimated_delivery_date) THEN 1
                    ELSE 0
                END AS is_late
            FROM orders o
            LEFT JOIN customers c ON o.customer_id = c.customer_id
            LEFT JOIN latest_reviews lr ON o.order_id = lr.order_id
            LEFT JOIN order_sellers os ON o.order_id = os.order_id
            WHERE o.order_status = 'delivered'
              AND o.order_delivered_customer_date IS NOT NULL;
        """
        orders_df = pd.read_sql(orders_query, conn)
        cat_df = pd.read_sql("SELECT * FROM v_order_category;", conn)
    finally:
        conn.close()

    for col in [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]:
        orders_df[col] = pd.to_datetime(orders_df[col])

    # 1. Stage timing (On-Time vs. Late)
    on_time_stage, _, _, _ = mod.compute_stage_timing(orders_df[orders_df["is_late"] == 0])
    late_stage, _, _, _ = mod.compute_stage_timing(orders_df[orders_df["is_late"] == 1])

    stages = [
        ("Purchase to Approval", "purchase_to_approval_days"),
        ("Approval to Carrier", "approval_to_carrier_days"),
        ("Carrier to Customer", "carrier_to_customer_days"),
    ]
    stage_rows = []
    for label, col in stages:
        ot_mean = on_time_stage[col].mean()
        late_mean = late_stage[col].mean()
        ot_med = on_time_stage[col].median()
        late_med = late_stage[col].median()
        stage_rows.append(
            {
                "stage": label,
                "on_time_mean_days": round(ot_mean, 4),
                "late_mean_days": round(late_mean, 4),
                "mean_diff_days": round(late_mean - ot_mean, 4),
                "on_time_median_days": round(ot_med, 4),
                "late_median_days": round(late_med, 4),
                "median_diff_days": round(late_med - ot_med, 4),
            }
        )
    stage_timing_df = pd.DataFrame(stage_rows)

    # 2. Priority tables (min 50 orders)
    reviewed_orders = orders_df.dropna(subset=["review_score"]).copy()
    state_rank, _ = mod.rank_priority(reviewed_orders, "customer_state", min_orders=50)

    cat_reviewed = cat_df.dropna(subset=["review_score"]).copy()
    cat_rank, _ = mod.rank_priority(cat_reviewed, "category_english", min_orders=50)

    single_seller_reviewed = reviewed_orders[reviewed_orders["seller_count"] == 1].copy()
    seller_rank, _ = mod.rank_priority(single_seller_reviewed, "seller_id", min_orders=50)

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "stage_timing.csv": stage_timing_df,
        "priority_states.csv": state_rank,
        "priority_categories.csv": cat_rank,
        "priority_sellers.csv": seller_rank,
    }
    for filename, df in outputs.items():
        out_path = EXPORTS_DIR / filename
        df.to_csv(out_path, index=False, encoding="utf-8")
        print(f"Exported {out_path} ({len(df)} rows)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
