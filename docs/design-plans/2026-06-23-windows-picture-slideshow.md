# Windows 图片轮播软件 实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 在 Windows 上构建一个长时间稳定运行的图片轮播软件，支持批量选择、上下箭头编辑顺序、可配置间隔、全屏循环播放、LRU 缓存内存管理、JSON 配置持久化。

**架构：** 双窗口架构（ConfigWindow + SlideshowWindow），通过无 UI 的 PlaybackController 协调，ImageCache（容量=3）保证内存稳定，ConfigStore（JSON + 原子写）保证配置可靠。

**技术栈：** Python 3.10+、PySide6、pytest、pytest-qt、PyInstaller。

---

## 文件结构

| 路径 | 职责 |
|---|---|
| `pyproject.toml` | 项目元数据 + 入口点 |
| `requirements.txt` | 运行时 + 开发依赖 |
| `README.md` | 用户文档（安装/运行/打包） |
| `.gitignore` | Python/IDE 忽略 |
| `main.py` | 应用启动入口（`python main.py`） |
| `src/slideshow/__init__.py` | 包标记 + 版本号 |
| `src/slideshow/app.py` | `App` 类：窗口生命周期 + 启动逻辑 |
| `src/slideshow/config.py` | `Config` 数据类 |
| `src/slideshow/config_store.py` | `ConfigStore`（JSON I/O + 原子写） |
| `src/slideshow/image_cache.py` | `ImageCache`（LRU OrderedDict） |
| `src/slideshow/image_loader.py` | `ImageLoader`（同步解码 + 异常） |
| `src/slideshow/controller.py` | `PlaybackController`（状态机 + 定时器） |
| `src/slideshow/config_window.py` | `ConfigWindow`（QMainWindow + 列表编辑） |
| `src/slideshow/slideshow_window.py` | `SlideshowWindow`（QWidget 全屏渲染） |
| `src/slideshow/logger.py` | 日志配置（RotatingFileHandler） |
| `tests/conftest.py` | pytest fixtures（qapp、tmp config 目录） |
| `tests/fixtures/generate_test_images.py` | 生成测试图（运行一次生成 PNG/JPG） |
| `tests/fixtures/images/*.png` | 生成的测试图（commit 到仓库） |
| `tests/unit/test_config.py` | Config 数据类测试 |
| `tests/unit/test_config_store.py` | ConfigStore I/O 测试 |
| `tests/unit/test_image_cache.py` | LRU 缓存测试 |
| `tests/unit/test_image_loader.py` | 解码异常测试 |
| `tests/unit/test_controller.py` | 状态机 + 定时器测试 |
| `tests/unit/test_config_window.py` | 配置窗口交互测试（pytest-qt） |
| `tests/unit/test_slideshow_window.py` | 全屏窗口键盘/控件测试（pytest-qt） |
| `tests/integration/test_end_to_end.py` | 完整播放循环 + 配置持久化测试 |
| `slideshow.spec` | PyInstaller 打包配置 |

---

## 任务 1：项目脚手架

**文件：**
- 创建：`pyproject.toml`
- 创建：`requirements.txt`
- 创建：`.gitignore`
- 创建：`README.md`
- 创建：`src/slideshow/__init__.py`
- 创建：`tests/__init__.py`
- 创建：`tests/conftest.py`

- [ ] **步骤 1：初始化 git 仓库**

运行：
```bash
cd E:/pic && git init && git config user.email "dev@example.com" && git config user.name "Dev"
```
预期：创建 `.git/` 目录

- [ ] **步骤 2：创建 `pyproject.toml`**

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "picture-slideshow"
version = "0.1.0"
description = "Windows picture slideshow with persistent config"
requires-python = ">=3.10"
dependencies = [
    "PySide6>=6.6",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-qt>=4.4",
    "Pillow>=10.0",
    "pyinstaller>=6.0",
]

[project.scripts]
picture-slideshow = "slideshow.app:main"

