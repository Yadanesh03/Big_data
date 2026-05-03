# ============================================================
#  plotly_export.py — Export analysis data as JSON for Plotly.js
# ============================================================

import os
import json

OUTPUT_DATA = os.path.join("output", "data")


def _save(filename: str, data) -> None:
    path = os.path.join(OUTPUT_DATA, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, default=str, ensure_ascii=False)
    print(f"  ✓ {filename}")


def export_all(results: dict, spark_df) -> None:
    """
    Export all query results as JSON files consumed by Plotly.js.
    All multi-country data is exported as a dict keyed by country.
    """
    os.makedirs(OUTPUT_DATA, exist_ok=True)
    print("\n  Exporting JSON for Plotly.js…")

    countries = results["country_summary"]["country"].tolist()

    # Helper: split a DataFrame by country → dict {country: {col: [vals]}}
    def by_country(df, sort_col=None, top_n=None):
        out = {}
        for c in countries:
            sub = df[df["country"] == c].copy()
            if sort_col:
                sub = sub.sort_values(sort_col, ascending=False)
            if top_n:
                sub = sub.head(top_n)
            out[c] = sub.drop(columns=["country"]).to_dict(orient="list")
        return out

    # Q1 — top 10 categories per country
    _save("q1_categories.json", by_country(results["top_categories"],
                                            sort_col="video_count", top_n=10))

    # Q2 — avg metrics per category per country
    _save("q2_avg_metrics.json", by_country(results["avg_metrics"]))

    # Q3 — days to trend per category per country
    _save("q3_days_to_trend.json", by_country(results["days_to_trend"],
                                               sort_col="avg_days_to_trend"))

    # Q4 — video count by day of week per country
    _save("q4_by_dow.json", by_country(results["by_dow"]))

    # Q5 — video count by hour per country
    _save("q5_by_hour.json", by_country(results["by_hour"]))

    # Q6 — top 10 channels per country
    _save("q6_channels.json", by_country(results["top_channels"],
                                          sort_col="trending_videos", top_n=10))

    # Q7 — like/view ratio per category per country
    _save("q7_like_ratio.json", by_country(results["like_ratio"],
                                            sort_col="avg_like_view_ratio"))

    # C1 — category share (%) per country — top 10
    _save("c1_category_share.json", by_country(results["category_share"],
                                                sort_col="pct_share", top_n=10))

    # C2 — country summary stats
    _save("c2_country_summary.json",
          results["country_summary"].to_dict(orient="records"))

    # Scatter sample — 10% per country, labelled
    print("  Sampling for scatter…")
    dfs = []
    for c in countries:
        sample = (spark_df
                  .filter(spark_df["country"] == c)
                  .sample(fraction=0.10, seed=42)
                  .select("view_count", "likes", "category_name", "country")
                  .toPandas()
                  .dropna())
        dfs.append(sample)

    import pandas as pd
    scatter = pd.concat(dfs, ignore_index=True)
    _save("scatter.json", scatter.to_dict(orient="list"))
    print(f"  {len(scatter):,} scatter points exported ({len(countries)} countries)")
