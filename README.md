# Memory Bridge

A local MCP server plus three Agent Skills that read and write an Obsidian vault.

The server (`memory-bridge`) exposes three tools over stdio. The skills teach an
agent when and how to call them. All data stays on your machine: the vault is a
plain folder of Markdown files.

The vault is a layered second brain, adapted from the LLM-wiki pattern:

- `raw/` is the locked, immutable layer. One free-form file per session.
- `wiki/` is the agent-maintained merged layer. One file per topic.
- `templates/` and the root `AGENTS.md` hold the schema and rules.

## Skills

| Skill | Use it when | MCP tool |
| --- | --- | --- |
| `remember` | The user asks to remember or save the current session. | `remember` |
| `retrieve` | The user wants to recall or read a stored note. | `retrieve` |
| `search` | The user asks whether a keyword is already in the vault. | `search` |

Skill definitions live in `skills/<name>/SKILL.md`. `skills.sh.json` groups the
three skills for the Vercel Skills catalog.

## Vault layout

| Path | Purpose |
| --- | --- |
| `raw/<slug>.md` | One free-form file per session. Locked layer: created, never edited or deleted. |
| `wiki/<topic>.md` | Merged topic pages (future `merge` skill). Agent-maintained layer. |
| `index.md` | Catalog. Each note has one line with a one-line summary. |
| `log.md` | Append-only dated log. The only place dates and times live. |
| `templates/session.md` | Session schema: header and free-form body rules. |
| `templates/merge.md` | Future merge schema. Not used yet. |

`remember` writes one file to `raw/`, adds it to `index.md`, and appends a dated
line to `log.md`. A repeated title gets a numbered suffix; existing files are
never touched. `retrieve` and `search` cover `raw/` and `wiki/`. The server only
touches `.md` files and refuses paths that escape the vault.

## Setup

Requirements: [uv](https://docs.astral.sh/uv/) and Python 3.14+.

```sh
uv sync
```

## Vault path

Set `OBSIDIAN_VAULT_PATH` to your vault folder. The default is:

```
C:\Users\meghp\Documents\Obsidian Vault
```

Create the folder before first use. The server does not create the vault root.

## OpenCode wiring

`opencode.json` in this repo does two things:

- loads the skills from `./skills`;
- registers the local `memory-bridge` MCP server, run with `uv run md-memory-bridge`,
  passing `OBSIDIAN_VAULT_PATH` in its environment.

Change the vault path in that file to point at your own vault.

## Run the server

```sh
uv run md-memory-bridge
```

## Tests

```sh
uv run pytest
```

`tests/test_packaging.py` statically checks the skills, the skills.sh catalog, and
the OpenCode config. No network access is needed.

## Install and publish

Install the skills into a project from GitHub:

```sh
npx skills add MeghPatel-007/Md-memory-bridge
```

Push the repo to GitHub first. `npx skills add` reads the remote repository, so it
cannot succeed until the branch is pushed and the default branch exists.
