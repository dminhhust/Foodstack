from __future__ import annotations

from typing import Any

import requests

from api_rotation import OVERPASS_ENDPOINT_POOL

USER_AGENT = "restaurant-ai-system/2.0 (billing-free; OpenStreetMap/Overpass)"


def build_overpass_query(south: float, west: float, north: float, east: float) -> str:
    return f"""
[out:json][timeout:60];
(
  node["amenity"="restaurant"]["name"]
  ({south},{west},{north},{east});
  way["amenity"="restaurant"]["name"]
  ({south},{west},{north},{east});
  relation["amenity"="restaurant"]["name"]
  ({south},{west},{north},{east});
);
out center tags;
""".strip()


def fetch_overpass(query: str, timeout: int = 120) -> dict[str, Any]:
    last_error: Exception | None = None

    for _ in range(len(OVERPASS_ENDPOINT_POOL.values)):
        url = OVERPASS_ENDPOINT_POOL.next()
        try:
            response = requests.post(
                url,
                data={"data": query},
                timeout=timeout,
                headers={"User-Agent": USER_AGENT},
            )
            response.raise_for_status()
            return response.json()
        except Exception as exc:
            last_error = exc
            continue

    raise RuntimeError(f"All Overpass endpoints failed: {last_error}")


def fetch_restaurants(south: float, west: float, north: float, east: float) -> dict[str, Any]:
    query = build_overpass_query(south, west, north, east)
    return fetch_overpass(query)
