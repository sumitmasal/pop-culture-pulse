
import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "tmdb"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "tmdb_titles.parquet"
CATALOGUE_FILE = PROJECT_ROOT / "config" / "titles.json"


def load_tracked_titles() -> dict[int, str]:
    """Map enabled TMDB IDs to the matching Wikimedia display titles."""

    with CATALOGUE_FILE.open("r", encoding="utf-8") as file:
        titles = json.load(file).get("titles", [])

    tracked_titles = {
        title["metadata_id"]: title["wikipedia_title"]
        for title in titles
        if title.get("enabled")
        and title.get("metadata_provider") == "tmdb"
        and isinstance(title.get("metadata_id"), int)
        and title.get("wikipedia_title")
    }

    if not tracked_titles:
        raise ValueError("Catalogue contains no enabled TMDB IDs.")

    return tracked_titles


def main():
    records = []
    tracked_titles = load_tracked_titles()

    for filepath in RAW_DIR.glob("*.json"):
        with filepath.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        ingested_at = payload.get("ingested_at")

        response = payload.get("response", {})
        # The ingestion uses TMDB's exact `/movie/{id}` endpoint, which
        # returns one movie object. Keep support for the older search response
        # shape so previously saved raw files remain transformable.
        if isinstance(response, dict) and isinstance(response.get("results"), list):
            movies = response["results"]
        elif isinstance(response, dict) and response.get("id") is not None:
            movies = [response]
        else:
            movies = []

        for movie in movies:
            movie_id = movie.get("id")

            if movie_id not in tracked_titles:
                continue

            records.append({
                "tmdb_id": movie_id,
                "title": tracked_titles[movie_id],
                "overview": movie.get("overview"),
                "release_date": movie.get("release_date"),
                "poster_path": movie.get("poster_path"),
                "backdrop_path": movie.get("backdrop_path"),
                "genre_ids": json.dumps(
                    movie.get("genre_ids")
                    or [genre.get("id") for genre in movie.get("genres", [])]
                ),
                "original_language": movie.get("original_language"),
                "popularity": movie.get("popularity"),
                "vote_average": movie.get("vote_average"),
                "vote_count": movie.get("vote_count"),
                "ingested_at": ingested_at,
            })

    if not records:
        raise ValueError("No tracked TMDB titles found.")

    df = pd.DataFrame(records)

    df["release_date"] = pd.to_datetime(
        df["release_date"], errors="coerce"
    ).dt.date

    df["popularity"] = pd.to_numeric(
        df["popularity"], errors="coerce"
    )

    df["vote_average"] = pd.to_numeric(
        df["vote_average"], errors="coerce"
    )

    df = df.drop_duplicates(subset=["tmdb_id"], keep="last")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUTPUT_FILE, index=False)

    print("TMDB transformation completed!")
    print(df[["title", "tmdb_id", "release_date", "popularity", "vote_average"]])
    print(f"\nSaved: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
