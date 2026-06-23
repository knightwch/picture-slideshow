# Windows 图片轮播软件 — UI 美化设计规格

**日期：** 2026-06-23
**状态：** 已批准（待用户审查书面规格）
**作者：** Claude + 用户协作
**前置规格：** [windows-picture-slideshow-design.md](./2026-06-23-windows-picture-slideshow-design.md)

## 目的

在 v0.1.0 已实现的功能基础上升级视觉风格，让软件看起来更"高级"。不改功能、不改架构，纯视觉升级。

## 范围

**包含：**
- 在 `ConfigWindow` 应用玻璃态 (Glassmorphism) + 蓝青渐变背景
- 在 `SlideshowWindow` 应用蓝青渐变背景（无图时）+ 玻璃态控件栏（有图时）
- 统一的圆角、阴影、间距设计系统
- QSS 样式表统一管理

**不包含（YAGNI）：**
- 主题切换 / 皮肤系统（仅一套设计）
- 自定义字体（继续使用 Qt 系统默认）
- 暗色 / 亮色双主题
- 动画过渡（除 Qt 内置 hover 状态变化）
- 用户自定义颜色
- 启动画面 (splash)

## 设计决策汇总

| 决策项 | 选择 |
|---|---|
| 整体风格 | 玻璃态 (Glassmorphism) |
| ConfigWindow 布局 | 顶栏 + 列表（保留当前结构） |
| SlideshowWindow 策略 | 渐变背景（无图时）+ 图片全屏（有图时） |
| 主渐变配色 | 清新蓝青 `#2193b0 → #6dd5ed` |
| 字体 | 系统默认（Windows = 微软雅黑 / Segoe UI） |
| 圆角 | 按钮/工具栏 8px，卡片/面板 12px |
| 模糊 | 控件栏 `blur(20px)`，面板 `blur(15px)` |

## 设计系统（Design Tokens）

### 颜色

```
主渐变（背景）：        linear-gradient(135deg, #2193b0 0%, #6dd5ed 100%)
玻璃面板（背景）：      rgba(255, 255, 255, 0.18)
玻璃按钮（默认）：      rgba(255, 255, 255, 0.25)
玻璃按钮（hover）：     rgba(255, 255, 255, 0.40)
玻璃按钮（按下）：      rgba(255, 255, 255, 0.55)
主 CTA（"开始播放"）：  rgba(255, 255, 255, 0.95) 背景 + #2193b0 文字
次要文字：              rgba(255, 255, 255, 0.70)
主要文字：              rgba(255, 255, 255, 0.95)
玻璃边框：              1px solid rgba(255, 255, 255, 0.30)
列表项选中：            rgba(255, 255, 255, 0.18)
列表项 hover：          rgba(255, 255, 255, 0.12)
分隔线：                rgba(255, 255, 255, 0.20)
状态栏文字：            rgba(255, 255, 255, 0.70)
```

### 圆角

- 按钮 / 输入框 / 列表项：`8px`
- 工具栏 / 控件栏胶囊：`12px`
- 卡片 / 列表容器面板：`12px`
- 加载提示卡片：`10px`

### 模糊与阴影

- 玻璃面板：`backdrop-filter: blur(15px)`
- 玻璃控件栏：`backdrop-filter: blur(20px)`
- 软阴影（按钮按下状态）：`box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15)`

### 间距

- 工具栏内边距：`12px 20px`
- 列表容器外边距：`16px`，内边距：`8px`
- 列表项内边距：`10px`
- 列表项缩略图：`48px × 36px`
- 列表项与文字间距：`12px`
- 底部状态栏外边距：`12px` 上 / `16px` 左右

### 字号

- 主文字：`12px`
- 缩略图旁文件名：`12px`，选中时 `font-weight: 500`
- 状态文字（计数 / 分辨率）：`10-11px`
- 底部提示（间隔秒数 / 总数）：`11px`
- 加载提示标题：`13px`，emoji：`24px`

## 组件级设计

### ConfigWindow（800 × 600）

```
┌──────────────────────────────────────────────────┐
│ 顶栏（玻璃态工具栏）                              │
│  [+ 添加文件] [+ 添加文件夹] [↑] [↓] [✕] [⊘]   [▶ 开始播放] │
├──────────────────────────────────────────────────┤
│                                                  │
│  列表面板（玻璃态卡片）                          │
│  ┌────────────────────────────────────────┐    │
│  │ ▓▓ photo_001.jpg              1920×1080│    │ ← 选中
│  │ ▓▓ photo_002.png              1080×1920│    │
│  │ ▓▓ photo_003.jpg              3840×2160│    │
│  └────────────────────────────────────────┘    │
│                                                  │
│  间隔 (秒): [5]              共 3 张 · 间隔 5 秒 │
└──────────────────────────────────────────────────┘
       ↑ 背景：#2193b0 → #6dd5ed 渐变
```

