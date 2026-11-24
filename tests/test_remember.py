"""remember: topic routing, date-free content, log line, and index catalog."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

LOG_LINE = re.compile(
    r"^## \[\d{4}-\d{2}-\d{2}\] remember \| (\w+) \| ([\w/]+\.md) \| \d{2}:\d{2}:\d{2}$"
)


def test_resume_topic_writes_date_free_resume(server, temp_vault: Path) -> None:
    assert server.remember("career", "Led a database migration.") == "Saved to resume.md"

    note = (temp_vault / "resume.md").read_text(encoding="utf-8")
    assert note.startswith("# resume\n")
    assert "Led a database migration." in note
    assert str(datetime.now().year) not in note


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
    assert sum("resume.md" in line for line in entries) == 1
    assert sum("os/os.md" in line for line in entries) == 1
    assert "[[resume]]" in index
    assert "[[os/os|os]]" in index
    assert "index.md" not in index
    assert "log.md" not in index
