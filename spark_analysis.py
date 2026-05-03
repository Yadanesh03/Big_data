# ============================================================
#  spark_analysis.py — Spark SQL queries (single + comparative)
# ============================================================

from pyspark.sql import SparkSession, DataFrame
import pandas as pd


def run_queries(spark: SparkSession, df: DataFrame) -> dict[str, pd.DataFrame]:
    """
    Run 7 per-country queries + 7 comparative queries.
    Returns a dict of { key: pandas_DataFrame }.
    """
    print("\n" + "=" * 60)
    print("  STEP 3 — Spark SQL Analysis")
    print("=" * 60)

    df.createOrReplaceTempView("videos")
    results = {}

    # ── Per-country queries (GROUP BY country + category / channel) ──

    # Q1 — Top 10 trending categories per country
    results["top_categories"] = spark.sql("""
        SELECT   country, category_name,
                 COUNT(*) AS video_count
        FROM     videos
        GROUP BY country, category_name
        ORDER BY country, video_count DESC
    """).toPandas()
    print("\n── Q1: Top Trending Categories per Country ──")
    print(results["top_categories"].to_string(index=False))

    # Q2 — Avg views, likes, comments per category per country
    results["avg_metrics"] = spark.sql("""
        SELECT   country, category_name,
                 ROUND(AVG(view_count),    0) AS avg_views,
                 ROUND(AVG(likes),         0) AS avg_likes,
                 ROUND(AVG(comment_count), 0) AS avg_comments
        FROM     videos
        GROUP BY country, category_name
        ORDER BY country, avg_views DESC
    """).toPandas()
    print("\n── Q2: Avg Views / Likes / Comments per Category per Country ──")
    print(results["avg_metrics"].to_string(index=False))

    # Q3 — Avg days_to_trend per category per country
    results["days_to_trend"] = spark.sql("""
        SELECT   country, category_name,
                 ROUND(AVG(days_to_trend), 2) AS avg_days_to_trend
        FROM     videos
        WHERE    days_to_trend >= 0
        GROUP BY country, category_name
        ORDER BY country, avg_days_to_trend ASC
    """).toPandas()
    print("\n── Q3: Avg Days to Trend per Category per Country ──")
    print(results["days_to_trend"].to_string(index=False))

    # Q4 — Video count by day of week per country
    results["by_dow"] = spark.sql("""
        SELECT   country,
                 publish_dow      AS dow_num,
                 publish_dow_name AS day_of_week,
                 COUNT(*)         AS video_count
        FROM     videos
        GROUP BY country, publish_dow, publish_dow_name
        ORDER BY country, dow_num
    """).toPandas()
    print("\n── Q4: Video Count by Day of Week per Country ──")
    print(results["by_dow"].to_string(index=False))

    # Q5 — Video count by publish hour per country
    results["by_hour"] = spark.sql("""
        SELECT   country,
                 publish_hour AS hour,
                 COUNT(*)     AS video_count
        FROM     videos
        GROUP BY country, publish_hour
        ORDER BY country, hour
    """).toPandas()
    print("\n── Q5: Video Count by Publish Hour per Country ──")
    print(results["by_hour"].to_string(index=False))

    # Q6 — Top 10 channels per country
    results["top_channels"] = spark.sql("""
        SELECT   country, channelTitle AS channel,
                 COUNT(DISTINCT video_id) AS trending_videos
        FROM     videos
        GROUP BY country, channelTitle
        ORDER BY country, trending_videos DESC
    """).toPandas()
    # Keep top 10 per country
    results["top_channels"] = (
        results["top_channels"]
        .sort_values("trending_videos", ascending=False)
        .groupby("country", group_keys=False)
        .head(10)
        .reset_index(drop=True)
    )
    print("\n── Q6: Top 10 Channels per Country ──")
    print(results["top_channels"].to_string(index=False))

    # Q7 — Avg like/view ratio per category per country
    results["like_ratio"] = spark.sql("""
        SELECT   country, category_name,
                 ROUND(AVG(like_view_ratio), 4) AS avg_like_view_ratio
        FROM     videos
        WHERE    like_view_ratio IS NOT NULL
        GROUP BY country, category_name
        ORDER BY country, avg_like_view_ratio DESC
    """).toPandas()
    print("\n── Q7: Avg Like/View Ratio per Category per Country ──")
    print(results["like_ratio"].to_string(index=False))

    # ── Comparative queries ──────────────────────────────────────

    # C1 — Category share (%) per country — top 10 per country
    results["category_share"] = spark.sql("""
        WITH totals AS (
            SELECT country, COUNT(*) AS total FROM videos GROUP BY country
        ),
        counts AS (
            SELECT country, category_name, COUNT(*) AS video_count
            FROM videos GROUP BY country, category_name
        )
        SELECT c.country, c.category_name,
               ROUND(c.video_count * 100.0 / t.total, 2) AS pct_share,
               c.video_count
        FROM   counts c JOIN totals t ON c.country = t.country
        ORDER  BY c.country, pct_share DESC
    """).toPandas()
    print("\n── C1: Category Share (%) per Country ──")
    print(results["category_share"].to_string(index=False))

    # C2 — Overall avg engagement by country
    results["country_summary"] = spark.sql("""
        SELECT   country,
                 COUNT(*)                           AS total_videos,
                 ROUND(AVG(view_count),    0)       AS avg_views,
                 ROUND(AVG(likes),         0)       AS avg_likes,
                 ROUND(AVG(like_view_ratio), 4)     AS avg_like_view_ratio,
                 ROUND(AVG(days_to_trend), 2)       AS avg_days_to_trend
        FROM     videos
        WHERE    days_to_trend >= 0
          AND    like_view_ratio IS NOT NULL
        GROUP BY country
    """).toPandas()
    print("\n── C2: Country-level Summary ──")
    print(results["country_summary"].to_string(index=False))

    return results
