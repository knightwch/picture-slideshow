# Picture Slideshow

Windows 图片轮播软件，长时间稳定运行，配置持久化。PySide6 + Python 3.10+。

## 功能

- 图片批量选择（文件 / 文件夹）
- 上下箭头 / 拖拽调整播放顺序
- 可配置间隔时间（1-3600 秒）
- 全屏循环播放（拉伸到屏幕分辨率）
- 横屏 / 竖屏自适应
- LRU 缓存（容量 3）保证长时间运行内存稳定
- 配置自动持久化（JSON 格式）
- 重启后自动恢复上次的播放列表和位置
- 跳过损坏 / 缺失的图片，不中断轮播

## 系统要求

- Windows 10 / 11（开发模式可运行于 Linux / macOS）
- Python 3.10+（推荐 3.14）
- 显示器分辨率不限（自动全屏拉伸）

## 开发

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## 运行

开发模式：
```bash
py -3.14 main.py
```

打包后：
```bash
dist\picture-slideshow.exe
```

## 测试

```bash
py -3.14 -m pytest -v
```

当前测试：39 passed（34 单元 + 5 集成）

## 打包为单 exe

```bash
py -3.14 -m PyInstaller slideshow.spec
```

产物：`dist/picture-slideshow.exe`（约 235MB），双击即可运行。

## 快捷键（播放中）

| 键 | 动作 |
|---|---|
| `ESC` / `Q` / 双击 | 退出全屏，回到配置 |
| `Space` | 暂停 / 继续 |
| `→` | 下一张 |
| `←` | 上一张 |
| 鼠标移到顶部 | 显示控件栏 |

## 配置文件位置

- 配置：`%APPDATA%\PictureSlideshow\config.json`
- 日志：`%APPDATA%\PictureSlideshow\logs\app.log`（轮转 3 个备份，单文件 5MB）

## 支持的图片格式

JPG / PNG / BMP / GIF（静态）/ WebP

## 已知限制

- 仅全部循环播放（不支持随机 / 单向 / 来回）
- 不包含图片编辑功能（裁剪 / 旋转 / 滤镜）
- 仅支持单显示器，不支持多屏独立播放
- 不支持 RAW / TIFF / HEIC 格式

## 验收清单

参考 `docs/superpowers/specs/2026-06-23-acceptance-checklist.md`。