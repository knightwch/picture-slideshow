"""Resolve the path to the bundled application icon.

PyInstaller extracts bundled assets to sys._MEIPASS at runtime; in dev mode
the icon lives next to the source tree under assets/. This helper picks the
right path automatically.
"""
from __future__ import annotations
import sys
from pathlib import Path


def get_icon_path() -> Path:
    """Return the absolute path to icon.ico, regardless of run mode.

    In dev:   <repo>/assets/icon.ico
    Bundled:  <PyInstaller tmpdir>/assets/icon.ico  (via sys._MEIPASS)
    """
    candidates = [
        # PyInstaller bundle (onefile/onedir): assets/ is extracted here
        Path(getattr(sys, "_MEIPASS", "")) / "assets" / "icon.ico",
        # Dev mode: assets/ at project root, two levels up from this file
        Path(__file__).resolve().parent.parent.parent / "assets" / "icon.ico",
    ]
    for path in candidates:
        if path.exists():
            return path
    # Fall back to first candidate even if missing — QIcon will show a
    # default placeholder, and the tests can detect this case explicitly.
    return candidates[0]