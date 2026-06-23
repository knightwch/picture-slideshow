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
