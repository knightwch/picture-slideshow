"""Tests for ConfigWindow: playlist manipulation + start button."""
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from PySide6.QtCore import Qt
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.image_cache import ImageCache
from slideshow.controller import PlaybackController
from slideshow.config_window import ConfigWindow


@pytest.fixture
def cfg_window(qapp, tmp_path):
    from PIL import Image
    for i, c in enumerate([(255,0,0), (0,255,0), (0,0,255)]):
        Image.new("RGB", (50, 50), c).save(tmp_path / f"{i}.png")
    images = sorted(tmp_path.glob("*.png"))

    cfg = Config(version=1, playlist=images, interval_seconds=3, last_index=0)
    store = ConfigStore(path=tmp_path / "config.json")
    real_loader = MagicMock()
    real_loader.load = lambda p: None
    cache = ImageCache(capacity=3, loader=real_loader.load)
    ctrl = PlaybackController(cache=cache)

    win = ConfigWindow(controller=ctrl, config_store=store, config=cfg)
    return win, ctrl, cfg, store, images


def test_window_displays_playlist(cfg_window, qtbot):
    win, _, _, _, images = cfg_window
    assert win._list_widget.count() == len(images)


def test_move_up_swaps_first_two(cfg_window, qtbot):
    win, ctrl, _, _, images = cfg_window
    win._list_widget.setCurrentRow(1)
    win._on_move_up()
    assert win._list_widget.currentItem().text() == images[0].name


def test_move_down_swaps_last_two(cfg_window, qtbot):
    win, ctrl, _, _, images = cfg_window
    win._list_widget.setCurrentRow(len(images) - 2)
    win._on_move_down()
    # last item should now be the second-to-last original
    assert win._list_widget.item(len(images) - 1).text() == images[-2].name


def test_remove_deletes_selected(cfg_window, qtbot):
    win, _, _, _, images = cfg_window
    win._list_widget.setCurrentRow(1)
    win._on_remove()
    assert win._list_widget.count() == len(images) - 1


def test_interval_spinbox_updates_config(cfg_window, qtbot):
    win, _, cfg, _, _ = cfg_window
    win._interval_spin.setValue(10)
    win._on_interval_changed(10)
    assert cfg.interval_seconds == 10


def test_toolbar_panel_exists_with_object_name(cfg_window, qtbot):
    """ConfigWindow must have a custom toolbarPanel widget (not QToolBar)."""
    from PySide6.QtWidgets import QWidget
    win, _, _, _, _ = cfg_window
    assert hasattr(win, "_toolbar_panel")
    assert isinstance(win._toolbar_panel, QWidget)
    assert win._toolbar_panel.objectName() == "toolbarPanel"


def test_start_button_has_primary_cta_object_name(cfg_window, qtbot):
    """The '开始播放' button must be tagged with #primaryCta for QSS."""
    win, _, _, _, _ = cfg_window
    assert win._btn_start.objectName() == "primaryCta"


def test_list_panel_wraps_list_widget(cfg_window, qtbot):
    """_list_widget must be inside _list_panel container with #listPanel."""
    win, _, _, _, _ = cfg_window
    assert hasattr(win, "_list_panel")
    assert win._list_panel.objectName() == "listPanel"
    # _list_widget is a child of _list_panel
    assert win._list_widget.parent() is win._list_panel


def test_central_widget_has_config_root_object_name(cfg_window, qtbot):
    """centralWidget must have objectName='configRoot' for gradient bg."""
    win, _, _, _, _ = cfg_window
    assert win.centralWidget().objectName() == "configRoot"


def test_window_icon_is_set(cfg_window, qtbot):
    """ConfigWindow must have a non-null window icon (from assets/icon.ico)."""
    from PySide6.QtGui import QIcon
    win, _, _, _, _ = cfg_window
    icon = win.windowIcon()
    assert isinstance(icon, QIcon)
    assert not icon.isNull()


def test_toolbar_panel_has_drop_shadow(cfg_window, qtbot):
    """_toolbar_panel must have QGraphicsDropShadowEffect for 'elevated glass' depth.
    NOT blur — blur would also blur the buttons inside."""
    from PySide6.QtWidgets import QGraphicsDropShadowEffect
    win, _, _, _, _ = cfg_window
    effect = win._toolbar_panel.graphicsEffect()
    assert isinstance(effect, QGraphicsDropShadowEffect)
    assert effect.blurRadius() == 12


def test_list_panel_has_drop_shadow(cfg_window, qtbot):
    """_list_panel must have QGraphicsDropShadowEffect for 'elevated glass' depth."""
    from PySide6.QtWidgets import QGraphicsDropShadowEffect
    win, _, _, _, _ = cfg_window
    effect = win._list_panel.graphicsEffect()
    assert isinstance(effect, QGraphicsDropShadowEffect)
    assert effect.blurRadius() == 16