# Memory Bridge Requirements

Three agent skills (`remember`, `retrieve`, `search`) that call the `memory-bridge` MCP tools.

The vault is a layered second brain, adapted from the LLM-wiki pattern: a locked
raw layer, an agent-maintained wiki layer, and a schema layer.

## Skills

### /remember
Capture the current session into one free-form Markdown file in the vault's locked `raw/` layer. The skill does minimal work: find the most meaningful, most repeated word to name the session, write the context as plain Markdown, then call `remember`. No fixed sections, no template. Never edit or delete; a repeated title gets a numbered suffix.

The server writes `raw/<slug>.md` with a readable header (`# <Title>` plus an optional `Session ID:`), updates `index.md`, and appends a dated line to `log.md`.

### /retrieve
Read a content `.md` file from `raw/` or `wiki/` and return its data. Never return dates. Never read `log.md`.

### /search
Tell the user whether a keyword or phrase exists in `raw/` or `wiki/` (yes/no). Presence check only; do not retrieve content.

## Vault structure

- `raw/` — locked, immutable session captures. One free-form file per session.
- `wiki/` — agent-maintained merged topic pages (future `merge` skill).
- `index.md` — catalog: one line per note with a one-line summary.
- `log.md` — chronological append-only log. The only place dates live.
- `templates/session.md` — schema for a session capture.
- `templates/merge.md` — schema for the future merge output.

## Layers (adapted from the LLM-wiki pattern)

1. **Raw (`raw/`)**: immutable ground truth. Created once, never edited or deleted.
2. **Wiki (`wiki/`)**: the agent-maintained derived layer. Merged topic pages.
3. **Schema (`AGENTS.md`, `LINT.md`, `templates/`)**: rules. The user owns these.

## Rules

- Vault path: `C:\Users\meghp\Documents\Obsidian Vault` (already created by the user; do not delete or forcibly edit).
- Dates/time only in `log.md`, using local time. Content files contain data only.
- Only `.md` files. No `..` path traversal. Never write outside the vault.
- `raw/` is locked: create new files only, never edit or delete.
- Preserve existing content; never delete history.
- `/retrieve` returns data only. `/search` returns yes/no only.

## Merge (future)

A separate `merge` skill reads every `raw/` session, groups content by common topic, and writes one ordered `wiki/<topic>.md` per topic. It is a vision item, not built yet.

## Dependency

`uv pip install mcp` (uv is installed at `/c/Users/meghp/.local/bin/uv`).

## Vercel Skills

- Layout: `skills/<name>/SKILL.md` for `remember`, `retrieve`, `search`.
- Catalog: `skills.sh.json` groups the three skills.
- Publish with `npx skills add MeghPatel-007/Md-memory-bridge`.
- OpenCode loads them through the `skills` list in `opencode.json`.
