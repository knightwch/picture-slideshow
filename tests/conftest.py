"""Shared pytest fixtures."""
import pytest


@pytest.fixture
def temp_config_dir(tmp_path, monkeypatch):
    """Redirect APPDATA to tmp_path for isolated config tests."""
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path
