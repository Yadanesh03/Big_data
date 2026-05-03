# ============================================================
#  visualizations.py — Generate and save all 7 plots
# ============================================================

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")       # non-interactive backend (no display needed)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pyspark.sql import DataFrame

from config import OUTPUT_DIR

# ── Shared theme constants ────────────────────────────────────
BG      = "#0F0F1A"
PALETTE = "husl"

plt.style.use("dark_background")


def _save(fig: plt.Figure, filename: str) -> None:
    """Save a figure to output/ and close it."""
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  ✓ Saved → {path}")


def generate_all(results: dict, spark_df: DataFrame) -> None:
    """
    Generate all 7 plots from pre-computed Pandas DataFrames
    (results dict from spark_analysis.run_queries) plus the
    cleaned Spark DF (used for the sampled scatter plot).
    """
    print("\n" + "=" * 60)
    print("  STEP 5 — Generating Visualisations")
    print("=" * 60)

    df_top_categories = results["top_categories"]
    df_avg_metrics    = results["avg_metrics"]
    df_by_dow         = results["by_dow"]
    df_by_hour        = results["by_hour"]
    df_top_channels   = results["top_channels"]
    df_like_ratio     = results["like_ratio"]

    # ── V1: Horizontal bar — top 10 categories by video count ────
    data_v1 = df_top_categories.sort_values("video_count")
    colors  = sns.color_palette(PALETTE, len(data_v1))

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    bars = ax.barh(data_v1["category_name"], data_v1["video_count"],
                   color=colors, edgecolor="none", height=0.65)
    ax.set_xlabel("Number of Trending Videos", color="white", fontsize=12)
    ax.set_title("Top 10 Trending Categories — India YouTube",
                 color="white", fontsize=15, fontweight="bold", pad=14)
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for bar, val in zip(bars, data_v1["video_count"]):
        ax.text(bar.get_width() + bar.get_width() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{int(val):,}", va="center", color="white", fontsize=9)
    _save(fig, "01_top_categories.png")

    # ── V2: Heatmap — average views per category ─────────────────
    hmap_data = (df_avg_metrics
                 .set_index("category_name")[["avg_views"]]
                 .sort_values("avg_views", ascending=False))
    fig, ax = plt.subplots(figsize=(5, 9))
    fig.patch.set_facecolor(BG)
    sns.heatmap(hmap_data, ax=ax, cmap="magma", annot=True, fmt=".0f",
                linewidths=0.4, linecolor="#1E1E2E",
                annot_kws={"size": 8},
                cbar_kws={"shrink": 0.6})
    ax.set_title("Average Views per Category\n(India YouTube Trending)",
                 color="white", fontsize=13, fontweight="bold")
    ax.tick_params(colors="white", labelsize=9)
    ax.set_ylabel(""); ax.set_xlabel("")
    _save(fig, "02_avg_views_heatmap.png")

    # ── V3: Scatter — views vs likes (20 % sample, coloured by category)
    print("  Sampling 20 % of data for scatter plot…")
    df_scatter = (spark_df
                  .sample(fraction=0.2, seed=42)
                  .select("view_count", "likes", "category_name")
                  .toPandas()
                  .dropna())
    cats    = df_scatter["category_name"].unique()
    palette = dict(zip(cats, sns.color_palette(PALETTE, len(cats))))

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    for cat, grp in df_scatter.groupby("category_name"):
        ax.scatter(grp["view_count"], grp["likes"], label=cat,
                   color=palette[cat], alpha=0.35, s=8, edgecolors="none")
    ax.set_xlabel("View Count", color="white", fontsize=12)
    ax.set_ylabel("Likes", color="white", fontsize=12)
    ax.set_title("Views vs Likes (Coloured by Category) — India YouTube Trending",
                 color="white", fontsize=13, fontweight="bold")
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
    ax.legend(fontsize=7, loc="upper left", framealpha=0.15,
              labelcolor="white", markerscale=3)
    _save(fig, "03_views_vs_likes_scatter.png")

    # ── V4: Bar — video count by day of week ─────────────────────
    DOW_ORDER = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    df_by_dow["day_of_week"] = pd.Categorical(
        df_by_dow["day_of_week"], categories=DOW_ORDER, ordered=True)
    df_by_dow = df_by_dow.sort_values("day_of_week")

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    bar_colors = sns.color_palette("cool", 7)
    ax.bar(df_by_dow["day_of_week"], df_by_dow["video_count"],
           color=bar_colors, edgecolor="none", width=0.6)
    ax.set_xlabel("Day of Week (Publish Date)", color="white", fontsize=12)
    ax.set_ylabel("Number of Videos", color="white", fontsize=12)
    ax.set_title("Video Count by Day of Week Published — India YouTube Trending",
                 color="white", fontsize=13, fontweight="bold")
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for bar in ax.patches:
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + bar.get_height() * 0.01,
                f"{int(bar.get_height()):,}",
                ha="center", color="white", fontsize=9)
    _save(fig, "04_video_count_by_dow.png")

    # ── V5: Line — video count by publish hour ───────────────────
    fig, ax = plt.subplots(figsize=(12, 5))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.plot(df_by_hour["hour"], df_by_hour["video_count"],
            color="#7C3AED", linewidth=2.5,
            marker="o", markersize=5,
            markerfacecolor="#A78BFA", markeredgecolor="none")
    ax.fill_between(df_by_hour["hour"], df_by_hour["video_count"],
                    alpha=0.15, color="#7C3AED")
    ax.set_xlabel("Hour of Day (UTC)", color="white", fontsize=12)
    ax.set_ylabel("Number of Videos", color="white", fontsize=12)
    ax.set_title("Video Count by Publish Hour — India YouTube Trending",
                 color="white", fontsize=13, fontweight="bold")
    ax.set_xticks(range(0, 24))
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    _save(fig, "05_video_count_by_hour.png")

    # ── V6: Horizontal bar — top 10 channels ─────────────────────
    data_v6   = df_top_channels.sort_values("trending_videos")
    ch_colors = sns.color_palette("flare", len(data_v6))

    fig, ax = plt.subplots(figsize=(11, 6))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.barh(data_v6["channel"], data_v6["trending_videos"],
            color=ch_colors, edgecolor="none", height=0.65)
    ax.set_xlabel("Trending Videos", color="white", fontsize=12)
    ax.set_title("Top 10 Channels by Trending Videos — India YouTube",
                 color="white", fontsize=13, fontweight="bold", pad=14)
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for bar in ax.patches:
        ax.text(bar.get_width() + bar.get_width() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width()):,}", va="center", color="white", fontsize=9)
    _save(fig, "06_top_channels.png")

    # ── V7: Horizontal bar — avg like/view ratio per category ────
    df_lr     = df_like_ratio.sort_values("avg_like_view_ratio")
    lr_colors = sns.color_palette("spring", len(df_lr))

    fig, ax = plt.subplots(figsize=(11, 7))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
    ax.barh(df_lr["category_name"], df_lr["avg_like_view_ratio"],
            color=lr_colors, edgecolor="none", height=0.65)
    ax.set_xlabel("Avg Like / View Ratio", color="white", fontsize=12)
    ax.set_title("Average Like/View Ratio per Category — India YouTube Trending",
                 color="white", fontsize=13, fontweight="bold", pad=14)
    ax.tick_params(colors="white")
    ax.spines[:].set_visible(False)
    for bar in ax.patches:
        ax.text(bar.get_width() + 0.0002,
                bar.get_y() + bar.get_height() / 2,
                f"{bar.get_width():.4f}", va="center", color="white", fontsize=9)
    _save(fig, "07_like_view_ratio.png")
