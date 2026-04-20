from __future__ import annotations

from dataclasses import dataclass

from google_client import ReviewRepository, RestaurantReviewAggregate


@dataclass
class ReviewSummary:
    rating: float | None
    review_count: int | None
    sentiment_score: float | None
    raw_review_count: int | None = None


def fetch_and_score(restaurant_id: int) -> ReviewSummary:
    repo = ReviewRepository()
    aggregate = next((item for item in repo.fetch_pending_aggregates() if item.restaurant_id == restaurant_id), None)

    if aggregate is None:
        return ReviewSummary(rating=None, review_count=0, sentiment_score=None, raw_review_count=0)

    return ReviewSummary(
        rating=aggregate.average_rating,
        review_count=aggregate.review_count,
        sentiment_score=aggregate.average_sentiment,
        raw_review_count=aggregate.review_count,
    )
