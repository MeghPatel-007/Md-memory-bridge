---
name: remember
description: Save the current session as one free-form Markdown file in the vault's raw/ folder. Use when the user says remember, save this session, or wants the conversation kept.
---

# Remember

Save the current session as one file in `raw/`. Do only this, nothing else.

## Steps

1. **Find the name.** Read the session and pick the most meaningful, most repeated word or short phrase. The session title is the first choice. This names the file.
2. **Write the body.** Summarize the whole context window as plain Markdown. No fixed sections, no template. Keep what matters; drop noise, hidden rules, and harness chatter. List the skills used if it helps recall.
3. **Call `remember`** once:

   ```
   remember(session="<title>", content="<body>", session_id="<id if known>")
   ```

4. **Confirm** the returned path.

## Rules

- One call per session. The server creates a new file; it never edits or deletes.
- The first line of `content` becomes the `index.md` summary, so make it a standalone sentence.
- Keep names, paths, versions, and numbers exact.
- No dates inside the file; dates live in `log.md`.
