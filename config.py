# ============================================================
#  config.py — Central configuration for the YouTube analysis
# ============================================================

import os

# ── File paths ────────────────────────────────────────────────
IN_DATA_PATH = "data/IN_youtube_trending_data.csv"
US_DATA_PATH = "data/US_youtube_trending_data.csv"
OUTPUT_DIR   = "output"

# Registry: (label, file_path) — add more countries here later
DATASETS = [
    ("India", IN_DATA_PATH),
    ("US",    US_DATA_PATH),
]

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(f"{OUTPUT_DIR}/data", exist_ok=True)

# ── MongoDB ──────────────────────────────────────────────────
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME   = "youtube_analysis"
COLL_NAME = "trending_videos"

# ── Standard YouTube category ID → name map ───────────────────
CATEGORY_MAP = {
    1:  "Film & Animation",
    2:  "Autos & Vehicles",
    10: "Music",
    15: "Pets & Animals",
    17: "Sports",
    18: "Short Movies",
    19: "Travel & Events",
    20: "Gaming",
    21: "Videoblogging",
    22: "People & Blogs",
    23: "Comedy",
    24: "Entertainment",
    25: "News & Politics",
    26: "Howto & Style",
    27: "Education",
    28: "Science & Technology",
    29: "Nonprofits & Activism",
    30: "Movies",
    43: "Shows",
    44: "Trailers",
}

# ── Day-of-week mapping (Spark: 1 = Sunday … 7 = Saturday) ───
DOW_MAP = {1: "Sun", 2: "Mon", 3: "Tue", 4: "Wed",
           5: "Thu", 6: "Fri", 7: "Sat"}