**变化点：**
1. 删除 `QToolBar`，改为 `QWidget` + `QHBoxLayout` 自定义玻璃态顶栏
2. 主窗口背景设为渐变（不再用 Qt 默认灰白）
3. 列表容器包裹在玻璃态 `QWidget` 内（带圆角 + 模糊）
4. 列表项改用自定义 `QListWidget` 样式（玻璃态背景、圆角、悬浮高亮）
5. 底部"开始播放"按钮改为右对齐胶囊按钮（高亮背景 + 主色文字）
6. 删除底部 `QSpinBox` 的默认 Qt 边框，改为玻璃态
7. `QStatusBar` 改为玻璃态（背景半透明白、文字白色）

### SlideshowWindow（全屏）

**有图时：**
```
┌──────────────────────────────────────────────────┐
│              ╔══════════════════════╗             │
│              ║  ⏸ 暂停  ←  →  退出 ║             │ ← 顶部玻璃态控件栏
│              ╚══════════════════════╝             │
│                                                  │
│                                                  │
│              ┌──────────────────────┐             │
│              │                      │             │
│              │      [图片全屏]       │             │
│              │                      │             │
│              │                      │             │
│              └──────────────────────┘             │
│                                                  │
│         3 / 10 · 间隔 5 秒 · 按 ESC 退出         │
└──────────────────────────────────────────────────┘
```

**无图 / 加载中时：**
```
┌──────────────────────────────────────────────────┐
│                                                  │
│     ╔════════════════════════════════════╗       │
│     ║                                    ║       │
│     ║              📷                    ║       │
│     ║        正在加载图片...             ║       │
│     ║                                    ║       │
│     ╚════════════════════════════════════╝       │
└──────────────────────────────────────────────────┘
       ↑ 背景：#2193b0 → #6dd5ed 渐变（不显示黑底）
```

**变化点：**
1. 删除 `setStyleSheet("background-color: black;")`，改为窗口级渐变背景
2. 顶部控件栏从纯黑半透明 (`rgba(0,0,0,180)`) 改为玻璃态白 (`rgba(255,255,255,0.25)` + `blur(20px)`)
3. 按钮文字保持白色，激活态（"继续"）用 `rgba(255,255,255,0.95)` 白底 + 主色字
4. 底部提示文字颜色 `#aaa` → `rgba(255,255,255,0.7)`
5. 状态文字字号保持 11px
6. 无图 / 加载中时显示玻璃态加载卡片（替代当前黑屏）
7. `_label`（图片 QLabel）保持黑色背景（确保图片透明时也是黑底，不会与渐变背景冲突）

## 实现方式

### QSS 文件结构

新建 `src/slideshow/styles.py`，用 Python 字符串常量保存 QSS，按需加载。

```python
# src/slideshow/styles.py
GRADIENT_BG = """
QMainWindow, QWidget#slideshowRoot {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #2193b0, stop:1 #6dd5ed
    );
}
"""

CONFIG_QSS = GRADIENT_BG + """
/* 顶栏玻璃面板 */
#toolbarPanel {
    background: rgba(255, 255, 255, 0.18);
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.25);
}

/* 玻璃按钮 */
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

/* 主 CTA */
QPushButton#primaryCta {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 700;
    padding: 6px 16px;
}

/* 列表面板 */
#listPanel {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 12px;
}

/* 列表项 */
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

/* 输入框 */
QSpinBox {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 8px;
    color: white;
    padding: 4px 10px;
    font-weight: 600;
}

/* 状态栏 */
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

/* 顶部玻璃控件栏 */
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
#toolbar QPushButton#pauseActive {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 600;
}

/* 状态文字 */
#statusText {
    color: rgba(255, 255, 255, 0.70);
    background: transparent;
}

/* 加载卡片 */
#loadingCard {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 10px;
    color: rgba(255, 255, 255, 0.90);
}
"""
```

### Python 代码改动点

**`config_window.py`：**
1. 删除 `QToolBar`，改用 `QWidget` + 按钮
2. 给 `centralWidget`、`toolbarPanel`、`listPanel`、`primaryCta` 设置 `objectName` 用于 QSS 选择器
3. 把 `setStyleSheet(CONFIG_QSS)` 应用到主窗口
4. 列表容器改为 `QWidget` 包裹 `QListWidget`
5. 移除 `QStatusBar` 的默认样式

**`slideshow_window.py`：**
1. 移除 `setStyleSheet("background-color: black;")` 和 `_label` 的黑底样式（改为透明，让渐变背景可见）
2. 给 `self`、`_toolbar`、`_label` 设置 `objectName`
3. 新增"加载中"卡片：`_loading_card` QLabel（默认隐藏），当 `controller.current_pixmap()` 返回 None 或空时显示
4. `_toolbar` 样式改为玻璃态（背景半透明白 + 模糊）
5. `_btn_pause` 激活时切换 `objectName` (`pauseActive`) 或 `setStyleSheet` 覆盖
6. 底部状态文字 QLabel 加 `objectName="statusText"`

