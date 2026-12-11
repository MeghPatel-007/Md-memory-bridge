"""remember: one free-form session file in raw/, header, index, log, immutability."""

from __future__ import annotations

from pathlib import Path

from conftest import LOG_LINE, current_year


def test_remember_writes_raw_session_file(server, temp_vault: Path) -> None:
    result = server.remember("Create Remember Skill", "Built the session capture flow.", "ses_123")
    assert result == "Saved to raw/create-remember-skill.md"

    note = (temp_vault / "raw" / "create-remember-skill.md").read_text(encoding="utf-8")
    assert note.startswith("# Create Remember Skill\n")
    assert "Session ID: ses_123" in note
    assert "Built the session capture flow." in note
    assert current_year() not in note


def test_remember_body_is_free_form(server, temp_vault: Path) -> None:
    server.remember("Ideas", "## Anything\ntext without a fixed schema")
    note = (temp_vault / "raw" / "ideas.md").read_text(encoding="utf-8")
    assert "## Anything" in note
    assert "text without a fixed schema" in note


def test_remember_never_overwrites(server, temp_vault: Path) -> None:
    server.remember("Same Title", "First.")
    assert server.remember("Same Title", "Second.") == "Saved to raw/same-title-2.md"

    first = (temp_vault / "raw" / "same-title.md").read_text(encoding="utf-8")
    second = (temp_vault / "raw" / "same-title-2.md").read_text(encoding="utf-8")
    assert "First." in first and "Second." not in first
    assert "Second." in second


def test_session_id_is_optional(server, temp_vault: Path) -> None:
    server.remember("No Id", "Body.")
    note = (temp_vault / "raw" / "no-id.md").read_text(encoding="utf-8")
    assert "Session ID:" not in note


def test_slug_strips_unsafe_characters(server, temp_vault: Path) -> None:
    assert server.remember("../Evil Title!!", "x") == "Saved to raw/evil-title.md"


def test_log_gains_one_dated_line(server, temp_vault: Path) -> None:
    server.remember("Create Remember Skill", "Body.")

    lines = (temp_vault / "log.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    match = LOG_LINE.match(lines[0])
    assert match
    assert match.group(1) == "Create Remember Skill"
    assert match.group(2) == "raw/create-remember-skill.md"


def test_index_lists_each_session_once(server, temp_vault: Path) -> None:
    server.remember("Alpha", "First summary.")
    server.remember("Beta", "Second summary.")

    index = (temp_vault / "index.md").read_text(encoding="utf-8")
    entries = [line for line in index.splitlines() if line.startswith("- [[")]

    assert len(entries) == 2
    assert sum("[[raw/alpha]]" in line for line in entries) == 1
    assert sum("[[raw/beta]]" in line for line in entries) == 1
    assert next(line for line in entries if "[[raw/alpha]]" in line).endswith("First summary.")
    assert "index.md" not in index
    assert "log.md" not in index


def test_index_reuses_existing_wikilink(server, temp_vault: Path) -> None:
    (temp_vault / "index.md").write_text(
        "# index\n- [[raw/alpha]] — Old summary.\n", encoding="utf-8"
    )

    server.remember("Alpha", "New summary.")

    index = (temp_vault / "index.md").read_text(encoding="utf-8")
    assert index.count("[[raw/alpha]]") == 1
    assert "New summary." in index


def test_long_title_slug_is_truncated(server, temp_vault: Path) -> None:
    result = server.remember("word " * 80, "Body.")
    slug = result.removeprefix("Saved to raw/").removesuffix(".md")
    assert len(slug) <= 100
    assert (temp_vault / "raw" / f"{slug}.md").is_file()


def test_title_whitespace_is_collapsed(server, temp_vault: Path) -> None:
    server.remember("Multi\nLine   Title", "Body.")
    note = (temp_vault / "raw" / "multi-line-title.md").read_text(encoding="utf-8")
    assert note.startswith("# Multi Line Title\n")


def test_catalog_failure_still_reports_saved_path(server, temp_vault: Path) -> None:
    import pytest

    (temp_vault / "log.md").mkdir()  # log append must fail after the note is written

    with pytest.raises(RuntimeError, match=r"Saved to raw/blocked-log\.md"):
        server.remember("Blocked Log", "Body.")

    assert (temp_vault / "raw" / "blocked-log.md").is_file()
