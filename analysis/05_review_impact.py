"""Analyze the association between late deliveries and customer review scores."""

from pathlib import Path
import os
import sys

from dotenv import load_dotenv
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pymysql
from scipy.stats import mannwhitneyu


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"
DOCS_PATH = PROJECT_ROOT / "docs" / "findings.md"
IMAGES_DIR = PROJECT_ROOT / "images"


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


def assign_delay_bucket(row: pd.Series) -> str:
    """Map an order to On Time, 1-3 days, 4-7 days, or 8+ days late."""
    if row["is_late"] == 0:
        return "On Time"
    days = row["days_late"]
    if days <= 3:
        return "1-3 days"
    if days <= 7:
        return "4-7 days"
    return "8+ days"


def summarize_groups(df: pd.DataFrame, group_col: str, order: list[str] | None = None) -> pd.DataFrame:
    """Compute order count, average review score, and % of 1-2 star reviews per group."""
    summary = (
        df.groupby(group_col, observed=False)
        .agg(
            order_count=("order_id", "count"),
            avg_review_score=("review_score", "mean"),
            pct_1_2_star=("is_low_review", lambda s: s.mean() * 100.0),
        )
        .reset_index()
    )
    if order is not None:
        summary[group_col] = pd.Categorical(summary[group_col], categories=order, ordered=True)
        summary = summary.sort_values(group_col).reset_index(drop=True)
    return summary


def check_subgroup_gap(
    df: pd.DataFrame, group_col: str, min_per_group: int = 30
) -> pd.DataFrame:
    """Check on-time vs. late review score gap within each subgroup (min 30 each)."""
    grouped = (
        df.groupby([group_col, "is_late"], observed=False)
        .agg(n=("order_id", "count"), avg_score=("review_score", "mean"))
        .unstack("is_late")
    )
    # Flatten MultiIndex columns safely
    result = pd.DataFrame(index=grouped.index)
    result["on_time_count"] = grouped[("n", 0)].fillna(0).astype(int)
    result["late_count"] = grouped[("n", 1)].fillna(0).astype(int)
    result["on_time_avg"] = grouped[("avg_score", 0)]
    result["late_avg"] = grouped[("avg_score", 1)]
    result = result[
        (result["on_time_count"] >= min_per_group)
        & (result["late_count"] >= min_per_group)
    ].copy()
    result["score_gap_on_time_minus_late"] = result["on_time_avg"] - result["late_avg"]
    result["gap_holds"] = result["score_gap_on_time_minus_late"] > 0
    return result.sort_values("score_gap_on_time_minus_late", ascending=False).reset_index()


