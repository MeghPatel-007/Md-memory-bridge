---
name: search
description: Find which raw/ or wiki/ notes mention a term through memory-bridge, returning path and keyword hints. Use before retrieve, or when the user asks if something is already saved.
---

`search` returns a short hit list, cheapest hint first:

```
raw/medsupply.md — Hardened the production routes.
wiki/dbms.md — Keywords: dbms, normalization, 3nf
```

Then `retrieve` the path directly. `no` means nothing matched.

Match is a case-insensitive substring over `raw/` and `wiki/`. `index.md`, `log.md`,
`templates/`, and hidden folders are skipped. At most 15 files come back.

## Steps

1. **Pick the query**: the most specific term, one to three words (a name or distinctive keyword), never a full sentence.
2. **Call** `search` with it.
3. **On hits**, pick the closest path. One or two files is normal; retrieve them, do not retrieve all.
4. **On `no`**, try up to two variants: singular or plural, an abbreviation or its expansion, a synonym. Stop at the first hit list.
5. **Report** what you found, or that nothing matched, and name every term tried.

## Example

User: "do I have notes on my gym schedule?"

1. `search` `gym schedule` returns `no`.
2. `search` `workout` returns `no`.
3. Reply: "No match for gym schedule or workout. Want me to save it?"
