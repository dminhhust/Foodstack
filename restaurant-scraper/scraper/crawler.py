from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from sqlalchemy import Column, Float, Integer, MetaData, String, Table, Text, create_engine
from sqlalchemy.dialects.postgresql import insert

from overpass_client import fetch_restaurants


@dataclass
class HanoiBoundingBox:
    south: float = 20.8
    west: float = 105.6
    north: float = 21.4
    east: float = 106.1


DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:123456@localhost:5432/restaurant_ai")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
metadata = MetaData()

restaurants_table = Table(
    "restaurants",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("osm_id", String(64), unique=True, index=True, nullable=True),
    Column("name", String(255), index=True, nullable=False),
    Column("address", Text, nullable=True),
    Column("latitude", Float, nullable=False),
    Column("longitude", Float, nullable=False),
    Column("cuisine", String(255), nullable=True),
    Column("price_level", Integer, nullable=True),
    Column("rating", Float, nullable=True),
    Column("review_count", Integer, nullable=True),
    Column("sentiment_score", Float, nullable=True),
    Column("rank_score", Float, nullable=True),
    Column("source", String(50), nullable=False, default="osm"),
)

metadata.create_all(engine)


def normalize_osm_element(element: dict[str, Any]) -> dict[str, Any]:
    tags = element.get("tags", {})
    lat = element.get("lat")
    lon = element.get("lon")

    if lat is None or lon is None:
        center = element.get("center", {})
        lat = center.get("lat")
        lon = center.get("lon")

    cuisine = tags.get("cuisine")
    if cuisine:
        cuisine = ", ".join(part.strip() for part in cuisine.split(";") if part.strip())

    return {
        "osm_id": str(element.get("id")),
        "name": tags.get("name", "Unnamed restaurant"),
        "address": ", ".join(
            part for part in [
                tags.get("addr:full"),
                tags.get("addr:street"),
                tags.get("addr:subdistrict"),
                tags.get("addr:district"),
                tags.get("addr:city"),
            ]
            if part
        ) or None,
        "latitude": lat,
        "longitude": lon,
        "cuisine": cuisine,
        "price_level": None,
        "rating": None,
        "review_count": None,
        "sentiment_score": None,
        "rank_score": None,
        "source": "osm",
    }


def crawl_hanoi_restaurants() -> list[dict[str, Any]]:
    bbox = HanoiBoundingBox()
    data = fetch_restaurants(bbox.south, bbox.west, bbox.north, bbox.east)
    elements = data.get("elements", [])
    restaurants: list[dict[str, Any]] = []

    for element in elements:
        if element.get("type") not in {"node", "way", "relation"}:
            continue
        tags = element.get("tags", {})
        if tags.get("amenity") != "restaurant":
            continue
        normalized = normalize_osm_element(element)
        if normalized["latitude"] is None or normalized["longitude"] is None:
            continue
        restaurants.append(normalized)

    return restaurants


def upsert_restaurants(restaurants: list[dict[str, Any]]) -> int:
    if not restaurants:
        return 0

    stmt = insert(restaurants_table).values(restaurants)
    update_cols = {
        c.name: stmt.excluded[c.name]
        for c in restaurants_table.c
        if c.name not in {"id"}
    }
    stmt = stmt.on_conflict_do_update(
        index_elements=[restaurants_table.c.osm_id],
        set_=update_cols,
    )
    with engine.begin() as conn:
        conn.execute(stmt)
    return len(restaurants)

if __name__ == "__main__":
    rows = crawl_hanoi_restaurants()
    saved = upsert_restaurants(rows)
    print(f"Fetched {len(rows)} restaurants, saved {saved} rows.")
