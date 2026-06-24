# Picture Slideshow

<div align="center">

![Icon](assets/icon.png)

**A lightweight, persistent-config image slideshow for Windows.**

Glassmorphism UI · LRU image cache · Auto-restore on launch · Single-file exe

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-green)](https://doc.qt.io/qtforpython-6/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows-0078d4)](https://www.microsoft.com/windows/)

</div>

---

## 🇨🇳 中文介绍

一款轻量、配置持久化的 Windows 图片轮播软件。

**核心特性**

- 📁 **批量导入** —— 单文件或整文件夹一次性添加
- 🎬 **手动排序** —— 拖拽或上下箭头按钮调整顺序
- ⏱️ **可配置间隔** —— 每张幻灯片 1~3600 秒
- 🖥️ **全屏循环** —— 自适应任意分辨率（横屏/竖屏）
- 💾 **配置持久化** —— JSON 存储于 `%APPDATA%\PictureSlideshow\config.json`，启动时自动恢复
- 🧠 **LRU 图像缓存** —— 容量 3，内存有界，适合长时间运行
- 🛡️ **自动跳过损坏图片** —— 永不中断播放
- ⌨️ **键盘优先** —— 常用操作均支持快捷键
- 🎨 **玻璃拟态 UI** —— 蓝青渐变、毛玻璃面板、阴影层次（v0.2+）

**技术栈**：Python 3.10+ · PySide6 6.6+ · Pillow 10+

**架构**

- **UI 层**：双窗口（配置窗口 + 全屏播放窗口），纯展示，信号/槽解耦
- **控制层**：`PlaybackController` 状态机（IDLE / PLAYING / PAUSED / SHUTDOWN），不依赖 Qt UI，完全可单元测试
- **数据层**：`ImageCache`（LRU，容量 3）+ `ConfigStore`（JSON 原子写入）

**测试**：64 个测试全部通过（59 单元 + 5 集成），CI 在 Windows 环境下跨 Python 3.10~3.13 验证。

**打包**：PyInstaller 单文件 exe，约 47 MB，零依赖运行。

> 完整文档请参考下方英文部分。详细设计规范见 `docs/design-specs/`，实现计划见 `docs/design-plans/`。

---

## ✨ Features

- 📁 **Batch import** — add individual files or whole folders at once
- 🎬 **Manual ordering** — drag-and-drop or up/down arrow buttons
- ⏱️ **Configurable interval** — 1 to 3600 seconds per slide
- 🖥️ **Fullscreen loop** — auto-stretches to any resolution (portrait/landscape)
- 💾 **Persistent config** — JSON in `%APPDATA%\PictureSlideshow\config.json`, auto-restored on launch
- 🧠 **LRU image cache** — bounded memory (capacity 3), safe for weeks-long continuous runs
- 🛡️ **Auto-skip corrupt images** — never interrupts the slideshow
- ⌨️ **Keyboard-first** — see shortcuts below
- 🎨 **Glassmorphism UI** — blue→cyan gradient, frosted panels, drop-shadow depth (v0.2+)

## 📸 Screenshots

Coming soon — run the app to see the live UI.

## 🚀 Quick Start

### Option 1: Download the prebuilt exe (easiest)

> Download `picture-slideshow.exe` from [Releases](../../releases). Double-click to run. No Python required.

### Option 2: Run from source

```bash
git clone https://github.com/knightwch/picture-slideshow.git
cd picture-slideshow
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -e ".[dev]"
py -3.14 main.py                # or just: python main.py
```

### Option 3: Build your own exe

```bash
pip install -e ".[dev]"
pyinstaller slideshow.spec
# → dist/picture-slideshow.exe (~47 MB)
```

## ⌨️ Keyboard Shortcuts (during slideshow)

| Key | Action |
|---|---|
| `ESC` / `Q` / Double-click | Exit fullscreen, return to config |
| `Space` | Pause / Resume |
| `→` | Next image |
| `←` | Previous image |
| Mouse near top | Reveal toolbar (auto-hides after 3s) |

## 📂 Config & Data Locations

| What | Path |
|---|---|
| Config | `%APPDATA%\PictureSlideshow\config.json` |
| Logs | `%APPDATA%\PictureSlideshow\logs\app.log` (rotating, 3 backups × 5 MB) |

## 🛠️ Editing Config After First Run

You have **three options** to modify the running config:

### 1. GUI (recommended)
Press `ESC` / `Q` / double-click during playback to return to the config window. Use the toolbar to add/remove files, reorder, and change the interval. Changes auto-save.

### 2. Edit `config.json` directly
1. **Close the app first** (otherwise your edits get overwritten)
2. Open `%APPDATA%\PictureSlideshow\config.json` in any editor
3. Modify `playlist`, `interval_seconds`, or `last_index`
4. Save and relaunch

### 3. Reset
Delete the entire `%APPDATA%\PictureSlideshow` folder to start fresh.

### Config schema

```json
{
  "version": 1,
  "playlist": [
    "C:\\Users\\you\\Pictures\\photo1.jpg",
    "D:\\ads\\banner-1920x1080.png"
  ],
  "interval_seconds": 5,
  "last_index": 0
}
```

If `config.json` is corrupted, the app auto-backs it up as `config.json.bak.<timestamp>` and starts with defaults — no crash.

## 🖼️ Supported Image Formats

JPG / PNG / BMP / GIF (static) / WebP

## 🧪 Testing

```bash
py -3.14 -m pytest -v
```

Currently **64 tests pass** (59 unit + 5 integration).

## 🏗️ Architecture

```
+--------------------+        +-------------------------+
|   ConfigWindow     |        |   SlideshowWindow       |
| (playlist, settings)|       | (fullscreen viewer)     |
+--------+-----------+        +------------+------------+
         |                              |
         v                              v
+----------------------------------------------------------------+
|                    PlaybackController                          |
|  - State machine (IDLE / PLAYING / PAUSED / SHUTDOWN)          |
|  - QTimer-driven auto-advance                                  |
+--------+-----------------------------+-------------------------+
         |                             |
         v                             v
+----------------+         +-------------------------+
|  ImageCache    |         |     ConfigStore         |
| (LRU, cap=3)   |         | (JSON atomic write)     |
+----------------+         +-------------------------+
```

- **UI layer** — pure presentation; signals/slots only
- **Control layer** — `PlaybackController` (no Qt UI deps, fully unit-testable)
- **Data layer** — `ImageCache` (LRU) + `ConfigStore` (atomic JSON I/O)

See `docs/design-specs/` for full design specs and `docs/design-plans/` for implementation plans.

## 🎨 Visual Design (v0.2+)

Glassmorphism design system applied throughout:

- Blue→cyan gradient background (`#2193b0 → #6dd5ed`)
- Frosted glass panels (`QGraphicsDropShadowEffect` for depth)
- Real blur on display-only widgets (loading card) — interactive panels use shadow instead to keep buttons sharp
- Dark teal text (`#0d3a4a`) for high contrast on light panels
- 8–12 px rounded corners throughout
- Inverted primary CTA (dark teal bg + white text) for visual hierarchy

The app icon (`assets/icon.ico`) is generated programmatically via `tools/generate_icon.py` — easy to recolor or rebrand.

## ⚠️ Known Limitations

- Loop mode only (no random / ping-pong / single-play)
- Single-monitor only (no multi-screen independent playback)
- No image editing (crop / rotate / filter)
- No RAW / TIFF / HEIC support
- Windows-first (PySide6 itself is cross-platform, but config paths assume `%APPDATA%`)

## 🤝 Contributing

Issues and pull requests welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) (TODO) for guidelines.

Before opening a PR:
1. `py -3.14 -m pytest -v` — all 64 tests must pass
2. Add tests for any new functionality
3. Update README if you change user-facing behavior

## 📜 License

[MIT](LICENSE) — Copyright © 2026 knightwch

## 🙏 Acknowledgments

- [PySide6](https://doc.qt.io/qtforpython-6/) — Qt for Python bindings
- [Pillow](https://pillow.readthedocs.io/) — image loading
- [PyInstaller](https://www.pyinstaller.org/) — single-file exe packaging