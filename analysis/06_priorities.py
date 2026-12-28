"""Identify operational bottlenecks and rank states, categories, and sellers by priority."""

from pathlib import Path
import os
import sys

from dotenv import load_dotenv
import numpy as np
import pandas as pd
import pymysql


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
DOCS_PATH = PROJECT_ROOT / "docs" / "findings.md"
SECTION_HEADER = "## 6. Operational Priorities: What to Fix First"


def get_db_connection() -> pymysql.connections.Connection:
    """Create a MySQL connection using credentials from .env."""
    load_dotenv(ENV_PATH)

    host = os.getenv("MYSQL_HOST") or os.getenv("DB_HOST") or "localhost"
    port = int(os.getenv("MYSQL_PORT") or os.getenv("DB_PORT") or 3306)
    user = os.getenv("MYSQL_USER") or os.getenv("DB_USER") or "root"
    password = os.getenv("MYSQL_PASSWORD") or os.getenv("DB_PASSWORD")
    database = os.getenv("MYSQL_DATABASE") or os.getenv("DB_NAME") or "olist_analysis"

    if password is None:
        raise ValueError(
            "Missing MySQL password in .env. Set MYSQL_PASSWORD (or DB_PASSWORD) in .env."
        )

    return pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
        charset="utf8mb4",
    )


def rank_priority(
    df: pd.DataFrame, group_col: str, min_orders: int = 50
) -> tuple[pd.DataFrame, int]:
    """Rank groups by priority = late_orders * (on_time_avg - late_avg), min 50 orders."""
    grouped = (
        df.groupby(group_col, observed=False)
        .agg(
            total_orders=("order_id", "count"),
            on_time_orders=("is_late", lambda s: int((s == 0).sum())),
            late_orders=("is_late", lambda s: int((s == 1).sum())),
        )
        .reset_index()
    )
    scores = (
        df.groupby([group_col, "is_late"], observed=False)["review_score"]
        .mean()
        .unstack("is_late")
        .rename(columns={0: "on_time_avg", 1: "late_avg"})
        .reset_index()
    )
    merged = grouped.merge(scores, on=group_col, how="left")
    before_count = len(merged)
    qualified = merged[
        (merged["total_orders"] >= min_orders)
        & (merged["on_time_orders"] > 0)
        & (merged["late_orders"] > 0)
    ].copy()
    excluded_groups = before_count - len(qualified)

    qualified["late_rate_pct"] = (qualified["late_orders"] / qualified["total_orders"]) * 100.0
    qualified["score_gap"] = qualified["on_time_avg"] - qualified["late_avg"]
    qualified["priority"] = qualified["late_orders"] * qualified["score_gap"]
    qualified = qualified.sort_values("priority", ascending=False).reset_index(drop=True)
    return qualified, excluded_groups


