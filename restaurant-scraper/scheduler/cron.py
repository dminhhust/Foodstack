from __future__ import annotations

from apscheduler.schedulers.blocking import BlockingScheduler

from scraper.crawler import crawl_hanoi_restaurants, upsert_restaurants


def ingest_batch() -> None:
    restaurants = crawl_hanoi_restaurants()
    saved = upsert_restaurants(restaurants)
    print(f"Fetched {len(restaurants)} restaurants from Overpass; saved {saved} rows.")


def main() -> None:
    scheduler = BlockingScheduler(timezone="Asia/Bangkok")
    scheduler.add_job(ingest_batch, "cron", day_of_week="sun", hour=2, minute=0)
    print("Scraper scheduler started.")
    scheduler.start()


if __name__ == "__main__":
    main()
