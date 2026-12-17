import json
from pathlib import Path
import duckdb
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = PROCESSED_DIR / "box_office.duckdb"
SQL_PATH = Path("sql/features.sql")


def main():
    # 1. Load raw weekly box-office CSV
    weekly_df = pd.read_csv(RAW_DIR / "weekly_box_office_raw.csv")

    # 2. Load and flatten raw OMDb metadata JSON
    with open(RAW_DIR / "omdb_metadata_raw.json", "r", encoding="utf-8") as f:
        raw_meta = json.load(f)

    meta_rows = []
    for item in raw_meta:
        meta_rows.append(
            {
                "movie_title": item.get("Title"),
                "year": item.get("Year"),
                "rated": item.get("Rated"),
                "runtime": item.get("Runtime"),
                "genre": item.get("Genre"),
                "imdb_rating": pd.to_numeric(item.get("imdbRating"), errors="coerce"),
                "metascore": pd.to_numeric(item.get("Metascore"), errors="coerce"),
            }
        )
    meta_df = pd.DataFrame(meta_rows)

    # 3. Load into DuckDB and run SQL window feature engineering
    con = duckdb.connect(str(DB_PATH))
    con.register("weekly_box_office", weekly_df)
    con.execute("CREATE OR REPLACE TABLE movie_metadata AS SELECT * FROM meta_df")

    feature_sql = SQL_PATH.read_text(encoding="utf-8")
    con.execute(feature_sql)

    # 4. Preview result and export processed CSV
    result_df = con.execute("SELECT * FROM movie_weekly_features").df()
    out_csv = PROCESSED_DIR / "movie_weekly_features.csv"
    result_df.to_csv(out_csv, index=False)

    print(result_df.to_string(index=False))
    print(f"\nSaved DuckDB database to {DB_PATH}")
    print(f"Saved processed CSV to {out_csv}")
    con.close()


if __name__ == "__main__":
    main()