"""
Seed the database from the bundled CSV on first startup.
Runs only when the restaurants table is empty.
"""
from __future__ import annotations

import csv
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from backend.db.session import SessionLocal
from backend.models.restaurant import Restaurant

logger = logging.getLogger(__name__)

# Resolve: main-app/data/restaurants_hust_5km.csv
# __file__ = main-app/backend/db/seed.py → go up 3 levels = main-app/
_BACKEND_ROOT = Path(__file__).resolve().parent.parent   # main-app/backend/
_MAIN_APP_ROOT = _BACKEND_ROOT.parent                    # main-app/
_SEED_CSV = _MAIN_APP_ROOT / "data" / "restaurants_hust_5km.csv"


def _parse_float(value: str) -> float | None:
    try:
        return float(value) if value not in ("", "None", "nan") else None
    except (ValueError, TypeError):
        return None


def _parse_int(value: str) -> int | None:
    try:
        return int(float(value)) if value not in ("", "None", "nan") else None
    except (ValueError, TypeError):
        return None


def seed_initial_data() -> None:
    """Insert restaurants from CSV when the table is empty."""
    db = SessionLocal()
    try:
        count = db.query(Restaurant).count()
        if count > 0:
            logger.info("Database already seeded (%d rows) — skipping.", count)
            return

        if not _SEED_CSV.exists():
            logger.warning(
                "Seed CSV not found at %s — skipping initial seed. "
                "Run the restaurant-scraper to populate the database.",
                _SEED_CSV,
            )
            return

        rows_added = 0
        with open(_SEED_CSV, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                osm_id = row.get("osm_id", "").strip()
                entry = Restaurant(
                    osm_id=osm_id if osm_id and osm_id.lower() not in ("", "none") else None,
                    name=row["name"].strip(),
                    address=row.get("address", "").strip() or None,
                    latitude=float(row["latitude"]),
                    longitude=float(row["longitude"]),
                    cuisine=row.get("cuisine", "").strip() or None,
                    price_level=_parse_int(row.get("price_level", "")),
                    rating=_parse_float(row.get("rating", "")),
                    review_count=_parse_int(row.get("review_count", "")),
                    sentiment_score=_parse_float(row.get("sentiment_score", "")),
                    rank_score=_parse_float(row.get("rank_score", "")),
                    source=row.get("source", "manual").strip() or "manual",
                    updated_at=datetime.now(timezone.utc),
                )
                db.add(entry)
                rows_added += 1

        db.commit()
        logger.info("✓ Seeded %d restaurants from %s.", rows_added, _SEED_CSV.name)

    except Exception:
        db.rollback()
        logger.exception("Failed to seed initial restaurant data.")
    finally:
        db.close()
