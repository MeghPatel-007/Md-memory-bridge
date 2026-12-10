"""Retrieve reads content from raw/ and wiki/, or a clear Not found; rejects unsafe paths."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_retrieve_reads_raw_and_wiki(server, temp_vault: Path) -> None:
    (temp_vault / "raw").mkdir()
    (temp_vault / "raw" / "session.md").write_text("session body", encoding="utf-8")
    (temp_vault / "wiki").mkdir()
    (temp_vault / "wiki" / "topic.md").write_text("topic body", encoding="utf-8")

    assert server.retrieve("raw/session.md") == "session body"
    assert server.retrieve("wiki/topic.md") == "topic body"


def test_retrieve_missing_note_returns_not_found(server, temp_vault: Path) -> None:
    assert server.retrieve("raw/missing.md") == "Not found: raw/missing.md"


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


def test_retrieve_rejects_schema_templates(server, temp_vault: Path) -> None:
    (temp_vault / "templates").mkdir()
    (temp_vault / "templates" / "session.md").write_text("schema", encoding="utf-8")

    with pytest.raises(ValueError, match="schema"):
        server.retrieve("templates/session.md")
