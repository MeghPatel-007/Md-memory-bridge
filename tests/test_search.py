"""search tool: compact `path — hint` hits across raw/ and wiki/, safely."""

from __future__ import annotations

from pathlib import Path

import pytest


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_search_returns_path_with_hint(server, temp_vault: Path) -> None:
    _write(
        temp_vault / "raw" / "medsupply.md",
        "# MedSupply\n\nSession ID: ses_1\n\nHardened the production routes.\n",
    )

    result = server.search("production routes")

    assert result.startswith("raw/medsupply.md — ")
    assert "Hardened the production routes." in result


def test_search_prefers_keywords_line(server, temp_vault: Path) -> None:
    _write(
        temp_vault / "wiki" / "dbms.md",
        "# DBMS\n\nKeywords: dbms, normalization, 3nf\n\nStudied normalization.\n",
    )

    assert server.search("normalization") == "wiki/dbms.md — Keywords: dbms, normalization, 3nf"


def test_search_finds_keyword_at_any_depth(server, temp_vault: Path) -> None:
    _write(temp_vault / "wiki" / "studies" / "dbms" / "notes.md", "normalization forms")

    assert server.search("normalization").startswith("wiki/studies/dbms/notes.md")


def test_search_returns_no_when_keyword_absent(server, temp_vault: Path) -> None:
    _write(temp_vault / "raw" / "note.md", "# Note\n\nLed a database migration.\n")

    assert server.search("kubernetes") == "no"


def test_search_is_case_insensitive(server, temp_vault: Path) -> None:
    _write(temp_vault / "raw" / "note.md", "# Note\n\nWorked at ACME Corp.\n")

    assert server.search("acme").startswith("raw/note.md")
    assert server.search("AcMe").startswith("raw/note.md")


def test_search_lists_multiple_files(server, temp_vault: Path) -> None:
    _write(temp_vault / "raw" / "a.md", "# A\n\nRedis caching.\n")
    _write(temp_vault / "wiki" / "b.md", "# B\n\nRedis queues.\n")

    result = server.search("redis")

    assert len(result.splitlines()) == 2
    assert "raw/a.md" in result and "wiki/b.md" in result


def test_search_caps_long_result_sets(server, temp_vault: Path) -> None:
    for i in range(20):
        _write(temp_vault / "raw" / f"note-{i}.md", "# Note\n\nshared term\n")

    result = server.search("shared term")

    assert result.splitlines()[-1] == "…and 5 more"


@pytest.mark.parametrize("query", ["", "   ", "\t\n"])
def test_search_empty_query_returns_no(server, temp_vault: Path, query: str) -> None:
    _write(temp_vault / "raw" / "note.md", "# Note\n\nanything at all\n")

    assert server.search(query) == "no"


def test_search_missing_vault_returns_no(
    server, temp_vault: Path, tmp_path_factory, monkeypatch
) -> None:
    missing = tmp_path_factory.mktemp("gone") / "does-not-exist"
    monkeypatch.setenv("OBSIDIAN_VAULT_PATH", str(missing))

    assert server.search("resume") == "no"


def test_search_ignores_catalog_log_and_templates(server, temp_vault: Path) -> None:
    _write(temp_vault / "index.md", "# index\n\nCatalog-only phrase\n")
    _write(temp_vault / "log.md", "Log-only phrase\n")
    _write(temp_vault / "templates" / "schema.md", "Template-only phrase\n")

    assert server.search("catalog-only") == "no"
    assert server.search("log-only") == "no"
    assert server.search("template-only") == "no"


def test_search_finds_term_deep_in_body(server, temp_vault: Path) -> None:
    body = "# Deep\n\n" + ("filler line\n" * 50) + "needle-in-deep-body\n"
    _write(temp_vault / "raw" / "deep.md", body)

    result = server.search("needle-in-deep-body")

    assert result.startswith("raw/deep.md")


def test_search_multiline_query_matches_across_lines(server, temp_vault: Path) -> None:
    _write(temp_vault / "raw" / "span.md", "# Span\n\nalpha\nbeta\n")

    assert server.search("alpha\nbeta").startswith("raw/span.md")
