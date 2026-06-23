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

## 打包为单 exe

```bash
pip install pyinstaller
py -3.14 -m PyInstaller slideshow.spec
```

产物：`dist/picture-slideshow.exe`（约 80-100MB），双击即可运行。
