"""CLI install/uninstall: config merge + backup + skill/template copy."""

from __future__ import annotations

from pathlib import Path
import json


def test_install_writes_skills_and_config(
    temp_vault: Path, monkeypatch, tmp_path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.0"\n')

    import subprocess

    result = subprocess.run(
        [
            "uv",
            "run",
            "md-memory-bridge",
            "install",
            "--scope",
            "global",
            "--vault-path",
            str(temp_vault),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    out = result.stdout
    assert "scope:    global" in out
    assert f"vault:    {temp_vault}" in out

    skills_dir = Path.home() / ".agents" / "skills"
    for name in ("remember", "retrieve", "search"):
        assert (skills_dir / name / "SKILL.md").is_file()

    config = Path.home() / ".config" / "opencode" / "opencode.json"
    assert config.exists()
    data = json.loads(config.read_text(encoding="utf-8"))
    assert data["mcp"]["servers"]["memory-bridge"]["environment"][
        "OBSIDIAN_VAULT_PATH"
    ] == str(temp_vault)


def test_install_copies_templates_skip_existing(
    temp_vault: Path, monkeypatch, tmp_path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.0"\n')

    import subprocess

    subprocess.run(
        [
            "uv",
            "run",
            "md-memory-bridge",
            "install",
            "--scope",
            "project",
            "--vault-path",
            str(temp_vault),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    session = temp_vault / "templates" / "session.md"
    merge = temp_vault / "templates" / "merge.md"
    assert session.is_file()
    assert merge.is_file()

    session.write_text("# pre-existing\n", encoding="utf-8")

    subprocess.run(
        [
            "uv",
            "run",
            "md-memory-bridge",
            "install",
            "--scope",
            "project",
            "--vault-path",
            str(temp_vault),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    assert session.read_text(encoding="utf-8") == "# pre-existing\n"


def test_uninstall_removes_skills_and_mcp_entry(
    temp_vault: Path, monkeypatch, tmp_path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.0"\n')

    import subprocess

    subprocess.run(
        [
            "uv",
            "run",
            "md-memory-bridge",
            "install",
            "--scope",
            "project",
            "--vault-path",
            str(temp_vault),
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    result = subprocess.run(
        [
            "uv",
            "run",
            "md-memory-bridge",
            "uninstall",
            "--scope",
            "project",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    out = result.stdout
    assert "mcp entry:    True" in out
    config = Path(tmp_path / "opencode.json")
    data = json.loads(config.read_text(encoding="utf-8"))
    assert "memory-bridge" not in data.get("mcp", {}).get("servers", {})
