"""Fullscreen image rendering window with keyboard control and hover toolbar."""
from __future__ import annotations
import logging
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QKeyEvent, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QWidget

from slideshow.controller import PlaybackController, State

log = logging.getLogger(__name__)

TOOLBAR_HEIGHT = 80
TOOLBAR_HIDE_MS = 3000
SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}


class SlideshowWindow(QWidget):
    # Emitted when user requests exit (ESC, Q, double-click, exit button).
    # App listens to this signal to show ConfigWindow.
    exited = Signal()

    def __init__(self, controller: PlaybackController, parent=None):
        super().__init__(parent)
        self._controller = controller
        self.setWindowTitle("Picture Slideshow")
        self.setStyleSheet("background-color: black;")

        # Image label fills the whole window
        self._label = QLabel(self)
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet("background-color: black;")

        # Toolbar (initially hidden, floats on top)
        self._toolbar = QWidget(self)
        self._toolbar.setStyleSheet(
            "background-color: rgba(0, 0, 0, 180);"
            "color: white;"
            "padding: 8px;"
        )
        toolbar_layout = QHBoxLayout(self._toolbar)
        toolbar_layout.setContentsMargins(20, 0, 20, 0)

        self._btn_pause = QPushButton("暂停", self._toolbar)
        self._btn_prev = QPushButton("上一张", self._toolbar)
        self._btn_next = QPushButton("下一张", self._toolbar)
        self._btn_exit = QPushButton("退出", self._toolbar)
        toolbar_layout.addWidget(self._btn_pause)
        toolbar_layout.addWidget(self._btn_prev)
        toolbar_layout.addWidget(self._btn_next)
        toolbar_layout.addStretch(1)
        toolbar_layout.addWidget(self._btn_exit)
        self._toolbar.hide()

        # Layout
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self._label)

        # Timer to auto-hide toolbar
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._toolbar.hide)

        # Connect signals
        self._controller.indexChanged.connect(self._on_index_changed)
        self._btn_pause.clicked.connect(self._toggle_pause)
        self._btn_prev.clicked.connect(self._controller.prev)
        self._btn_next.clicked.connect(self._controller.next)
        self._btn_exit.clicked.connect(self.exit_fullscreen)

        # Initial render
        self._on_index_changed(self._controller.current_index)

    # ----- public API -----
    def show_fullscreen(self) -> None:
        self.showFullScreen()
        self._on_index_changed(self._controller.current_index)

    def exit_fullscreen(self) -> None:
        """User requested exit. Notify App (via signal) BEFORE hiding."""
        self._controller.stop()
        self.exited.emit()
        self.showNormal()
        self.hide()

    # ----- events -----
    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        if key in (Qt.Key_Escape, Qt.Key_Q):
            self.exit_fullscreen()
        elif key == Qt.Key_Space:
            self._toggle_pause()
        elif key == Qt.Key_Right:
            self._controller.next()
        elif key == Qt.Key_Left:
            self._controller.prev()
        else:
            super().keyPressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        # Show toolbar if mouse is near top of screen
        if event.position().y() < TOOLBAR_HEIGHT:
            self._show_toolbar()
        super().mouseMoveEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        self.exit_fullscreen()

    def resizeEvent(self, event) -> None:
        # Reposition toolbar at top
        self._toolbar.setGeometry(0, 0, self.width(), TOOLBAR_HEIGHT)
        self._render_current()
        super().resizeEvent(event)

    # ----- internals -----
    def _show_toolbar(self) -> None:
        self._toolbar.show()
        self._toolbar.raise_()
        self._hide_timer.start(TOOLBAR_HIDE_MS)

    def _toggle_pause(self) -> None:
        if self._controller.state == State.PLAYING:
            self._controller.pause()
            self._btn_pause.setText("继续")
        else:
            self._controller.play()
            self._btn_pause.setText("暂停")

    def _on_index_changed(self, _index: int) -> None:
        self._render_current()

    def _render_current(self) -> None:
        pix = self._controller.current_pixmap()
        if pix is None or pix.isNull():
            return
        # Stretch to full window (1:1 design — no aspect preservation)
        scaled = pix.scaled(
            self.size(),
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation,
        )
        self._label.setPixmap(scaled)
        self._label.setGeometry(0, 0, self.width(), self.height())
