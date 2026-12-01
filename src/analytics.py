"""Pandas analytics and Matplotlib chart generation for expense data."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PALETTE = [
    "#2563EB",
    "#0D9488",
    "#D97706",
    "#7C3AED",
    "#DC2626",
    "#059669",
    "#DB2777",
    "#4F46E5",
    "#EA580C",
    "#64748B",
]


def filter_expenses(
    df: pd.DataFrame,
    category: str = "All",
    start_date: str = "",
    end_date: str = "",
) -> pd.DataFrame:
    """Filter expenses by category and optional start/end dates."""
    filtered = df.copy()
    if filtered.empty:
        return filtered

    if category and category != "All":
        filtered = filtered[filtered["Category"] == category]
    if start_date:
        filtered = filtered[filtered["Date"] >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered["Date"] <= pd.to_datetime(end_date)]
    return filtered


def get_summary_metrics(df: pd.DataFrame) -> dict:
    """Compute high-level KPI metrics from an expense DataFrame."""
    if df.empty:
        return {
            "total_spend": 0.0,
            "avg_expense": 0.0,
            "transaction_count": 0,
            "top_category": "N/A",
            "top_category_amount": 0.0,
            "max_expense": 0.0,
        }

    cat_totals = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    top_cat = cat_totals.index[0]
    top_cat_amt = float(cat_totals.iloc[0])

    return {
        "total_spend": round(float(df["Amount"].sum()), 2),
        "avg_expense": round(float(df["Amount"].mean()), 2),
        "transaction_count": int(len(df)),
        "top_category": str(top_cat),
        "top_category_amount": round(top_cat_amt, 2),
        "max_expense": round(float(df["Amount"].max()), 2),
    }


def get_category_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Return aggregated spend, count, and average by category."""
    if df.empty:
        return pd.DataFrame(columns=["Category", "Total", "Count", "Average", "Share"])
    grouped = (
        df.groupby("Category")["Amount"]
        .agg(Total="sum", Count="count", Average="mean")
        .reset_index()
        .sort_values(by="Total", ascending=False)
    )
    total_all = grouped["Total"].sum()
    grouped["Share"] = (grouped["Total"] / total_all * 100).round(1) if total_all > 0 else 0.0
    grouped["Total"] = grouped["Total"].round(2)
    grouped["Average"] = grouped["Average"].round(2)
    return grouped


def generate_charts(df: pd.DataFrame, charts_dir: Path) -> dict:
    """Generate Matplotlib visualizations and return relative chart filenames."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.sans-serif": "DejaVu Sans", "axes.edgecolor": "#E2E8F0"})

    chart_files = {
        "category": "category_breakdown.png",
        "monthly": "monthly_trend.png",
        "payment": "payment_methods.png",
    }

    if df.empty:
        for key, fname in chart_files.items():
            fig, ax = plt.subplots(figsize=(6, 4), dpi=140)
            ax.text(0.5, 0.5, "No expense data for selected filters", ha="center", va="center", color="#64748B", fontsize=11)
            ax.axis("off")
            fig.savefig(charts_dir / fname, bbox_inches="tight", facecolor="white")
            plt.close(fig)
        return chart_files

    # 1. Category Donut Chart
    cat_series = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=150)
    colors = PALETTE[: len(cat_series)]
    wedges, _, autotexts = ax.pie(
        cat_series.values,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 3.5 else "",
        startangle=140,
        colors=colors,
        pctdistance=0.78,
        wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 8.5, "color": "#1E293B"},
    )
    ax.legend(
        wedges,
        [f"{k} ({v/cat_series.sum()*100:.1f}%)" for k, v in cat_series.items()],
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        frameon=False,
        fontsize=8,
    )
    for at in autotexts:
        at.set_fontsize(7.5)
        at.set_fontweight("bold")
    ax.set_title("Spending by Category", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    fig.savefig(charts_dir / chart_files["category"], bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Monthly Trend Bar Chart
    monthly = df.copy()
    monthly["Month"] = monthly["Date"].dt.to_period("M").astype(str)
    monthly_series = monthly.groupby("Month")["Amount"].sum().sort_index()
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=150)
    bars = ax.bar(monthly_series.index, monthly_series.values, color="#2563EB", width=0.52, zorder=3)
    ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Monthly Expense Trend", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax.set_ylabel("Amount (INR)", fontsize=9.5, color="#475569")
    ax.tick_params(axis="x", labelsize=9)
    ax.tick_params(axis="y", labelsize=8.5)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:,.0f}", ha="center", va="bottom", fontsize=8, color="#1E293B")
    fig.savefig(charts_dir / chart_files["monthly"], bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Payment Method Horizontal Bar Chart
    pay_series = df.groupby("Payment_Method")["Amount"].sum().sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=150)
    bars = ax.barh(pay_series.index, pay_series.values, color="#0D9488", height=0.55, zorder=3)
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Spending by Payment Method", fontsize=12, fontweight="bold", color="#0F172A", pad=12)
    ax.set_xlabel("Amount (INR)", fontsize=9.5, color="#475569")
    ax.tick_params(axis="both", labelsize=9)
    for bar in bars:
        w = bar.get_width()
        ax.text(w, bar.get_y() + bar.get_height() / 2, f" {w:,.0f}", ha="left", va="center", fontsize=8, color="#1E293B")
    ax.set_xlim(0, pay_series.max() * 1.18)
    fig.savefig(charts_dir / chart_files["payment"], bbox_inches="tight", facecolor="white")
    plt.close(fig)

    return chart_files
