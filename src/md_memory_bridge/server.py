"""Memory Bridge MCP server (mcp 2.x).

Three tools:
- remember: capture one session into raw/<slug>.md and update index.md + log.md.
- retrieve: read a content .md file from raw/, wiki/, or an older root note.
- search: yes/no presence check across raw/ and wiki/.
"""

from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

from mcp.server.mcpserver import MCPServer

DEFAULT_VAULT = r"C:\Users\meghp\Documents\Obsidian Vault"

# Server-managed root files: never written through `remember`, never searched.
RESERVED_FILES = {"index.md", "log.md"}

# Content folders. `raw/` is the locked, immutable session layer; `wiki/` is the
# agent-maintained merged layer. `remember` writes only to `raw/`.
CONTENT_DIRS = {"raw", "wiki"}

# Templates and hidden folders are not content: `retrieve` skips them and
# `search` never sees them.
SKIP_DIRS = {"templates", "template", ".obsidian", ".trash"}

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


def _relative(vault: Path, target: Path) -> str:
    return target.relative_to(vault).as_posix()


SLUG_LIMIT = 100


def _slug(text: str) -> str:
    """Turn a readable title into a safe lowercase-kebab file name."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    slug = slug[:SLUG_LIMIT].rstrip("-")
    return slug or "session"


def _is_search_target(rel_posix: str) -> bool:
    parts = Path(rel_posix).parts
    return len(parts) > 1 and parts[0].lower() in CONTENT_DIRS


def _is_retrievable(rel_posix: str) -> bool:
    parts = Path(rel_posix).parts
    if not parts:
        return False
    if len(parts) == 1:
        return parts[0].lower() != "log.md"
    return parts[0].lower() not in SKIP_DIRS


def _unique_target(vault: Path, folder: str, slug: str) -> Path:
    """Return a free <folder>/<slug>.md path, adding a number if it exists."""
    base = vault / folder
    candidate = base / f"{slug}.md"
    n = 2
    while candidate.exists():
        candidate = base / f"{slug}-{n}.md"
        n += 1
    return candidate


def _update_index(vault: Path, rel_path: str, summary: str) -> None:
    """Add the page link and a short summary to index.md once."""
    if rel_path in RESERVED_FILES:
        return
    index_path = vault / "index.md"
    if not index_path.exists():
        index_path.write_text("# index\n", encoding="utf-8")
    link = rel_path.removesuffix(".md")
    summary = " ".join(summary.split())[:100]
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


def _append_log(vault: Path, session: str, rel_path: str) -> None:
    log_path = vault / "log.md"
    now = _now_local()
    entry = f"## [{now:%Y-%m-%d}] remember | {session} | {rel_path} | {now:%H:%M:%S}\n"
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(entry)


@mcp.tool()
def remember(session: str, content: str, session_id: str = "") -> str:
    """Capture one session as a free-form Markdown file in the locked raw/ layer.

        Create a new note under raw/. This is append-only and immutable: an
        existing file is never edited or deleted. When the title repeats, a
        numbered suffix is added (raw/same-title.md, raw/same-title-2.md, ...).
        The header is a readable title plus an optional session ID; the body is
        free-form with no fixed sections.

        Args:
            session: Readable session title, such as "Create Remember Skill".
                The server turns it into `raw/<title-slug>.md`.
            content: The free-form Markdown body. No template. The first
                non-empty line is copied into index.md as the page summary, so
                make it a standalone sentence.
            session_id: Optional harness session ID, written as a header field.

        Returns:
            "Saved to <vault-relative path>".

        Side effects: creates the raw file, adds or replaces its line in
        index.md, and appends a dated entry to log.md.
    """
    vault = _vault_dir()
    title = " ".join(session.split()) or "session"
    slug = _slug(title)
    target = _unique_target(vault, "raw", slug)
    target.parent.mkdir(parents=True, exist_ok=True)

    header = f"# {title}\n"
    if session_id.strip():
        header += f"\nSession ID: {session_id.strip()}\n"
    body = content.strip()
    target.write_text(f"{header}\n{body}\n", encoding="utf-8")

    relative = _relative(vault, target)
    summary = next(
        (" ".join(line.split()) for line in body.splitlines() if line.strip()),
        title,
    )
    try:
        _update_index(vault, relative, summary)
        _append_log(vault, title, relative)
    except (OSError, UnicodeError) as exc:
        raise RuntimeError(
            f"Saved to {relative}, but catalog update failed: {exc}"
        ) from exc
    return f"Saved to {relative}"


@mcp.tool()
def retrieve(rel_path: str) -> str:
    """Read one Markdown file from the vault and return its full text.

    Use it on index.md to list every note with a one-line summary, on a raw/
    session file to replay a past session, or on a wiki/ topic page. Notes carry
    no save dates; dates live in log.md, which this tool refuses.

    Args:
        rel_path: Vault-relative .md path with forward slashes, for example
            "index.md", "raw/create-remember-skill.md", or "wiki/dbms.md".

    Returns:
        The file text, or "Not found: <rel_path>" if it does not exist. A missing
        file is not an error.

    Raises:
        ValueError for log.md, templates/ or hidden folders, paths outside the
        vault, and non-.md paths.
    """
    vault = _vault_dir()
    target = _safe_path(rel_path, vault)
    relative = _relative(vault, target)
    if relative.lower() == "log.md":
        raise ValueError("Cannot retrieve log.md; retrieve content notes only.")
    if not _is_retrievable(relative):
        raise ValueError(f"Cannot retrieve schema or hidden path: {relative}")
    if not target.exists():
        return f"Not found: {rel_path}"
    return target.read_text(encoding="utf-8")


SEARCH_LIMIT = 15
HINT_LIMIT = 120


def _hint(text: str) -> str:
    """Return the cheapest line that tells an agent what the file is about.

    A `Keywords:` line is preferred, so `search` reads two lines instead of a
    whole topic page. Otherwise the first non-heading line is used.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:4]:
        if line.lower().startswith("keywords:"):
            return line[:HINT_LIMIT]
    for line in lines:
        if line.startswith("#") or line.lower().startswith("session id:"):
            continue
        return " ".join(line.split())[:HINT_LIMIT]
    return ""


