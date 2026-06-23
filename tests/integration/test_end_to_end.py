"""End-to-end integration tests."""
import os
from pathlib import Path
from unittest.mock import patch
import pytest
from PySide6.QtCore import Qt, QEventLoop, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication
from slideshow.app import App
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.image_cache import ImageCache
from slideshow.controller import PlaybackController, State


@pytest.fixture
def app_with_images(qapp, tmp_path, monkeypatch):
    from PIL import Image
    monkeypatch.setenv("APPDATA", str(tmp_path))
    images_dir = tmp_path / "imgs"
    images_dir.mkdir()
    paths = []
    for i, c in enumerate([(255,0,0), (0,255,0), (0,0,255), (255,255,0)]):
        p = images_dir / f"{i}.png"
        Image.new("RGB", (100, 100), c).save(p)
        paths.append(p)

    cfg = Config(version=1, playlist=paths, interval_seconds=1, last_index=0)
    store = ConfigStore()
    store.save(cfg)

    return paths, store, cfg


def test_config_persists_across_loads(app_with_images):
    paths, store, _ = app_with_images
    loaded = store.load()
    assert [Path(p) for p in loaded.playlist] == paths
    assert loaded.interval_seconds == 1


def test_controller_advances_through_all_images(qapp, app_with_images):
    paths, _, _ = app_with_images
    real_loader = lambda p: QPixmap(str(p))
    cache = ImageCache(capacity=3, loader=real_loader)
    ctrl = PlaybackController(cache=cache)
    ctrl.set_playlist(paths)
    ctrl.set_interval(1)
    ctrl.play()
    visited = [ctrl.current_index]
    for _ in range(len(paths) - 1):
        ctrl.next()
        visited.append(ctrl.current_index)
    assert sorted(visited) == list(range(len(paths)))


def test_app_starts_with_config_shows_slideshow(qapp, app_with_images, monkeypatch):
    from slideshow.config_window import ConfigWindow
    paths, store, cfg = app_with_images
    # Avoid actually showing GUI in headless test; also make qapp.exec return immediately
    with patch("slideshow.app.SlideshowWindow.show_fullscreen") as mock_show:
        with patch.object(ConfigWindow, "show"):
            with patch.object(QApplication, "exec", return_value=0):
                app_obj = App()
                app_obj.run()  # mocked exec returns immediately
                mock_show.assert_called()


def test_missing_file_is_skipped_during_playback(qapp, tmp_path):
    from PIL import Image
    paths = []
    for i, c in enumerate([(255,0,0), (0,255,0), (0,0,255)]):
        p = tmp_path / f"{i}.png"
        Image.new("RGB", (50, 50), c).save(p)
        paths.append(p)
    paths[1].unlink()  # delete middle one

    real_loader = lambda p: QPixmap(str(p)) if p.exists() else (_ for _ in ()).throw(FileNotFoundError(p))
    cache = ImageCache(capacity=3, loader=real_loader)
    ctrl = PlaybackController(cache=cache)
    ctrl.set_playlist(paths)
    # Navigate to the missing index (1) first
    ctrl.next()
    assert ctrl.current_index == 1
    pix = ctrl.current_pixmap()
    assert pix is not None
    # Should have skipped the missing one and ended at index 2
    assert ctrl.current_index == 2


def test_memory_does_not_grow_with_many_images(qapp, tmp_path):
    """Smoke test: cache size stays bounded across many iterations."""
    from PIL import Image
    images = []
    for i in range(20):
        p = tmp_path / f"{i}.png"
        Image.new("RGB", (50, 50), (i*10 % 255, 0, 0)).save(p)
        images.append(p)

    real_loader = lambda p: QPixmap(str(p))
    cache = ImageCache(capacity=3, loader=real_loader)
    ctrl = PlaybackController(cache=cache)
    ctrl.set_playlist(images)
    ctrl.set_interval(1)

    for _ in range(100):  # simulate 100 image advances
        ctrl.next()
        ctrl.current_pixmap()

    assert len(cache) <= 3, f"Cache grew beyond capacity: {len(cache)}"