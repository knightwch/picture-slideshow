"""Fullscreen image rendering window with keyboard control and hover toolbar.

Glassmorphism UI: blue→cyan gradient background when no image is loaded,
semi-transparent white toolbar when image is displayed.
"""
from __future__ import annotations
import logging
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QKeyEvent, QPixmap, QIcon, QColor
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import (
    QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QWidget,
    QGraphicsBlurEffect, QGraphicsDropShadowEffect,
)
from slideshow.controller import PlaybackController, State
from slideshow.icon import get_icon_path
from slideshow.styles import SLIDESHOW_QSS

log = logging.getLogger(__name__)

TOOLBAR_HEIGHT = 80
TOOLBAR_HIDE_MS = 3000
SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}


class SlideshowWindow(QWidget):
    """Fullscreen image viewer with hover toolbar and gradient fallback."""

    # Emitted when user requests exit (ESC, Q, double-click, exit button).
    exited = Signal()

    def __init__(self, controller: PlaybackController, parent=None):
        super().__init__(parent)
        self._controller = controller
        self.setWindowTitle("Picture Slideshow")
        self.setWindowIcon(QIcon(str(get_icon_path())))
        self.setObjectName("slideshowRoot")

        # Image label fills the whole window (transparent so gradient shows when empty)
        self._label = QLabel(self)
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet("background-color: transparent;")

        # Loading card (shown when no image is ready)
        self._loading_card = QLabel("📷\n正在加载图片...", self)
        self._loading_card.setObjectName("loadingCard")
        self._loading_card.setAlignment(Qt.AlignCenter)
        self._loading_card.setStyleSheet(
            "background: rgba(255, 255, 255, 0.40);"
            "border: 1px solid rgba(255, 255, 255, 0.55);"
            "border-radius: 12px;"
            "color: #0d3a4a;"
            "font-size: 14px;"
            "font-weight: 600;"
            "padding: 20px;"
        )
        self._loading_card.hide()
        self._loading_card.setGraphicsEffect(
            QGraphicsBlurEffect(self._loading_card, blurRadius=15)
        )

        # Top glass toolbar (initially hidden, floats on top)
        self._toolbar = QWidget(self)
        self._toolbar.setObjectName("toolbar")
        toolbar_layout = QHBoxLayout(self._toolbar)
        toolbar_layout.setContentsMargins(12, 6, 12, 6)
        toolbar_layout.setSpacing(8)

        self._btn_pause = QPushButton("⏸ 暂停", self._toolbar)
        self._btn_prev = QPushButton("← 上一张", self._toolbar)
        self._btn_next = QPushButton("下一张 →", self._toolbar)
        self._btn_exit = QPushButton("退出", self._toolbar)
        toolbar_layout.addWidget(self._btn_pause)
        toolbar_layout.addWidget(self._btn_prev)
        toolbar_layout.addWidget(self._btn_next)
        toolbar_layout.addStretch(1)
        toolbar_layout.addWidget(self._btn_exit)
        self._toolbar.hide()
        # Drop shadow for "elevated glass" feel (NOT blur — blur would blur buttons)
        self._toolbar.setGraphicsEffect(
            QGraphicsDropShadowEffect(
                self._toolbar,
                blurRadius=16,
                offset=QPointF(0, 3),
                color=QColor(0, 0, 0, 50),
            )
        )

        # Status text (bottom)
        self._status_text = QLabel(self)
        self._status_text.setObjectName("statusText")
        self._status_text.setAlignment(Qt.AlignCenter)
        self._status_text.hide()

        # Apply QSS
        self.setStyleSheet(SLIDESHOW_QSS)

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
        # Reposition toolbar at top, loading card centered, status at bottom
        self._toolbar.setGeometry(
            (self.width() - 400) // 2, 16, 400, TOOLBAR_HEIGHT - 30
        )
        card_size = 280
        self._loading_card.setGeometry(
            (self.width() - card_size) // 2,
            (self.height() - 140) // 2,
            card_size, 140,
        )
        self._label.setGeometry(0, 0, self.width(), self.height())
        self._status_text.setGeometry(
            0, self.height() - 32, self.width(), 20
        )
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
            self._btn_pause.setText("▶ 继续")
            self._btn_pause.setObjectName("pauseActive")
        else:
            self._controller.play()
            self._btn_pause.setText("⏸ 暂停")
            self._btn_pause.setObjectName("")
        # Re-apply stylesheet so pauseActive selector picks up
        self.setStyleSheet(SLIDESHOW_QSS)

    def _on_index_changed(self, _index: int) -> None:
        self._render_current()

    def _render_current(self) -> None:
        pix = self._controller.current_pixmap()
        if pix is None or pix.isNull():
            # No image → show loading card on gradient background
            self._label.clear()
            self._label.setStyleSheet("background-color: transparent;")
            self._loading_card.show()
            self._status_text.hide()
            return
        # Image ready → hide loading card, fill window with scaled image
        self._loading_card.hide()
        scaled = pix.scaled(
            self.size(),
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation,
        )
        self._label.setPixmap(scaled)
        self._label.setStyleSheet("background-color: black;")
        # Update status text
        total = len(self._controller.playlist)
        idx = self._controller.current_index + 1
        if total > 0:
            self._status_text.setText(
                f"{idx} / {total} · 间隔 {self._controller.interval_seconds} 秒 · 按 ESC 退出"
            )
            self._status_text.show()
