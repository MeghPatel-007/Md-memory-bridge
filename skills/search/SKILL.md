---
name: search
description: Check whether a term is already stored in the Obsidian vault through memory-bridge, returning only yes or no. Use when the user asks if they already saved or have notes on something.
---

A presence check. The tool returns `yes` or `no` and never says which page matched or what it says. To read content, use `retrieve`.

The match is a case-insensitive substring over wiki pages, so `index` matches `indexing`. Schema and housekeeping files are skipped. A `no` proves only that this phrasing is absent.

## Steps

1. **Pick the query**: the most specific term, one to three words (an entity name or distinctive keyword), never a full sentence.
2. **Call** `search` with it.
3. **On `yes`**, say something about the term is stored and offer to open it. To report where, `retrieve` `index.md`, then the likely page, and give its path.
4. **On `no`**, try up to two variants: singular or plural, an abbreviation or its expansion (`dbms`, `database`), a synonym. Stop at the first `yes`.
5. **Report** the result and every term tried. Done when the answer rests on a tool result and names the terms searched.

Another skill's duplicate check treats a `yes` as a pointer: open the topic page and look for a `##` section for that entity.

Search the user's own term and keep sensitive details out of the reply unless asked.

## Example

User: "do I have notes on my gym schedule?"

1. `search` `gym schedule` returns `no`.
2. `search` `gym` returns `no`.
3. `search` `workout` returns `no`.
4. Reply: "No match for gym schedule, gym, or workout. Want me to save it?"
