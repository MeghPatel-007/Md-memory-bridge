"""search tool: yes/no keyword presence across the vault, safely."""

from __future__ import annotations

from pathlib import Path

import pytest


def test_search_finds_keyword_at_any_depth(server, temp_vault: Path) -> None:
    nested = temp_vault / "studies" / "dbms" / "notes"
    nested.mkdir(parents=True)
    (nested / "deep.md").write_text("normalization forms", encoding="utf-8")

    assert server.search("normalization") == "yes"


def test_search_returns_no_when_keyword_absent(server, temp_vault: Path) -> None:
    (temp_vault / "resume.md").write_text("Led a database migration.", encoding="utf-8")

    assert server.search("kubernetes") == "no"


def test_search_is_case_insensitive(server, temp_vault: Path) -> None:
    (temp_vault / "resume.md").write_text("Worked at ACME Corp.", encoding="utf-8")

    assert server.search("acme") == "yes"
    assert server.search("AcMe") == "yes"


@pytest.mark.parametrize("query", ["", "   ", "\t\n"])
def test_search_empty_query_returns_no(server, temp_vault: Path, query: str) -> None:
    (temp_vault / "resume.md").write_text("anything at all", encoding="utf-8")

    assert server.search(query) == "no"


def test_search_missing_vault_returns_no(
    server, temp_vault: Path, tmp_path_factory, monkeypatch
) -> None:
    missing = tmp_path_factory.mktemp("gone") / "does-not-exist"
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(missing))

    assert server.search("resume") == "no"


def test_search_ignores_catalog_and_log(server, temp_vault: Path) -> None:
    (temp_vault / "index.md").write_text("Catalog-only phrase", encoding="utf-8")
    (temp_vault / "log.md").write_text("Log-only phrase", encoding="utf-8")

    assert server.search("catalog-only") == "no"
    assert server.search("log-only") == "no"
