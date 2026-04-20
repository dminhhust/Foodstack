from __future__ import annotations

from typing import Iterable


def normalize_sentiment(values: Iterable[float | None]) -> float | None:
    usable = [v for v in values if v is not None]
    if not usable:
        return None
    return sum(usable) / len(usable)


def ranking_score(rating: float | None, sentiment: float | None, review_count: int | None) -> float:
    rating_component = (rating or 0.0) / 5.0
    sentiment_component = ((sentiment or 0.0) + 1.0) / 2.0
    review_component = min((review_count or 0) / 100.0, 1.0)
    return round(0.55 * rating_component + 0.30 * sentiment_component + 0.15 * review_component, 6)
