---
name: retrieve
description: Read a stored note from the local Obsidian vault via the memory-bridge MCP tool and return its data. Use when the user wants to recall or read what was saved.
metadata:
  author: meghpatel
  version: "0.1.0"
---

# Retrieve

When the user asks to retrieve or recall stored content:

1. Determine the vault-relative path (for example `resume.md` or `study/study.md`).
2. Call the `memory-bridge` MCP tool `retrieve` with `rel_path`.
3. Return the tool output. Do not add dates or "what day" info.
