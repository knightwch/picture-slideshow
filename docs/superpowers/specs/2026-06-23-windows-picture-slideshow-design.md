# Windows 图片轮播软件 — 设计规格

**日期：** 2026-06-23
**状态：** 已批准（待用户审查）
**作者：** Claude + 用户协作

## 目的

为 Windows 平台开发一个长时间稳定运行的图片轮播软件，主要用于数字标牌、展示等场景。用户批量添加图片、编辑播放顺序、设置间隔，全屏循环播放，配置自动持久化。

## 范围

**包含：**
- 图片批量选择与播放顺序编辑（上下箭头）
- 可配置间隔时间的全屏循环播放
- 横屏/竖屏分辨率自适应（图片按 1:1 设计，全屏拉伸显示）
- LRU 缓存内存管理（长时间运行不溢出）
- 配置自动持久化（JSON，启动自动加载）
- 启动模式：直接全屏（如有上次播放列表）或配置窗口（首次/空列表）
- PyInstaller 打包为单 exe

**不包含（YAGNI）：**
- 图片编辑（裁剪/旋转/滤镜）
- 云同步、多设备同步
- 多语言（仅中文）
- 网络图片源
- 视频播放
- 播放模式切换（仅全部循环）
- 主题/皮肤
- 多屏独立播放

## 技术栈

- **语言：** Python 3.10+
- **GUI：** PySide6（Qt 6.x，LGPL 许可）
- **打包：** PyInstaller（单 exe，--onefile）
- **配置：** 标准库 `json`
- **日志：** 标准库 `logging` + `RotatingFileHandler`
- **测试：** `pytest` + `pytest-qt`

## 架构概览

双窗口架构：配置窗口 + 独立全屏播放窗口，通过 `PlaybackController`（无 UI 控制层）协调。

```
+---------------------------------+
|        ConfigWindow             |  ← 普通窗口
|  - 文件列表 (QListWidget)       |
|  - 间隔 SpinBox / 开始按钮     |
+-----------+---------------------+
            | signals
            v
+---------------------------------+
|       PlaybackController        |  ← 核心控制层（无 UI）
|  - 顺序/索引/间隔状态机         |
|  - LRU 缓存（容量=3）           |
|  - 配置加载/保存                |
+----+-----------------+---------+
     |                 |
     v                 v
+--------+      +---------------+
|Slideshow|     | ConfigStore   |
|Window   |     | (JSON I/O)    |
|(全屏)   |     +---------------+
+--------+
```

**分层：**
- **UI 层**：`ConfigWindow`（配置）、`SlideshowWindow`（播放）— 只负责展示和事件
- **控制层**：`PlaybackController`（无 UI 状态机）— 顺序、间隔、暂停/恢复
- **数据层**：`ImageCache`（LRU 缓存）、`ConfigStore`（JSON I/O）
- **工具层**：`ImageLoader`（异步解码封装）

## 组件细节

### `PlaybackController`

**职责：** 协调播放状态、当前索引、定时器、缓存。

**状态枚举：**
```python
class State(Enum):
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()
```

**信号：**
- `indexChanged(int)` — 当前索引变化
- `stateChanged(State)` — 状态变化
- `errorOccurred(str)` — 错误信息（如图片加载失败）

**关键 API：**
- `set_playlist(list[Path])` — 设置播放列表
- `set_interval(int seconds)` — 设置间隔（接受 1-3600；UI 层强制约束，传 0 或负数视为非法，控制器兜底 clamp 到 [1, 3600]）
- `play() / pause() / stop() / next() / prev()` — 播放控制
- `current_pixmap() -> QPixmap | None` — 获取当前帧（从缓存）

**定时器：** `QTimer` 单次触发模式。每次 `play()` 启动 timer，到期时推 index 并重启 timer。避免累积漂移。

### `ImageCache`（LRU，容量=3）

**实现：** `collections.OrderedDict[str, QPixmap]`

**API：**
- `get(path: Path) -> QPixmap` — 命中移到末尾；未命中则同步加载并插入末尾；超容量弹出头部
- `clear()` — 清空所有（切换列表/退出全屏时调用）

**线程：** 主线程（Qt 线程亲和性要求）。

### `ConfigStore`

**路径：** `Path(os.environ['APPDATA']) / 'PictureSlideshow' / 'config.json'`

**首次运行：** 自动创建目录。

**API：**
- `load() -> Config` — 加载配置，文件不存在时返回默认配置
- `save(Config)` — 原子写（先写 `.tmp` 再 `os.replace`）

**保存触发：** 每次状态变更（debounce 500ms 合并连续修改）。

**错误处理：** JSON 解析失败时备份为 `config.json.bak.YYYYMMDD-HHMMSS` 并返回默认配置。

### `SlideshowWindow`（全屏）

**类型：** `QWidget`，启动时 `setWindowState(Qt.WindowFullScreen)`

**渲染：** 单一 `QLabel`，`setPixmap(pixmap.scaled(size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))`。
图片按 1:1 设计，全屏拉伸（用户已确认图片本身已按目标分辨率设计）。

**键盘快捷键：**
- `ESC` / `Q` — 退出全屏，回到配置窗口
- `Space` — 暂停/继续
- `→` — 下一张
- `←` — 上一张
- 双击 — 退出全屏

**控件栏：** 鼠标移动到屏幕顶部 80px 区域显示（半透明黑色），3 秒无操作自动隐藏。
控件：暂停/继续、上一张、下一张、退出。

### `ConfigWindow`

**布局：**
- 顶部工具栏：添加文件、添加文件夹、上移、下移、删除、清空
- 中间：`QListWidget` 显示文件路径 + 缩略图（`QListWidgetItem.setIcon`）
- 底部：间隔 SpinBox（默认 3 秒，范围 1-3600 秒，最小步长 1）、开始播放按钮、状态栏

