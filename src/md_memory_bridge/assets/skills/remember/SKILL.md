---
name: remember
description: Save the current session as one dense record in the vault's raw/ folder. Use when the user says remember, save this session, or wants the conversation kept.
---

# Remember

Save the current session as one dense record in `raw/`. Do only this, nothing else.

## Steps

1. **Find the name.** Pick the most meaningful, most repeated word or short phrase from the session. This names the file.
2. **Write the dense record.** Include context, decisions, files touched, commands run, evidence (test results, build output), and open questions. Do not compress facts to save space. Drop only harness chatter and hidden rules.
3. **Call `remember` once:**

   ```
   remember(session="<title>", content="<body>", session_id="<id if known>")
   ```

4. **Checkpoint.** For long sessions, save again mid-session. A repeated title gets `-2`, `-3`; earlier checkpoints are never edited or deleted.
5. **Confirm** the returned path.

## Rules

- One call per session checkpoint. The server creates a new file; it never edits or deletes.
- The first line of `content` becomes the `index.md` summary. Make it a standalone sentence.
- Keep names, paths, versions, and numbers exact.
- No dates inside the file; dates live in `log.md`.
