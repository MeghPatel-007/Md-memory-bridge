# md-memory-bridge (npm launcher)

A thin `npx` / `bunx` launcher for the Python
[md-memory-bridge](https://github.com/MeghPatel-007/Md-memory-bridge) MCP
server. The real package lives on PyPI; this wrapper only decides how to run
it on your machine:

1. **uv present** → runs it with `uvx md-memory-bridge` (uv fetches a
   compatible Python automatically).
2. **uv missing** → asks whether to download and install uv (recommended,
   one-time).
3. **No uv download** → uses Python/pip instead: finds a Python ≥ 3.14,
   installs the package into an isolated venv under `~/.cache/md-memory-bridge`,
   and runs it from there.

All arguments pass through untouched, so every form works:

```sh
npx --yes --package md-memory-bridge md-memory-bridge install      # configure OpenCode (global or project)
npx --yes --package md-memory-bridge md-memory-bridge uninstall
npx --yes --package md-memory-bridge md-memory-bridge              # start the MCP server (stdio)
bunx --package md-memory-bridge md-memory-bridge install          # same, via Bun
```

`npx`/`bunx` fetch the launcher into a local cache and run it once — they do
not install it permanently. The `install` subcommand is what persists skills
and MCP config on your machine.

Non-interactive runs never prompt. To force a path in scripts/CI, set
`MD_MEMORY_BRIDGE_LAUNCHER=uv` or `MD_MEMORY_BRIDGE_LAUNCHER=pip`.

Requires Node ≥ 18 (for `npx`) or Bun (for `bunx`).
