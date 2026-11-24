"""Retrieve returns note data only, or a clear Not found, and rejects unsafe paths."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_retrieve_returns_content_without_dates(server, temp_vault: Path) -> None:
    note = "Met with the team to review candidate pipeline."
    (temp_vault / "work").mkdir()
    (temp_vault / "work" / "work.md").write_text(note, encoding="utf-8")

    result = server.retrieve("work/work.md")

    assert result == note


def test_retrieve_missing_note_returns_not_found(server, temp_vault: Path) -> None:
    assert server.retrieve("study/study.md") == "Not found: study/study.md"


def test_retrieve_rejects_path_escaping_vault(server, temp_vault: Path) -> None:
    outside = temp_vault.parent / "outside.md"
    outside.write_text("secret", encoding="utf-8")

    with pytest.raises(ValueError, match="Access denied"):
        server.retrieve("../outside.md")


def test_retrieve_rejects_non_markdown_target(server, temp_vault: Path) -> None:
    (temp_vault / "notes.txt").write_text("plain text", encoding="utf-8")

    with pytest.raises(ValueError, match=r"\.md"):
        server.retrieve("notes.txt")


def test_retrieve_rejects_log_file(server, temp_vault: Path) -> None:
    (temp_vault / "log.md").write_text("## [2026-01-01] remembered\n", encoding="utf-8")

    with pytest.raises(ValueError, match="log"):
        server.retrieve("log.md")
