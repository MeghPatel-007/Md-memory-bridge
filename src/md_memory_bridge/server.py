"""Memory Bridge MCP server (mcp 2.x).

Three tools:
- remember: save conversation context to the vault + append to log.md.
- retrieve: read a content .md file and return data only (no dates).
- search: yes/no presence check across vault .md files.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import List

from mcp.server.mcpserver import MCPServer

DEFAULT_VAULT = r"C:\Users\meghp\Documents\Obsidian Vault"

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


def _topic_folder(topic: str) -> str:
    t = topic.strip().lower()
    resume_topics = {"resume", "career", "bio", "education", "skills", "project"}
    if t in resume_topics:
        return "resume.md"
    return f"{t}/{t}.md"


def _update_index(vault: Path, rel_path: str, content: str) -> None:
    """Add the page link and a short content summary to index.md once."""
    if rel_path in {"index.md", "log.md"}:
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
    """Save conversation context to the vault.

    topic: conversation topic (resume, os, dbms, study, daily life, work, scheduling, or custom).
    content: the data to store (dates are NOT stored inside content files).
    rel_path: optional explicit vault-relative path; otherwise derived from topic.
    """
    target_rel = rel_path or _topic_folder(topic)
    vault = _vault_dir()
    target = _safe_path(target_rel, vault)
    relative_path = target.relative_to(vault).as_posix()
    if relative_path in {"index.md", "log.md"}:
        raise ValueError(f"Cannot remember into reserved file: {relative_path}")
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
    """Read a content .md file and return its data only (no dates)."""
    vault = _vault_dir()
    target = _safe_path(rel_path, vault)
    if target == vault / "log.md":
        raise ValueError("Cannot retrieve log.md; retrieve content notes only.")
    if not target.exists():
        return f"Not found: {rel_path}"
    return target.read_text(encoding="utf-8")


@mcp.tool()
def search(query: str) -> str:
    """Yes/no presence check: does query appear in any vault .md file?"""
    q = query.strip().lower()
    if not q:
        return "no"
    vault = _vault_dir()
    if not vault.exists():
        return "no"
    for md_file in sorted(vault.rglob("*.md")):
        if md_file.name.lower() in {"index.md", "log.md"}:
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
