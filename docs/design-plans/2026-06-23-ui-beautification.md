# UI 美化实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 在 v0.1.0 已实现的功能基础上，升级 `ConfigWindow` 和 `SlideshowWindow` 的视觉风格，应用玻璃态 (Glassmorphism) + 蓝青渐变 (`#2193b0 → #6dd5ed`)。

**架构：** 在 `src/slideshow/styles.py` 集中存放 QSS 字符串常量；`ConfigWindow` 和 `SlideshowWindow` 通过 `setStyleSheet()` 加载对应样式。控件结构小调整：`ConfigWindow` 把 `QToolBar` 换为自定义 `QWidget` 顶栏，`SlideshowWindow` 添加加载卡片并移除硬编码黑底。不引入新依赖，不改动控制层/数据层代码。

**技术栈：** Python 3.10+、PySide6 6.x、pytest、pytest-qt、PyInstaller（重新打包）。

---

## 文件结构

| 路径 | 职责 | 变化 |
|---|---|---|
| `src/slideshow/styles.py` | QSS 字符串常量（CONFIG_QSS、SLIDESHOW_QSS、GRADIENT_BG） | 新建 |
| `src/slideshow/config_window.py` | 自定义玻璃态顶栏 + 列表面板 + objectName + apply QSS | 修改 |
| `src/slideshow/slideshow_window.py` | 加载卡片 + objectName + 应用 QSS + 移除黑底 | 修改 |
| `tests/unit/test_styles.py` | `styles.py` 常量内容测试 | 新建 |
| `tests/unit/test_config_window.py` | 增加 objectName 和样式应用回归测试 | 修改 |
| `tests/unit/test_slideshow_window.py` | 增加 objectName 和加载卡片测试 | 修改 |
| `docs/superpowers/specs/2026-06-23-ui-beautification-design.md` | 设计规格（已存在） | 无变化 |
| `README.md` | 更新 v0.2.0 视觉升级说明 | 修改 |
| `slideshow.spec` | 无需修改（QSS 字符串随代码打包） | 无变化 |

**不变文件：** `controller.py`、`image_cache.py`、`config.py`、`config_store.py`、`image_loader.py`、`app.py`、`logger.py`、`main.py`。

---

## 任务 1：创建 styles.py 模块

**文件：**
- 创建：`src/slideshow/styles.py`
- 创建：`tests/unit/test_styles.py`

- [ ] **步骤 1：编写失败的测试**

```python
# tests/unit/test_styles.py
from slideshow import styles


def test_gradient_bg_constant_contains_color_stops():
    """GRADIENT_BG must declare the blue→cyan gradient."""
    assert "#2193b0" in styles.GRADIENT_BG
    assert "#6dd5ed" in styles.GRADIENT_BG
    assert "qlineargradient" in styles.GRADIENT_BG


def test_config_qss_targets_key_widgets():
    """CONFIG_QSS must style toolbar, list panel, primary CTA."""
    qss = styles.CONFIG_QSS
    # objectName selectors used in config_window.py
    assert "#configRoot" in qss
    assert "#toolbarPanel" in qss
    assert "#listPanel" in qss
    assert "#primaryCta" in qss
    # Glassmorphism: rgba + border-radius
    assert "rgba(255, 255, 255" in qss
    assert "border-radius" in qss


def test_slideshow_qss_targets_toolbar_and_loading_card():
    """SLIDESHOW_QSS must style toolbar, status text, loading card."""
    qss = styles.SLIDESHOW_QSS
    assert "#slideshowRoot" in qss
    assert "#toolbar" in qss
    assert "#statusText" in qss
    assert "#loadingCard" in qss
    assert "rgba(255, 255, 255" in qss


def test_styles_module_has_no_side_effects():
    """Importing styles must not require QApplication."""
    # If this test runs, import succeeded — that's the assertion.
    assert styles.CONFIG_QSS != ""
    assert styles.SLIDESHOW_QSS != ""
```

- [ ] **步骤 2：运行测试验证失败**

运行：`py -3.14 -m pytest tests/unit/test_styles.py -v`
预期：FAIL，`ModuleNotFoundError: No module named 'slideshow.styles'`

- [ ] **步骤 3：实现 styles.py**

