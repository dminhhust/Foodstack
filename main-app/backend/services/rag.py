from __future__ import annotations

from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.models.restaurant import Restaurant


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


@dataclass
class RetrievedRestaurant:
    restaurant: Restaurant
    distance_km: float | None = None


def _keyword_filters(query: str) -> list[str]:
    lowered = query.lower().strip()
    keywords: list[str] = []
    for token in [
        "restaurant", "coffee", "cafe", "noodle", "pho", "bun",
        "rice", "chicken", "seafood", "hotpot", "buffet", "vegan",
        "spicy", "dessert", "bakery", "barbecue", "bbq",
    ]:
        if token in lowered:
            keywords.append(token)
    return keywords


def fetch_relevant_restaurants(
    db: Session,
    query: str,
    user_latitude: float | None = None,
    user_longitude: float | None = None,
    max_distance_km: float | None = None,
    limit: int = 10,
) -> list[RetrievedRestaurant]:
    stmt = select(Restaurant)
    keywords = _keyword_filters(query)

    if keywords:
        filters = []
        for kw in keywords:
            filters.append(Restaurant.name.ilike(f"%{kw}%"))
            filters.append(Restaurant.cuisine.ilike(f"%{kw}%"))
            filters.append(Restaurant.address.ilike(f"%{kw}%"))
        stmt = stmt.where(or_(*filters))

    restaurants = db.scalars(stmt.limit(limit * 5)).all()

    results: list[RetrievedRestaurant] = []
    for restaurant in restaurants:
        distance = None
        if user_latitude is not None and user_longitude is not None:
            distance = haversine_km(user_latitude, user_longitude, restaurant.latitude, restaurant.longitude)
            if max_distance_km is not None and distance > max_distance_km:
                continue
        results.append(RetrievedRestaurant(restaurant=restaurant, distance_km=distance))
        if len(results) >= limit:
            break

    if not results:
        stmt = select(Restaurant).order_by(
            Restaurant.rank_score.desc().nullslast(),
            Restaurant.rating.desc().nullslast(),
            Restaurant.review_count.desc().nullslast(),
            Restaurant.name.asc(),
        ).limit(limit * 2)
        restaurants = db.scalars(stmt).all()
        for restaurant in restaurants:
            distance = None
            if user_latitude is not None and user_longitude is not None:
                distance = haversine_km(user_latitude, user_longitude, restaurant.latitude, restaurant.longitude)
                if max_distance_km is not None and distance > max_distance_km:
                    continue
            results.append(RetrievedRestaurant(restaurant=restaurant, distance_km=distance))
            if len(results) >= limit:
                break

    return results


def build_context(restaurants: list[RetrievedRestaurant]) -> str:
    if not restaurants:
        return "No restaurants found in the database."
    lines = []
    for r in restaurants:
        rest = r.restaurant
        lines.append(
            f"- {rest.name} | rating={rest.rating or 'n/a'} | reviews={rest.review_count or 'n/a'} | "
            f"sentiment={rest.sentiment_score or 'n/a'} | score={rest.rank_score or 'n/a'} | "
            f"cuisine={rest.cuisine or 'n/a'} | "
            f"distance_km={round(r.distance_km, 2) if r.distance_km is not None else 'n/a'} | "
            f"address={rest.address or 'n/a'}"
        )
    return "\n".join(lines)
