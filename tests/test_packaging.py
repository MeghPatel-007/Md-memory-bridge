"""Static packaging checks: skills, skills.sh catalog, OpenCode wiring, README.

No network. Frontmatter is parsed with plain string handling so the tests do not
need a YAML dependency.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("remember", "retrieve", "search")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _frontmatter(text: str) -> tuple[dict[str, str], dict[str, str], str]:
    """Return (top-level fields, metadata fields, body) from YAML frontmatter."""
    lines = text.splitlines()
    assert lines and lines[0].strip() == "---", "SKILL.md must start with ---"
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:  # pragma: no cover - assertion path
        pytest.fail("SKILL.md frontmatter is not closed with ---")

    fields: dict[str, str] = {}
    metadata: dict[str, str] = {}
    in_metadata = False
    for raw in lines[1:end]:
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] not in " \t" and ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            in_metadata = key == "metadata"
            if not in_metadata:
                fields[key] = value.strip().strip("\"'")
        elif in_metadata and ":" in line:
            key, _, value = line.strip().partition(":")
            metadata[key.strip()] = value.strip().strip("\"'")

    return fields, metadata, "\n".join(lines[end + 1 :])


@pytest.mark.parametrize("skill", SKILLS)
def test_skill_file_frontmatter_and_tool(skill: str) -> None:
    path = ROOT / "skills" / skill / "SKILL.md"
    assert path.is_file(), f"missing {path}"

    fields, metadata, body = _frontmatter(path.read_text(encoding="utf-8"))

    name = fields.get("name", "")
    assert name == skill
    assert len(name) <= 64
    assert NAME_RE.fullmatch(name), f"invalid skill name: {name!r}"

    description = fields.get("description", "")
    assert 1 <= len(description) <= 1024

    assert "author" in metadata and metadata["author"]
    assert "version" in metadata and metadata["version"]

    assert skill in body, f"{path} body does not name the `{skill}` MCP tool"


def test_skills_catalog(tmp_path: Path) -> None:
    path = ROOT / "skills.sh.json"
    assert path.is_file(), "missing skills.sh.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)

    allowed = {"$schema", "schema", "notGrouped", "groupings", "paths"}
    assert set(data) <= allowed, f"unexpected keys: {set(data) - allowed}"

    if "notGrouped" in data:
        assert data["notGrouped"] in {"top", "bottom"}

    groupings = data.get("groupings")
    assert isinstance(groupings, list) and groupings, "groupings must be a non-empty list"

    grouped: set[str] = set()
    for group in groupings:
        assert isinstance(group.get("title"), str) and group["title"].strip()
        skills = group.get("skills")
        assert isinstance(skills, list), "each grouping needs a skills list"
        grouped.update(skills)

    assert grouped == set(SKILLS)


def test_opencode_config() -> None:
    path = ROOT / "opencode.json"
    assert path.is_file(), "missing opencode.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    assert "./skills" in data.get("skills", [])

    server = data["mcp"]["servers"]["memory-bridge"]
    assert server.get("type") == "local"

    command = server.get("command", [])
    assert isinstance(command, list)
    joined = " ".join(command)
    assert "uv" in command and "run" in command and "md-memory-bridge" in command, joined

    environment = server.get("environment", {})
    assert environment.get("OBSIDIAN_VAULT_PATH"), "OBSIDIAN_VAULT_PATH not set"


def test_readme_documents_skills() -> None:
    path = ROOT / "README.md"
    assert path.is_file(), "missing README.md"
    text = path.read_text(encoding="utf-8")
    for needle in ("remember", "retrieve", "search", "OBSIDIAN_VAULT_PATH", "npx skills add"):
        assert needle in text, f"README.md does not mention {needle!r}"
