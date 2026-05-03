# ============================================================
#  main.py — Orchestrator: run all 5 steps in order
# ============================================================

import warnings
warnings.filterwarnings("ignore")

from spark_session  import get_spark
from data_loader    import load_and_clean
from spark_analysis import run_queries
from mongo_storage  import store_and_aggregate
from visualizations  import generate_all
from plotly_export   import export_all   as export_plotly


def main() -> None:
    # Step 1 — Initialise SparkSession
    spark = get_spark()

    # Step 2 — Load & clean the CSV into a cached Spark DataFrame
    df = load_and_clean(spark)

    # Step 3 — Run 7 Spark SQL queries; results returned as Pandas DFs
    results = run_queries(spark, df)

    # Step 4 — Push cleaned data to MongoDB + run 3 aggregations
    store_and_aggregate(df)

    # Step 5 — Generate and save all 7 visualisation PNG files
    generate_all(results, df)

    # Step 6 — Export JSON data files for Plotly.js dashboard
    export_plotly(results, df)

    print("\n" + "=" * 60)
    print("  All done! PNG plots in output/ · JSON data in output/data/")
    print("  Run: python serve.py  to open the dashboard.")
    print("=" * 60)

    spark.stop()


if __name__ == "__main__":
    main()
