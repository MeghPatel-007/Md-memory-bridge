---
name: remember
description: Save resume facts to the Obsidian vault through memory-bridge. Use when the user shares or asks to save a job, education, skill, project, bio detail, or target role.
---

The vault is an append-only **ledger**: each `remember` call appends one block, blocks are never edited, and later blocks supersede earlier ones. Every block is read back months later with no conversation around it, so it must stand alone.

This skill saves **resume material** only: roles and achievements, degrees and certifications, skills, projects, bio details, resume wording and target roles. For anything else, tell the user it falls outside this skill, and stop.

Each entity is saved twice. `resume.md` keeps a **short entry** that reads like a resume line. The full information lives in a **detail page** at `<entity-slug>/<entity-slug>.md`, and the short entry links to it. The slug is the entity name in lowercase kebab-case (`memory-bridge`, `acme-corp`, `btech-cse`); the server creates that folder and page.

The server writes each page title (`# <topic>`) and updates `index.md`. The `index.md` summary is the first line of your content, cut to 100 characters. Save dates go to `log.md` automatically.

## Steps

1. **Select** the resume facts the user asked to save. Done when each one belongs on a resume.
2. **Check the vault.** `retrieve` `index.md` once per conversation; `Not found` means the vault is new. `search` the entity name: `no` means new. `yes` may come from schema files, so `retrieve` `resume.md` and the detail page, and look for a `##` section for that entity.
3. **Ask** when a trigger below fires. Done when the user has answered.
4. **Save the detail page first**: `remember` with `topic: <entity-slug>` and the detail block. The short entry can then link to a page that exists.
5. **Save the short entry**: `remember` with `topic: resume` and the resume block. Omit `rel_path` on both calls.
6. **Confirm** with both returned paths and one line on what was saved. If a call errors, report it and stop. A skill with a single small fact (a one-line skill or a bio detail) skips step 4 and saves the short entry alone.

## Ask first

Hold the calls until the user answers when any of these holds:

- **Duplicate entity**: `resume.md` or the detail page already has a `##` section for this entity. A new entity needs no question.
- **Conflict**: the content contradicts a stored fact.
- **Sensitive**: phone, home address, ID numbers, salary, or health details. Ask every time, even when the user said "remember this".

Ask one question with 2-4 concrete options, combining triggers:

> `resume.md` already has a section on "Memory Bridge". Should I:
> 1. Add it as an update to that section
> 2. Save it as a separate entry
> 3. Skip saving

## Block formats

Both blocks open with one plain sentence of 100 characters or fewer that stands alone as the index summary.

**Detail block** (full information):

```
<Sentence: subject plus core claim.>

## <Entity name>
- **Type:** role | education | skill | project | bio | target
- **Context:** where this applies and why it matters
- **Details:**
  - one claim per bullet
- **Source:** stated by user | inferred | from document <name>
- **Status:** confirmed | unconfirmed | outdated
- **Keywords:** search terms and synonyms
```

**Resume block** (short entry, three summary bullets at most, no explanation):

```
<Sentence: subject plus core claim.>

## <Entity name>
- **Type:** role | education | skill | project | bio | target
- **Summary:**
  - resume-style line: what, with what, result
- **More:** [[entity-slug]]
- **Status:** confirmed | unconfirmed | outdated
```

Omit fields with nothing to say.

The server depends on four rules:

- Line one is a plain sentence, not a heading.
- Entries start at `##`; the server owns the H1.
- The separator `---` belongs to the server, so no line in your block is only `---`.
- The block opens with the sentence, with no YAML frontmatter.

## Writing

- **Self-contained**: name the entity every time, in neutral third person ("Built X using Y").
- **Atomic**: one claim per bullet.
- **Exact**: keep numbers, names, versions, and dates as given; mark gaps `Status: unconfirmed`.
- **Short on the resume**: only what a recruiter would read; everything else goes on the detail page.
- **Update**: append `## <Entity> (update)` with only new or changed facts, to whichever page holds them. When it replaces a stored fact, add `Superseded: <old value>`.
- **Links**: `More` points to the detail page you just saved. Link to other pages only if they appear in `index.md`.

## Example

User: "remember I built Memory Bridge, an MCP server in Python that connects Claude to my Obsidian vault with remember, retrieve, and search tools"

`search "Memory Bridge"` returns `no`. No trigger fires, so save.

Call 1, `topic`: `memory-bridge`

```
Memory Bridge is a Python MCP server connecting Claude to an Obsidian vault.

## Memory Bridge
- **Type:** project
- **Context:** Gives Claude persistent memory stored as Markdown in a local vault
- **Details:**
  - Built in Python as an MCP server
  - Exposes three tools: remember, retrieve, search
  - Storage: Obsidian vault
- **Source:** stated by user
- **Status:** confirmed
- **Keywords:** memory bridge, mcp, obsidian, claude, python, llm memory
```

Call 2, `topic`: `resume`

```
Built Memory Bridge, a Python MCP server giving Claude Obsidian-backed memory.

## Memory Bridge
- **Type:** project
- **Summary:**
  - Python MCP server with remember, retrieve, and search tools over an Obsidian vault
- **More:** [[memory-bridge]]
- **Status:** confirmed
```

Reply: "Saved to `memory-bridge/memory-bridge.md` (full details) and `resume.md` (short entry): Memory Bridge project."
