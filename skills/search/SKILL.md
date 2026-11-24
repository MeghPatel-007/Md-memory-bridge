---
name: search
description: Check whether a keyword exists in the local Obsidian vault via the memory-bridge MCP tool. Use when the user asks whether something is already saved.
metadata:
  author: meghpatel
  version: "0.1.0"
---

# Search

When the user asks whether something exists in the vault:

1. Take the keyword or phrase from the request.
2. Call the `memory-bridge` MCP tool `search` with `query`.
3. Report only `yes` or `no`.
