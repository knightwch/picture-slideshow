"""Shared pytest fixtures."""
import os
import pytest
from pathlib import Path


@pytest.fixture
def qapp(qtbot):
    """Provide QApplication instance (provided by pytest-qt as 'qapp')."""
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    return app


@pytest.fixture
def temp_config_dir(tmp_path, monkeypatch):
    """Redirect APPDATA to tmp_path for isolated config tests."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path
