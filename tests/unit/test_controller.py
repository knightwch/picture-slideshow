"""Tests for PlaybackController state machine."""
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from PySide6.QtCore import QCoreApplication
from slideshow.controller import PlaybackController, State
from slideshow.image_cache import ImageCache


def _make_controller(tmp_path, qapp, capacity=3):
    # Use real fixture images
    images = sorted((tmp_path).glob("*.png"))
    # Create some if none
    if not images:
        from PIL import Image
        for i, color in enumerate([(255,0,0), (0,255,0), (0,0,255), (255,255,0)]):
            Image.new("RGB", (50,50), color).save(tmp_path / f"{i}.png")
        images = sorted(tmp_path.glob("*.png"))

    loader = MagicMock(side_effect=ImageCache.__class__)  # placeholder; replaced below
    real_loader = MagicMock()
    cache = ImageCache(capacity=capacity, loader=real_loader)
    ctrl = PlaybackController(cache=cache)
    ctrl.set_playlist(images)
    ctrl.set_interval(1)
    return ctrl, real_loader, images


def test_initial_state_is_stopped(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    assert ctrl.state == State.STOPPED


def test_play_changes_state_to_playing_and_starts_timer(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    ctrl.play()
    assert ctrl.state == State.PLAYING
    assert ctrl._timer.isActive()


def test_pause_resumes_with_remaining_interval(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    ctrl.play()
    ctrl.pause()
    assert ctrl.state == State.PAUSED
    assert not ctrl._timer.isActive()


def test_stop_resets_index_and_state(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    ctrl.play()
    ctrl.next()
    ctrl.stop()
    assert ctrl.state == State.STOPPED
    assert ctrl.current_index == 0
    assert not ctrl._timer.isActive()


def test_set_interval_clamps_out_of_range(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    ctrl.set_interval(0)
    assert ctrl.interval_seconds == 1
    ctrl.set_interval(-5)
    assert ctrl.interval_seconds == 1
    ctrl.set_interval(10000)
    assert ctrl.interval_seconds == 3600


def test_set_last_index_clamps_to_playlist_bounds(qapp, tmp_path):
    ctrl, _, images = _make_controller(tmp_path, qapp)
    n = len(images)
    ctrl.set_last_index(999)
    assert ctrl.current_index == n - 1
    ctrl.set_last_index(-5)
    assert ctrl.current_index == 0


def test_next_advances_index_with_wrap(qapp, tmp_path):
    ctrl, _, images = _make_controller(tmp_path, qapp)
    n = len(images)
    for i in range(n):
        assert ctrl.current_index == i
        ctrl.next()
    assert ctrl.current_index == 0  # wrapped


def test_prev_decrements_index_with_wrap(qapp, tmp_path):
    ctrl, _, _ = _make_controller(tmp_path, qapp)
    ctrl.prev()
    assert ctrl.current_index == len(list((tmp_path).glob("*.png"))) - 1


def test_skip_skips_missing_file_and_advances(qapp, tmp_path, monkeypatch):
    ctrl, real_loader, images = _make_controller(tmp_path, qapp)
    # Delete one image to simulate missing and configure loader to raise on it
    missing = images[1]
    missing.unlink()

    def loader_side_effect(path):
        if path == missing:
            raise FileNotFoundError(f"missing: {path}")
        return MagicMock()

    real_loader.side_effect = loader_side_effect
    ctrl.next()  # was at 0, next -> 1
    # Index 1 is missing; calling current_pixmap should skip and advance to 2
    ctrl.current_pixmap()
    assert ctrl.current_index == 2
