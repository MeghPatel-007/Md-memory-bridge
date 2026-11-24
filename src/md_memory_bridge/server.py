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
VAULT_DIR = Path(os.getenv("OBSIDIAN_VAULT_PATH", DEFAULT_VAULT)).resolve()

mcp = MCPServer("memory-bridge")


def _now_local() -> datetime:
    return datetime.now()


def _safe_path(rel_path: str) -> Path:
    cleaned = rel_path.strip().lstrip("/\\")
    target = (VAULT_DIR / cleaned).resolve()
    if target != VAULT_DIR and VAULT_DIR not in target.parents:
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


def _append_log(topic: str, rel_path: str) -> None:
    log_path = VAULT_DIR / "log.md"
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
    target = _safe_path(target_rel)
    target.parent.mkdir(parents=True, exist_ok=True)

    block = f"\n---\n{content.strip()}\n"
    if not target.exists():
        target.write_text(f"# {target.stem}\n", encoding="utf-8")
    with target.open("a", encoding="utf-8") as fh:
        fh.write(block)

    _append_log(topic, target.relative_to(VAULT_DIR).as_posix())
    return f"Saved to {target.relative_to(VAULT_DIR)}"


@mcp.tool()
def retrieve(rel_path: str) -> str:
    """Read a content .md file and return its data only (no dates)."""
    target = _safe_path(rel_path)
    if not target.exists():
        return f"Not found: {rel_path}"
    return target.read_text(encoding="utf-8")


@mcp.tool()
def search(query: str) -> str:
    """Yes/no presence check: does query appear in any vault .md file?"""
    q = query.strip().lower()
    if not q:
        return "no"
    if not VAULT_DIR.exists():
        return "no"
    for md_file in sorted(VAULT_DIR.rglob("*.md")):
        try:
            text = md_file.read_text(encoding="utf-8").lower()
        except OSError:
            continue
        if q in text:
            return "yes"
    return "no"


if __name__ == "__main__":
    mcp.run()
