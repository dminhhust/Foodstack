from __future__ import annotations

from apscheduler.schedulers.blocking import BlockingScheduler

from updater.google_client import ReviewRepository


def update_reviews() -> None:
    repo = ReviewRepository()
    aggregates = repo.fetch_pending_aggregates()

    updated = repo.update_restaurant_metrics(aggregates)
    for aggregate in aggregates:
        rank_score = round(
            0.55 * ((aggregate.average_rating or 0.0) / 5.0)
            + 0.30 * (((aggregate.average_sentiment or 0.0) + 1.0) / 2.0)
            + 0.15 * min((aggregate.review_count or 0) / 100.0, 1.0),
            6,
        )
        print(
            f"restaurant_id={aggregate.restaurant_id}: rating={aggregate.average_rating}, "
            f"reviews={aggregate.review_count}, sentiment={aggregate.average_sentiment}, score={rank_score}"
        )

    print(f"Updated {updated} restaurant aggregates.")


def main() -> None:
    scheduler = BlockingScheduler(timezone="Asia/Bangkok")
    scheduler.add_job(update_reviews, "cron", hour=3, minute=0)
    print("Review updater scheduler started.")
    scheduler.start()


if __name__ == "__main__":
    main()
