# Session Schema

How one session is captured into `raw/`. This is the general session format.

## Rules

- One file per session: `raw/<slug>.md`.
- `raw/` is the locked, immutable layer. Create new files only; never edit or delete.
- Filename slug: the most meaningful, most repeated word or short phrase from the session. Fall back to the session title. Lowercase kebab-case.
- If the slug already exists, the server adds a number (`-2`, `-3`). Existing files are never touched.
- Header: `# <Readable Title>` then an optional `Session ID: <id>`. No date inside.
- Body: free-form Markdown. No fixed sections, no template. Keep what matters; drop noise, hidden rules, and harness chatter.
- The first body line is the `index.md` summary. Make it a standalone sentence.
- Dates and times live only in `log.md`.

## Header

```
# <Readable Title>

Session ID: <id>

<free-form body>
```

Omit the `Session ID:` line when the ID is unknown.
