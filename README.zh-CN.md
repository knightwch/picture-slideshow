# 图片轮播

<div align="center">

![图标](assets/icon.png)

**一款轻量、配置持久化的 Windows 图片轮播软件。**

玻璃拟态 UI · LRU 图像缓存 · 启动自动恢复 · 单文件 exe

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-green)](https://doc.qt.io/qtforpython-6/)
[![许可证: MIT](https://img.shields.io/badge/许可证-MIT-yellow.svg)](LICENSE)
[![平台: Windows](https://img.shields.io/badge/平台-Windows-0078d4)](https://www.microsoft.com/windows/)

</div>

<div align="center">

[**English**](README.md) · [**简体中文**](README.zh-CN.md)

</div>

---

## ✨ 功能特性

- 📁 **批量导入** — 单个文件或整个文件夹一次性添加
- 🎬 **手动排序** — 拖拽或上下箭头按钮调整顺序
- ⏱️ **可配置间隔** — 每张幻灯片 1~3600 秒
- 🖥️ **全屏循环播放** — 自适应任意分辨率（横屏/竖屏）
- 💾 **配置持久化** — JSON 存储于 `%APPDATA%\PictureSlideshow\config.json`，启动时自动恢复
- 🧠 **LRU 图像缓存** — 容量 3，内存有界，适合长时间连续运行
- 🛡️ **自动跳过损坏图片** — 永不中断播放
- ⌨️ **键盘优先** — 常用操作均支持快捷键
- 🎨 **玻璃拟态 UI** — 蓝青渐变、毛玻璃面板、阴影层次（v0.2+）

## 📸 截图

即将推出 — 运行程序即可查看实际效果。

## 🚀 快速开始

### 方式一：下载预编译 exe（推荐）

> 从 [Releases](../../releases) 下载 `picture-slideshow.exe`，双击即可运行，无需 Python 环境。

### 方式二：从源码运行

```bash
git clone https://github.com/knightwch/picture-slideshow.git
cd picture-slideshow
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -e ".[dev]"
py -3.14 main.py                # 或: python main.py
```

### 方式三：自行打包

```bash
pip install -e ".[dev]"
pyinstaller slideshow.spec
# → dist/picture-slideshow.exe（约 47 MB）
```

## ⌨️ 快捷键（播放时）

| 按键 | 操作 |
|---|---|
| `ESC` / `Q` / 双击 | 退出全屏，返回配置窗口 |
| `Space` | 暂停 / 继续 |
| `→` | 下一张 |
| `←` | 上一张 |
| 鼠标靠近顶部 | 显示工具栏（3 秒后自动隐藏） |

## 📂 配置与数据位置

| 内容 | 路径 |
|---|---|
| 配置文件 | `%APPDATA%\PictureSlideshow\config.json` |
| 日志文件 | `%APPDATA%\PictureSlideshow\logs\app.log`（轮转，3 个备份 × 5 MB） |

## 🛠️ 首次运行后修改配置

有**三种方式**可以修改运行中的配置：

### 1. 通过 GUI（推荐）

播放时按 `ESC` / `Q` / 双击 返回配置窗口，使用工具栏添加/删除文件、调整顺序、更改间隔，修改会自动保存。

### 2. 直接编辑 `config.json`

1. **先关闭程序**（否则你的修改会被覆盖）
2. 用任意编辑器打开 `%APPDATA%\PictureSlideshow\config.json`
3. 修改 `playlist`、`interval_seconds` 或 `last_index`
4. 保存并重新启动

### 3. 重置

删除整个 `%APPDATA%\PictureSlideshow` 目录即可重新开始。

### 配置 schema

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

如果 `config.json` 损坏，程序会自动备份为 `config.json.bak.<timestamp>` 并使用默认配置启动 — 不会崩溃。

## 🖼️ 支持的图像格式

JPG / PNG / BMP / GIF（静态）/ WebP

## 🧪 测试

```bash
py -3.14 -m pytest -v
```

目前 **64 个测试全部通过**（59 单元 + 5 集成）。

## 🏗️ 架构

```
+--------------------+        +-------------------------+
|   ConfigWindow     |        |   SlideshowWindow       |
| (playlist, settings)|       | (fullscreen viewer)     |
+--------+-----------+        +------------+------------+
         |                              |
         v                              v
+----------------------------------------------------------------+
|                    PlaybackController                          |
|  - 状态机 (IDLE / PLAYING / PAUSED / SHUTDOWN)                 |
|  - QTimer 驱动的自动切换                                       |
+--------+-----------------------------+-------------------------+
         |                             |
         v                             v
+----------------+         +-------------------------+
|  ImageCache    |         |     ConfigStore         |
| (LRU, cap=3)   |         | (JSON 原子写入)         |
+----------------+         +-------------------------+
```

- **UI 层** — 纯展示；只使用信号/槽
- **控制层** — `PlaybackController`（不依赖 Qt UI，完全可单元测试）
- **数据层** — `ImageCache`（LRU）+ `ConfigStore`（原子 JSON 读写）

详细设计规范见 `docs/design-specs/`，实现计划见 `docs/design-plans/`。

## 🎨 视觉设计（v0.2+）

贯穿全局的玻璃拟态设计系统：

- 蓝青渐变背景（`#2193b0 → #6dd5ed`）
- 毛玻璃面板（`QGraphicsDropShadowEffect` 营造层次感）
- 仅在显示型组件（加载卡片）上使用真实模糊，交互面板改用阴影以保证按钮清晰
- 暗青色文字（`#0d3a4a`），在浅色面板上对比度更高
- 全局 8~12 px 圆角
- 主操作按钮采用反色设计（暗青底 + 白字），凸显视觉层级

应用图标（`assets/icon.ico`）通过 `tools/generate_icon.py` 程序化生成 — 方便重新着色或更换品牌。

## ⚠️ 已知限制

- 仅循环播放模式（不支持随机 / 来回切换 / 单次播放）
- 仅单显示器（不支持多屏独立播放）
- 不支持图像编辑（裁剪 / 旋转 / 滤镜）
- 不支持 RAW / TIFF / HEIC 格式
- Windows 优先（PySide6 本身跨平台，但配置路径基于 `%APPDATA%`）

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！详见 [CONTRIBUTING.md](CONTRIBUTING.md)（TODO）了解指南。

提交 PR 前请确保：

1. `py -3.14 -m pytest -v` — 全部 64 个测试通过
2. 为新功能添加测试
3. 如果改动影响用户行为，请更新 README

## 📜 许可证

[MIT](LICENSE) — Copyright © 2026 knightwch

## 🙏 致谢

- [PySide6](https://doc.qt.io/qtforpython-6/) — Qt for Python 绑定
- [Pillow](https://pillow.readthedocs.io/) — 图像加载
- [PyInstaller](https://www.pyinstaller.org/) — 单文件 exe 打包
