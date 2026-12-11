"""Installer and uninstaller for md-memory-bridge.

Runs as `md-memory-bridge install` / `md-memory-bridge uninstall`.

Copies skills, merges MCP config (with backup + print), copies templates into the
vault (skip existing). One scope for both skills and MCP: global or project.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from importlib.resources import files
from pathlib import Path

SKILL_NAMES = ("remember", "retrieve", "search")


def _backup(path: Path) -> Path | None:
    """Back up path as path.bakN if it exists. Returns backup path or None."""
    if not path.exists():
        return None
    backup = path.with_name(path.name + ".bak")
    n = 1
    while backup.exists():
        backup = path.with_name(f"{path.name}.bak{n}")
        n += 1
    shutil.copy2(path, backup)
    return backup


def _config_path(scope: str, cwd: Path) -> Path:
    if scope == "global":
        return Path.home() / ".config" / "opencode" / "opencode.json"
    return cwd / "opencode.json"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _is_repo_checkout(cli_file: Path | None = None) -> bool:
    """True when running from a source checkout, False for an installed wheel."""
    here = (cli_file or Path(__file__)).resolve()
    root = here.parents[2]
    return (
        here.parent.parent == root / "src"
        and (root / "skills").is_dir()
        and (root / "pyproject.toml").is_file()
    )


def _uvx_command() -> list[str] | None:
    if shutil.which("uvx"):
        return ["uvx", "md-memory-bridge"]
    if shutil.which("uv"):
        return ["uv", "tool", "run", "md-memory-bridge"]
    return None


def _launcher_venv_exe(executable: str) -> str | None:
    """Entry point of the pip launcher venv, when running inside it.

    The npx/bunx pip fallback installs into ~/.cache/md-memory-bridge/venv;
    the config written then must point at that venv binary, not at uvx,
    which may not exist on that machine at all.
    """
    marker = (".cache", "md-memory-bridge", "venv")
    parts = Path(executable).parts
    if not any(parts[i : i + 3] == marker for i in range(len(parts) - 2)):
        return None
    for name in ("md-memory-bridge.exe", "md-memory-bridge"):
        candidate = Path(executable).parent / name
        if candidate.is_file():
            return str(candidate)
    return None


def _installed_command() -> list[str]:
    uvx_command = _uvx_command()
    if uvx_command:
        return uvx_command
    venv_exe = _launcher_venv_exe(sys.executable)
    if venv_exe:
        return [venv_exe]
    return ["uvx", "md-memory-bridge"]


def _mcp_command(scope: str, cwd: Path) -> list[str]:
    # Repo checkout: run the local tree. Installed context: match how this
    # package is actually runnable here (uvx, uv tool run, or the pip venv
    # the npx/bunx launcher created) instead of an ephemeral repo path.
    if not _is_repo_checkout():
        return _installed_command()
    if scope == "global":
        return ["uv", "run", "--directory", str(_repo_root()), "md-memory-bridge"]
    return ["uv", "run", "--directory", str(cwd), "md-memory-bridge"]


def _interactive() -> bool:
    """True only when stdin is a real terminal (safe to prompt)."""
    stdin = sys.stdin
    if stdin is None:
        return False
    try:
        return stdin.isatty()
    except (AttributeError, ValueError):
        return False


def _prompt_scope(default: str, verb: str = "Install") -> str:
    print(f"{verb} memory-bridge where?")
    print("  1) Globally - every project on this machine")
    print("  2) This project only - skills + config in this folder")
    while True:
        try:
            answer = input(f"Choose [1/2] (default {'1' if default == 'global' else '2'}): ").strip().lower()
        except EOFError:
            return default
        if not answer:
            return default
        if answer in ("1", "global", "g"):
            return "global"
        if answer in ("2", "project", "p"):
            return "project"
        print("Please enter 1 or 2.")


def _bundled(rel: str):
    """Bundled asset path inside the package, or None outside a wheel checkout.

    Skills and templates ship inside the wheel under assets/, so the installer
    works when run via uvx from the published package, not only in a repo clone.
    The repo-root copy is the fallback for source checkouts.
    """
    root = files("md_memory_bridge") / "assets"
    node = root
    for part in rel.split("/"):
        node = node / part
    return node if node.is_file() else None


def _bundled_walk(rel: str):
    """Yield (relative posix path, traversable) for every bundled file."""
    root = files("md_memory_bridge") / "assets" / rel
    if not root.is_dir():
        return
    stack = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        for child in node.iterdir():
            child_rel = f"{prefix}/{child.name}" if prefix else child.name
            if child.is_dir():
                stack.append((child, child_rel))
            else:
                yield child_rel, child


def _skill_bytes(name: str) -> bytes:
    bundled = _bundled(f"skills/{name}/SKILL.md")
    if bundled is not None:
        return bundled.read_bytes()
    return (_repo_root() / "skills" / name / "SKILL.md").read_bytes()


def _copy_skills(scope: str, cwd: Path) -> list[Path]:
    written = []
    for name in SKILL_NAMES:
        if scope == "global":
            dst = Path.home() / ".agents" / "skills" / name / "SKILL.md"
        else:
            dst = cwd / "skills" / name / "SKILL.md"
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = _skill_bytes(name)
        if dst.exists() and dst.read_bytes() != data:
            _backup(dst)
        dst.write_bytes(data)
        written.append(dst)
    return written


def _template_items() -> list[tuple[str, bytes]]:
    bundled = list(_bundled_walk("templates"))
    if bundled:
        return [(rel, src.read_bytes()) for rel, src in bundled]
    src_templates = _repo_root() / "templates"
    return [
        (src.relative_to(src_templates).as_posix(), src.read_bytes())
        for src in sorted(src_templates.rglob("*"))
        if src.is_file()
    ]


def _copy_templates(vault: Path) -> list[Path]:
    dst_dir = vault / "templates"
    dst_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for rel, data in _template_items():
        dst = dst_dir / rel
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        written.append(dst)
    return written


def _remove_skills(scope: str, cwd: Path) -> list[Path]:
    removed = []
    for name in SKILL_NAMES:
        if scope == "global":
            dst = Path.home() / ".agents" / "skills" / name / "SKILL.md"
        else:
            dst = cwd / "skills" / name / "SKILL.md"
        if dst.exists():
            dst.unlink()
            removed.append(dst)
    return removed


def cmd_install(args: argparse.Namespace) -> int:
    scope = args.scope
    cwd = Path.cwd()

    if scope is None:
        scope = "project" if (cwd / "pyproject.toml").exists() else "global"
        if _interactive():
            scope = _prompt_scope(scope)

    vault_path = args.vault_path or os.getenv("OBSIDIAN_VAULT_PATH")
    if not vault_path:
        print("Where do you want to keep this vault?")
        example = (
            r"C:\Users\<you>\Documents\Obsidian Vault"
            if os.name == "nt"
            else "~/Documents/Obsidian Vault"
        )
        print(f"  Example: {example}")
        try:
            vault_path = input("Vault path: ").strip()
        except EOFError:
            print("error: --vault-path or OBSIDIAN_VAULT_PATH is required.")
            return 1
    if not vault_path:
        print("error: --vault-path or OBSIDIAN_VAULT_PATH is required.")
        return 1

    vault = Path(vault_path).resolve()
    if not vault.exists():
        print(f"error: vault does not exist: {vault}")
        return 1

    # Dev-context project installs run via uv from cwd, so cwd needs a project.
    # Installed (uvx) project installs resolve by package name anywhere.
    if (
        scope == "project"
        and _is_repo_checkout()
        and not (cwd / "pyproject.toml").exists()
    ):
        print("error: --scope project requires a pyproject.toml in this folder.")
        return 1

    written_skills = _copy_skills(scope, cwd)

    config_path = _config_path(scope, cwd)
    backup = _backup(config_path)
    config = {}
    if config_path.exists():
        config = json.loads(config_path.read_text(encoding="utf-8"))

    server_entry = {
        "type": "local",
        "command": _mcp_command(scope, cwd),
        "protocol": "2026-07-28",
        "environment": {"OBSIDIAN_VAULT_PATH": str(vault)},
    }
    if scope == "project":
        server_entry["cwd"] = "."

    config.setdefault("mcp", {}).setdefault("servers", {})["memory-bridge"] = server_entry
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    written_templates = _copy_templates(vault)

    print("Install complete.")
    print(f"  scope:    {scope}")
    print(f"  vault:    {vault}")
    print(f"  config:   {config_path}")
    if backup:
        print(f"  backup:   {backup}")
    print(f"  skills:   {len(written_skills)}")
    for p in written_skills:
        print(f"    + {p}")
    print(f"  templates:{len(written_templates)} new")
    for p in written_templates:
        print(f"    + {p}")
    return 0


def _looks_like_vault(path: Path) -> bool:
    """Guard against deleting a wrongly configured path on uninstall."""
    resolved = path.resolve()
    if resolved in (Path.home().resolve(), Path(resolved.anchor)):
        return False
    return any((resolved / name).exists() for name in ("index.md", "log.md", "raw", "wiki"))


def _handle_vault_on_uninstall(vault_path: str | None, delete_requested: bool) -> None:
    """Tell the user the vault remains, and delete it only on explicit consent."""
    if not vault_path:
        return
    vault = Path(vault_path).expanduser().resolve()
    print(f"  vault:        {vault} (kept - contains your remembered data)")
    if not vault.exists():
        print("  vault note:   folder no longer exists")
        return

    delete = False
    if _interactive():
        print("  This folder contains everything memory-bridge remembered about you.")
        try:
            answer = input('Delete it permanently? Type "delete" to confirm: ').strip()
        except EOFError:
            answer = ""
        delete = answer == "delete"
    elif delete_requested:
        delete = True
    if not delete:
        return

    if not _looks_like_vault(vault):
        print(f"  vault delete: refused - {vault} does not look like a memory-bridge vault")
        return
    shutil.rmtree(vault)
    print(f"  vault delete: removed {vault}")


def cmd_uninstall(args: argparse.Namespace) -> int:
    scope = args.scope
    cwd = Path.cwd()

    if scope is None:
        scope = "project" if (cwd / "opencode.json").exists() else "global"
        if _interactive():
            scope = _prompt_scope(scope, verb="Uninstall")

    removed = _remove_skills(scope, cwd)
    config_path = _config_path(scope, cwd)
    removed_entry = False
    vault_path = None

    if config_path.exists():
        _backup(config_path)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        servers = config.get("mcp", {}).get("servers", {})
        if "memory-bridge" in servers:
            vault_path = servers["memory-bridge"].get("environment", {}).get(
                "OBSIDIAN_VAULT_PATH"
            )
            del servers["memory-bridge"]
            removed_entry = True
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    print("Uninstall complete.")
    print(f"  scope:        {scope}")
    print(f"  skills:       {len(removed)}")
    for p in removed:
        print(f"    - {p}")
    print(f"  mcp entry:    {removed_entry}")
    print(f"  config:       {config_path}")
    _handle_vault_on_uninstall(vault_path, getattr(args, "delete_vault", False))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="md-memory-bridge")
    sub = parser.add_subparsers(dest="command")

    install_p = sub.add_parser("install", help="Install skills and MCP config")
    install_p.add_argument("--scope", choices=["global", "project"])
    install_p.add_argument("--vault-path")
    install_p.set_defaults(func=cmd_install)

    uninstall_p = sub.add_parser("uninstall", help="Remove skills and MCP config")
    uninstall_p.add_argument("--scope", choices=["global", "project"])
    uninstall_p.add_argument(
        "--delete-vault",
        action="store_true",
        help="Also delete the vault folder (asks you to type 'delete' in a "
        "terminal; deletes directly only in non-interactive runs)",
    )
    uninstall_p.set_defaults(func=cmd_uninstall)

    args = parser.parse_args()
    if args.command is None:
        from .server import mcp

        mcp.run()
    else:
        raise SystemExit(args.func(args))