**`_label` 行为说明：**
- 图片正常显示时，`_label` 填充整个窗口，遮住渐变背景 → 视觉上仍是全屏图片
- 图片为空时，`_label` 隐藏，渐变背景透出 + 显示加载卡片
- 决策：`_label` 在加载时设为 `setStyleSheet("background-color: transparent;")`，加载完成后图片填充整个 label 区域

### backdrop-filter 支持

Qt 5/6 的 QSS 不原生支持 `backdrop-filter` 属性。但 PySide6 在 Windows 10/11 上可以通过：
- **方案 A（推荐）：** 用 `QGraphicsBlurEffect` 应用到 `QWidget`，配合半透明白色实现"近似玻璃态"
- **方案 B：** 直接用 `rgba(255, 255, 255, 0.25)` 等纯色背景（视觉差异可接受，Windows 上更稳定）

**决策：方案 B**（QSS 简单，兼容性最好，视觉已足够"高级"）。如果实际渲染对比度不足，再切换到方案 A。

## 边界情况

| 场景 | 行为 |
|---|---|
| ConfigWindow 列表为空 | 顶部工具栏 + 底部按钮正常显示，"开始播放"点击弹"请先添加图片"提示 |
| SlideshowWindow 无图 + 启动 | 显示加载卡片（📷 + "正在加载图片..."），背景为渐变 |
| SlideshowWindow 加载完成 | 加载卡片隐藏，图片全屏显示 |
| SlideshowWindow 切换到下一张失败（图片损坏） | 自动跳到下一张；短暂显示加载卡片（< 200ms 通常用户无感） |
| 列表项被拖拽重排序 | 玻璃态样式自动应用（无需额外代码） |
| 系统 DPI 缩放（150% / 200%） | QSS 用 `px` 单位，Qt 自动按 DPI 缩放；缩略图 `QSize(64,64)` 保持 |
| 用户在中文 / 英文系统 | 字体自动 fallback 到系统默认（中文→微软雅黑，英文→Segoe UI） |
| 旧配置（无 playlist） | 首次启动显示空列表 + 加载卡片，无崩溃 |

## 测试策略

**视觉验证（手动）：**
1. 启动 ConfigWindow，截图确认：
   - 蓝青渐变背景
   - 工具栏半透明白
   - 列表项带缩略图 + 圆角
2. 添加 3 张图片，确认列表项选中/hover 效果
3. 点击"开始播放"，切换到 SlideshowWindow
4. 全屏播放图片，鼠标移到顶部，确认控件栏玻璃态显示
5. ESC 退出回到 ConfigWindow

**自动化测试（保持原有覆盖）：**
- 现有 39 个测试（34 单元 + 5 集成）应全部通过
- 新增 1-2 个测试验证 `_toolbar.setStyleSheet()` 应用成功（不具体断言颜色值，避免脆弱）
- 集成测试 `test_app_starts_with_config_shows_slideshow` 应继续通过

**兼容性回归：**
- 截图对比 v0.1.0 与 v0.2.0 的 ConfigWindow，确认布局未破坏
- 检查 exe 打包后样式仍生效（PyInstaller + QSS 字符串打包已知 OK）

## 验收标准

1. ✅ ConfigWindow 启动后背景为蓝青渐变（不再是 Qt 默认灰）
2. ✅ 工具栏呈半透明白色玻璃效果，所有按钮圆角 8px
3. ✅ 列表面板有圆角和半透明背景，列表项选中/hover 可见
4. ✅ "开始播放"按钮是高亮胶囊（白底蓝字）
5. ✅ SlideshowWindow 启动时若列表为空，显示渐变背景 + 加载卡片
6. ✅ SlideshowWindow 播放图片时，全屏显示图片，鼠标悬停顶部显示玻璃态控件栏
7. ✅ ESC / Q 退出仍然返回 ConfigWindow（v0.1.0 已修复的回归测试不破）
8. ✅ 所有现有测试（39 个）继续通过
9. ✅ exe 打包后视觉效果一致
10. ✅ 系统 DPI 缩放下无错位

## 实现约束

- **改动文件：** `src/slideshow/config_window.py`、`src/slideshow/slideshow_window.py`、新增 `src/slideshow/styles.py`
- **不改文件：** `controller.py`、`image_cache.py`、`config.py`、`config_store.py`、`image_loader.py`、`app.py`、`logger.py`
- **测试文件：** 在 `tests/unit/test_config_window.py` 和 `tests/unit/test_slideshow_window.py` 增加 QSS 应用回归测试
- **不引入新依赖**（QSS 是 Qt 内置支持）
- **exe 大小变化：** < 100KB（QSS 字符串 + 少量 Python 代码）
- **commit 数量：** 3-5 个小 commit（QSS 抽离 → ConfigWindow → SlideshowWindow → 测试 → 文档）