def _scan(md_file: Path, q: str) -> tuple[bool, str]:
    """Return (matched, hint) streaming lines instead of loading the whole file.

    Stops early once matched and the hint is settled: a Keywords line inside
    the first four non-empty lines wins, otherwise the first content line.
    Multi-line queries fall back to a full-text check.
    """
    if "\n" in q:
        text = md_file.read_text(encoding="utf-8")
        return q in text.lower(), _hint(text)

    keywords = ""
    first_content = ""
    nonempty = 0
    matched = False
    with md_file.open(encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line:
                nonempty += 1
                if nonempty <= 4 and not keywords and line.lower().startswith("keywords:"):
                    keywords = line[:HINT_LIMIT]
                if (
                    not first_content
                    and not line.startswith("#")
                    and not line.lower().startswith("session id:")
                ):
                    first_content = " ".join(line.split())[:HINT_LIMIT]
            if not matched and q in raw.lower():
                matched = True
            if matched and (keywords or (first_content and nonempty > 4)):
                break
    return matched, keywords or first_content


@mcp.tool()
def search(query: str) -> str:
    """Find which raw/ or wiki/ notes mention a term, cheapest hint first.

    Case-insensitive substring match. Returns one line per matching file:
    `path — hint`, where hint is that file's `Keywords:` line when it has one.
    The agent can then call retrieve on the path directly. It skips index.md,
    log.md, templates/, and hidden folders.

    Args:
        query: A specific term, such as an entity name or keyword, not a full
            sentence. An empty query returns "no".

    Returns:
        Up to 15 `path — hint` lines, then `…and N more` if there are more.
        "no" when nothing matches.
    """
    q = query.strip().lower()
    if not q:
        return "no"
    vault = _vault_dir()
    if not vault.exists():
        return "no"

    hits: list[str] = []
    for md_file in sorted(vault.rglob("*.md")):
        relative = _relative(vault, md_file)
        if not _is_search_target(relative):
            continue
        try:
            matched, hint = _scan(md_file, q)
        except (OSError, UnicodeError):
            continue
        if matched:
            hits.append(f"{relative} — {hint}" if hint else relative)

    if not hits:
        return "no"
    extra = len(hits) - SEARCH_LIMIT
    if extra > 0:
        return "\n".join([*hits[:SEARCH_LIMIT], f"…and {extra} more"])
    return "\n".join(hits)


if __name__ == "__main__":
    mcp.run()
