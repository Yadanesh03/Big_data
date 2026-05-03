# ============================================================
#  data_loader.py — Load & clean both IN and US CSVs
#  Adds a `country` column, unions into one Spark DataFrame
# ============================================================

from itertools import chain

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import LongType, IntegerType, DoubleType

from config import DATASETS, CATEGORY_MAP, DOW_MAP


def _load_single(spark: SparkSession, path: str, country: str) -> DataFrame:
    """Load one CSV, cast types, add derived columns and country label."""

    df_raw = spark.read.csv(
        path,
        header=True,
        inferSchema=False,
        multiLine=True,
        escape='"',
        encoding="UTF-8",
    )

    # Cast numeric columns + parse timestamps
    df = (df_raw
          .withColumn("view_count",    F.col("view_count").cast(LongType()))
          .withColumn("likes",         F.col("likes").cast(LongType()))
          .withColumn("dislikes",      F.col("dislikes").cast(LongType()))
          .withColumn("comment_count", F.col("comment_count").cast(LongType()))
          .withColumn("categoryId",    F.col("categoryId").cast(IntegerType()))
          .withColumn("publish_ts",    F.to_timestamp("publishedAt",   "yyyy-MM-dd'T'HH:mm:ss'Z'"))
          .withColumn("trending_ts",   F.to_timestamp("trending_date", "yyyy-MM-dd'T'HH:mm:ss'Z'"))
          .withColumn("country",       F.lit(country)))

    # Derived columns (division-by-zero safe)
    df = (df
          .withColumn("days_to_trend",
                      F.datediff(F.col("trending_ts"), F.col("publish_ts")))
          .withColumn("like_view_ratio",
                      F.when(F.col("view_count") > 0,
                             F.col("likes").cast(DoubleType()) / F.col("view_count"))
                       .otherwise(None))
          .withColumn("comment_view_ratio",
                      F.when(F.col("view_count") > 0,
                             F.col("comment_count").cast(DoubleType()) / F.col("view_count"))
                       .otherwise(None))
          .withColumn("publish_hour", F.hour("publish_ts"))
          .withColumn("publish_dow",  F.dayofweek("publish_ts")))

    # Drop nulls on critical columns + exact duplicates
    critical = ["video_id", "view_count", "likes", "comment_count",
                "publish_ts", "trending_ts", "categoryId"]
    df = df.dropna(subset=critical).dropDuplicates(["video_id", "trending_date", "country"])

    # Map categoryId → name
    cat_expr = F.create_map([F.lit(x) for x in chain(*CATEGORY_MAP.items())])
    df = df.withColumn("category_name",
                       F.coalesce(cat_expr[F.col("categoryId")], F.lit("Unknown")))

    # Map publish_dow → abbreviated day name
    dow_expr = F.create_map([F.lit(x) for x in chain(*DOW_MAP.items())])
    df = df.withColumn("publish_dow_name", dow_expr[F.col("publish_dow")])

    return df


def load_and_clean(spark: SparkSession) -> DataFrame:
    """
    Load all datasets defined in DATASETS, add a country column,
    union into one cached Spark DataFrame, and return it.
    """
    print("\n" + "=" * 60)
    print("  STEP 2 — Loading & Cleaning Data")
    print("=" * 60)

    frames = []
    for country, path in DATASETS:
        print(f"  Loading {country}: {path}")
        df_c = _load_single(spark, path, country)
        count = df_c.count()
        print(f"  ✓ {country}: {count:,} rows after cleaning")
        frames.append(df_c)

    # Union all country frames (schemas are identical)
    df = frames[0]
    for frame in frames[1:]:
        df = df.union(frame)

    total = df.count()
    print(f"\n  ✓ Combined total: {total:,} rows  ({len(DATASETS)} countries)")
    print("  Caching combined DataFrame…")
    df.cache()
    return df
