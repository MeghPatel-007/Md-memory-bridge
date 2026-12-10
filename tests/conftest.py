"""Shared fixtures: a throwaway vault and a freshly imported server module."""

from __future__ import annotations

import importlib
import re
from datetime import datetime
from pathlib import Path
from types import ModuleType

import pytest

LOG_LINE = re.compile(
    r"^## \[\d{4}-\d{2}-\d{2}\] remember \| (.+?) \| ([\w./-]+\.md) \| \d{2}:\d{2}:\d{2}$"
)


def current_year() -> str:
    return str(datetime.now().year)


@pytest.fixture
def temp_vault(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Empty directory pointed at by OBSIDIAN_VAULT_PATH."""
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(tmp_path))
    return tmp_path


@pytest.fixture
def server(temp_vault: Path) -> ModuleType:
    """Server module, with OBSIDIAN_VAULT_PATH already set."""
    return importlib.import_module("md_memory_bridge.server")
