
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "tmdb"
CATALOGUE_FILE = PROJECT_ROOT / "config" / "titles.json"

load_dotenv(PROJECT_ROOT / ".env")

ACCESS_TOKEN = os.getenv("TMDB_READ_ACCESS_TOKEN")

API_URL = "https://api.themoviedb.org/3/movie"


def load_movie_titles(catalogue_file: Path = CATALOGUE_FILE) -> list[dict]:
    """Load enabled TMDB-backed titles from the shared catalogue."""

    with catalogue_file.open("r", encoding="utf-8") as file:
        titles = json.load(file).get("titles", [])

    movies = [
        title
        for title in titles
        if title.get("enabled")
        and title.get("metadata_provider") == "tmdb"
        and isinstance(title.get("metadata_id"), int)
    ]

    if not movies:
        raise ValueError("Catalogue contains no enabled TMDB movie titles.")

    return movies


def fetch_movie(movie_id: int):
    if not ACCESS_TOKEN:
        raise ValueError(
            "TMDB_READ_ACCESS_TOKEN is missing from the environment"
        )

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "accept": "application/json",
    }

    response = requests.get(
        f"{API_URL}/{movie_id}",
        headers=headers,
        params={"language": "en-US"},
        timeout=30,
    )

    response.raise_for_status()
    return response.json()


def save_raw_response(title: str, payload: dict):
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    safe_title = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    timestamp = datetime.now(timezone.utc)

    filename = (
        f"{safe_title}_{timestamp.strftime('%Y%m%dT%H%M%SZ')}.json"
    )

    output = {
        "source": "TMDB",
        "search_query": title,
        "ingested_at": timestamp.isoformat(),
        "response": payload,
    }

    filepath = RAW_DIR / filename

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    return filepath


def main():
    movies = load_movie_titles()
    print(f"TMDB catalogue titles: {len(movies)}")

    for index, movie in enumerate(movies):
        title = movie["name"]
        print(f"\nFetching TMDB ID {movie['metadata_id']}: {title}")

        payload = fetch_movie(movie["metadata_id"])

        filepath = save_raw_response(title, payload)

        print(
            f"TMDB ID: {payload.get('id')}, "
            f"Release: {payload.get('release_date')}, "
            f"Popularity: {payload.get('popularity')}"
        )

        print(f"Raw response saved: {filepath}")

        if index < len(movies) - 1:
            time.sleep(1)

    print("\nTMDB ingestion completed!")


if __name__ == "__main__":
    main()
