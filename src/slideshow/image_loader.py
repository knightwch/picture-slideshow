"""Image loading: disk -> QPixmap with structured error reporting."""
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