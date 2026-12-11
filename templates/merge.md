# Merge Schema

How `raw/` sessions become `wiki/` topic pages. Built later; this file is the contract.

A merge run reads every `raw/<slug>.md`, groups what it finds by topic, and writes
one file per topic to `wiki/<topic>.md`. One run may write many files. It never
edits `raw/`.

## Format

```
# <Topic>

Keywords: <term>, <term>, <term>

<free-form prose>
```

## Rules

- **Line 1** is `# <Topic>`. The topic name is the filename slug in readable form.
- **Line 2** is exactly one `Keywords:` line, comma separated. This is the line
  `search` reads, so keep it to the words a later question would use: names,
  synonyms, abbreviations, and the domain term itself.
- **Line 3 onward** is free-form prose. No fixed sections, no required order.
  Write the topic the way it should be read back, not the way it was captured.
- **Link inline.** When a sentence names something that has its own topic, write
  it as `[[topic]]`. The reader clicks the word and lands on the deeper page.
  Link only to pages that exist in `wiki/`.
- **One topic per file.** Unrelated material splits into separate files. Related
  material merges into the existing file rather than starting a near-duplicate.
- **No save-time dates.** Dates that belong to a fact (a deadline, a start year)
  stay. Dates that belong to the save live only in `log.md`.
- **Facts stay exact.** Names, numbers, versions, and paths copy unchanged from
  `raw/`. Nothing is invented to fill a gap.
- **Coverage.** Every `raw/` session is either merged into a topic or recorded as
  too thin to merge. No session disappears silently.

## Splitting and merging

| Situation | Action |
| --- | --- |
| Two sessions describe the same subject | One file, rewritten to read as one piece |
| One session covers two unrelated subjects | Two files |
| A subject already has a page | Merge into that page, keep its filename |
| A subject has two near-duplicate pages | Merge them, keep the most specific name |
| Raw material is one line | Leave it in `raw/`, no page |
