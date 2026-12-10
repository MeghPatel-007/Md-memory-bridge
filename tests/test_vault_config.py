"""Every tool must honor the vault selected by OBSIDIAN_VAULT_PATH."""

from __future__ import annotations

from pathlib import Path

from conftest import LOG_LINE


def test_remember_writes_and_retrieve_reads_temp_vault(server, temp_vault: Path) -> None:
    assert server.remember("Resume Note", "Led a database migration.") == (
        "Saved to raw/resume-note.md"
    )

    note = (temp_vault / "raw" / "resume-note.md").read_text(encoding="utf-8")
    assert "Led a database migration." in note
    assert server.retrieve("raw/resume-note.md") == note


def test_remember_appends_log_line_in_temp_vault(server, temp_vault: Path) -> None:
    server.remember("Some Note", "Some fact.")

    lines = (temp_vault / "log.md").read_text(encoding="utf-8").splitlines()
    assert LOG_LINE.match(lines[-1])


def test_search_sees_marker_file_in_temp_vault(server, temp_vault: Path) -> None:
    assert server.search("needle") == "no"

    (temp_vault / "raw").mkdir()
    (temp_vault / "raw" / "marker.md").write_text("contains NEEDLE here", encoding="utf-8")

    assert server.search("Needle").startswith("raw/marker.md")


def test_tools_follow_vault_change_after_import(
    server, temp_vault: Path, tmp_path_factory, monkeypatch
) -> None:
    other = tmp_path_factory.mktemp("other-vault")
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(other))

    assert server.remember("Second Vault", "Second vault fact.") == (
        "Saved to raw/second-vault.md"
    )

    assert (other / "raw" / "second-vault.md").exists()
    assert not (temp_vault / "raw" / "second-vault.md").exists()
