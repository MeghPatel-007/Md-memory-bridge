# Templates

Schema files. One file per schema. The agent reads these; you edit them.

Add a schema by dropping a new `.md` file here and listing it below. Nothing else
needs to change.

| File | Used by | Purpose |
| --- | --- | --- |
| `session.md` | `remember` skill, `remember` tool | Shape of one `raw/<slug>.md` session file. |
| `merge.md` | future `merge` skill | Shape of one `wiki/<topic>.md` topic page. |

## Legacy shapes

These describe the older block-append model (`## <Entity>` blocks, `Type`, `Source`,
`Status` fields). Nothing writes them now. Kept until you decide to delete them.

- `entity.md`
- `decision.md`
- `preference.md`
- `howto.md`
- `project.md`
