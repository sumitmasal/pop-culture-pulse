
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import requests


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw" / "wikimedia"
CATALOGUE_FILE = PROJECT_ROOT / "config" / "titles.json"

BASE_URL = (
    "https://wikimedia.org/api/rest_v1/metrics/pageviews"
)

HEADERS = {
    "User-Agent": (
        "PopCulturePulse/0.1 "
        "(personal data engineering portfolio project)"
    )
}


def load_articles(catalogue_file: Path = CATALOGUE_FILE) -> list[dict]:
    """Load enabled Wikimedia articles from the shared title catalogue."""

    with catalogue_file.open("r", encoding="utf-8") as file:
        catalogue = json.load(file)

    titles = catalogue.get("titles")
    if not isinstance(titles, list):
        raise ValueError("Catalogue must contain a 'titles' list.")

    articles = []
    seen_page_ids = set()

    for title in titles:
        if not title.get("enabled", False):
            continue

        wikipedia_title = title.get("wikipedia_title")
        page_id = title.get("wikipedia_page_id")

        if not isinstance(wikipedia_title, str) or not wikipedia_title.strip():
            raise ValueError(
                f"Enabled title {title.get('slug', '<unknown>')!r} "
                "is missing wikipedia_title."
            )
        if not isinstance(page_id, int) or page_id <= 0:
            raise ValueError(
                f"Enabled title {title.get('slug', '<unknown>')!r} "
                "must have a positive wikipedia_page_id."
            )
        if page_id in seen_page_ids:
            raise ValueError(
                f"Duplicate wikipedia_page_id in catalogue: {page_id}"
            )

        seen_page_ids.add(page_id)
        articles.append(
            {
                "slug": title.get("slug"),
                "name": title.get("name"),
                "category": title.get("category"),
                "title": wikipedia_title,
                "page_id": page_id,
            }
        )

    if not articles:
        raise ValueError("Catalogue contains no enabled Wikimedia titles.")

    return articles


def fetch_article_pageviews(
    article: dict,
    start_date: str,
    end_date: str,
) -> dict:
    """Fetch pageviews for one article over a date range."""

    article_title = quote(
        article["title"].replace(" ", "_"),
        safe="",
    )

    url = (
        f"{BASE_URL}/per-article/"
        f"en.wikipedia.org/all-access/user/"
        f"{article_title}/daily/"
        f"{start_date}/{end_date}"
    )

    for attempt in range(3):
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=30,
            )

            if response.status_code == 429:
                retry_after = int(
                    response.headers.get("Retry-After", 5)
                )
                time.sleep(retry_after)
                continue

            response.raise_for_status()

            return response.json()

        except requests.RequestException:
            if attempt == 2:
                raise

            time.sleep(2 ** attempt)

    raise RuntimeError(
        f"Unable to fetch data for {article['title']}"
    )


def save_raw_response(
    article: dict,
    payload: dict,
    start_date: str,
    end_date: str,
) -> Path:
    """Save the original API response as a JSON file."""

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    ingestion_time = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%SZ")

    filename = (
        f"{article['page_id']}_"
        f"{start_date}_{end_date}_"
        f"{ingestion_time}.json"
    )

    output_path = RAW_DATA_DIR / filename

    raw_record = {
        "metadata": {
            "source": "wikimedia_pageviews",
            "article_title": article["title"],
            "page_id": article["page_id"],
            "title_slug": article["slug"],
            "title_name": article["name"],
            "category": article["category"],
            "project": "en.wikipedia.org",
            "access": "all-access",
            "agent": "user",
            "granularity": "daily",
            "requested_start": start_date,
            "requested_end": end_date,
            "ingested_at": datetime.now(
                timezone.utc
            ).isoformat(),
        },
        "response": payload,
    }

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            raw_record,
            file,
            indent=2,
            ensure_ascii=False,
        )

    return output_path


def main():
    """Run the initial Wikimedia ingestion."""

    days_back = int(os.getenv("WIKIMEDIA_DAYS_BACK", "30"))
    if days_back < 1:
        raise ValueError("WIKIMEDIA_DAYS_BACK must be at least 1")

    # Wikimedia data is normally complete only through yesterday.
    end_date = (
        datetime.now(timezone.utc).date()
        - timedelta(days=1)
    )

    start_date = end_date - timedelta(days=days_back - 1)

    start = start_date.strftime("%Y%m%d")
    end = end_date.strftime("%Y%m%d")

    print("WIKIMEDIA INGESTION")
    print("=" * 50)
    print(f"Fetching Wikimedia data from {start} through {end}")

    articles = load_articles()
    print(f"Enabled catalogue titles: {len(articles)}")

    for article in articles:
        print(f"\nFetching: {article['title']}")

        payload = fetch_article_pageviews(
            article,
            start,
            end,
        )

        items = payload.get("items", [])

        if not items:
            print("No records returned.")
            continue

        output_path = save_raw_response(
            article,
            payload,
            start,
            end,
        )

        total_views = sum(
            item["views"] for item in items
        )

        print(f"Records: {len(items)}")
        print(f"Total views: {total_views:,}")
        print(f"Saved: {output_path.relative_to(PROJECT_ROOT)}")

        # Avoid making requests too frequently.
        time.sleep(2)

    print("\nIngestion completed.")


if __name__ == "__main__":
    main()
