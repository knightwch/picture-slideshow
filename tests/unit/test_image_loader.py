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