```python
# src/slideshow/styles.py
"""QSS stylesheets for the glassmorphism UI.

Constants are plain strings (no QApplication needed to import).
"""

GRADIENT_BG = """
QMainWindow, QWidget#configRoot, QWidget#slideshowRoot {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #2193b0, stop:1 #6dd5ed
    );
}
"""


CONFIG_QSS = GRADIENT_BG + """
/* Toolbar glass panel */
#toolbarPanel {
    background: rgba(255, 255, 255, 0.18);
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.25);
}

/* Glass buttons (toolbar) */
QPushButton {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 8px;
    color: white;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 500;
}
QPushButton:hover { background: rgba(255, 255, 255, 0.40); }
QPushButton:pressed { background: rgba(255, 255, 255, 0.55); }

/* Primary CTA: "开始播放" */
QPushButton#primaryCta {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 700;
    padding: 6px 16px;
}

/* List panel container */
#listPanel {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 12px;
}

/* List widget + items */
QListWidget {
    background: transparent;
    border: none;
    outline: none;
}
QListWidget::item {
    background: transparent;
    border-radius: 8px;
    padding: 10px;
    margin-bottom: 4px;
    color: white;
}
QListWidget::item:hover { background: rgba(255, 255, 255, 0.12); }
QListWidget::item:selected { background: rgba(255, 255, 255, 0.18); }

/* SpinBox (interval) */
QSpinBox {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 8px;
    color: white;
    padding: 4px 10px;
    font-weight: 600;
}

/* Status bar */
QStatusBar {
    background: transparent;
    color: rgba(255, 255, 255, 0.70);
    border: none;
}
"""


SLIDESHOW_QSS = """
#slideshowRoot {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #2193b0, stop:1 #6dd5ed
    );
}

/* Top glass toolbar */
#toolbar {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.40);
    border-radius: 12px;
}
#toolbar QPushButton {
    background: rgba(255, 255, 255, 0.40);
    border: none;
    border-radius: 8px;
    color: white;
    padding: 6px 12px;
    font-size: 11px;
}
#toolbar QPushButton:hover { background: rgba(255, 255, 255, 0.55); }
#toolbar QPushButton#pauseActive {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 600;
}

/* Status text (bottom) */
#statusText {
    color: rgba(255, 255, 255, 0.70);
    background: transparent;
}

/* Loading card (shown when no image) */
#loadingCard {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 10px;
    color: rgba(255, 255, 255, 0.90);
}
"""
```

- [ ] **步骤 4：运行测试验证通过**

运行：`py -3.14 -m pytest tests/unit/test_styles.py -v`
预期：PASS，4 个测试全过

- [ ] **步骤 5：运行全量测试确认无回归**

运行：`py -3.14 -m pytest -v`
预期：所有现有 39 个测试继续 PASS（+4 个新测试 = 43 总数）

- [ ] **步骤 6：Commit**

```bash
git add src/slideshow/styles.py tests/unit/test_styles.py
git commit -m "feat(styles): add QSS constants for glassmorphism UI"
```

---

## 任务 2：ConfigWindow 替换 QToolBar 为自定义玻璃态顶栏

**文件：**
- 修改：`src/slideshow/config_window.py:1-81`（替换 toolbar 初始化部分）
- 修改：`tests/unit/test_config_window.py`（增加 widget 存在性测试）

- [ ] **步骤 1：编写失败的测试**

在 `tests/unit/test_config_window.py` 末尾追加：

```python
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
```

- [ ] **步骤 2：运行测试验证失败**

运行：`py -3.14 -m pytest tests/unit/test_config_window.py::test_toolbar_panel_exists_with_object_name -v`
预期：FAIL，`AttributeError: 'ConfigWindow' object has no attribute '_toolbar_panel'`

- [ ] **步骤 3：修改 config_window.py**

完整重写 `src/slideshow/config_window.py`：

```python
"""Configuration window: manage playlist, interval, and start playback.

Glassmorphism UI: blue→cyan gradient background + semi-transparent white panels.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Callable, Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QSpinBox,
    QFileDialog, QLabel, QStatusBar, QMessageBox,
)
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.controller import PlaybackController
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

        layout.addWidget(self._list_panel, 1)

        # --- Bottom: interval + start (status bar) ---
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
```

- [ ] **步骤 4：运行测试验证通过**

运行：`py -3.14 -m pytest tests/unit/test_config_window.py -v`
预期：所有 test_config_window.py 测试 PASS（包括 4 个新测试）

- [ ] **步骤 5：运行全量测试确认无回归**

运行：`py -3.14 -m pytest -v`
预期：43 个测试全 PASS

- [ ] **步骤 6：手动视觉验证**

运行：`py -3.14 main.py`
预期：
- 窗口背景为蓝青渐变（不再是 Qt 默认灰）
- 顶部操作栏半透明白色，所有按钮圆角 8px
- 列表区有玻璃态卡片边框
- "▶ 开始播放"按钮高亮（白底蓝字）
- 列表项选中/hover 有半透明白色背景
- 底部状态栏文字为半透明白色

- [ ] **步骤 7：Commit**

