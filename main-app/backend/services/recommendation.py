from __future__ import annotations

from sqlalchemy.orm import Session

from backend.models.restaurant import Restaurant
from backend.services.rag import fetch_relevant_restaurants


def score_restaurant(
    restaurant: Restaurant,
    distance_km: float | None = None,
    preference_score: float = 0.0,
) -> float:
    rating_component = (restaurant.rating or 0.0) / 5.0
    sentiment_component = ((restaurant.sentiment_score or 0.0) + 1.0) / 2.0
    ranking_component = restaurant.rank_score if restaurant.rank_score is not None else 0.0
    preference_component = max(0.0, min(1.0, preference_score))
    if distance_km is None:
        distance_component = 0.5
    else:
        distance_component = 1.0 / (1.0 + distance_km / 10.0)

    score = (
        0.00 * rating_component +
        0.00 * sentiment_component +
        0.00 * ranking_component +
        0.00 * preference_component +
        1.0 * distance_component
    )
    return round(score, 6)


def recommend_restaurants(
    db: Session,
    query: str,
    user_latitude: float | None = None,
    user_longitude: float | None = None,
    max_distance_km: float | None = 10.0,
    limit: int = 5,
) -> list[dict]:
    retrieved = fetch_relevant_restaurants(
        db=db,
        query=query,
        user_latitude=user_latitude,
        user_longitude=user_longitude,
        max_distance_km=max_distance_km,
        limit=limit,
    )

    results = []
    query_lower = query.lower()
    for item in retrieved:
        rest = item.restaurant
        cuisine_bonus = 0.0
        if rest.cuisine:
            cuisine_terms = [term.strip() for term in rest.cuisine.lower().replace(";", ",").split(",") if term.strip()]
            if any(term in query_lower for term in cuisine_terms):
                cuisine_bonus = 0.2
        score = score_restaurant(rest, item.distance_km, preference_score=cuisine_bonus)

        results.append(
            {
                "id": rest.id,
                "name": rest.name,
                "address": rest.address,
                "latitude": rest.latitude,
                "longitude": rest.longitude,
                "cuisine": rest.cuisine,
                "price_level": rest.price_level,
                "rating": rest.rating,
                "review_count": rest.review_count,
                "sentiment_score": rest.sentiment_score,
                "rank_score": rest.rank_score,
                "distance_km": item.distance_km,
                "score": score,
                "source": rest.source,
            }
        )

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:limit]
