"""Shared fixtures: a throwaway vault and a freshly imported server module."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest


@pytest.fixture
def temp_vault(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Empty directory pointed at by OBSIDIAN_VAULT_PATH."""
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(tmp_path))
    return tmp_path


@pytest.fixture
def server(temp_vault: Path) -> object:
    """Server module imported fresh, with OBSIDIAN_VAULT_PATH already set."""
    sys.modules.pop("md_memory_bridge.server", None)
    return importlib.import_module("md_memory_bridge.server")
