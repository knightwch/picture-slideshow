"""Tests for ConfigStore: load/save with atomic write and corruption recovery."""
import json
from pathlib import Path
from slideshow.config import Config
from slideshow.config_store import ConfigStore


def test_load_returns_default_when_file_missing(temp_config_dir):
    store = ConfigStore()
    cfg = store.load()
    assert cfg == Config.default()


def test_save_then_load_roundtrip(temp_config_dir):
    store = ConfigStore()
    original = Config(
        version=1,
        playlist=[Path("C:/test/a.jpg"), Path("C:/test/b.png")],
        interval_seconds=7,
        last_index=1,
    )
    store.save(original)
    loaded = store.load()
    assert loaded == original


def test_save_creates_directory_if_missing(temp_config_dir):
    store = ConfigStore()
    store.save(Config.default())
    assert (temp_config_dir / "PictureSlideshow").exists()


def test_corrupted_json_creates_backup_and_returns_default(temp_config_dir):
    config_dir = temp_config_dir / "PictureSlideshow"
    config_dir.mkdir()
    config_file = config_dir / "config.json"
    config_file.write_text("{ this is not valid json", encoding="utf-8")

    store = ConfigStore()
    cfg = store.load()
    assert cfg == Config.default()

    backups = list(config_dir.glob("config.json.bak.*"))
    assert len(backups) == 1


def test_save_is_atomic_uses_tmp_file(temp_config_dir, monkeypatch):
    store = ConfigStore()
    # If os.replace fails partway, .tmp should not exist
    real_replace = Path.replace
    def fail_replace(self, target):
        raise OSError("disk full")
    monkeypatch.setattr(Path, "replace", fail_replace)

    try:
        store.save(Config.default())
    except OSError:
        pass

    config_file = temp_config_dir / "PictureSlideshow" / "config.json"
    tmp_file = config_file.with_suffix(".json.tmp")
    assert not tmp_file.exists(), "tmp file leaked after failed replace"
    assert not config_file.exists(), "config file should not exist after failed save"
