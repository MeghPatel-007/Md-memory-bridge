"""remember: topic routing, date-free content, log line, and index catalog."""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import LOG_LINE, current_year


def test_resume_topic_writes_content_verbatim(server, temp_vault: Path) -> None:
    content = "Led a database migration in 2025."
    assert server.remember("career", content) == "Saved to resume.md"

    note = (temp_vault / "resume.md").read_text(encoding="utf-8")
    assert note.startswith("# resume\n")
    assert content in note
    assert current_year() not in note


def test_custom_topic_writes_topic_folder(server, temp_vault: Path) -> None:
    assert server.remember("os", "Processes share the CPU.") == "Saved to os/os.md"

    note = (temp_vault / "os" / "os.md").read_text(encoding="utf-8")
    assert note.startswith("# os\n")
    assert "Processes share the CPU." in note


def test_log_gains_one_dated_line_with_topic_and_path(server, temp_vault: Path) -> None:
    server.remember("os", "Processes share the CPU.")

    lines = (temp_vault / "log.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    match = LOG_LINE.match(lines[0])
    assert match
    assert match.group(1) == "os"
    assert match.group(2) == "os/os.md"


def test_index_lists_each_page_once(server, temp_vault: Path) -> None:
    server.remember("resume", "First fact.")
    server.remember("resume", "Second fact.")
    server.remember("os", "Third fact.")

    index = (temp_vault / "index.md").read_text(encoding="utf-8")
    entries = [line for line in index.splitlines() if line.startswith("- [[")]

    assert len(entries) == 2
    assert sum("[[resume]]" in line for line in entries) == 1
    assert sum("[[os/os]]" in line for line in entries) == 1
    assert "[[resume]]" in index
    assert "[[os/os]]" in index
    assert next(line for line in entries if "[[resume]]" in line).endswith("Second fact.")
    assert "Third fact." in index
    assert "index.md" not in index
    assert "log.md" not in index


def test_index_preserves_existing_wikilink(server, temp_vault: Path) -> None:
    (temp_vault / "index.md").write_text("# index\n- [[resume]] — Existing summary.\n", encoding="utf-8")

    server.remember("resume", "New fact.")

    index = (temp_vault / "index.md").read_text(encoding="utf-8")
    assert index.count("[[resume]]") == 1
    assert "New fact." in index


@pytest.mark.parametrize("rel_path", ["index.md", "log.md"])
def test_remember_rejects_reserved_files(server, rel_path: str) -> None:
    with pytest.raises(ValueError, match="reserved"):
        server.remember("custom", "content", rel_path=rel_path)