**交互：**
- 多选支持（`QListWidget.ExtendedSelection`）
- 上下箭头按钮调整顺序（交换选中项的位置）
- 删除按钮移除选中项

## 内存管理

**核心原则：常驻内存的 QPixmap 永远不超过 3 张。**

**关键实现：**
- `QPixmap.scaled()` 返回新对象。每次切换图片立即替换旧引用，让 Qt 回收。
- 切换播放列表或退出全屏时 `cache.clear()` 立即释放。
- 大图（>50MB 解码后）记录 warning 日志（未来优化：检测超大图自动降采样）。

**验证方法：**
- 模拟 1000 张图片连续播放 1 小时，监控 `psutil.Process().memory_info().rss`
- 断言：稳定后 RSS < 200MB

**为什么不用异步预加载：**
1 张 4K PNG 解码后约 30-100MB，3 张上限即 100-300MB。Qt 解码+缩放约 50-100ms，用户无感知。异步预加载需要 QThread + 跨线程信号传 QPixmap（Qt 线程亲和性要求），复杂度高、收益小。

## 配置持久化

**配置文件格式：**
```json
{
  "version": 1,
  "playlist": [
    "C:\\Users\\xxx\\Pictures\\a.jpg",
    "C:\\Users\\xxx\\Pictures\\b.png"
  ],
  "interval_seconds": 5,
  "last_index": 0,
  "window_geometry": null
}
```

**关键决策：**
- **`playlist` 存绝对路径**：用户在 Windows 上图片路径相对稳定
- **图片丢失处理：** 加载时若路径不存在 → 跳过该条目 + warning 日志，不自动删除配置（方便用户恢复）
- **`last_index`：** 恢复上次播放位置
- **版本字段 `version`：** 未来配置结构变更时可做迁移

**启动逻辑：**
- `config.json` 不存在或 `playlist` 为空 → 显示 `ConfigWindow`
- 否则 → 直接进入全屏，从 `last_index` 开始播放
- **索引越界保护：** `last_index` 若超过 playlist 长度（用户删了部分图片），自动 clamp 到 `len(playlist) - 1`

## 错误处理

**原则：宁可跳过坏图，不中断轮播。**

| 场景 | 处理 |
|---|---|
| 图片文件不存在 | 跳过该条目，记录 warning，继续下一张 |
| 图片解码失败（损坏） | 同上 |
| 图片格式不支持 | 启动扫描 + UI 提示，但不阻止添加（事后跳过） |
| 配置文件损坏 | 备份为 `config.json.bak.YYYYMMDD-HHMMSS`，用默认配置启动 |
| 配置文件写入失败 | 内存继续运行，下次保存重试；状态栏提示 |
| 内存告警（单图 >200MB） | warning 日志，建议转码 |
| 全屏播放中显示器断开 | 优雅降级到次显示器；只有一个显示器时保持当前 |

**日志：**
- 路径：`%APPDATA%/PictureSlideshow/logs/app.log`
- 轮转：`RotatingFileHandler`，单文件 5MB，最多保留 3 个备份

**用户可见反馈：**
- 配置窗口状态栏显示最近一条警告（"2 张图片加载失败，已跳过"）
- 全屏播放时图片加载失败：保持上一张（不黑屏），仅日志记录

## 测试策略

**单元测试（`pytest` + `pytest-qt`）：**

| 模块 | 测试重点 |
|---|---|
| `ImageCache` | LRU 弹出顺序正确；容量上限；clear 后内存释放 |
| `ConfigStore` | round-trip（save→load 一致）；原子写；损坏 JSON 备份+降级 |
| `PlaybackController` | 状态机转换；边界（空 playlist、interval 越界被 clamp）；定时器到期索引推进；last_index 越界 clamp |
| `ImageLoader` | 不存在的路径抛特定异常；损坏文件抛特定异常 |

**集成测试：**
- 启动 → 加载 10 张测试图 → 播放 5 轮 → 断言所有图都被访问过
- 模拟修改 playlist → 保存 → 重新加载 → 验证一致
- 模拟 Space 暂停 → 3 秒后恢复 → 验证 index 不漂移

**手工验收清单：**
- [ ] 启动空配置：直接显示配置窗口
- [ ] 启动有配置：直接全屏
- [ ] 100 张图循环播放 1 小时，任务管理器内存稳定不增长
- [ ] ESC/双击退出全屏，回到配置窗口（保持 playlist）
- [ ] 关闭软件、重启，配置完整恢复（包括 last_index）
- [ ] 删除配置中的某张图片，播放时跳过该图，不崩溃
- [ ] 横向显示器（1920×1080）和纵向显示器（1080×1920）切换，图片正常显示

**测试图：** 用 PIL 生成 100 张不同尺寸/格式的测试图，提交到 `tests/fixtures/`，不依赖外部资源。

## 验收标准

1. 所有上述测试通过（单元 + 集成 + 手工）
2. PyInstaller 打包后 exe 在干净 Windows 10/11 上双击运行
3. 1 小时连续播放，RSS < 200MB（4K 图片场景）
4. 配置文件损坏、缺失、被占用场景下均能优雅降级
5. 用户体验符合需求文档所有项

## 风险与权衡

| 风险 | 缓解 |
|---|---|
| Qt 跨线程 QPixmap 限制 | 所有缓存操作主线程执行 |
| 超大图（>100MB）一次性解码 | warning + 未来优化降采样（不在本期） |
| PyInstaller 打包体积大（~80MB） | 用户接受；可后续拆分 |
| 多显示器热插拔 | 主屏断开时优雅降级到次屏 |
| 配置路径含中文 | Windows 标准路径均支持；测试覆盖 |