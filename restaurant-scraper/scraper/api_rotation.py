from __future__ import annotations

import itertools
import os
from dataclasses import dataclass


def _parse_csv_env(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass
class RotatingPool:
    values: list[str]

    def __post_init__(self):
        if not self.values:
            self.values = [""]
        self._cycle = itertools.cycle(self.values)

    def next(self) -> str:
        return next(self._cycle)


OVERPASS_ENDPOINT_POOL = RotatingPool(
    _parse_csv_env(
        "OVERPASS_ENDPOINTS",
        "https://overpass-api.de/api/interpreter,https://overpass.private.coffee/api/interpreter",
    )
)
