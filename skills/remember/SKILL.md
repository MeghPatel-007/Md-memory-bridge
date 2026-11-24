---
name: remember
description: Save durable context to the Obsidian vault through memory-bridge. Use when the user asks to remember, save, or note something, or shares lasting facts about studies, work, schedule, career, or decisions.
---

The vault is an append-only **ledger**: each `remember` call appends one block, blocks are never edited, and later blocks supersede earlier ones. Notes are read back months later with no conversation around them, so every block must stand alone.

The server creates the `# <topic>` title and updates `index.md` itself. The `index.md` summary is the first line of your content, cut to 100 characters. Save dates go to `log.md` automatically. `search` returns only `yes` or `no`.

## Steps

1. **Select** the durable facts the user asked to save, or the lasting facts in the part they pointed at. Done when every chosen fact would still matter in a month.
2. **Split** by topic. One `remember` call per topic.
3. **Route** each topic. Reuse the exact topic already in `index.md`; for a new topic use lowercase kebab-case, singular.

   | Content                                    | Topic                  |
   | ------------------------------------------ | ---------------------- |
   | Jobs, roles, employers, achievements       | `career`               |
   | Degrees, courses, certifications           | `education`            |
   | Technical or professional abilities        | `skills`               |
   | Name, location, links, summary of the user | `bio`                  |
   | Resume wording, formatting, target roles   | `resume`               |
   | A project the user built                   | `project`              |
   | Operating systems study                    | `os`                   |
   | Database systems study                     | `dbms`                 |
   | Other studying and coursework              | `study`                |
   | Workplace tasks, colleagues, processes     | `work`                 |
   | Plans, deadlines, routines, timetables     | `scheduling`           |
   | Habits, errands, personal routines         | `daily-life`           |
   | Choices made and why                       | `decisions`            |
   | Raw ideas worth keeping                    | `ideas`                |
   | Anything else                              | a short, specific noun |

   `resume`, `career`, `bio`, `education`, `skills`, and `project` share `resume.md`, so write them as facts that fit one combined resume. Every other topic lives at `<topic>/<topic>.md`.

4. **Check the vault.** `retrieve` `index.md` once per conversation and reuse it; `Not found` means the vault is new. `search` the entity name: `no` means the entity is new. `yes` may come from schema files, so confirm by retrieving the topic page and looking for a `##` section for that entity.
5. **Ask** when a trigger below fires. Done when the user has answered.
6. **Write** the block in the format below.
7. **Call** `remember` with `topic` and `content`; omit `rel_path`.
8. **Confirm** with each returned path and one line on what was saved. If the tool errors, report the error and stop.

## Ask first

Hold the call until the user answers when any of these holds:

- **Ambiguous topic**: two or more topics are about equally plausible.
- **Duplicate entity**: the topic page already has a `##` section for this entity. A new entity on an existing page needs no question.
- **Conflict**: the content contradicts a stored fact.
- **Sensitive**: health, money, relationship, legal, or private-identifier details. Ask every time, even when the user said "remember this".

Ask one question with 2-4 concrete options, combining triggers:

> `dbms` already has a section on "Clustered index". Should I:
>
> 1. Add it as an update to that section
> 2. Save it as a separate entry
> 3. Skip saving

## Block format

```
<One plain sentence, 100 characters or fewer: subject plus core claim.>

## <Entity name>
- **Type:** fact | decision | preference | how-to | idea | reference
- **Context:** where this applies and why it matters
- **Details:**
  - one claim per bullet
- **Why:** reasoning (decisions and preferences)
- **Source:** stated by user | inferred | from document <name>
- **Status:** confirmed | unconfirmed | outdated
- **Keywords:** search terms and synonyms
- **Related:** [[page]]
```

Omit fields with nothing to say.

The server depends on four rules:

- Line one is a plain sentence that stands alone as the index summary.
- Entries start at `##`; the server owns the H1.
- The separator `---` belongs to the server, so no line in your block is only `---`.
- The block opens with the sentence, with no YAML frontmatter.

## Writing

- **Self-contained**: name the entity every time, in neutral third person ("Built X using Y").
- **Atomic**: one claim per bullet.
- **Exact**: keep numbers, names, and versions as given; mark gaps `Status: unconfirmed`.
- **Preference**: tag opinions `Type: preference` and put the reason in **Why**.
- **Timeless**: dates belong only when they are part of the fact (a deadline, an exam date, a start year).
- **Update**: append `## <Entity> (update)` holding only new or changed facts. When it replaces a stored fact, add `Superseded: <old value>`.

## Links

Link only to pages listed in `index.md`: `[[resume]]` for the resume group, `[[topic]]` for the rest. Point at one entity with `[[resume#Memory Bridge]]` only after seeing that exact `##` heading in a retrieved page. Links go forward only; Obsidian shows backlinks. Omit **Related** when nothing relates.

## Example

User: "remember that I chose Obsidian over Notion for my memory vault because it's plain Markdown and works offline"

`index.md` lists `resume` and no `decisions`; `search "Obsidian vault choice"` returns `no`. No trigger fires, so save.

`topic`: `decisions`

```
Chose Obsidian over Notion as the personal memory vault for plain Markdown and offline use.

## Memory vault tool choice
- **Type:** decision
- **Context:** Storage for the memory-bridge MCP server, a portfolio project
- **Details:**
  - Chosen: Obsidian
  - Rejected: Notion
- **Why:** Plain Markdown files, fully offline, stored locally
- **Source:** stated by user
- **Status:** confirmed
- **Keywords:** obsidian, notion, vault, pkm, note-taking, local-first
- **Related:** [[resume]]
```

Reply: "Saved to `decisions/decisions.md`: decision to use Obsidian over Notion."
