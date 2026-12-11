"""CLI install/uninstall: config merge + backup + skill/template copy."""

from __future__ import annotations

from pathlib import Path
import json
import os


def test_install_writes_skills_and_config(
    temp_vault: Path, monkeypatch, tmp_path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0.1.0"\n')

    # Isolate the install target home; keep uv caches pointed at the real ones
    # so the inner `uv run` subprocess does not re-download everything.
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    orig_home = Path.home()
    monkeypatch.setenv("HOME", str(fake_home))
    monkeypatch.setenv("USERPROFILE", str(fake_home))
    for var, candidate in (
        ("UV_CACHE_DIR", orig_home / ".cache" / "uv"),
        ("UV_PYTHON_INSTALL_DIR", orig_home / ".local" / "share" / "uv" / "python"),
    ):
        if candidate.exists():
            monkeypatch.setenv(var, str(candidate))
    if os.environ.get("LOCALAPPDATA"):
        monkeypatch.setenv("LOCALAPPDATA", os.environ["LOCALAPPDATA"])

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


def test_prompt_scope_choices(monkeypatch) -> None:
    from md_memory_bridge.cli import _prompt_scope

    monkeypatch.setattr("builtins.input", lambda _prompt="": "2")
    assert _prompt_scope("global") == "project"

    monkeypatch.setattr("builtins.input", lambda _prompt="": "")
    assert _prompt_scope("global") == "global"
    assert _prompt_scope("project") == "project"

    monkeypatch.setattr("builtins.input", lambda _prompt="": "global")
    assert _prompt_scope("project") == "global"


def test_repo_checkout_detection(tmp_path: Path) -> None:
    from md_memory_bridge.cli import _is_repo_checkout

    repo = tmp_path / "repo"
    cli_file = repo / "src" / "md_memory_bridge" / "cli.py"
    cli_file.parent.mkdir(parents=True)
    (repo / "skills").mkdir()
    (repo / "pyproject.toml").write_text('[project]\nname = "x"\n')
    assert _is_repo_checkout(cli_file)

    installed = tmp_path / "site-packages" / "md_memory_bridge" / "cli.py"
    installed.parent.mkdir(parents=True)
    assert not _is_repo_checkout(installed)


def test_dev_checkout_global_command_uses_local_tree(tmp_path: Path) -> None:
    from md_memory_bridge import cli

    command = cli._mcp_command("global", tmp_path)
    assert command[:3] == ["uv", "run", "--directory"]
    assert command[-1] == "md-memory-bridge"


def test_installed_command_prefers_uvx(tmp_path: Path, monkeypatch) -> None:
    from md_memory_bridge import cli

    monkeypatch.setattr(cli, "_is_repo_checkout", lambda *a, **k: False)
    monkeypatch.setattr(
        cli.shutil, "which", lambda name: "C:/tools/uvx.exe" if name == "uvx" else None
    )
    assert cli._mcp_command("global", tmp_path) == ["uvx", "md-memory-bridge"]


def test_installed_command_falls_back_to_uv_tool_run(tmp_path: Path, monkeypatch) -> None:
    from md_memory_bridge import cli

    monkeypatch.setattr(cli, "_is_repo_checkout", lambda *a, **k: False)
    monkeypatch.setattr(
        cli.shutil, "which", lambda name: "C:/tools/uv.exe" if name == "uv" else None
    )
    assert cli._mcp_command("project", tmp_path) == [
        "uv",
        "tool",
        "run",
        "md-memory-bridge",
    ]


def test_installed_command_uses_launcher_pip_venv_without_uv(
    tmp_path: Path, monkeypatch
) -> None:
    from md_memory_bridge import cli

    monkeypatch.setattr(cli, "_is_repo_checkout", lambda *a, **k: False)
    monkeypatch.setattr(cli.shutil, "which", lambda _name: None)

    bin_dir = (
        tmp_path / ".cache" / "md-memory-bridge" / "venv"
        / ("Scripts" if os.name == "nt" else "bin")
    )
    bin_dir.mkdir(parents=True)
    exe_name = "md-memory-bridge.exe" if os.name == "nt" else "md-memory-bridge"
    exe = bin_dir / exe_name
    exe.write_text("", encoding="utf-8")
    monkeypatch.setattr(
        cli.sys, "executable", str(bin_dir / ("python.exe" if os.name == "nt" else "python"))
    )

    assert cli._mcp_command("global", tmp_path) == [str(exe)]


def test_prompt_scope_uninstall_verb(monkeypatch, capsys) -> None:
    from md_memory_bridge.cli import _prompt_scope

    monkeypatch.setattr("builtins.input", lambda _prompt="": "1")
    assert _prompt_scope("project", verb="Uninstall") == "global"
    assert "Uninstall memory-bridge where?" in capsys.readouterr().out


def test_interactive_false_without_stdin(monkeypatch) -> None:
    from md_memory_bridge import cli

    monkeypatch.setattr(cli.sys, "stdin", None)
    assert cli._interactive() is False


def test_copy_skills_backs_up_changed_file(tmp_path: Path, monkeypatch) -> None:
    from md_memory_bridge import cli

    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))

    cli._copy_skills("global", tmp_path)
    dst = home / ".agents" / "skills" / "remember" / "SKILL.md"
    dst.write_text("custom skill\n", encoding="utf-8")

    cli._copy_skills("global", tmp_path)

    backups = list(dst.parent.glob("SKILL.md.bak*"))
    assert backups and backups[0].read_text(encoding="utf-8") == "custom skill\n"
    assert dst.read_text(encoding="utf-8") != "custom skill\n"


