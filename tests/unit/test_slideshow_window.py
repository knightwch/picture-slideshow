"""Tests for SlideshowWindow: keyboard shortcuts + pixmap rendering + exit signal."""
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QWidget
from slideshow.controller import PlaybackController, State
from slideshow.image_cache import ImageCache
from slideshow.slideshow_window import SlideshowWindow


@pytest.fixture
def slideshow(qapp, tmp_path):
    from PIL import Image
    for i, c in enumerate([(255,0,0), (0,255,0), (0,0,255)]):
        Image.new("RGB", (100, 100), c).save(tmp_path / f"{i}.png")
    images = sorted(tmp_path.glob("*.png"))

    real_loader = MagicMock()
    real_loader.load = lambda p: QPixmap(str(p))
    cache = ImageCache(capacity=3, loader=real_loader.load)
    ctrl = PlaybackController(cache=cache)
    ctrl.set_playlist(images)

    win = SlideshowWindow(controller=ctrl)
    return win, ctrl, images


def test_window_renders_current_pixmap(slideshow, qtbot):
    win, ctrl, _ = slideshow
    ctrl.play()
    qtbot.waitExposed(win)
    win.show_fullscreen()
    qtbot.wait(50)
    pixmap = win._label.pixmap()
    assert pixmap is not None
    assert not pixmap.isNull()


def test_esc_key_exits_fullscreen(slideshow, qtbot):
    win, ctrl, _ = slideshow
    win.show_fullscreen()
    qtbot.waitExposed(win)
    qtbot.keyClick(win, Qt.Key_Escape)
    assert not win.isFullScreen()


def test_esc_key_emits_exited_signal(slideshow, qtbot):
    """Regression: ESC must emit `exited` so App can show ConfigWindow."""
    win, _, _ = slideshow
    received = []
    win.exited.connect(lambda: received.append(True))

    win.show_fullscreen()
    qtbot.waitExposed(win)
    qtbot.keyClick(win, Qt.Key_Escape)

    assert received == [True]


def test_q_key_emits_exited_signal(slideshow, qtbot):
    win, _, _ = slideshow
    received = []
    win.exited.connect(lambda: received.append(True))

    win.show_fullscreen()
    qtbot.waitExposed(win)
    qtbot.keyClick(win, Qt.Key_Q)

    assert received == [True]


def test_double_click_emits_exited_signal(slideshow, qtbot):
    win, _, _ = slideshow
    received = []
    win.exited.connect(lambda: received.append(True))

    win.show_fullscreen()
    qtbot.waitExposed(win)
    from PySide6.QtCore import QEvent, QPointF
    from PySide6.QtGui import QMouseEvent
    click = QMouseEvent(
        QEvent.MouseButtonDblClick,
        QPointF(100, 100),
        Qt.LeftButton, Qt.LeftButton, Qt.NoModifier,
    )
    win.mouseDoubleClickEvent(click)

    assert received == [True]


def test_exit_button_emits_exited_signal(slideshow, qtbot):
    win, _, _ = slideshow
    received = []
    win.exited.connect(lambda: received.append(True))

    win._btn_exit.click()

    assert received == [True]


def test_space_key_pauses(slideshow, qtbot):
    win, ctrl, _ = slideshow
    win.show_fullscreen()
    ctrl.play()
    qtbot.keyClick(win, Qt.Key_Space)
    assert ctrl.state == State.PAUSED


def test_right_arrow_advances(slideshow, qtbot):
    win, ctrl, images = slideshow
    win.show_fullscreen()
    qtbot.waitExposed(win)
    start = ctrl.current_index
    qtbot.keyClick(win, Qt.Key_Right)
    assert ctrl.current_index == (start + 1) % len(images)
