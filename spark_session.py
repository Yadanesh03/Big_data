# ============================================================
#  spark_session.py — Build and return the SparkSession
# ============================================================

from pyspark.sql import SparkSession


def get_spark() -> SparkSession:
    """Initialise a local SparkSession and return it."""
    print("\n" + "=" * 60)
    print("  STEP 1 — Initialising SparkSession")
    print("=" * 60)

    spark = (SparkSession.builder
             .appName("India YouTube Trending Analysis")
             .master("local[*]")
             .config("spark.driver.memory", "6g")
             .config("spark.sql.legacy.timeParserPolicy", "LEGACY")
             .getOrCreate())

    spark.sparkContext.setLogLevel("ERROR")
    print("✓ SparkSession started (local[*], driver=6 GB)")
    return spark
