from __future__ import annotations

import itertools
import threading
from collections.abc import Iterator


class APIKeyRotation:
    def __init__(self, keys: list[str]):
        self._keys = [key.strip() for key in keys if key and key.strip()]
        self._lock = threading.Lock()
        self._cycle: Iterator[str] | None = itertools.cycle(self._keys) if self._keys else None

    @property
    def keys(self) -> list[str]:
        return list(self._keys)

    def has_keys(self) -> bool:
        return bool(self._keys)

    def next_key(self) -> str | None:
        if self._cycle is None:
            return None
        with self._lock:
            return next(self._cycle)
