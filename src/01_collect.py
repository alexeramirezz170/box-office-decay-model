import os
import json
from pathlib import Path
import requests
import pandas as pd

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

OMDB_API_KEY = os.getenv("OMDB_API_KEY")


def fetch_omdb_metadata(titles: list[str]) -> list[dict]:
    """Fetch movie metadata and ratings from OMDb API."""
    if not OMDB_API_KEY:
        raise ValueError(
            "OMDB_API_KEY not found. Set it with: setx OMDB_API_KEY \"your_key\""
        )

    records = []
    for title in titles:
        url = "https://www.omdbapi.com/"
        params = {"t": title, "apikey": OMDB_API_KEY}
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        if data.get("Response") == "True":
            records.append(data)
            print(f"Fetched: {title} ({data.get('Year')})")
        else:
            print(f"Warning - not found: {title} ({data.get('Error')})")

    return records


def create_sample_weekly_box_office() -> pd.DataFrame:
    """Starter weekly domestic box-office table to test the full pipeline end-to-end."""
    rows = [
        ("Dune: Part Two", 1, "2024-03-01", 111100000, 4071),
        ("Dune: Part Two", 2, "2024-03-08", 61200000, 4074),
        ("Dune: Part Two", 3, "2024-03-15", 38100000, 3847),
        ("Dune: Part Two", 4, "2024-03-22", 24000000, 3437),
        ("Inside Out 2", 1, "2024-06-14", 204600000, 4440),
        ("Inside Out 2", 2, "2024-06-21", 142500000, 4440),
        ("Inside Out 2", 3, "2024-06-28", 85400000, 4440),
        ("Inside Out 2", 4, "2024-07-05", 50200000, 4060),
        ("Oppenheimer", 1, "2023-07-21", 128000000, 3610),
        ("Oppenheimer", 2, "2023-07-28", 74000000, 3647),
        ("Oppenheimer", 3, "2023-08-04", 47000000, 3761),
        ("Oppenheimer", 4, "2023-08-11", 29500000, 3365),
    ]
    return pd.DataFrame(
        rows,
        columns=["movie_title", "week_num", "week_start", "weekly_gross", "theaters"],
    )


def main():
    weekly_df = create_sample_weekly_box_office()
    weekly_path = RAW_DIR / "weekly_box_office_raw.csv"
    weekly_df.to_csv(weekly_path, index=False)
    print(f"Saved weekly box-office data to {weekly_path}")

    titles = weekly_df["movie_title"].unique().tolist()
    metadata = fetch_omdb_metadata(titles)
    meta_path = RAW_DIR / "omdb_metadata_raw.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved OMDb metadata to {meta_path}")


if __name__ == "__main__":
    main()