"""Memory Bridge MCP server (mcp 2.x).

Three tools:
- remember: save conversation context to the vault + append to log.md.
- retrieve: read a content .md file and return data only (no dates).
- search: yes/no presence check across vault wiki .md files.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import List

from mcp.server.mcpserver import MCPServer

DEFAULT_VAULT = r"C:\Users\meghp\Documents\Obsidian Vault"

# Server-managed files: never written through `remember`, never searched.
RESERVED_FILES = {"index.md", "log.md"}

# Schema and helper files that live at the vault root. They are rules, not
# knowledge, so `remember` must not write to them and `search` must not match them.
SCHEMA_ROOT_FILES = {"agents.md", "lint.md", "readme.md"}

# Top-level folders that are not part of the wiki layer.
NON_WIKI_DIRS = {"raw", "templates", ".obsidian", ".trash"}

mcp = MCPServer("memory-bridge")


def _now_local() -> datetime:
    return datetime.now()


def _vault_dir() -> Path:
    """Resolve the vault root on every call so tests can inject a temp vault."""
    return Path(os.getenv("OBSIDIAN_VAULT_PATH", DEFAULT_VAULT)).resolve()


def _safe_path(rel_path: str, vault: Path) -> Path:
    cleaned = rel_path.strip().lstrip("/\\")
    target = (vault / cleaned).resolve()
    if target != vault and vault not in target.parents:
        raise ValueError("Access denied: path must stay inside OBSIDIAN_VAULT_PATH.")
    if target.suffix.lower() != ".md":
        raise ValueError("Only .md Markdown files are supported.")
    return target


def _is_wiki_path(rel_posix: str) -> bool:
    """True if a vault-relative path belongs to the wiki layer.

    False for server-managed files (index.md, log.md), root schema files
    (AGENTS.md, LINT.md, README.md), and anything under raw/, templates/,
    .obsidian/, or .trash/.
    """
    parts = Path(rel_posix).parts
    if not parts:
        return False
    if len(parts) == 1:
        name = parts[0].lower()
        return name not in RESERVED_FILES and name not in SCHEMA_ROOT_FILES
    return parts[0].lower() not in NON_WIKI_DIRS


def _topic_folder(topic: str) -> str:
    t = topic.strip().lower()
    resume_topics = {"resume", "career", "bio", "education", "skills", "project"}
    if t in resume_topics:
        return "resume.md"
    return f"{t}/{t}.md"


def _update_index(vault: Path, rel_path: str, content: str) -> None:
    """Add the page link and a short content summary to index.md once."""
    if rel_path in RESERVED_FILES:
        return
    index_path = vault / "index.md"
    if not index_path.exists():
        index_path.write_text("# index\n", encoding="utf-8")
    link = rel_path.removesuffix(".md")
    summary = next((" ".join(line.split()) for line in content.splitlines() if line.strip()), "")
    summary = summary[:100]
    wikilink = f"[[{link}]]"
    alias_prefix = f"[[{link}|"
    lines = index_path.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if line.lstrip().startswith("- ") and (wikilink in line or alias_prefix in line):
            closing_brackets = line.find("]]", line.find("[["))
            if closing_brackets != -1:
                lines[index] = f"{line[: closing_brackets + 2]} — {summary}"
                break
    else:
        lines.append(f"- {wikilink} — {summary}")
    index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _append_log(vault: Path, topic: str, rel_path: str) -> None:
    log_path = vault / "log.md"
    now = _now_local()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    entry = f"## [{date_str}] remember | {topic} | {rel_path} | {time_str}\n"
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(entry)


@mcp.tool()
def remember(topic: str, content: str, rel_path: str | None = None) -> str:
    """Append a note to the Obsidian wiki vault. Append-only: it cannot edit or delete.

        Make one call per topic. Check index.md first (via retrieve) to reuse an
        existing topic and to avoid duplicating an entity.

        Args:
            topic: Lowercase kebab-case topic. resume, career, bio, education, skills
                and project all write to resume.md. Any other topic writes to
                <topic>/<topic>.md (for example os, dbms, study, work, scheduling,
                daily-life, decisions, ideas).
            content: The note text, written in neutral third person.
                - The first line must be a plain sentence of at most 100 characters,
                not a heading. The server copies it into index.md as the summary.
                - Use ## headings for entries.
                - Do not include an H1 heading, a line that is only ---, YAML
                frontmatter, or save-time dates. The server writes dates to log.md.
            rel_path: Leave unset. Overrides the destination path and is only for an
                explicit user request.

        Returns:
            "Saved to <vault-relative path>".

        Raises:
            ValueError for index.md, log.md, AGENTS.md, LINT.md, README.md, anything
            under raw/, templates/, .obsidian/ or .trash/, paths outside the vault,
            and non-.md paths.

        Side effects: appends a --- separator and the content to the page (creating
        it with a "# <topic>" title if new), replaces that page's summary line in
        index.md, and appends a dated entry to log.md.
    """
    target_rel = rel_path or _topic_folder(topic)
    vault = _vault_dir()
    target = _safe_path(target_rel, vault)
    relative_path = target.relative_to(vault).as_posix()
    if relative_path in RESERVED_FILES:
        raise ValueError(f"Cannot remember into reserved file: {relative_path}")
    if not _is_wiki_path(relative_path):
        raise ValueError(
            f"Cannot remember into protected path: {relative_path}. "
            "Schema files and raw/, templates/ are read-only."
        )
    target.parent.mkdir(parents=True, exist_ok=True)

    clean_content = content.strip()
    block = f"\n---\n{clean_content}\n"
    if not target.exists():
        target.write_text(f"# {target.stem}\n", encoding="utf-8")
    with target.open("a", encoding="utf-8") as fh:
        fh.write(block)

    _update_index(vault, relative_path, clean_content)
    _append_log(vault, topic, relative_path)
    return f"Saved to {relative_path}"


@mcp.tool()
def retrieve(rel_path: str) -> str:
    """Read one Markdown file from the vault and return its full text.

    Read index.md to list every page with a one-line summary and to find valid
    [[wikilink]] targets. Read a page to see its notes. On a page, blocks are
    separated by --- lines and later blocks are newer, so they supersede earlier ones.

    Args:
        rel_path: Vault-relative .md path with forward slashes, for example
            "index.md", "resume.md" or "dbms/dbms.md".

    Returns:
        The file text, or "Not found: <rel_path>" if it does not exist. A missing
        file is not an error.

    Raises:
        ValueError for log.md, paths outside the vault, and non-.md paths.
    """
    vault = _vault_dir()
    target = _safe_path(rel_path, vault)
    if target == vault / "log.md":
        raise ValueError("Cannot retrieve log.md; retrieve content notes only.")
    if not target.exists():
        return f"Not found: {rel_path}"
    return target.read_text(encoding="utf-8")


@mcp.tool()
def search(query: str) -> str:
    """Check whether text appears in any wiki page. Returns only "yes" or "no".

    Case-insensitive substring match. It never says which page matched, so after
    a "yes", call retrieve (index.md first) to find it. Use it before saving to
    test whether an entity or keyword is already stored. It skips index.md,
    log.md, AGENTS.md, LINT.md, README.md, and anything under raw/, templates/,
    .obsidian/ and .trash/.

    Args:
        query: A specific term, such as an entity name or keyword, not a full
            sentence. An empty query returns "no".

    Returns:
        "yes" or "no".
    """
    q = query.strip().lower()
    if not q:
        return "no"
    vault = _vault_dir()
    if not vault.exists():
        return "no"
    for md_file in sorted(vault.rglob("*.md")):
        if not _is_wiki_path(md_file.relative_to(vault).as_posix()):
            continue
        try:
            text = md_file.read_text(encoding="utf-8").lower()
        except OSError:
            continue
        if q in text:
            return "yes"
    return "no"


if __name__ == "__main__":
    mcp.run()