def test_project_install_outside_checkout_skips_pyproject_guard(
    tmp_path: Path, monkeypatch
) -> None:
    from types import SimpleNamespace

    from md_memory_bridge import cli

    project = tmp_path / "proj"
    project.mkdir()  # no pyproject.toml: a plain user project
    vault = tmp_path / "vault"
    vault.mkdir()
    monkeypatch.chdir(project)
    monkeypatch.setattr(cli, "_is_repo_checkout", lambda *a, **k: False)

    rc = cli.cmd_install(
        SimpleNamespace(scope="project", vault_path=str(vault))
    )

    assert rc == 0
    data = json.loads((project / "opencode.json").read_text(encoding="utf-8"))
    assert data["mcp"]["servers"]["memory-bridge"]["command"] == [
        "uvx",
        "md-memory-bridge",
    ]


def _uninstall_project(tmp_path: Path, monkeypatch, *, vault_marker: bool = True):
    """Project dir + vault wired through a minimal opencode.json."""
    from types import SimpleNamespace

    from md_memory_bridge import cli

    project = tmp_path / "proj"
    project.mkdir(exist_ok=True)
    vault = tmp_path / "vault"
    vault.mkdir(exist_ok=True)
    if vault_marker:
        (vault / "index.md").write_text("# index\n", encoding="utf-8")
        (vault / "raw").mkdir(exist_ok=True)
    (project / "opencode.json").write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "memory-bridge": {
                            "environment": {"OBSIDIAN_VAULT_PATH": str(vault)}
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.chdir(project)
    return cli, SimpleNamespace, project, vault


def test_uninstall_keeps_vault_by_default(tmp_path: Path, monkeypatch, capsys) -> None:
    cli, ns, _project, vault = _uninstall_project(tmp_path, monkeypatch)
    monkeypatch.setattr(cli, "_interactive", lambda: False)

    rc = cli.cmd_uninstall(ns(scope="project", delete_vault=False))

    out = capsys.readouterr().out
    assert rc == 0
    assert vault.is_dir()
    assert str(vault) in out and "kept" in out


def test_uninstall_deletes_vault_on_typed_delete(
    tmp_path: Path, monkeypatch
) -> None:
    cli, ns, _project, vault = _uninstall_project(tmp_path, monkeypatch)
    monkeypatch.setattr(cli, "_interactive", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _prompt="": "delete")

    rc = cli.cmd_uninstall(ns(scope="project", delete_vault=False))

    assert rc == 0
    assert not vault.exists()


def test_uninstall_flag_deletes_vault_non_interactive(
    tmp_path: Path, monkeypatch
) -> None:
    cli, ns, _project, vault = _uninstall_project(tmp_path, monkeypatch)
    monkeypatch.setattr(cli, "_interactive", lambda: False)

    rc = cli.cmd_uninstall(ns(scope="project", delete_vault=True))

    assert rc == 0
    assert not vault.exists()


def test_uninstall_refuses_to_delete_non_vault_folder(
    tmp_path: Path, monkeypatch, capsys
) -> None:
    cli, ns, _project, vault = _uninstall_project(
        tmp_path, monkeypatch, vault_marker=False
    )
    monkeypatch.setattr(cli, "_interactive", lambda: True)
    monkeypatch.setattr("builtins.input", lambda _prompt="": "delete")

    rc = cli.cmd_uninstall(ns(scope="project", delete_vault=True))

    out = capsys.readouterr().out
    assert rc == 0
    assert vault.is_dir()
    assert "refused" in out
