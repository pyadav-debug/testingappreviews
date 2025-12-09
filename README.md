# App Review Scraper

This repository provides a simple command-line utility to export reviews for apps published on Google Play Store or Apple App Store.

## Quick start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the scraper for Google Play:
   ```bash
   python app_review_scraper.py google-play com.example.app --country us --language en --limit 200 --output google_reviews.json
   ```

3. Run the scraper for Apple App Store (requires the app's name and ID):
   ```bash
   python app_review_scraper.py app-store 284882215 --app-name facebook --country us --limit 200 --output app_store_reviews.csv --format csv
   ```

The script supports JSON or CSV output. Results include username, rating, title, body, version, timestamp, and other metadata to help analyze competitor feedback.