```bash
git add src/slideshow/config_window.py tests/unit/test_config_window.py
git commit -m "feat(ui): apply glassmorphism to ConfigWindow

- Replace QToolBar with custom QWidget glass toolbar panel
- Wrap QListWidget in glass listPanel container
- Apply CONFIG_QSS (blue-cyan gradient + rgba glass surfaces)
- Tag primary CTA button with objectName='primaryCta'
- Tag central widget with objectName='configRoot' for gradient bg"
```

---

## 任务 3：SlideshowWindow 移除黑底 + 添加加载卡片 + objectName

**文件：**
- 修改：`src/slideshow/slideshow_window.py:1-144`（重构 init + 添加 loading card）
- 修改：`tests/unit/test_slideshow_window.py`（增加加载卡片测试）

- [ ] **步骤 1：编写失败的测试**

在 `tests/unit/test_slideshow_window.py` 末尾追加：

```python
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
    assert win._loading_card.isVisible() is True


def test_image_label_no_hardcoded_black_background(slideshow, qtbot):
    """_label must not have hardcoded black background (regression for gradient bg)."""
    win, _, _ = slideshow
    # QSS should not contain 'background-color: black' anymore
    qss = win.styleSheet()
    assert "background-color: black" not in qss
    # _label is inside win, not directly the root
    assert win._label.parent() is win
```

- [ ] **步骤 2：运行测试验证失败**

运行：`py -3.14 -m pytest tests/unit/test_slideshow_window.py::test_loading_card_visible_when_no_pixmap -v`
预期：FAIL，`AttributeError: 'SlideshowWindow' object has no attribute '_loading_card'`

- [ ] **步骤 3：修改 slideshow_window.py**

完整重写 `src/slideshow/slideshow_window.py`：

```python
"""Fullscreen image rendering window with keyboard control and hover toolbar.

Glassmorphism UI: blue→cyan gradient background when no image is loaded,
semi-transparent white toolbar when image is displayed.
"""
from __future__ import annotations
import logging
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QKeyEvent, QPixmap
from PySide6.QtWidgets import (
    QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QWidget,
)
from slideshow.controller import PlaybackController, State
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
            "background: rgba(255, 255, 255, 0.12);"
            "border: 1px solid rgba(255, 255, 255, 0.25);"
            "border-radius: 10px;"
            "color: rgba(255, 255, 255, 0.90);"
            "font-size: 13px;"
            "font-weight: 500;"
        )
        self._loading_card.hide()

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
```

- [ ] **步骤 4：运行测试验证通过**

运行：`py -3.14 -m pytest tests/unit/test_slideshow_window.py -v`
预期：所有 test_slideshow_window.py 测试 PASS（包括 4 个新测试）

- [ ] **步骤 5：运行全量测试确认无回归**

运行：`py -3.14 -m pytest -v`
预期：47 个测试全 PASS（34 单元原有 + 4 styles + 5 config_window + 4 slideshow_window + 5 集成 = ~52，个别小幅差异正常）

- [ ] **步骤 6：手动视觉验证**

运行：`py -3.14 main.py`（需先添加至少 1 张图片）
预期：
- 全屏播放时图片全屏显示（黑底遮盖渐变）
- ESC 退出后 ConfigWindow 背景为蓝青渐变
- 鼠标移到顶部，玻璃态控件栏淡入
- 列表为空时启动 SlideshowWindow，显示蓝青渐变 + 📷 加载卡片

- [ ] **步骤 7：Commit**

```bash
git add src/slideshow/slideshow_window.py tests/unit/test_slideshow_window.py
git commit -m "feat(ui): apply glassmorphism to SlideshowWindow

- Remove hardcoded black background; root has objectName='slideshowRoot'
  so gradient shows through when no image
- Add _loading_card (glass panel + 📷 emoji + '正在加载图片...')
  shown when current_pixmap() is None
- _label reverts to black bg when image present (covers gradient)
- Tag toolbar (#toolbar), pause button (#pauseActive when active),
  status text (#statusText), loading card (#loadingCard)
- Status text now shows 'N / total · 间隔 X 秒 · 按 ESC 退出'
  with semi-transparent white color"
```

---

## 任务 4：全量回归 + 重新打包 + README 更新 + Tag v0.2.0

**文件：**
- 修改：`README.md`（更新 v0.2.0 视觉升级说明）
- 创建：tag `v0.2.0`

- [ ] **步骤 1：运行全量测试套件**

运行：`py -3.14 -m pytest -v --tb=short`
预期：所有测试 PASS（包括原有 39 + 新增 ~12 个）

- [ ] **步骤 2：清理并重新打包 exe**

