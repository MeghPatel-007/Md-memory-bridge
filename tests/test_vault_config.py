"""Every tool must honor the vault selected by OBSIDIAN_VAULT_PATH."""

from __future__ import annotations

from pathlib import Path

from conftest import LOG_LINE


def test_remember_writes_and_retrieve_reads_temp_vault(server, temp_vault: Path) -> None:
    content = "Led a database migration in 2025."
    assert server.remember("resume", content) == "Saved to resume.md"

    note = (temp_vault / "resume.md").read_text(encoding="utf-8")
    assert content in note
    assert server.retrieve("resume.md") == note


def test_remember_appends_log_line_in_temp_vault(server, temp_vault: Path) -> None:
    server.remember("resume", "Some fact.")

    lines = (temp_vault / "log.md").read_text(encoding="utf-8").splitlines()
    assert LOG_LINE.match(lines[-1])


def test_search_sees_marker_file_in_temp_vault(server, temp_vault: Path) -> None:
    assert server.search("needle") == "no"

    (temp_vault / "topic").mkdir()
    (temp_vault / "topic" / "t.md").write_text("contains NEEDLE here", encoding="utf-8")

    assert server.search("Needle") == "yes"


def test_tools_follow_vault_change_after_import(
    server, temp_vault: Path, tmp_path_factory, monkeypatch
) -> None:
    other = tmp_path_factory.mktemp("other-vault")
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(other))

    assert server.remember("resume", "Second vault fact.") == "Saved to resume.md"

    assert (other / "resume.md").exists()
    assert not (temp_vault / "resume.md").exists()
