"""JSON-backed configuration store with atomic writes and corruption recovery."""
from __future__ import annotations
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from slideshow.config import Config, CURRENT_VERSION

log = logging.getLogger(__name__)

APP_NAME = "PictureSlideshow"
CONFIG_FILENAME = "config.json"


def _config_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if not appdata:
        # Fallback for non-Windows (tests on Linux CI)
        appdata = str(Path.home() / ".config")
    return Path(appdata) / APP_NAME


def _config_path() -> Path:
    return _config_dir() / CONFIG_FILENAME


class ConfigStore:
    def __init__(self, path: Path | None = None):
        self.path = path or _config_path()

    def load(self) -> Config:
        if not self.path.exists():
            return Config.default()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            log.warning("Config file corrupted (%s); backing up and resetting", e)
            backup = self.path.with_name(
                f"{self.path.name}.bak.{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            )
            try:
                self.path.rename(backup)
            except OSError:
                log.exception("Failed to back up corrupted config")
            return Config.default()
        if data.get("version", 1) != CURRENT_VERSION:
            log.warning("Unknown config version %s; using default", data.get("version"))
            return Config.default()
        return Config.from_dict(data)

    def save(self, config: Config) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            tmp.write_text(
                json.dumps(config.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            Path(tmp).replace(Path(self.path))
        except OSError:
            log.exception("Failed to save config to %s", self.path)
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
            raise
