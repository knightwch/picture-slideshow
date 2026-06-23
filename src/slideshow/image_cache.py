"""LRU image cache with bounded memory footprint."""
from __future__ import annotations
from collections import OrderedDict
from pathlib import Path
from typing import Callable, Optional


LoaderFn = Callable[[Path], object]  # returns QPixmap or None


class ImageCache:
    def __init__(self, capacity: int = 3, loader: Optional[LoaderFn] = None):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._capacity = capacity
        self._loader = loader
        self._cache: "OrderedDict[str, object]" = OrderedDict()

    def __contains__(self, path: Path) -> bool:
        return str(path) in self._cache

    def __len__(self) -> int:
        return len(self._cache)

    def get(self, path: Path):
        key = str(path)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        if self._loader is None:
            raise RuntimeError("No loader configured")
        pix = self._loader(path)
        self._cache[key] = pix
        if len(self._cache) > self._capacity:
            self._cache.popitem(last=False)  # evict LRU
        return pix

    def clear(self) -> None:
        self._cache.clear()
