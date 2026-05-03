# ============================================================
#  mongo_storage.py — Insert data into MongoDB + run aggregations
# ============================================================

import pandas as pd
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from pyspark.sql import DataFrame

from config import MONGO_URI, DB_NAME, COLL_NAME


def store_and_aggregate(df: DataFrame) -> None:
    """
    Connect to local MongoDB, insert all cleaned records, then
    run 3 aggregation pipelines and print results to console.
    Gracefully skips if MongoDB is not reachable.
    """
    print("\n" + "=" * 60)
    print("  STEP 4 — MongoDB Storage")
    print("=" * 60)

    try:
        # Connect — fail fast (5 s timeout) if mongod is not running
        mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        mongo_client.server_info()
        print(f"✓ Connected to MongoDB at {MONGO_URI}")

        mdb  = mongo_client[DB_NAME]
        coll = mdb[COLL_NAME]
        coll.drop()     # idempotent: fresh start on every run

        # Convert Spark DF → Pandas, sanitise types, then bulk-insert
        print("  Converting Spark DF → Pandas (may take 1-2 min)…")
        pdf = df.toPandas()

        # Stringify datetime columns — BSON cannot serialise pandas Timestamps
        for col in pdf.select_dtypes(
                include=["datetime64[ns]", "datetime64[ns, UTC]"]).columns:
            pdf[col] = pdf[col].dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        # Replace NaN / NaT with Python None for BSON compatibility
        pdf = pdf.astype(object).where(pd.notnull(pdf), None)

        records = pdf.to_dict("records")
        coll.insert_many(records, ordered=False)
        print(f"✓ Inserted {len(records):,} documents → {DB_NAME}.{COLL_NAME}")

        # ── Aggregation 1: video count per country per category ───
        print("\n── MongoDB Agg 1: Video Count per Country per Category ──")
        agg1 = list(coll.aggregate([
            {"$group": {"_id": {"country": "$country",
                                "category": "$category_name"},
                        "video_count": {"$sum": 1}}},
            {"$sort": {"video_count": -1}},
            {"$project": {"country": "$_id.country",
                          "category": "$_id.category",
                          "video_count": 1, "_id": 0}},
        ]))
        print(pd.DataFrame(agg1).to_string(index=False))

        # ── Aggregation 2: avg views per country per category ─────
        print("\n── MongoDB Agg 2: Avg Views per Country per Category ──")
        agg2 = list(coll.aggregate([
            {"$group": {"_id": {"country": "$country",
                                "category": "$category_name"},
                        "avg_views": {"$avg": "$view_count"}}},
            {"$sort": {"avg_views": -1}},
            {"$project": {"country": "$_id.country",
                          "category": "$_id.category",
                          "avg_views": {"$round": ["$avg_views", 0]},
                          "_id": 0}},
        ]))
        print(pd.DataFrame(agg2).to_string(index=False))

        # ── Aggregation 3: top 10 channels per country ───────────
        print("\n── MongoDB Agg 3: Top 10 Channels per Country ──")
        for country in ["India", "US"]:
            agg3 = list(coll.aggregate([
                {"$match": {"country": country}},
                {"$group": {"_id": "$channelTitle",
                            "trending_count": {"$sum": 1}}},
                {"$sort":  {"trending_count": -1}},
                {"$limit": 10},
            ]))
            print(f"  {country}:")
            print(pd.DataFrame(agg3).rename(columns={"_id": "channel"})
                    .to_string(index=False))

    except ServerSelectionTimeoutError:
        print("⚠  MongoDB not reachable — skipping Step 4.")
        print("   Start MongoDB with:  mongod --dbpath <your-data-dir>")
        print("   Then re-run this script.")
    except Exception as exc:
        print(f"⚠  MongoDB error: {exc}")
