# Memory Bridge

A local MCP server plus three Agent Skills that read and write an Obsidian vault.

The server (`memory-bridge`) exposes three tools over stdio. The skills teach an
agent when and how to call them. All data stays on your machine: the vault is a
plain folder of Markdown files.

## Skills

| Skill | Use it when | MCP tool |
| --- | --- | --- |
| `remember` | The user asks to remember, save, or store something. | `remember` |
| `retrieve` | The user wants to recall or read a stored note. | `retrieve` |
| `search` | The user asks whether a keyword is already in the vault. | `search` |

Skill definitions live in `skills/<name>/SKILL.md`. `skills.sh.json` groups the
three skills for the Vercel Skills catalog.

## Vault layout

| Path | Purpose |
| --- | --- |
| `index.md` | Content catalog. Each page with a link and one-line summary. |
| `log.md` | Append-only chronological log. The only place dates and times live. |
| `resume.md` | Resume facts for resume, career, bio, education, skills, and project topics. Appended, never overwritten. |
| `<topic>/<topic>.md` | Any other topic, written as its own folder. |

The server only touches `.md` files and refuses paths that escape the vault.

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

Run the server from this repo:

```sh
uv run md-memory-bridge
```

Install the skills into a project from GitHub:

```sh
npx skills add MeghPatel-007/Md-memory-bridge
```

Push the repo to GitHub first. `npx skills add` reads the remote repository, so it
cannot succeed until the branch is pushed and the default branch exists.
