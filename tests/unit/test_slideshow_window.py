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


def test_root_widget_has_slideshow_root_object_name(slideshow, qtbot):
    """SlideshowWindow root widget must have objectName='slideshowRoot'."""
    win, _, _ = slideshow
    assert win.objectName() == "slideshowRoot"


def test_loading_card_exists_and_is_hidden_when_image_present(slideshow, qtbot):
    """_loading_card must exist; hidden when current_pixmap() returns valid pixmap."""
    win, ctrl, _ = slideshow
    assert hasattr(win, "_loading_card")
    # When an image is in the playlist, _loading_card should be hidden
    win._on_index_changed(0)
    assert win._loading_card.isHidden() is True


def test_loading_card_visible_when_no_pixmap(slideshow, qtbot):
    """When controller.current_pixmap() returns None, _loading_card is shown."""
    win, ctrl, _ = slideshow
    # Force controller to have empty playlist
    ctrl.set_playlist([])
    # Trigger re-render
    win._on_index_changed(0)
    # isVisible() depends on parent chain visibility; use isHidden() to assert
    # that show() was actually called (test fixture does not show win itself).
    assert win._loading_card.isHidden() is False


def test_image_label_no_hardcoded_black_background(slideshow, qtbot):
    """_label must not have hardcoded black background (regression for gradient bg)."""
    win, _, _ = slideshow
    # QSS should not contain 'background-color: black' anymore
    qss = win.styleSheet()
    assert "background-color: black" not in qss
    # _label is inside win, not directly the root
    assert win._label.parent() is win


def test_toolbar_has_drop_shadow(slideshow, qtbot):
    """_toolbar must have QGraphicsDropShadowEffect for 'elevated glass' depth.
    NOT blur — blur would also blur the buttons inside."""
    from PySide6.QtWidgets import QGraphicsDropShadowEffect
    win, _, _ = slideshow
    effect = win._toolbar.graphicsEffect()
    assert isinstance(effect, QGraphicsDropShadowEffect)
    assert effect.blurRadius() == 16


def test_loading_card_has_blur_effect(slideshow, qtbot):
    """_loading_card must have QGraphicsBlurEffect — it has no interactive children,
    so blur is safe and creates an atmospheric frosted feel."""
    from PySide6.QtWidgets import QGraphicsBlurEffect
    win, _, _ = slideshow
    effect = win._loading_card.graphicsEffect()
    assert isinstance(effect, QGraphicsBlurEffect)
    assert effect.blurRadius() == 15


def test_window_icon_is_set(slideshow, qtbot):
    """SlideshowWindow must have a non-null window icon (from assets/icon.ico)."""
    from PySide6.QtGui import QIcon
    win, _, _ = slideshow
    icon = win.windowIcon()
    assert isinstance(icon, QIcon)
    assert not icon.isNull()
