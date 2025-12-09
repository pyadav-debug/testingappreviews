"""Command-line scraper for Google Play Store and Apple App Store reviews."""
from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from app_store_scraper import AppStore
from google_play_scraper import Sort, reviews as google_reviews


@dataclass
class Review:
    store: str
    app_id: str
    user_name: str
    rating: int
    title: str
    content: str
    at: Optional[str]
    version: Optional[str]
    thumbs_up: Optional[int]


def fetch_google_play_reviews(
    app_id: str,
    *,
    country: str = "us",
    language: str = "en",
    limit: int = 100,
) -> List[Review]:
    """Fetch Google Play reviews sorted by newest first."""
    raw_reviews, _ = google_reviews(
        app_id,
        lang=language,
        country=country,
        sort=Sort.NEWEST,
        count=limit,
    )

    reviews: List[Review] = []
    for item in raw_reviews:
        reviewed_at = item.get("at")
        reviews.append(
            Review(
                store="google_play",
                app_id=app_id,
                user_name=item.get("userName", ""),
                rating=int(item.get("score", 0)),
                title=item.get("reviewCreatedVersion") or "",
                content=item.get("content", ""),
                at=_format_datetime(reviewed_at) if reviewed_at else None,
                version=item.get("reviewCreatedVersion"),
                thumbs_up=item.get("thumbsUpCount"),
            )
        )
    return reviews


def fetch_app_store_reviews(
    app_id: str,
    *,
    app_name: str,
    country: str = "us",
    limit: int = 100,
) -> List[Review]:
    """Fetch Apple App Store reviews sorted by newest first."""
    app = AppStore(country=country, app_name=app_name, app_id=app_id)
    app.review(how_many=limit)

    reviews: List[Review] = []
    for item in app.reviews or []:
        reviewed_at = item.get("date")
        reviews.append(
            Review(
                store="app_store",
                app_id=app_id,
                user_name=item.get("userName", ""),
                rating=int(item.get("rating", 0)),
                title=item.get("title", ""),
                content=item.get("review", ""),
                at=_format_datetime(reviewed_at) if reviewed_at else None,
                version=item.get("version"),
                thumbs_up=item.get("isEdited"),
            )
        )
    return reviews


def _format_datetime(value: datetime) -> str:
    return value.isoformat() if isinstance(value, datetime) else str(value)


def write_json(reviews: Iterable[Review], output_path: Path) -> None:
    data = [asdict(review) for review in reviews]
    output_path.write_text(json.dumps(data, indent=2))


def write_csv(reviews: Iterable[Review], output_path: Path) -> None:
    rows = [asdict(review) for review in reviews]
    if not rows:
        output_path.write_text("")
        return

    with output_path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "store",
        choices=["google-play", "app-store"],
        help="Target marketplace to scrape",
    )
    parser.add_argument("app_id", help="Application identifier")
    parser.add_argument(
        "--app-name",
        help="App Store requires the human-readable app name",
    )
    parser.add_argument(
        "--country",
        default="us",
        help="2-letter country code (default: us)",
    )
    parser.add_argument(
        "--language",
        default="en",
        help="Language code for Google Play (default: en)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Maximum number of reviews to fetch (default: 100)",
    )
    parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reviews.json"),
        help="Path to write results",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.store == "google-play":
        reviews = fetch_google_play_reviews(
            args.app_id, country=args.country, language=args.language, limit=args.limit
        )
    else:
        if not args.app_name:
            raise SystemExit("--app-name is required when scraping the App Store")
        reviews = fetch_app_store_reviews(
            args.app_id,
            app_name=args.app_name,
            country=args.country,
            limit=args.limit,
        )

    if args.format == "json":
        write_json(reviews, args.output)
    else:
        write_csv(reviews, args.output)

    print(f"Saved {len(reviews)} reviews to {args.output}")


if __name__ == "__main__":
    main()