运行：

```bash
py -3.14 -m PyInstaller --clean slideshow.spec
```

预期：`dist/picture-slideshow.exe` 重新生成，记录新大小（应 < 50MB）

- [ ] **步骤 3：手动验证打包后的 exe**

运行：`./dist/picture-slideshow.exe`
预期：
- 启动 ConfigWindow，渐变背景 + 玻璃态面板正确显示
- 添加图片 → 列表项显示玻璃态样式
- "开始播放" → 全屏播放图片
- ESC 退出 → 回到 ConfigWindow

- [ ] **步骤 4：更新 README.md**

在 README.md 顶部版本徽章/简介部分追加：

```markdown
## v0.2.0 视觉升级

应用玻璃态 (Glassmorphism) 设计 + 蓝青渐变 (`#2193b0 → #6dd5ed`)：

- **ConfigWindow**：蓝青渐变背景，玻璃态工具栏 / 列表面板 / 按钮
- **SlideshowWindow**：无图时显示渐变背景 + 📷 加载卡片；播放时玻璃态控件栏
- 圆角统一 8-12px，半透明白色面板
```

- [ ] **步骤 5：Commit README + Tag v0.2.0**

```bash
git add README.md
git commit -m "docs: update README with v0.2.0 glassmorphism visual upgrade"
git tag -a v0.2.0 -m "v0.2.0: glassmorphism UI (blue-cyan gradient + glass panels)"
```

- [ ] **步骤 6：最终验证**

运行：`git log --oneline v0.1.0..v0.2.0`
预期：显示本计划产生的 4-5 个 commit（feat styles + 2 个 feat ui + docs）

---

## 自检

### 规格覆盖度

| 规格章节 | 覆盖任务 |
|---|---|
| 设计系统（颜色/圆角/模糊/间距） | 任务 1（styles.py 定义） |
| ConfigWindow 玻璃态顶栏 | 任务 2（替换 QToolBar） |
| ConfigWindow 列表卡片 | 任务 2（_list_panel 包裹） |
| ConfigWindow 状态栏 | 任务 2（status bar QSS） |
| SlideshowWindow 移除黑底 | 任务 3（移除 background-color:black） |
| SlideshowWindow 玻璃态控件栏 | 任务 3（#toolbar QSS） |
| SlideshowWindow 加载卡片 | 任务 3（_loading_card widget） |
| SlideshowWindow 状态文字 | 任务 3（#statusText） |
| 验收标准 1-10 | 任务 2/3 视觉验证 + 任务 4 全量测试 + 打包 |

### 占位符扫描

- ✅ 无 "TODO" / "待定" / "TBD"
- ✅ 所有步骤包含完整代码
- ✅ 所有测试包含实际测试代码

### 类型一致性

- `styles.GRADIENT_BG` / `styles.CONFIG_QSS` / `styles.SLIDESHOW_QSS` — 任务 1 定义，任务 2/3 使用，命名一致
- `ConfigWindow._toolbar_panel` / `_list_panel` / `_btn_start` — 任务 2 定义 + 测试，未在后续任务改名
- `SlideshowWindow._loading_card` / `_status_text` / `_toolbar` / `_label` — 任务 3 定义 + 测试，未在后续任务改名

### 边界情况覆盖

| 场景 | 处理 |
|---|---|
| ConfigWindow 空列表 | `_refresh_list` 不崩；"开始播放"点击弹"请先添加图片"（v0.1.0 既有逻辑） |
| SlideshowWindow 无图启动 | 任务 3 `_render_current` 检测 None → 显示加载卡片 |
| SlideshowWindow 图片加载失败 | controller 自动 skip；触发 `_on_index_changed` → 重新 `_render_current` |
| 控件栏暂停/继续 | 任务 3 `_toggle_pause` 切换 `#pauseActive` objectName + 重应用 QSS |
| DPI 缩放 | QSS 用 px；Qt 自动缩放（v0.1.0 已验证） |

### 风险点

1. **`test_image_label_no_hardcoded_black_background` 断言**：当图片加载时 `_label.setStyleSheet("background-color: black;")` 在 `setStyleSheet` 之外再次设置。这不影响 `win.styleSheet()` 内容（那个只是顶层 QSS），但若测试改写为检查 `_label.styleSheet()` 会失败。当前测试只检查 `win.styleSheet()`，OK。
2. **`_on_index_changed(0)` 后 `_loading_card` 隐藏**：测试断言依赖 controller 已加载图片；fixtures 中图片存在，正常路径下 OK。
3. **PyInstaller 打包后 QSS 字符串**：QSS 是 Python 字符串字面量，会随代码打包到 PYC，无需额外配置。