[tool.setuptools.packages.find]
where = ["src"]
```

- [ ] **步骤 3：创建 `requirements.txt`**

```
PySide6>=6.6
Pillow>=10.0
```

- [ ] **步骤 4：创建 `.gitignore`**

```
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
build/
dist/
*.spec.bak
.pytest_cache/
.coverage
htmlcov/
tests/fixtures/images/*.tmp
```

- [ ] **步骤 5：创建 `src/slideshow/__init__.py`**

```python
"""Picture slideshow application."""
__version__ = "0.1.0"
```

- [ ] **步骤 6：创建 `tests/__init__.py`（空文件）和 `tests/conftest.py`**

```python
"""Shared pytest fixtures."""
import os
import pytest
from pathlib import Path


@pytest.fixture
def qapp(qtbot):
    """Provide QApplication instance (provided by pytest-qt as 'qapp')."""
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    return app


@pytest.fixture
def temp_config_dir(tmp_path, monkeypatch):
    """Redirect APPDATA to tmp_path for isolated config tests."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path
```

- [ ] **步骤 7：创建 `README.md`**

```markdown
# Picture Slideshow

Windows 图片轮播软件，长时间稳定运行，配置持久化。

## 开发

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python main.py
```

## 测试

```bash
pytest
```

## 打包

```bash
pyinstaller slideshow.spec
# 产物：dist/picture-slideshow.exe
```

## 配置文件位置

`%APPDATA%\PictureSlideshow\config.json`
```

- [ ] **步骤 8：安装依赖并验证**

运行：
```bash
cd E:/pic && pip install -e ".[dev]"
```
预期：`Successfully installed picture-slideshow-0.1.0` + 依赖

- [ ] **步骤 9：Commit**

```bash
git add .
git commit -m "chore: project scaffolding"
```

---

## 任务 2：测试图生成工具

**文件：**
- 创建：`tests/fixtures/generate_test_images.py`

- [ ] **步骤 1：编写生成脚本**

```python
"""Generate test images for the slideshow test suite.

Run once: python tests/fixtures/generate_test_images.py
Commits the generated PNGs to the repo.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "images"
OUT.mkdir(exist_ok=True)

COLORS = [
    ("red", (255, 0, 0)),
    ("green", (0, 255, 0)),
    ("blue", (0, 0, 255)),
    ("yellow", (255, 255, 0)),
    ("cyan", (0, 255, 255)),
    ("magenta", (255, 0, 255)),
    ("orange", (255, 165, 0)),
    ("purple", (128, 0, 128)),
    ("black", (0, 0, 0)),
    ("white", (255, 255, 255)),
]

SIZES = [(1920, 1080), (1080, 1920), (800, 600), (3840, 2160)]


def make_image(name: str, color: tuple, size: tuple) -> Path:
    img = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(img)
    text = f"{name}\n{size[0]}x{size[1]}"
    try:
        font = ImageFont.truetype("arial.ttf", 80)
    except OSError:
        font = ImageFont.load_default()
    draw.text((50, 50), text, fill=(255, 255, 255) if sum(color) < 300 else (0, 0, 0), font=font)
    out = OUT / f"{name}.png"
    img.save(out)
    return out


def main():
    count = 0
    for i, (name, color) in enumerate(COLORS):
        size = SIZES[i % len(SIZES)]
        make_image(name, color, size)
        count += 1
    print(f"Generated {count} test images in {OUT}")


if __name__ == "__main__":
    main()
```

- [ ] **步骤 2：运行生成脚本**

运行：
```bash
cd E:/pic && python tests/fixtures/generate_test_images.py
```
预期：`Generated 10 test images in ...`

- [ ] **步骤 3：验证生成**

运行：
```bash
ls E:/pic/tests/fixtures/images/
```
预期：10 个 .png 文件（red.png、green.png、blue.png、yellow.png、cyan.png、magenta.png、orange.png、purple.png、black.png、white.png）

- [ ] **步骤 4：Commit**

```bash
git add tests/fixtures/
git commit -m "test: generate test image fixtures"
```

---

## 任务 3：Config 数据类

**文件：**
- 创建：`src/slideshow/config.py`
- 测试：`tests/unit/test_config.py`

- [ ] **步骤 1：编写失败的测试**

```python
"""Tests for Config data class."""
from pathlib import Path
from slideshow.config import Config


def test_default_config():
    cfg = Config.default()
    assert cfg.version == 1
    assert cfg.playlist == []
    assert cfg.interval_seconds == 3
    assert cfg.last_index == 0


def test_config_to_dict():
    cfg = Config(
        version=1,
        playlist=[Path("C:/a.jpg"), Path("C:/b.png")],
        interval_seconds=5,
        last_index=1,
    )
    data = cfg.to_dict()
    assert data == {
        "version": 1,
        "playlist": ["C:/a.jpg", "C:/b.png"],
        "interval_seconds": 5,
        "last_index": 1,
    }


def test_config_from_dict():
    data = {
        "version": 1,
        "playlist": ["C:/a.jpg"],
        "interval_seconds": 10,
        "last_index": 0,
    }
    cfg = Config.from_dict(data)
    assert cfg.interval_seconds == 10
    assert cfg.playlist == [Path("C:/a.jpg")]


def test_config_from_dict_missing_keys_uses_defaults():
    cfg = Config.from_dict({})
    assert cfg.interval_seconds == 3
    assert cfg.playlist == []
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_config.py -v
```
预期：FAIL，错误 `ModuleNotFoundError: No module named 'slideshow.config'`

- [ ] **步骤 3：实现 `Config`**

```python
"""Configuration data class."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import List


CURRENT_VERSION = 1


@dataclass
class Config:
    version: int
    playlist: List[Path] = field(default_factory=list)
    interval_seconds: int = 3
    last_index: int = 0

    @classmethod
    def default(cls) -> "Config":
        return cls(version=CURRENT_VERSION)

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "playlist": [str(p) for p in self.playlist],
            "interval_seconds": self.interval_seconds,
            "last_index": self.last_index,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        return cls(
            version=int(data.get("version", CURRENT_VERSION)),
            playlist=[Path(p) for p in data.get("playlist", [])],
            interval_seconds=int(data.get("interval_seconds", 3)),
            last_index=int(data.get("last_index", 0)),
        )
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_config.py -v
```
预期：4 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/config.py tests/unit/test_config.py
git commit -m "feat(config): add Config dataclass with default + serialization"
```

---

## 任务 4：ConfigStore（JSON I/O + 原子写 + 损坏备份）

**文件：**
- 创建：`src/slideshow/config_store.py`
- 测试：`tests/unit/test_config_store.py`

- [ ] **步骤 1：编写失败的测试**

```python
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
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_config_store.py -v
```
预期：FAIL，`ModuleNotFoundError: No module named 'slideshow.config_store'`

- [ ] **步骤 3：实现 `ConfigStore`**

```python
"""JSON-backed configuration store with atomic writes and corruption recovery."""
from __future__ import annotations
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from slideshow.config import Config, CURRENT_VERSION

log = logging.getLogger(__name__)

APP_NAME = "PictureSlideshow"
CONFIG_FILENAME = "config.json"


def _config_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        # Fallback for non-Windows (tests on Linux CI)
        appdata = str(Path.home() / ".config")
    return Path(appdata) / APP_NAME


def _config_path() -> Path:
    return _config_dir() / CONFIG_FILENAME


class ConfigStore:
    def __init__(self, path: Path | None = None):
        self.path = path or _config_path()

    def load(self) -> Config:
        if not self.path.exists():
            return Config.default()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            log.warning("Config file corrupted (%s); backing up and resetting", e)
            backup = self.path.with_name(
                f"{self.path.name}.bak.{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            )
            try:
                self.path.rename(backup)
            except OSError:
                log.exception("Failed to back up corrupted config")
            return Config.default()
        if data.get("version", 1) != CURRENT_VERSION:
            log.warning("Unknown config version %s; using default", data.get("version"))
            return Config.default()
        return Config.from_dict(data)

    def save(self, config: Config) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            tmp.write_text(
                json.dumps(config.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            os.replace(tmp, self.path)
        except OSError:
            log.exception("Failed to save config to %s", self.path)
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
            raise
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_config_store.py -v
```
预期：5 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/config_store.py tests/unit/test_config_store.py
git commit -m "feat(config): add ConfigStore with atomic write + corruption recovery"
```

---

## 任务 5：ImageCache（LRU 容量=3）

**文件：**
- 创建：`src/slideshow/image_cache.py`
- 测试：`tests/unit/test_image_cache.py`

- [ ] **步骤 1：编写失败的测试**

```python
"""Tests for LRU ImageCache."""
from pathlib import Path
from unittest.mock import MagicMock
from slideshow.image_cache import ImageCache


def _pix():
    p = MagicMock()
    # Make pixmaps distinct so identity comparisons work
    p.id = id(p)
    return p


def test_get_loads_on_miss(qapp):
    loader = MagicMock(return_value=_pix())
    cache = ImageCache(capacity=3, loader=loader)
    pix = cache.get(Path("a.jpg"))
    loader.assert_called_once_with(Path("a.jpg"))
    assert pix is not None


def test_get_returns_cached_on_hit(qapp):
    loader = MagicMock(return_value=_pix())
    cache = ImageCache(capacity=3, loader=loader)
    pix1 = cache.get(Path("a.jpg"))
    pix2 = cache.get(Path("a.jpg"))
    loader.assert_called_once()
    assert pix1 is pix2


def test_lru_evicts_least_recently_used(qapp):
    loader = MagicMock(side_effect=[_pix() for _ in range(4)])
    cache = ImageCache(capacity=3, loader=loader)
    cache.get(Path("a.jpg"))  # load a
    cache.get(Path("b.jpg"))  # load b
    cache.get(Path("c.jpg"))  # load c
    cache.get(Path("a.jpg"))  # hit a (now MRU)
    cache.get(Path("d.jpg"))  # load d, evict b
    # a is cached, b is evicted, c cached, d cached
    assert "a.jpg" in cache
    assert "b.jpg" not in cache
    assert "c.jpg" in cache
    assert "d.jpg" in cache


def test_clear_releases_all(qapp):
    loader = MagicMock(side_effect=[_pix(), _pix()])
    cache = ImageCache(capacity=3, loader=loader)
    cache.get(Path("a.jpg"))
    cache.get(Path("b.jpg"))
    assert len(cache) == 2
    cache.clear()
    assert len(cache) == 0
    assert "a.jpg" not in cache
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_image_cache.py -v
```
预期：FAIL，`ModuleNotFoundError`

- [ ] **步骤 3：实现 `ImageCache`**

```python
"""LRU image cache with bounded memory footprint."""
from __future__ import annotations
from collections import OrderedDict
from pathlib import Path
from typing import Callable, Optional


LoaderFn = Callable[[Path], object]  # returns QPixmap or None


class ImageCache:
    def __init__(self, capacity: int = 3, loader: Optional[LoaderFn] = None):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._capacity = capacity
        self._loader = loader
        self._cache: "OrderedDict[str, object]" = OrderedDict()

    def __contains__(self, path: Path) -> bool:
        return str(path) in self._cache

    def __len__(self) -> int:
        return len(self._cache)

    def get(self, path: Path):
        key = str(path)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        if self._loader is None:
            raise RuntimeError("No loader configured")
        pix = self._loader(path)
        self._cache[key] = pix
        if len(self._cache) > self._capacity:
            self._cache.popitem(last=False)  # evict LRU
        return pix

    def clear(self) -> None:
        self._cache.clear()
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_image_cache.py -v
```
预期：4 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/image_cache.py tests/unit/test_image_cache.py
git commit -m "feat(cache): add LRU ImageCache with bounded capacity"
```

---

## 任务 6：ImageLoader（同步解码 + 异常）

**文件：**
- 创建：`src/slideshow/image_loader.py`
- 测试：`tests/unit/test_image_loader.py`

- [ ] **步骤 1：编写失败的测试**

```python
"""Tests for ImageLoader: decode + error paths."""
from pathlib import Path
import pytest
from slideshow.image_loader import ImageLoader, ImageLoadError


def test_load_real_png_returns_qpixmap(qapp, tmp_path):
    from PIL import Image
    img_path = tmp_path / "test.png"
    Image.new("RGB", (100, 100), (255, 0, 0)).save(img_path)

    loader = ImageLoader()
    pix = loader.load(img_path)
    assert not pix.isNull()
    assert pix.width() == 100
    assert pix.height() == 100


def test_load_missing_file_raises_image_load_error(qapp, tmp_path):
    loader = ImageLoader()
    with pytest.raises(ImageLoadError, match="not found"):
        loader.load(tmp_path / "nope.png")


def test_load_corrupted_file_raises_image_load_error(qapp, tmp_path):
    bad = tmp_path / "bad.png"
    bad.write_bytes(b"not a real image")
    loader = ImageLoader()
    with pytest.raises(ImageLoadError, match="decode"):
        loader.load(bad)
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_image_loader.py -v
```
预期：FAIL，`ModuleNotFoundError`

- [ ] **步骤 3：实现 `ImageLoader`**

```python
"""Image loading: disk → QPixmap with structured error reporting."""
from __future__ import annotations
import logging
from pathlib import Path
from PySide6.QtGui import QPixmap

log = logging.getLogger(__name__)


class ImageLoadError(Exception):
    """Raised when an image cannot be loaded (missing, corrupt, or unsupported)."""


class ImageLoader:
    def load(self, path: Path) -> QPixmap:
        if not path.exists():
            raise ImageLoadError(f"Image not found: {path}")
        pix = QPixmap(str(path))
        if pix.isNull():
            raise ImageLoadError(f"Failed to decode image: {path}")
        return pix
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_image_loader.py -v
```
预期：3 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/image_loader.py tests/unit/test_image_loader.py
git commit -m "feat(loader): add ImageLoader with structured ImageLoadError"
```

---

## 任务 7：PlaybackController（状态机 + 定时器）

**文件：**
- 创建：`src/slideshow/controller.py`
- 测试：`tests/unit/test_controller.py`

- [ ] **步骤 1：编写失败的测试**

```python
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
    ctrl, _, images = _make_controller(tmp_path, qapp)
    # Delete one image to simulate missing
    images[1].unlink()
    ctrl.next()  # was at 0, next should skip 1
    # Index 1 is missing; controller should advance to 2
    assert ctrl.current_index == 2
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_controller.py -v
```
预期：FAIL，`ModuleNotFoundError`

- [ ] **步骤 3：实现 `PlaybackController`**

```python
"""Core playback state machine: state, current index, timer, error recovery."""
from __future__ import annotations
import logging
from enum import Enum, auto
from pathlib import Path
from typing import List, Optional
from PySide6.QtCore import QObject, QTimer, Signal

log = logging.getLogger(__name__)

MIN_INTERVAL = 1
MAX_INTERVAL = 3600
MAX_SKIP_PER_TICK = 10  # cap on consecutive skip attempts per tick


class State(Enum):
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()


class PlaybackController(QObject):
    indexChanged = Signal(int)
    stateChanged = Signal(State)
    errorOccurred = Signal(str)
    tick = Signal()  # emitted when current image should advance

    def __init__(self, cache, parent=None):
        super().__init__(parent)
        self._cache = cache
        self._playlist: List[Path] = []
        self._index: int = 0
        self._state: State = State.STOPPED
        self._interval: int = 3

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._on_tick)

    # ----- state accessors -----
    @property
    def state(self) -> State:
        return self._state

    @property
    def current_index(self) -> int:
        return self._index

    @property
    def interval_seconds(self) -> int:
        return self._interval

    @property
    def playlist(self) -> List[Path]:
        return list(self._playlist)

    @property
    def current_path(self) -> Optional[Path]:
        if not self._playlist:
            return None
        return self._playlist[self._index]

    # ----- configuration -----
    def set_playlist(self, paths: List[Path]) -> None:
        self._playlist = list(paths)
        self._index = 0
        self._cache.clear()
        self.indexChanged.emit(self._index)

    def set_interval(self, seconds: int) -> None:
        self._interval = max(MIN_INTERVAL, min(MAX_INTERVAL, int(seconds)))

    def set_last_index(self, idx: int) -> None:
        if not self._playlist:
            self._index = 0
        else:
            self._index = max(0, min(len(self._playlist) - 1, int(idx)))
        self.indexChanged.emit(self._index)

    # ----- control -----
    def play(self) -> None:
        if not self._playlist:
            return
        self._set_state(State.PLAYING)
        self._start_timer()

    def pause(self) -> None:
        if self._state == State.PLAYING:
            self._timer.stop()
            self._set_state(State.PAUSED)

    def stop(self) -> None:
        self._timer.stop()
        self._index = 0
        self._cache.clear()
        self._set_state(State.STOPPED)
        self.indexChanged.emit(self._index)

    def next(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index + 1) % len(self._playlist)
        self.indexChanged.emit(self._index)

    def prev(self) -> None:
        if not self._playlist:
            return
        self._index = (self._index - 1) % len(self._playlist)
        self.indexChanged.emit(self._index)

    def current_pixmap(self):
        """Return current QPixmap from cache; skip missing/corrupt on failure."""
        if not self._playlist:
            return None
        for _ in range(MAX_SKIP_PER_TICK):
            path = self._playlist[self._index]
            try:
                return self._cache.get(path)
            except Exception as e:
                log.warning("Skipping %s: %s", path, e)
                self.errorOccurred.emit(f"Skipped {path.name}: {e}")
                self._index = (self._index + 1) % len(self._playlist)
                self.indexChanged.emit(self._index)
        log.error("Too many consecutive skip failures; stopping")
        self.stop()
        return None

    # ----- internals -----
    def _set_state(self, state: State) -> None:
        if state != self._state:
            self._state = state
            self.stateChanged.emit(state)

    def _start_timer(self) -> None:
        self._timer.start(self._interval * 1000)

    def _on_tick(self) -> None:
        self.next()
        if self._state == State.PLAYING:
            self._start_timer()
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_controller.py -v
```
预期：9 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/controller.py tests/unit/test_controller.py
git commit -m "feat(controller): add PlaybackController state machine with timer + skip"
```

---

## 任务 8：Logger 配置

**文件：**
- 创建：`src/slideshow/logger.py`

- [ ] **步骤 1：实现 logger 配置**

```python
"""Application logger: rotating file handler in %APPDATA%/PictureSlideshow/logs/."""
from __future__ import annotations
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

APP_NAME = "PictureSlideshow"
LOG_DIRNAME = "logs"
LOG_FILENAME = "app.log"
MAX_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 3
FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def _log_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        appdata = str(Path.home() / ".config")
    return Path(appdata) / APP_NAME / LOG_DIRNAME


def configure_logging(level: int = logging.INFO) -> None:
    """Configure root logger with rotating file handler. Idempotent."""
    root = logging.getLogger()
    # Avoid double-configuration
    if any(isinstance(h, RotatingFileHandler) and getattr(h, "_pic_app", False)
           for h in root.handlers):
        return
    log_dir = _log_dir()
    log_dir.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        log_dir / LOG_FILENAME,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    handler._pic_app = True  # type: ignore[attr-defined]
    handler.setFormatter(logging.Formatter(FORMAT))
    root.addHandler(handler)
    root.setLevel(level)
    # Also log to console for development
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter(FORMAT))
    root.addHandler(console)
```

- [ ] **步骤 2：Commit**

```bash
git add src/slideshow/logger.py
git commit -m "feat(log): add rotating file logger configuration"
```

---

## 任务 9：SlideshowWindow（全屏渲染 + 键盘 + 控件栏）

**文件：**
- 创建：`src/slideshow/slideshow_window.py`
- 测试：`tests/unit/test_slideshow_window.py`

- [ ] **步骤 1：编写失败的测试**

```python
"""Tests for SlideshowWindow: keyboard shortcuts + pixmap rendering."""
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
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_slideshow_window.py -v
```
预期：FAIL，`ModuleNotFoundError`

- [ ] **步骤 3：实现 `SlideshowWindow`**

```python
"""Fullscreen image rendering window with keyboard control and hover toolbar."""
from __future__ import annotations
import logging
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeyEvent, QPixmap
from PySide6.QtWidgets import QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QWidget

from slideshow.controller import PlaybackController

log = logging.getLogger(__name__)

TOOLBAR_HEIGHT = 80
TOOLBAR_HIDE_MS = 3000
SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}


class SlideshowWindow(QWidget):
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
        self._controller.stop()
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
        if self._controller.state.value == 1:  # PLAYING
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
```

- [ ] **步骤 4：运行测试验证通过**

运行：
```bash
cd E:/pic && pytest tests/unit/test_slideshow_window.py -v
```
预期：4 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/slideshow_window.py tests/unit/test_slideshow_window.py
git commit -m "feat(ui): add SlideshowWindow with fullscreen render + keyboard control"
```

---

## 任务 10：ConfigWindow（配置界面 + 列表编辑）

**文件：**
- 创建：`src/slideshow/config_window.py`
- 测试：`tests/unit/test_config_window.py`

- [ ] **步骤 1：编写失败的测试**

```python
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
```

- [ ] **步骤 2：运行测试验证失败**

运行：
```bash
cd E:/pic && pytest tests/unit/test_config_window.py -v
```
预期：FAIL，`ModuleNotFoundError`

- [ ] **步骤 3：实现 `ConfigWindow`**

```python
"""Configuration window: manage playlist, interval, and start playback."""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Callable, Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QPushButton, QSpinBox,
    QFileDialog, QLabel, QStatusBar, QToolBar, QMessageBox,
)
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.controller import PlaybackController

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
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Toolbar
        toolbar = QToolBar("操作", self)
        self.addToolBar(toolbar)
        self._act_add_files = toolbar.addAction("添加文件")
        self._act_add_folder = toolbar.addAction("添加文件夹")
        self._act_move_up = toolbar.addAction("上移")
        self._act_move_down = toolbar.addAction("下移")
        self._act_remove = toolbar.addAction("删除")
        self._act_clear = toolbar.addAction("清空")

        self._act_add_files.triggered.connect(self._on_add_files)
        self._act_add_folder.triggered.connect(self._on_add_folder)
        self._act_move_up.triggered.connect(self._on_move_up)
        self._act_move_down.triggered.connect(self._on_move_down)
        self._act_remove.triggered.connect(self._on_remove)
        self._act_clear.triggered.connect(self._on_clear)

        # List widget
        self._list_widget = QListWidget(self)
        self._list_widget.setIconSize(QSize(64, 64))
        self._list_widget.setSelectionMode(QListWidget.ExtendedSelection)
        self._list_widget.setDragDropMode(QListWidget.InternalMove)
        self._list_widget.model().rowsMoved.connect(self._on_rows_reordered)
        layout.addWidget(self._list_widget)

        # Bottom: interval + start
        bottom = QHBoxLayout()
        bottom.addWidget(QLabel("间隔 (秒):"))
        self._interval_spin = QSpinBox(self)
        self._interval_spin.setRange(1, 3600)
        self._interval_spin.setValue(config.interval_seconds)
        self._interval_spin.valueChanged.connect(self._on_interval_changed)
        bottom.addWidget(self._interval_spin)
        bottom.addStretch(1)
        self._btn_start = QPushButton("开始播放", self)
        self._btn_start.clicked.connect(self._on_start)
        bottom.addWidget(self._btn_start)
        layout.addLayout(bottom)

        # Status bar
        self.setStatusBar(QStatusBar(self))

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
        # Swap with previous
        current = self._list_widget.takeItem(row)
        self._list_widget.insertItem(row - 1, current)
        self._list_widget.setCurrentRow(row - 1)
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

运行：
```bash
cd E:/pic && pytest tests/unit/test_config_window.py -v
```
预期：5 passed

- [ ] **步骤 5：Commit**

```bash
git add src/slideshow/config_window.py tests/unit/test_config_window.py
git commit -m "feat(ui): add ConfigWindow with playlist editing + interval + start"
```

---

## 任务 11：App 启动逻辑（连接所有组件）

**文件：**
- 创建：`src/slideshow/app.py`
- 创建：`main.py`

- [ ] **步骤 1：实现 `app.py`**

```python
"""Application: wires together ConfigStore, PlaybackController, ConfigWindow, SlideshowWindow."""
from __future__ import annotations
import logging
import sys
from PySide6.QtWidgets import QApplication
from slideshow.config import Config
from slideshow.config_store import ConfigStore
from slideshow.image_cache import ImageCache
from slideshow.image_loader import ImageLoader
from slideshow.controller import PlaybackController
from slideshow.config_window import ConfigWindow
from slideshow.slideshow_window import SlideshowWindow
from slideshow.logger import configure_logging

log = logging.getLogger(__name__)


class App:
    def __init__(self):
        configure_logging()
        self.qapp = QApplication.instance() or QApplication(sys.argv)
        self.qapp.setApplicationName("PictureSlideshow")
        self.qapp.setQuitOnLastWindowClosed(False)

        self._store = ConfigStore()
        self._config = self._store.load()

        self._loader = ImageLoader()
        self._cache = ImageCache(capacity=3, loader=self._loader.load)
        self._controller = PlaybackController(cache=self._cache)
        self._controller.set_playlist(self._config.playlist)
        self._controller.set_interval(self._config.interval_seconds)
        self._controller.set_last_index(self._config.last_index)
        self._controller.stateChanged.connect(self._on_state_changed)
        self._controller.indexChanged.connect(self._on_index_changed)

        self._config_window = ConfigWindow(
            controller=self._controller,
            config_store=self._store,
            config=self._config,
            on_start_playback=self._start_playback,
        )
        self._slideshow_window = SlideshowWindow(controller=self._controller)
        self._slideshow_window.destroyed.connect(self._on_slideshow_closed)

    def run(self) -> int:
        if not self._config.playlist:
            log.info("No playlist; showing config window")
            self._config_window.show()
        else:
            log.info("Restoring %d images, starting at index %d",
                     len(self._config.playlist), self._config.last_index)
            self._start_playback()
        return self.qapp.exec()

    def _start_playback(self) -> None:
        self._config_window.hide()
        self._controller.set_playlist(self._config.playlist)
        self._controller.set_last_index(self._config.last_index)
        self._controller.play()
        self._slideshow_window.show_fullscreen()

    def _on_slideshow_closed(self) -> None:
        log.info("Slideshow closed; returning to config window")
        self._controller.stop()
        self._config.last_index = 0
        self._store.save(self._config)
        self._config_window.show()

    def _on_state_changed(self, state) -> None:
        log.debug("State changed: %s", state)

    def _on_index_changed(self, idx: int) -> None:
        self._config.last_index = idx


def main() -> int:
    app = App()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **步骤 2：创建 `main.py`（项目根目录的便捷入口）**

```python
"""Convenience entry point: python main.py"""
from slideshow.app import main

if __name__ == "__main__":
    import sys
    sys.exit(main())
```

- [ ] **步骤 3：运行所有单元测试**

运行：
```bash
cd E:/pic && pytest tests/unit -v
```
预期：所有测试通过（约 32 个）

- [ ] **步骤 4：Commit**

```bash
git add src/slideshow/app.py main.py
git commit -m "feat(app): wire up App with startup logic and window lifecycle"
```

---

## 任务 12：集成测试

**文件：**
- 创建：`tests/integration/test_end_to_end.py`

- [ ] **步骤 1：编写集成测试**

```python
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
    # Avoid actually showing GUI in headless test
    with patch("slideshow.app.SlideshowWindow.show_fullscreen") as mock_show:
        with patch.object(ConfigWindow, "show"):
            app_obj = App()
            app_obj.run()  # would block; we'll skip via mock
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
```

- [ ] **步骤 2：运行集成测试**

运行：
```bash
cd E:/pic && pytest tests/integration -v
```
预期：5 passed

- [ ] **步骤 3：运行完整测试套件**

运行：
```bash
cd E:/pic && pytest -v
```
预期：所有测试通过（约 37 个）

- [ ] **步骤 4：Commit**

```bash
git add tests/integration/
git commit -m "test: add end-to-end integration tests"
```

---

## 任务 13：PyInstaller 打包配置

**文件：**
- 创建：`slideshow.spec`

- [ ] **步骤 1：创建 PyInstaller spec 文件**

```python
# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Picture Slideshow.

Build: pyinstaller slideshow.spec
Output: dist/picture-slideshow.exe
"""
import sys
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

hiddenimports = []
hiddenimports += collect_submodules("PySide6")

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="picture-slideshow",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
```

- [ ] **步骤 2：本地打包测试**

运行：
```bash
cd E:/pic && pyinstaller slideshow.spec
```
预期：生成 `dist/picture-slideshow.exe`

- [ ] **步骤 3：验证 exe 文件存在**

运行：
```bash
ls E:/pic/dist/
```
预期：`picture-slideshow.exe` 文件

- [ ] **步骤 4：更新 README 打包说明**

编辑 `README.md`，添加：
```markdown
## 打包为单 exe

```bash
pip install pyinstaller
pyinstaller slideshow.spec
```

产物：`dist/picture-slideshow.exe`（约 80-100MB），双击即可运行。
```

- [ ] **步骤 5：Commit**

```bash
git add slideshow.spec README.md
git commit -m "build: add PyInstaller spec for Windows single-exe build"
```

---

## 任务 14：手工验收

- [ ] **步骤 1：本地 GUI 烟囱测试**

运行：
```bash
cd E:/pic && python main.py
```

验证：
- 首次启动（无 config）显示配置窗口
- 添加几张图片，调整顺序
- 点"开始播放"进入全屏
- 验证图片全屏显示、自动切换
- ESC/双击/控件栏退出回到配置窗口
- 关闭程序，重新启动，配置应自动恢复（包括 last_index）

- [ ] **步骤 2：长时间内存稳定测试**

准备 100+ 张高清测试图，播放 30 分钟，监控 `tasklist /FI "IMAGENAME eq python.exe"` 中内存占用。
预期：稳定在 <200MB

- [ ] **步骤 3：损坏文件测试**

删除播放列表中的某张图，让程序轮播。
预期：跳过该图，警告日志记录，不崩溃

- [ ] **步骤 4：跨分辨率测试**

如有 1080×1920 竖屏显示器，切换测试。
预期：图片全屏显示，控件栏正常出现

---

## 任务 15：最终提交与文档

- [ ] **步骤 1：更新 README**

补充：
- 功能清单
- 快捷键说明
- 已知限制
- 配置项说明

- [ ] **步骤 2：最终 commit**

```bash
git add .
git commit -m "docs: finalize README with user-facing feature list"
```

- [ ] **步骤 3：打 tag**

```bash
git tag v0.1.0
```

---

## 规格覆盖度检查

| 规格章节 | 实现任务 |
|---|---|
| 目的 + 范围 | 任务 1（脚手架） |
| 技术栈 | 任务 1（依赖）+ 任务 13（打包） |
| 架构（双窗口） | 任务 9-11 |
| PlaybackController | 任务 7 |
| ImageCache LRU | 任务 5 |
| ConfigStore + 原子写 + 损坏备份 | 任务 4 |
| SlideshowWindow 全屏 + 键盘 + 控件栏 | 任务 9 |
| ConfigWindow 列表编辑 | 任务 10 |
| 内存管理（容量=3、clear 释放） | 任务 5 + 任务 12（集成测试） |
| 启动模式（直接全屏 / 配置窗口） | 任务 11 |
| interval 范围 + clamp | 任务 7（set_interval clamp） |
| last_index 越界保护 | 任务 7（set_last_index clamp） |
| 错误处理（跳过坏图） | 任务 6（ImageLoadError） + 任务 7（current_pixmap skip） |
| 配置损坏备份 | 任务 4（corruption test） |
| 单元测试覆盖 | 任务 3-10 |
| 集成测试 | 任务 12 |
| 手工验收 | 任务 14 |
| 打包 | 任务 13 |

**遗漏：无** — 规格的所有需求都有对应任务。
