from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from sqlalchemy import create_engine, text


DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:123456@localhost:5432/restaurant_ai")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)


@dataclass
class RestaurantReviewAggregate:
    restaurant_id: int
    review_count: int
    average_rating: float | None
    average_sentiment: float | None


class ReviewRepository:
    def fetch_pending_aggregates(self) -> list[RestaurantReviewAggregate]:
        query = text(
            """
            SELECT
                restaurant_id,
                COUNT(*) AS review_count,
                AVG(rating) AS average_rating,
                AVG(sentiment_score) AS average_sentiment
            FROM restaurant_reviews
            GROUP BY restaurant_id
            ORDER BY restaurant_id ASC
            """
        )
        with engine.begin() as conn:
            rows = conn.execute(query).mappings().all()
        return [
            RestaurantReviewAggregate(
                restaurant_id=row["restaurant_id"],
                review_count=int(row["review_count"]),
                average_rating=float(row["average_rating"]) if row["average_rating"] is not None else None,
                average_sentiment=float(row["average_sentiment"]) if row["average_sentiment"] is not None else None,
            )
            for row in rows
        ]

    def update_restaurant_metrics(self, aggregates: list[RestaurantReviewAggregate]) -> int:
        if not aggregates:
            return 0

        update_sql = text(
            """
            UPDATE restaurants
            SET rating = :rating,
                review_count = :review_count,
                sentiment_score = :sentiment_score,
                rank_score = :rank_score,
                updated_at = NOW()
            WHERE id = :restaurant_id
            """
        )
        with engine.begin() as conn:
            for agg in aggregates:
                rank_score = _rank_score(agg.average_rating, agg.average_sentiment, agg.review_count)
                conn.execute(
                    update_sql,
                    {
                        "restaurant_id": agg.restaurant_id,
                        "rating": agg.average_rating,
                        "review_count": agg.review_count,
                        "sentiment_score": agg.average_sentiment,
                        "rank_score": rank_score,
                    },
                )
        return len(aggregates)


def _rank_score(rating: float | None, sentiment: float | None, review_count: int | None) -> float:
    rating_component = (rating or 0.0) / 5.0
    sentiment_component = ((sentiment or 0.0) + 1.0) / 2.0
    review_component = min((review_count or 0) / 100.0, 1.0)
    return round(0.55 * rating_component + 0.30 * sentiment_component + 0.15 * review_component, 6)
