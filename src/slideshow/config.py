"""Configuration data class."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import List


CURRENT_VERSION = 1


@dataclass
class Config:
    version: int
    playlist: List[Path] = field(default_factory=list)
    interval_seconds: int = 3
    last_index: int = 0

    @classmethod
    def default(cls) -> "Config":
        return cls(version=CURRENT_VERSION)

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "playlist": [p.as_posix() for p in self.playlist],
            "interval_seconds": self.interval_seconds,
            "last_index": self.last_index,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        return cls(
            version=int(data.get("version", CURRENT_VERSION)),
            playlist=[Path(p) for p in data.get("playlist", [])],
            interval_seconds=int(data.get("interval_seconds", 3)),
            last_index=int(data.get("last_index", 0)),
        )