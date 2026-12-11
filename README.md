# Memory Bridge

> **A persistent, Obsidian-backed second brain for any MCP agent.**
> *Save what a session did, then read it back later with no conversation around it.*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.14%2B-blue.svg)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-2.x-black.svg)](https://modelcontextprotocol.io)
[![PyPI](https://img.shields.io/pypi/v/md-memory-bridge.svg)](https://pypi.org/project/md-memory-bridge/)

---

## 30-Second Elevator Pitch

Agents forget. A chat ends, the context window clears, and everything the session
decided is gone. Chat history is not a knowledge base: it is a transcript you
cannot query by topic.

**Memory Bridge** is a local MCP server plus three agent skills that read and
write an Obsidian vault. `remember` captures a whole session as one free-form
Markdown file, `retrieve` feeds a stored file back into the agent, and `search`
finds which files mention a term. All data stays on your machine as plain
Markdown.

![MB Memory Bridge launch video](brag-output/brag.gif)

▶ [Watch the launch video (MP4, with sound)](brag-output/brag.mp4)

---

## Key Features

1. **Session capture** — `remember` writes one free-form file per session to `raw/`, with a readable title and an optional session ID. It never edits or deletes; a repeated title gets a numbered suffix.
2. **Topic search** — `search` matches a term across `raw/` and `wiki/` and returns a compact hit list, not whole files.
3. **Context retrieval** — `retrieve` returns a stored note in full, so a later agent gets the same context.
4. **Layered vault** — `raw/` is the locked source layer, `wiki/` the merged layer, `templates/` the schema layer.
5. **Catalog and log** — `index.md` lists every note with a one-line summary; `log.md` records dated writes.
6. **Guided install/uninstall** — one command prompts for scope (global/project) and vault path, backs up config before writing, and on uninstall tells you your vault remains (it holds your data) — deleting it only on explicit typed confirmation.

---

## Tools

| Tool | Arguments | Returns |
| --- | --- | --- |
| `remember` | `session`, `content`, `session_id=""` | `Saved to raw/<slug>.md` — one immutable session file, `index.md` + `log.md` updated |
| `retrieve` | `rel_path` | Full file text, or `Not found: <path>`; refuses `log.md`, `templates/`, paths outside the vault |
| `search` | `query` | Up to 15 `path — hint` lines across `raw/` + `wiki/`, or `no` |

Transport is stdio. The agent skills (`skills/`) orchestrate them:
`retrieve` searches first, then reads the best hit.

---

## System Architecture

```mermaid
flowchart LR
    User["User"] --> Launcher["uvx / npx / bunx launcher"]
    Launcher --> Server["memory-bridge MCP server"]
    Agent["MCP agent"] --> Skills["Skills: remember / retrieve / search"]
    Skills --> Server
    Server --> Raw["raw/ — immutable session files"]
    Server --> Wiki["wiki/ — merged topic files"]
    Server --> Index["index.md"]
    Server --> Log["log.md"]
    Templates["templates/ — schema"] -. rules .-> Server
```

- **Skills** — teach the agent when and how to call each tool.
- **Server** — owns the file layout, `index.md`, and `log.md`; never writes outside the vault.
- **Vault** — plain Markdown, readable in Obsidian and in any editor.

---

## Quick Start (Local Setup)

### Prerequisites

One of: **[uv](https://docs.astral.sh/uv/)** (recommended — `uvx` fetches a
compatible Python automatically), **Node ≥ 18** (`npx`), **Bun** (`bunx`), or
**Python 3.14+** for running from a repo clone.

### 1. Install

Published package (no clone needed):

```bash
uvx md-memory-bridge install
# or
npx --yes --package md-memory-bridge md-memory-bridge install
# or
bunx --package md-memory-bridge md-memory-bridge install
```

From a clone:

```bash
uv sync
```

### 2. Point at your vault

Create a vault folder, then run the installer; it asks where to keep the vault
if you do not pass `--vault-path` or set `OBSIDIAN_VAULT_PATH`. The server does
not create the vault root — create the folder first.

```bash
# Project scope: configure just this project (recommended)
uv run md-memory-bridge install --scope project

# Global scope: available from every project on this machine
uv run md-memory-bridge install --scope global
```

In a terminal, `uv run md-memory-bridge install` (no flags) asks where to
install — globally or this project only — then: "Where do you want to keep
this vault?" Flags `--scope` and `--vault-path` skip the prompts.

### 3. Run the server

```bash
uv run md-memory-bridge
```

`opencode.json` already loads the skills from `./skills` and registers this
server with the vault path in its environment.

### Connect any MCP client

The same server works in any stdio MCP client. Generic config:

```json
{
  "mcpServers": {
    "memory-bridge": {
      "command": "uvx",
      "args": ["md-memory-bridge"],
      "env": { "OBSIDIAN_VAULT_PATH": "/absolute/path/to/your/vault" }
    }
  }
}
```

With Node instead of uv: `"command": "npx"`, `"args": ["--package",
"md-memory-bridge", "md-memory-bridge"]`. `server.json` in this repo is the
manifest registries consume for the same configuration.

### Using memory-bridge in another project

Clone this repo into the other project, or keep it standalone and run the
installer there. One scope covers both skills and MCP config.

```bash
# Project scope (recommended): configure just this project
uv run md-memory-bridge install --scope project --vault-path "/path/to/your/vault"

# Global scope: available from every project on this machine
uv run md-memory-bridge install --scope global --vault-path "/path/to/your/vault"
```

The installer:

- Copies `skills/remember`, `skills/retrieve`, `skills/search` into the target
  (`./skills` for project, `~/.agents/skills` for global).
- Merges the `memory-bridge` MCP server into `opencode.json`, writing a `.bak`
  backup first and printing the block it added.
- Copies `templates/` into the vault, skipping any file that already exists.

To remove (prompts for scope in a terminal when `--scope` is omitted):

```bash
uv run md-memory-bridge uninstall --scope project
# or
uv run md-memory-bridge uninstall --scope global
```

Changed skills are backed up as `SKILL.md.bak` next to the original before
overwrite.

`uvx md-memory-bridge` runs the published package (uv fetches a compatible
Python automatically). Inside a repo checkout the installer writes
`uv run --directory <repo> md-memory-bridge` instead, which needs no publish.

### No uv? Use npx or bunx

The thin Node launcher in `npm-wrapper/` sits on top of the same Python
package — no rewrite. It tries, in order:

1. `uvx` on PATH → run the PyPI package.
2. uv missing → asks: download/install uv now (recommended), use Python/pip,
   or exit.
3. Python/pip → finds Python ≥ 3.14 and installs into an isolated venv under
   `~/.cache/md-memory-bridge`. The generated config then points at that
   venv's binary, so the server keeps launching with no uv installed.

```bash
npx --yes --package md-memory-bridge md-memory-bridge install
bunx --package md-memory-bridge md-memory-bridge install
```

Both pass arguments straight through (`install`, `uninstall`, or no args to
start the MCP server). `npx`/`bunx` fetch the launcher into a cache and run it
once — they do not install it permanently; the `install` subcommand is what
persists skills and MCP config. Scripts can force a path with
`MD_MEMORY_BRIDGE_LAUNCHER=uv|pip`; non-interactive runs never prompt. From a
clone, the folder spec works today:
`npx --package ./npm-wrapper md-memory-bridge install`.

---

## Verification & Testing

```bash
uv run pytest
```

| Suite | Result |
| --- | --- |
| `uv run pytest` | 57 passed |
| `npm test` (in `npm-wrapper/`) | 3 passed |

Tests run against a throwaway vault. No network access is needed. CI runs the
same pytest command on Ubuntu with Python 3.14 (`.github/workflows/tests.yml`).

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Language** | Python 3.14+ |
| **Protocol** | MCP 2.x (`mcp[cli]>=2.3.0`) |
| **Testing** | pytest 9.2+ |
| **Packaging** | uv / uv_build (PyPI), npm launcher (`npm-wrapper/`) |
| **Storage** | Obsidian Markdown vault |
| **Releases** | GitHub Releases (wheel + sdist assets per version) |

---

## Repository Structure

```text
Md-memory-bridge/
├── src/md_memory_bridge/   # server.py — the three MCP tools
├── npm-wrapper/            # thin npx/bunx launcher over the Python package
├── web/                    # single-page landing site (Next.js, Vercel)
├── skills/                 # remember, retrieve, search SKILL.md files
├── templates/              # session + merge schemas copied into vaults
├── tests/                  # pytest suite against a throwaway vault
├── docs/agents/            # domain docs and issue-tracker conventions
├── .github/workflows/      # Tests CI
├── opencode.json           # skills + MCP server wiring
├── server.json             # MCP registry manifest (official registry format)
└── requirements.md         # behavior contract
```

---

## Documentation Index

- :page_facing_up: [**Requirements**](requirements.md) — the behavior contract.
- :scroll: [**LLM-wiki pattern**](llm-wiki.md) — the layered-wiki idea this adapts.
- :handshake: [**Contributing**](CONTRIBUTING.md) — setup, workflow, commits, scope boundaries.
- :shield: [**Security**](SECURITY.md) — supported versions, private reporting, accepted limits.
- :heart: [**Code of Conduct**](CODE_OF_CONDUCT.md) — Contributor Covenant 2.1.
- :balance_scale: [**License**](LICENSE) — MIT.
- :wrench: [**Domain docs**](docs/agents/domain.md) — how the skills consume domain docs.
- :bug: [**Issue tracker**](docs/agents/issue-tracker.md) — GitHub issue conventions.
- :jigsaw: [**Agent rules**](AGENTS.md) — repo-level agent instructions.
- :package: [**npm launcher**](npm-wrapper/README.md) — the thin npx/bunx wrapper.

---

## Install the Skills

```bash
npx skills add MeghPatel-007/Md-memory-bridge
```

`npx skills add` reads the remote repository, so push first.

---

## Assumptions and Limits

- **Local only.** No sync, no cloud, no auth.
- **Append-only raw layer.** A repeated title gets a numbered suffix; the server cannot edit or delete.
- **Search scope.** `search` covers `raw/` and `wiki/` only. Older root-level notes are readable but not searched.
- **Merge is planned.** The `merge` skill is not built; `templates/merge.md` is a schema placeholder.
- **Uninstall keeps your vault.** Uninstall removes skills/config only. The vault folder stays, with a notice naming it; it is deleted only on typed confirmation (or `--delete-vault` in scripts).
- **One user.** Designed for a single local vault, not multi-user.

---

## License

This project is licensed under the [MIT License](LICENSE).
