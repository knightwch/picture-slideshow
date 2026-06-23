"""Tests for Config data class."""
from pathlib import Path
from slideshow.config import Config


def test_default_config():
    cfg = Config.default()
    assert cfg.version == 1
    assert cfg.playlist == []
    assert cfg.interval_seconds == 3
    assert cfg.last_index == 0


def test_config_to_dict():
    cfg = Config(
        version=1,
        playlist=[Path("C:/a.jpg"), Path("C:/b.png")],
        interval_seconds=5,
        last_index=1,
    )
    data = cfg.to_dict()
    assert data == {
        "version": 1,
        "playlist": ["C:/a.jpg", "C:/b.png"],
        "interval_seconds": 5,
        "last_index": 1,
    }


def test_config_from_dict():
    data = {
        "version": 1,
        "playlist": ["C:/a.jpg"],
        "interval_seconds": 10,
        "last_index": 0,
    }
    cfg = Config.from_dict(data)
    assert cfg.interval_seconds == 10
    assert cfg.playlist == [Path("C:/a.jpg")]


def test_config_from_dict_missing_keys_uses_defaults():
    cfg = Config.from_dict({})
    assert cfg.interval_seconds == 3
    assert cfg.playlist == []