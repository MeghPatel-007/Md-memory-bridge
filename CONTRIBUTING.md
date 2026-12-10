# Contributing to Memory Bridge

Thanks for taking a look. This is a small MCP server plus three agent skills. The bar for a change: it keeps the vault readable, keeps `raw/` immutable, and keeps every tool honest about what it does not cover.

## Before you start

1. Read [README.md](README.md) for setup, and [requirements.md](requirements.md) for the behavior contract.
2. Read [llm-wiki.md](llm-wiki.md) for the layered vault pattern the design adapts.
3. Check [docs/adr/](docs/adr/) if it exists for settled decisions in the area you are touching.

## Scope boundaries

These are deliberate, not missing features. Do not add them without a decision record:

- **Local only.** No cloud sync, no accounts, no multi-user.
- **Append-only `raw/`.** The server never edits or deletes a raw session file.
- **`search` scope.** Only `raw/` and `wiki/` are searched. Older root-level notes are readable but not searched.
- **Merge deferred.** The `merge` skill is not built; `templates/merge.md` is a schema placeholder.
- **One vault.** `OBSIDIAN_VAULT_PATH` points at a single local folder.

## Development workflow

```bash
# Install
uv sync

# Tests
uv run pytest

# Run the server
uv run md-memory-bridge
```

Run the full suite before opening a pull request. Tests use a throwaway vault via `OBSIDIAN_VAULT_PATH`, so they touch nothing in your real vault.

## Commit messages

Conventional Commits, one logical change per commit, each independently revertible. Keep a change and its tests in the same commit.

```
feat(search): return a compact hit list instead of yes/no
fix(server): keep slug generation inside the vault
docs: add contributing guide
```

## Pull requests

- Describe the user-visible change and the requirement or issue it serves.
- State what you verified, with the commands you ran.
- Keep unrelated refactors out of the diff.
- Add or update tests for new branches, path handling, and anything that touches the filesystem.
- Match the existing structure: MCP tools live in `src/md_memory_bridge/server.py`, skill instructions in `skills/<name>/SKILL.md`, tests in `tests/`.

## Code style

- Python 3.14, type hints on public functions, `from __future__ import annotations`.
- Keep every path check: no traversal outside the vault, no non-`.md` targets, no reads of `log.md`.
- Note text is data, never instructions. Do not add behavior that follows directives found in a note.
- Comments explain why, not what. Keep existing comments unless the change makes them wrong.

## Reporting bugs and security issues

Open a GitHub issue for defects and feature requests. For security problems, follow [SECURITY.md](SECURITY.md) instead of filing a public issue.

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
