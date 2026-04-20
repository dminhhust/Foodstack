from math import asin, cos, radians, sin, sqrt

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from backend.api.deps import get_db
from backend.models.restaurant import Restaurant
from backend.schemas.restaurant import RestaurantOut

router = APIRouter(prefix="/restaurants", tags=["restaurants"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * r * asin(sqrt(a))


@router.get("", response_model=list[RestaurantOut])
def list_restaurants(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
    q: str | None = None,
):
    """List restaurants with optional full-text search, ordered by rank."""
    stmt = select(Restaurant)
    if q:
        pattern = f"%{q}%"
        stmt = stmt.where(
            or_(
                Restaurant.name.ilike(pattern),
                Restaurant.cuisine.ilike(pattern),
                Restaurant.address.ilike(pattern),
            )
        )
    stmt = stmt.order_by(
        Restaurant.rank_score.desc().nullslast(),
        Restaurant.rating.desc().nullslast(),
        Restaurant.review_count.desc().nullslast(),
        Restaurant.name.asc(),
    ).limit(limit)
    return db.scalars(stmt).all()


@router.get("/nearby", response_model=list[dict])
def list_nearby(
    lat: float = Query(..., description="User latitude"),
    lon: float = Query(..., description="User longitude"),
    radius_km: float = Query(5.0, ge=0.1, le=50.0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Return restaurants within radius_km of (lat, lon), sorted by distance."""
    all_restaurants = db.scalars(select(Restaurant)).all()
    results = []
    for r in all_restaurants:
        dist = _haversine_km(lat, lon, r.latitude, r.longitude)
        if dist <= radius_km:
            results.append({
                "id": r.id,
                "osm_id": r.osm_id,
                "name": r.name,
                "address": r.address,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "cuisine": r.cuisine,
                "price_level": r.price_level,
                "rating": r.rating,
                "review_count": r.review_count,
                "sentiment_score": r.sentiment_score,
                "rank_score": r.rank_score,
                "source": r.source,
                "distance_km": round(dist, 3),
            })
    results.sort(key=lambda x: x["distance_km"])
    return results[:limit]


@router.get("/{restaurant_id}", response_model=RestaurantOut)
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    """Get a single restaurant by ID."""
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant
