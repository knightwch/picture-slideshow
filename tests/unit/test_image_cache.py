"""Tests for LRU ImageCache."""
from pathlib import Path
from unittest.mock import MagicMock
from slideshow.image_cache import ImageCache


def _pix():
    p = MagicMock()
    # Make pixmaps distinct so identity comparisons work
    p.id = id(p)
    return p


def test_get_loads_on_miss(qapp):
    loader = MagicMock(return_value=_pix())
    cache = ImageCache(capacity=3, loader=loader)
    pix = cache.get(Path("a.jpg"))
    loader.assert_called_once_with(Path("a.jpg"))
    assert pix is not None


def test_get_returns_cached_on_hit(qapp):
    loader = MagicMock(return_value=_pix())
    cache = ImageCache(capacity=3, loader=loader)
    pix1 = cache.get(Path("a.jpg"))
    pix2 = cache.get(Path("a.jpg"))
    loader.assert_called_once()
    assert pix1 is pix2


def test_lru_evicts_least_recently_used(qapp):
    loader = MagicMock(side_effect=[_pix() for _ in range(4)])
    cache = ImageCache(capacity=3, loader=loader)
    cache.get(Path("a.jpg"))  # load a
    cache.get(Path("b.jpg"))  # load b
    cache.get(Path("c.jpg"))  # load c
    cache.get(Path("a.jpg"))  # hit a (now MRU)
    cache.get(Path("d.jpg"))  # load d, evict b
    # a is cached, b is evicted, c cached, d cached
    assert "a.jpg" in cache
    assert "b.jpg" not in cache
    assert "c.jpg" in cache
    assert "d.jpg" in cache


def test_clear_releases_all(qapp):
    loader = MagicMock(side_effect=[_pix(), _pix()])
    cache = ImageCache(capacity=3, loader=loader)
    cache.get(Path("a.jpg"))
    cache.get(Path("b.jpg"))
    assert len(cache) == 2
    cache.clear()
    assert len(cache) == 0
    assert "a.jpg" not in cache
