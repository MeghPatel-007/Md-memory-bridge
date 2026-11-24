---
name: remember
description: Save conversation context into the local Obsidian vault via the memory-bridge MCP tool. Use when the user asks to remember, save, or store something.
metadata:
  author: meghpatel
  version: "0.1.0"
---

# Remember

When the user asks to remember or save context:

1. Infer the topic from the conversation: resume, career, bio, education, skills, project, or another topic name.
2. Call the `memory-bridge` MCP tool `remember` with:
   - `topic`: the inferred topic.
   - `content`: a concise summary of the data to store.
3. Store data only. Never put dates or times in `content`; the tool writes them to `log.md`.
4. Confirm the vault-relative path the tool returned.