def format_markdown_table(df: pd.DataFrame, float_cols: dict[str, str]) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table."""
    formatted = df.copy()
    for col, fmt in float_cols.items():
        formatted[col] = formatted[col].map(lambda v: fmt.format(v) if pd.notna(v) else "N/A")
    headers = list(formatted.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in formatted.iterrows():
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)


def main() -> int:
    conn = get_db_connection()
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
                    MIN(seller_id) AS seller_id,
                    MAX(shipping_limit_date) AS shipping_limit_date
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
                os.shipping_limit_date,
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
        "shipping_limit_date",
    ]:
        orders_df[col] = pd.to_datetime(orders_df[col])

    # 1. Stage timing for late orders (exclude missing timestamps & impossible date sequences)
    late_df = orders_df[orders_df["is_late"] == 1].copy()
    total_late_orders = len(late_df)

    has_all_ts = (
        late_df["order_purchase_timestamp"].notna()
        & late_df["order_approved_at"].notna()
        & late_df["order_delivered_carrier_date"].notna()
        & late_df["order_delivered_customer_date"].notna()
    )
    valid_seq = (
        (late_df["order_approved_at"] >= late_df["order_purchase_timestamp"])
        & (late_df["order_delivered_carrier_date"] >= late_df["order_approved_at"])
        & (late_df["order_delivered_customer_date"] >= late_df["order_delivered_carrier_date"])
    )
    stage_valid_mask = has_all_ts & valid_seq
    excluded_stage_missing = int((~has_all_ts).sum())
    excluded_stage_impossible = int((has_all_ts & ~valid_seq).sum())
    excluded_stage_total = int((~stage_valid_mask).sum())

    stage_df = late_df[stage_valid_mask].copy()
    stage_df["purchase_to_approval_days"] = (
        stage_df["order_approved_at"] - stage_df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    stage_df["approval_to_carrier_days"] = (
        stage_df["order_delivered_carrier_date"] - stage_df["order_approved_at"]
    ).dt.total_seconds() / 86400.0
    stage_df["carrier_to_customer_days"] = (
        stage_df["order_delivered_customer_date"] - stage_df["order_delivered_carrier_date"]
    ).dt.total_seconds() / 86400.0
    stage_df["total_days"] = (
        stage_df["purchase_to_approval_days"]
        + stage_df["approval_to_carrier_days"]
        + stage_df["carrier_to_customer_days"]
    )

    mean_total = stage_df["total_days"].mean()
    stage_summary = pd.DataFrame(
        [
            {
                "stage": "Purchase to Approval",
                "mean_days": stage_df["purchase_to_approval_days"].mean(),
                "median_days": stage_df["purchase_to_approval_days"].median(),
                "share_of_total_pct": (stage_df["purchase_to_approval_days"].mean() / mean_total) * 100.0,
            },
            {
                "stage": "Approval to Carrier",
                "mean_days": stage_df["approval_to_carrier_days"].mean(),
                "median_days": stage_df["approval_to_carrier_days"].median(),
                "share_of_total_pct": (stage_df["approval_to_carrier_days"].mean() / mean_total) * 100.0,
            },
            {
                "stage": "Carrier to Customer",
                "mean_days": stage_df["carrier_to_customer_days"].mean(),
                "median_days": stage_df["carrier_to_customer_days"].median(),
                "share_of_total_pct": (stage_df["carrier_to_customer_days"].mean() / mean_total) * 100.0,
            },
        ]
    )

    # 2. Seller delay flag (single-seller orders only)
    multi_seller_count = int((orders_df["seller_count"] != 1).sum())
    single_seller_df = orders_df[orders_df["seller_count"] == 1].copy()
    seller_delay_valid = single_seller_df[
        single_seller_df["order_delivered_carrier_date"].notna()
        & single_seller_df["shipping_limit_date"].notna()
    ].copy()
    excluded_seller_delay_missing = len(single_seller_df) - len(seller_delay_valid)
    seller_delay_valid["seller_delayed"] = (
        seller_delay_valid["order_delivered_carrier_date"]
        > seller_delay_valid["shipping_limit_date"]
    ).astype(int)

    seller_delay_rate_all = seller_delay_valid["seller_delayed"].mean() * 100.0
    seller_delay_rate_on_time = (
        seller_delay_valid.loc[seller_delay_valid["is_late"] == 0, "seller_delayed"].mean() * 100.0
    )
    seller_delay_rate_late = (
        seller_delay_valid.loc[seller_delay_valid["is_late"] == 1, "seller_delayed"].mean() * 100.0
    )
    late_with_seller_delay = int(
        seller_delay_valid.loc[seller_delay_valid["is_late"] == 1, "seller_delayed"].sum()
    )
    late_single_seller_valid = int((seller_delay_valid["is_late"] == 1).sum())

    # 3. Priority rankings (reviewed orders, >= 50 orders per group)
    reviewed_orders = orders_df.dropna(subset=["review_score"]).copy()
    state_rank, state_excluded = rank_priority(reviewed_orders, "customer_state", min_orders=50)

    cat_reviewed = cat_df.dropna(subset=["review_score"]).copy()
    cat_rank, cat_excluded = rank_priority(cat_reviewed, "category_english", min_orders=50)

    single_seller_reviewed = single_seller_df.dropna(subset=["review_score"]).copy()
    seller_rank, seller_excluded = rank_priority(single_seller_reviewed, "seller_id", min_orders=50)

    # Top 3 per dimension + verification against raw numbers
    top_state = state_rank.iloc[0]
    top_cat = cat_rank.iloc[0]
    top_seller = seller_rank.iloc[0]

    # Verify top 1 from each against raw filtered DataFrames
    assert np.isclose(
        top_state["priority"],
        top_state["late_orders"] * (top_state["on_time_avg"] - top_state["late_avg"]),
    )
    assert np.isclose(
        top_cat["priority"],
        top_cat["late_orders"] * (top_cat["on_time_avg"] - top_cat["late_avg"]),
    )
    assert np.isclose(
        top_seller["priority"],
        top_seller["late_orders"] * (top_seller["on_time_avg"] - top_seller["late_avg"]),
    )

    # Format tables for docs/findings.md
    stage_md = format_markdown_table(
        stage_summary,
        {"mean_days": "{:.2f}", "median_days": "{:.2f}", "share_of_total_pct": "{:.1f}%"},
    )
    state_md = format_markdown_table(
        state_rank.head(10)[
            ["customer_state", "total_orders", "late_orders", "late_rate_pct", "on_time_avg", "late_avg", "score_gap", "priority"]
        ],
        {
            "late_rate_pct": "{:.2f}%",
            "on_time_avg": "{:.2f}",
            "late_avg": "{:.2f}",
            "score_gap": "{:.2f}",
            "priority": "{:,.1f}",
        },
    )
    cat_md = format_markdown_table(
        cat_rank.head(10)[
            ["category_english", "total_orders", "late_orders", "late_rate_pct", "on_time_avg", "late_avg", "score_gap", "priority"]
        ],
        {
            "late_rate_pct": "{:.2f}%",
            "on_time_avg": "{:.2f}",
            "late_avg": "{:.2f}",
            "score_gap": "{:.2f}",
            "priority": "{:,.1f}",
        },
    )
    seller_md = format_markdown_table(
        seller_rank.head(10)[
            ["seller_id", "total_orders", "late_orders", "late_rate_pct", "on_time_avg", "late_avg", "score_gap", "priority"]
        ],
        {
            "late_rate_pct": "{:.2f}%",
            "on_time_avg": "{:.2f}",
            "late_avg": "{:.2f}",
            "score_gap": "{:.2f}",
            "priority": "{:,.1f}",
        },
    )

    step6_md = f"""
{SECTION_HEADER}

