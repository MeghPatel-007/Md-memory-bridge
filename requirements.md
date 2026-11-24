# Memory Bridge Requirements

Three agent skills (`remember`, `retrieve`, `search`) that call the `memory-bridge` MCP tools.

## Skills

### /remember
Save conversation context into the local Obsidian vault. Route by topic:
- Resume / career / bio / education / skills / project → `resume.md` (append, never overwrite).
- Anything else → its own subtree under the vault root (Obsidian graph style: folders + subfolders).

Every `/remember` write appends a single-line entry to `log.md` (the dated log). Content `.md` files hold data only — never dates inside them.

### /retrieve
Read a content `.md` file and return only its data: title of discussion and what was discussed. Never return dates or "on what day" info. Retrieve from MD files only, never from logs.

### /search
Tell the user whether a keyword/phrase exists in the vault docs (yes/no). Just presence check — do not retrieve content.

## Vault Structure (per `llm-wiki.md` pattern)

- `index.md` — content catalog: each page listed with link + one-line summary. Updated on every ingest.
- `log.md` — chronological append-only log. One line per entry: date, time, topic, file touched. This is the only place dates live.
- `resume.md` — resume facts, append-only.
- `<subtree>/` — any other topic as folders + subfolders.

## Rules

- Vault path: `C:\Users\meghp\Documents\Obsidian Vault` (already created by user; do not delete or forcibly edit).
- Dates/time only in `log.md`, using local time. Content files contain data only.
- Only `.md` files. No `..` path traversal. Never write outside the vault.
- Preserve existing content; never delete history.
- `/retrieve` returns data only. `/search` returns yes/no only.

## Dependency

`uv pip install mcp` (uv is installed at `/c/Users/meghp/.local/bin/uv`).

## Vercel Skills

- Layout: `skills/<name>/SKILL.md` for `remember`, `retrieve`, `search`.
- Catalog: `skills.sh.json` groups the three skills.
- Publish with `npx skills add MeghPatel-007/Md-memory-bridge`.
- OpenCode loads them through the `skills` list in `opencode.json`.
