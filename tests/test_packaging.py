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
        elif line[0] in " \t" and in_metadata and ":" in line:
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

    assert f"`{skill}`" in body, f"{path} body does not reference the `{skill}` MCP tool"


def test_skills_catalog() -> None:
    path = ROOT / "skills.sh.json"
    assert path.is_file(), "missing skills.sh.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)

    # Offline subset of https://skills.sh/schemas/skills.sh.schema.json.
    allowed = {"$schema", "schema", "notGrouped", "groupings", "paths"}
    assert set(data) <= allowed, f"unexpected keys: {set(data) - allowed}"
    for key in ("$schema", "schema"):
        schema_uri = data.get(key)
        if schema_uri is not None:
            assert isinstance(schema_uri, str) and re.match(r"^https?://\S+$", schema_uri)

    if "notGrouped" in data:
        assert data["notGrouped"] in {"top", "bottom"}

    groupings = data.get("groupings")
    paths = data.get("paths")
    assert groupings is not None or paths is not None
    if paths is not None:
        assert isinstance(paths, list) and len(paths) >= 1
        assert all(isinstance(path, str) for path in paths)
        assert len(paths) == len(set(paths))
        assert all(isinstance(path, str) and re.fullmatch(r"\./[^\\]+", path) for path in paths)

    grouped: set[str] = set()
    if groupings is not None:
        assert isinstance(groupings, list) and 1 <= len(groupings) <= 50
        for group in groupings:
            assert isinstance(group, dict) and set(group) <= {"title", "description", "skills"}
            assert "title" in group and "skills" in group
            title = group.get("title")
            assert isinstance(title, str) and 1 <= len(title) <= 120
            if "description" in group:
                assert isinstance(group["description"], str) and len(group["description"]) <= 500
            skills = group.get("skills")
            assert isinstance(skills, list) and 1 <= len(skills) <= 500
            assert all(isinstance(skill, str) for skill in skills)
            assert all(isinstance(skill, str) and 1 <= len(skill) <= 120 for skill in skills)
            grouped.update(skills)

    if groupings is not None:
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


def test_bundled_assets_match_repo_copies() -> None:
    """Wheel assets must stay identical to the canonical repo skills/templates."""
    assets = ROOT / "src" / "md_memory_bridge" / "assets"
    for skill in SKILLS:
        bundled = assets / "skills" / skill / "SKILL.md"
        assert bundled.is_file(), f"missing bundled skill asset: {bundled}"
        assert bundled.read_bytes() == (ROOT / "skills" / skill / "SKILL.md").read_bytes()
    bundled_templates = {p.name for p in (assets / "templates").glob("*.md")}
    repo_templates = {p.name for p in (ROOT / "templates").glob("*.md")}
    assert bundled_templates == repo_templates
    for name in repo_templates:
        assert (assets / "templates" / name).read_bytes() == (
            ROOT / "templates" / name
        ).read_bytes()


def test_npm_wrapper_packaging() -> None:
    wrapper = ROOT / "npm-wrapper"
    data = json.loads((wrapper / "package.json").read_text(encoding="utf-8"))
    assert data["name"] == "md-memory-bridge"
    assert data["bin"]["md-memory-bridge"] == "bin/md-memory-bridge.js"

    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    py_version = re.search(r'^version = "([^"]+)"', pyproject, re.MULTILINE)
    assert py_version and data["version"] == py_version.group(1)

    launcher = (wrapper / "bin" / "md-memory-bridge.js").read_text(encoding="utf-8")
    for needle in (
        "uvx",
        "Download and install uv",
        "Use Python/pip instead",
        "MD_MEMORY_BRIDGE_LAUNCHER",
        ">= 3.14",
    ):
        assert needle in launcher, f"launcher missing {needle!r}"


def test_server_json_registry_manifest() -> None:
    manifest = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+", manifest["name"])
    assert 1 <= len(manifest["description"]) <= 100

    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    py_version = re.search(r'^version = "([^"]+)"', pyproject, re.MULTILINE)
    assert py_version and manifest["version"] == py_version.group(1)

    packages = {p["registryType"]: p for p in manifest["packages"]}
    assert set(packages) == {"pypi", "npm"}
    for package in packages.values():
        assert package["identifier"] == "md-memory-bridge"
        assert package["transport"] == {"type": "stdio"}
        env = {e["name"]: e for e in package["environmentVariables"]}
        assert env["OBSIDIAN_VAULT_PATH"]["isRequired"] is True

    assert manifest["repository"]["source"] == "github"


def test_glama_claim_file() -> None:
    glama = json.loads((ROOT / "glama.json").read_text(encoding="utf-8"))
    assert glama["$schema"] == "https://glama.ai/mcp/schemas/server.json"
    assert glama["maintainers"] == ["MeghPatel-007"]