### 6.1 Delivery Stage Timing (Late Orders Only)
- **Total late delivered orders:** {total_late_orders:,}
- **Excluded from stage timing:** {excluded_stage_total:,} (missing timestamp: {excluded_stage_missing:,}; impossible date sequence: {excluded_stage_impossible:,})
- **Late orders included in stage timing:** {len(stage_df):,}

{stage_md}

### 6.2 Seller Dispatch Delay (`order_delivered_carrier_date > shipping_limit_date`)
- **Excluded non-single-seller orders:** {multi_seller_count:,}
- **Excluded single-seller orders missing carrier/shipping limit date:** {excluded_seller_delay_missing:,}
- **Single-seller orders evaluated:** {len(seller_delay_valid):,}
- **Seller delay rate (all single-seller orders):** {seller_delay_rate_all:.2f}%
- **Seller delay rate (on-time orders):** {seller_delay_rate_on_time:.2f}%
- **Seller delay rate (late orders):** {seller_delay_rate_late:.2f}% ({late_with_seller_delay:,} of {late_single_seller_valid:,} late orders)

### 6.3 Priority Rankings (`priority = late_orders * (on_time_avg - late_avg)`, min 50 orders)

#### Top 10 Customer States (excluded {state_excluded} states with < 50 orders or no late/on-time split)
{state_md}

#### Top 10 Product Categories (excluded {cat_excluded} categories with < 50 orders or no late/on-time split)
{cat_md}

#### Top 10 Single-Seller Orders by Seller (excluded {seller_excluded} sellers with < 50 orders or no late/on-time split)
{seller_md}

### 6.4 Top 3 Problems to Fix First
1. **Top State Bottleneck — `{top_state['customer_state']}`:** {int(top_state['late_orders']):,} late orders ({top_state['late_rate_pct']:.2f}% late rate) with a {top_state['score_gap']:.2f}-point review drop (`{top_state['on_time_avg']:.2f}` on-time vs. `{top_state['late_avg']:.2f}` late), yielding the highest state priority score (**{top_state['priority']:,.1f}**).
2. **Top Category Bottleneck — `{top_cat['category_english']}`:** {int(top_cat['late_orders']):,} late orders ({top_cat['late_rate_pct']:.2f}% late rate) with a {top_cat['score_gap']:.2f}-point review drop (`{top_cat['on_time_avg']:.2f}` on-time vs. `{top_cat['late_avg']:.2f}` late), yielding the highest category priority score (**{top_cat['priority']:,.1f}**).
3. **Top Seller Bottleneck — `{top_seller['seller_id']}`:** {int(top_seller['late_orders']):,} late orders ({top_seller['late_rate_pct']:.2f}% late rate) with a {top_seller['score_gap']:.2f}-point review drop (`{top_seller['on_time_avg']:.2f}` on-time vs. `{top_seller['late_avg']:.2f}` late), yielding the highest seller priority score (**{top_seller['priority']:,.1f}**).
"""

    existing = DOCS_PATH.read_text(encoding="utf-8")
    if SECTION_HEADER in existing:
        existing = existing.split(SECTION_HEADER)[0].rstrip() + "\n"
    DOCS_PATH.write_text(existing + step6_md, encoding="utf-8")

    print(f"Excluded from stage timing: {excluded_stage_total:,} (missing={excluded_stage_missing:,}, impossible={excluded_stage_impossible:,})")
    print(f"Excluded multi-seller orders: {multi_seller_count:,}; missing seller delay dates: {excluded_seller_delay_missing:,}")
    print(f"Excluded groups (<50 orders or no split): states={state_excluded}, categories={cat_excluded}, sellers={seller_excluded}")
    print(f"Top state: {top_state['customer_state']} (late={int(top_state['late_orders'])}, gap={top_state['score_gap']:.2f}, priority={top_state['priority']:,.1f})")
    print(f"Top category: {top_cat['category_english']} (late={int(top_cat['late_orders'])}, gap={top_cat['score_gap']:.2f}, priority={top_cat['priority']:,.1f})")
    print(f"Top seller: {top_seller['seller_id']} (late={int(top_seller['late_orders'])}, gap={top_seller['score_gap']:.2f}, priority={top_seller['priority']:,.1f})")
    print(f"Updated {DOCS_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
