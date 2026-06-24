"""Configuration window: manage playlist, interval, and start playback.

Glassmorphism UI: blue→cyan gradient background + semi-transparent white panels.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Callable, Optional
from PySide6.QtCore import Qt, QSize, QPointF
from PySide6.QtGui import QIcon, QPixmap, QColor
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QSpinBox,
    QFileDialog, QLabel, QStatusBar, QMessageBox,
    QGraphicsDropShadowEffect,
)
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.controller import PlaybackController
from slideshow.icon import get_icon_path
from slideshow.styles import CONFIG_QSS

log = logging.getLogger(__name__)

SUPPORTED_EXTS = "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.webp);;所有文件 (*)"


class ConfigWindow(QMainWindow):
    def __init__(
        self,
        controller: PlaybackController,
        config_store: ConfigStore,
        config: Config,
        on_start_playback: Optional[Callable[[], None]] = None,
        parent=None,
    ):
        super().__init__(parent)
        self._controller = controller
        self._store = config_store
        self._config = config
        self._on_start_playback = on_start_playback

        self.setWindowTitle("图片轮播 - 配置")
        self.setWindowIcon(QIcon(str(get_icon_path())))
        self.resize(800, 600)

        central = QWidget(self)
        central.setObjectName("configRoot")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # --- Toolbar (custom glass panel; replaces QToolBar) ---
        self._toolbar_panel = QWidget(central)
        self._toolbar_panel.setObjectName("toolbarPanel")
        toolbar_layout = QHBoxLayout(self._toolbar_panel)
        toolbar_layout.setContentsMargins(12, 8, 12, 8)
        toolbar_layout.setSpacing(8)

        self._act_add_files = QPushButton("＋ 添加文件", self._toolbar_panel)
        self._act_add_folder = QPushButton("📁 添加文件夹", self._toolbar_panel)
        self._act_move_up = QPushButton("↑ 上移", self._toolbar_panel)
        self._act_move_down = QPushButton("↓ 下移", self._toolbar_panel)
        self._act_remove = QPushButton("✕ 删除", self._toolbar_panel)
        self._act_clear = QPushButton("⊘ 清空", self._toolbar_panel)
        for btn in (
            self._act_add_files, self._act_add_folder,
            self._act_move_up, self._act_move_down,
            self._act_remove, self._act_clear,
        ):
            toolbar_layout.addWidget(btn)
        toolbar_layout.addStretch(1)

        self._btn_start = QPushButton("▶ 开始播放", self._toolbar_panel)
        self._btn_start.setObjectName("primaryCta")
        toolbar_layout.addWidget(self._btn_start)

        self._act_add_files.clicked.connect(self._on_add_files)
        self._act_add_folder.clicked.connect(self._on_add_folder)
        self._act_move_up.clicked.connect(self._on_move_up)
        self._act_move_down.clicked.connect(self._on_move_down)
        self._act_remove.clicked.connect(self._on_remove)
        self._act_clear.clicked.connect(self._on_clear)
        self._btn_start.clicked.connect(self._on_start)

        # Subtle drop shadow for "elevated glass" feel (NOT blur — blur would blur buttons)
        self._toolbar_panel.setGraphicsEffect(
            QGraphicsDropShadowEffect(
                self._toolbar_panel,
                blurRadius=12,
                offset=QPointF(0, 2),
                color=QColor(0, 0, 0, 40),
            )
        )

        layout.addWidget(self._toolbar_panel)

        # --- List panel (glass card wrapping QListWidget) ---
        self._list_panel = QWidget(central)
        self._list_panel.setObjectName("listPanel")
        list_layout = QVBoxLayout(self._list_panel)
        list_layout.setContentsMargins(8, 8, 8, 8)

        self._list_widget = QListWidget(self._list_panel)
        self._list_widget.setIconSize(QSize(64, 64))
        self._list_widget.setSelectionMode(QListWidget.ExtendedSelection)
        self._list_widget.setDragDropMode(QListWidget.InternalMove)
        self._list_widget.model().rowsMoved.connect(self._on_rows_reordered)
        list_layout.addWidget(self._list_widget)

        # Subtle drop shadow for "elevated glass" feel (NOT blur — blur would blur list items)
        self._list_panel.setGraphicsEffect(
            QGraphicsDropShadowEffect(
                self._list_panel,
                blurRadius=16,
                offset=QPointF(0, 2),
                color=QColor(0, 0, 0, 40),
            )
        )

        layout.addWidget(self._list_panel, 1)

        # --- Bottom: interval + status bar ---
        bottom = QHBoxLayout()
        bottom.addWidget(QLabel("间隔 (秒):"))
        self._interval_spin = QSpinBox(self)
        self._interval_spin.setRange(1, 3600)
        self._interval_spin.setValue(config.interval_seconds)
        self._interval_spin.valueChanged.connect(self._on_interval_changed)
        bottom.addWidget(self._interval_spin)
        bottom.addStretch(1)
        layout.addLayout(bottom)

        # Status bar
        self.setStatusBar(QStatusBar(self))

        # Apply QSS
        self.setStyleSheet(CONFIG_QSS)

        # Populate list
        self._refresh_list()

    # ----- public helpers -----
    def get_playlist(self) -> list[Path]:
        result = []
        for i in range(self._list_widget.count()):
            data = self._list_widget.item(i).data(Qt.UserRole)
            if data:
                result.append(Path(data))
        return result

    # ----- internals -----
    def _refresh_list(self) -> None:
        self._list_widget.clear()
        for path in self._config.playlist:
            item = QListWidgetItem(path.name)
            item.setData(Qt.UserRole, str(path))
            try:
                pix = QPixmap(str(path))
                if not pix.isNull():
                    item.setIcon(QIcon(pix.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)))
            except Exception:
                pass
            item.setToolTip(str(path))
            self._list_widget.addItem(item)
        self._update_status()

    def _update_status(self) -> None:
        n = self._list_widget.count()
        self.statusBar().showMessage(f"共 {n} 张图片，间隔 {self._config.interval_seconds} 秒")

    def _persist(self) -> None:
        self._config.playlist = self.get_playlist()
        try:
            self._store.save(self._config)
        except OSError as e:
            self.statusBar().showMessage(f"保存配置失败: {e}", 5000)

    # ----- slot handlers -----
    def _on_add_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择图片", str(Path.home()), SUPPORTED_EXTS
        )
        added = 0
        for f in files:
            p = Path(f)
            self._config.playlist.append(p)
            item = QListWidgetItem(p.name)
            item.setData(Qt.UserRole, str(p))
            try:
                pix = QPixmap(str(p))
                if not pix.isNull():
                    item.setIcon(QIcon(pix.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)))
            except Exception:
                pass
            self._list_widget.addItem(item)
            added += 1
        if added:
            self._persist()
        self._update_status()

    def _on_add_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹", str(Path.home()))
        if not folder:
            return
        added = 0
        for p in sorted(Path(folder).iterdir()):
            if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}:
                self._config.playlist.append(p)
                item = QListWidgetItem(p.name)
                item.setData(Qt.UserRole, str(p))
                self._list_widget.addItem(item)
                added += 1
        if added:
            self._persist()
        self._update_status()
        if added == 0:
            QMessageBox.information(self, "提示", "该文件夹下未发现支持的图片格式")

    def _on_move_up(self) -> None:
        row = self._list_widget.currentRow()
        if row <= 0:
            return
        current = self._list_widget.takeItem(row)
        self._list_widget.insertItem(row - 1, current)
        self._list_widget.setCurrentRow(row)
        self._persist()

    def _on_move_down(self) -> None:
        row = self._list_widget.currentRow()
        if row < 0 or row >= self._list_widget.count() - 1:
            return
        current = self._list_widget.takeItem(row)
        self._list_widget.insertItem(row + 1, current)
        self._list_widget.setCurrentRow(row + 1)
        self._persist()

    def _on_remove(self) -> None:
        for item in self._list_widget.selectedItems():
            self._list_widget.takeItem(self._list_widget.row(item))
        self._persist()
        self._update_status()

    def _on_clear(self) -> None:
        confirm = QMessageBox.question(self, "确认", "清空所有图片?")
        if confirm == QMessageBox.Yes:
            self._list_widget.clear()
            self._persist()
            self._update_status()

    def _on_rows_reordered(self, *_args) -> None:
        self._persist()

    def _on_interval_changed(self, value: int) -> None:
        self._config.interval_seconds = value
        self._controller.set_interval(value)
        self._persist()
        self._update_status()

    def _on_start(self) -> None:
        if self._list_widget.count() == 0:
            QMessageBox.warning(self, "提示", "请先添加图片")
            return
        self._config.playlist = self.get_playlist()
        self._persist()
        if self._on_start_playback:
            self._on_start_playback()