def save_charts(bucket_summary: pd.DataFrame) -> tuple[Path, Path]:
    """Generate and save charts for average review score and 1-2 star rate by delay bucket."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    colors = ["#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]

    # Chart 1: Average Review Score by Delay Bucket
    chart1_path = IMAGES_DIR / "review_score_by_delay.png"
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        bucket_summary["delay_bucket"].astype(str),
        bucket_summary["avg_review_score"],
        color=colors,
    )
    ax.set_title("Average Review Score by Delivery Timeliness")
    ax.set_xlabel("Delivery Delay Bucket")
    ax.set_ylabel("Average Review Score (1-5)")
    ax.set_ylim(0, 5.2)
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.08,
            f"{height:.2f}",
            ha="center",
            va="bottom",
            fontsize=10,
        )
    fig.tight_layout()
    fig.savefig(chart1_path, dpi=150)
    plt.close(fig)

    # Chart 2: % of 1-2 Star Reviews by Delay Bucket
    chart2_path = IMAGES_DIR / "low_star_rate_by_delay.png"
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(
        bucket_summary["delay_bucket"].astype(str),
        bucket_summary["pct_1_2_star"],
        color=colors,
    )
    ax.set_title("Share of 1-2 Star Reviews by Delivery Timeliness")
    ax.set_xlabel("Delivery Delay Bucket")
    ax.set_ylabel("1-2 Star Reviews (%)")
    max_pct = float(bucket_summary["pct_1_2_star"].max())
    ax.set_ylim(0, max_pct * 1.18)
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + max_pct * 0.02,
            f"{height:.1f}%",
            ha="center",
            va="bottom",
            fontsize=10,
        )
    fig.tight_layout()
    fig.savefig(chart2_path, dpi=150)
    plt.close(fig)

    return chart1_path, chart2_path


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
        orders_df = pd.read_sql("SELECT * FROM v_orders;", conn)
        cat_df = pd.read_sql("SELECT * FROM v_order_category;", conn)
    finally:
        conn.close()

    total_delivered = len(orders_df)
    missing_reviews = int(orders_df["review_score"].isna().sum())
    reviewed_df = orders_df.dropna(subset=["review_score"]).copy()
    reviewed_df["review_score"] = reviewed_df["review_score"].astype(int)
    reviewed_df["is_low_review"] = (reviewed_df["review_score"] <= 2).astype(int)
    reviewed_df["timeliness"] = np.where(reviewed_df["is_late"] == 1, "Late", "On Time")
    reviewed_df["delay_bucket"] = reviewed_df.apply(assign_delay_bucket, axis=1)

    on_time_count = int((reviewed_df["is_late"] == 0).sum())
    late_count = int((reviewed_df["is_late"] == 1).sum())
    reviewed_count = len(reviewed_df)
    assert on_time_count + late_count == reviewed_count, (
        f"Mismatch: {on_time_count} + {late_count} != {reviewed_count}"
    )

    # Overall comparison: On Time vs Late
    overall_summary = summarize_groups(reviewed_df, "timeliness", order=["On Time", "Late"])

    # Delay buckets
    bucket_order = ["On Time", "1-3 days", "4-7 days", "8+ days"]
    bucket_summary = summarize_groups(reviewed_df, "delay_bucket", order=bucket_order)

    # One-sided Mann-Whitney U test: H1 = On-time review scores > Late review scores
    on_time_scores = reviewed_df.loc[reviewed_df["is_late"] == 0, "review_score"]
    late_scores = reviewed_df.loc[reviewed_df["is_late"] == 1, "review_score"]
    u_stat, p_value = mannwhitneyu(on_time_scores, late_scores, alternative="greater")
    p_str = "p < 0.001" if p_value < 0.001 else f"{p_value:.4f}"
    n1, n2 = len(on_time_scores), len(late_scores)
    prob_superiority = u_stat / (n1 * n2)
    rank_biserial_r = 2.0 * prob_superiority - 1.0

    # Subgroup checks (minimum 30 on-time and 30 late orders)
    state_gap = check_subgroup_gap(reviewed_df, "customer_state", min_per_group=30)

    cat_reviewed = cat_df.dropna(subset=["review_score"]).copy()
    cat_gap = check_subgroup_gap(cat_reviewed, "category_english", min_per_group=30)

    save_charts(bucket_summary)

    # Write docs/findings.md
    DOCS_PATH.parent.mkdir(parents=True, exist_ok=True)
    overall_md = format_markdown_table(
        overall_summary,
        {"avg_review_score": "{:.2f}", "pct_1_2_star": "{:.2f}%"},
    )
    bucket_md = format_markdown_table(
        bucket_summary,
        {"avg_review_score": "{:.2f}", "pct_1_2_star": "{:.2f}%"},
    )
    state_holds = int(state_gap["gap_holds"].sum())
    state_total = len(state_gap)
    cat_holds = int(cat_gap["gap_holds"].sum())
    cat_total = len(cat_gap)

    state_md = format_markdown_table(
        state_gap.head(10),
        {
            "on_time_avg": "{:.2f}",
            "late_avg": "{:.2f}",
            "score_gap_on_time_minus_late": "{:.2f}",
        },
    )
    cat_md = format_markdown_table(
        cat_gap.head(10),
        {
            "on_time_avg": "{:.2f}",
            "late_avg": "{:.2f}",
            "score_gap_on_time_minus_late": "{:.2f}",
        },
    )

    findings_text = f"""# Delivery Timeliness & Customer Review Score Findings

> **Note:** These results describe statistical **association** in historical Olist data, not proven causation.

## 1. Sample Summary
- **Total delivered orders (with delivery date):** {total_delivered:,}
- **Excluded (missing `review_score`):** {missing_reviews:,}
- **Reviewed delivered orders analyzed:** {reviewed_count:,}
  - **On Time:** {on_time_count:,}
  - **Late:** {late_count:,}
  - **Verification (`On Time + Late == Reviewed`):** {on_time_count + late_count:,} == {reviewed_count:,}

## 2. On-Time vs. Late Delivery Comparison
{overall_md}

## 3. Review Scores by Delay Duration
{bucket_md}

![Average Review Score by Delay](../images/review_score_by_delay.png)

![Share of 1-2 Star Reviews by Delay](../images/low_star_rate_by_delay.png)

## 4. Statistical Test (One-Sided Mann-Whitney U)
- **Hypothesis tested:** On-time orders are associated with higher review scores than late orders (`alternative="greater"`).
- **U statistic:** {u_stat:,.1f}
- **p-value:** {p_str}
- **Rank-biserial correlation ($r$):** {rank_biserial_r:.4f}
- **Probability of superiority ($P(\\text{{on-time}} > \\text{{late}})$):** {prob_superiority:.4f}

## 5. Subgroup Consistency (Minimum 30 On-Time and 30 Late Orders)
- **Customer states (`v_orders`):** The positive score gap (`on_time_avg - late_avg > 0`) holds in **{state_holds} of {state_total}** qualifying states.
- **Product categories (`v_order_category`):** The positive score gap (`on_time_avg - late_avg > 0`) holds in **{cat_holds} of {cat_total}** qualifying categories.

### Top 10 Qualifying States by Score Gap
{state_md}

### Top 10 Qualifying Categories by Score Gap
{cat_md}
"""
    DOCS_PATH.write_text(findings_text, encoding="utf-8")

    print(f"Total delivered orders: {total_delivered:,}")
    print(f"Excluded (missing review_score): {missing_reviews:,}")
    print(f"Reviewed orders: {reviewed_count:,} (On Time: {on_time_count:,}, Late: {late_count:,})")
    print(f"Mann-Whitney U={u_stat:,.1f}, {p_str}, rank_biserial_r={rank_biserial_r:.4f}")
    print(f"State gap holds: {state_holds}/{state_total}; Category gap holds: {cat_holds}/{cat_total}")
    print(f"Saved {DOCS_PATH} and charts in {IMAGES_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
