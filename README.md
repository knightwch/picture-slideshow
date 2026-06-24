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

当前测试：55 passed（50 单元 + 5 集成）

## 打包为单 exe

```bash
py -3.14 -m PyInstaller slideshow.spec
```

产物：`dist/picture-slideshow.exe`（约 47MB），双击即可运行。

## v0.2.0 视觉升级

应用玻璃态 (Glassmorphism) 设计 + 蓝青渐变 (`#2193b0 → #6dd5ed`)：

- **ConfigWindow**：蓝青渐变背景，玻璃态工具栏 / 列表面板 / 按钮
- **SlideshowWindow**：无图时显示渐变背景 + 📷 加载卡片；播放时玻璃态控件栏
- 圆角统一 8-12px，半透明白色面板

### v0.2.1 视觉微调

- 真实模糊 (`QGraphicsBlurEffect`)：工具栏 / 列表面板 / 加载卡片 / 顶部控件栏
- 文字改用深青色 `#0d3a4a`，对比度大幅提升
- 面板不透明度上调 (0.18 → 0.35-0.45)，磨砂玻璃质感更明显
- 主 CTA 反色（深青底白字），状态文字加玻璃胶囊背景
- 测试覆盖：62 个（55 旧 + 7 新增回归）

## 快捷键（播放中）

| 键 | 动作 |
|---|---|
| `ESC` / `Q` / 双击 | 退出全屏，回到配置 |
| `Space` | 暂停 / 继续 |
| `→` | 下一张 |
| `←` | 上一张 |
| 鼠标移到顶部 | 显示控件栏 |

## 首次运行后如何修改配置

应用启动后，所有配置自动保存到本地。你可以用 **3 种方式** 修改：

### 方式 1：图形界面（推荐）

正常退出全屏（按 `ESC` / `Q` / 双击，或点控件栏"退出"按钮）后，会回到配置窗口：

- 工具栏：添加文件 / 添加文件夹 / 上移 / 下移 / 删除 / 清空
- 间隔 SpinBox：直接修改（1-3600 秒）
- 列表项拖拽或上下箭头调整顺序
- 修改后 **立即自动保存**，无需手动操作

### 方式 2：直接编辑 JSON 文件

配置文件路径：

```
%APPDATA%\PictureSlideshow\config.json
```

打开资源管理器，地址栏粘贴上面的路径回车就能看到。文件内容示例：

```json
{
  "version": 1,
  "playlist": [
    "C:\\Users\\你的用户名\\Pictures\\photo1.jpg",
    "D:\\广告素材\\ad-1920x1080.png"
  ],
  "interval_seconds": 5,
  "last_index": 0
}
```

字段说明：

| 字段 | 含义 |
|---|---|
| `playlist` | 图片绝对路径列表（顺序即播放顺序） |
| `interval_seconds` | 切换间隔（秒），范围 1-3600 |
| `last_index` | 上次播放到的索引（重启后从这里继续） |
| `version` | 配置格式版本（当前为 1） |

**编辑步骤：**

1. **关闭应用**（重要！编辑前必须先关闭，否则会被覆盖）
2. 用记事本 / VSCode 打开 `config.json`
3. 修改 `playlist` 路径、`interval_seconds` 或 `last_index`
4. 保存
5. 重新启动应用，新配置生效

### 方式 3：重置配置

如果想清空所有配置重新开始：

1. 关闭应用
2. 删除整个目录：`%APPDATA%\PictureSlideshow`
3. 重新启动应用 → 显示空配置窗口

### 日志位置

- 日志：`%APPDATA%\PictureSlideshow\logs\app.log`（轮转 3 个备份，单文件 5MB）

如果应用异常，查看此文件获取详细错误信息。

### 配置文件损坏恢复

如果 `config.json` 被损坏（例如手动编辑出错）：

- 应用启动时会自动备份损坏文件为 `config.json.bak.YYYYMMDD-HHMMSS`
- 然后用默认空配置启动（不会崩溃）
- 你可以重新添加图片，或用备份文件恢复

## 支持的图片格式

JPG / PNG / BMP / GIF（静态）/ WebP

## 已知限制

- 仅全部循环播放（不支持随机 / 单向 / 来回）
- 不包含图片编辑功能（裁剪 / 旋转 / 滤镜）
- 仅支持单显示器，不支持多屏独立播放
- 不支持 RAW / TIFF / HEIC 格式

## 验收清单

参考 `docs/superpowers/specs/2026-06-23-acceptance-checklist.md`。