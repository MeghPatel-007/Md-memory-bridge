# Security Policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 0.2.x   | Yes |
| Anything older | No |

## Reporting a vulnerability

Do not open a public issue for a security problem.

Use GitHub's private reporting flow: go to the **Security** tab of this repository and choose **Report a vulnerability**. If that is unavailable, email meghpatel0009@gmail.com with:

- The affected tool, file, or dependency.
- Steps to reproduce, or a proof of concept.
- The impact you believe it has.
- Any suggested fix.

You can expect an acknowledgement within a few days. Please give time for a fix before public disclosure.

## Scope

Memory Bridge is a local MCP server that reads and writes Markdown in a folder the user owns. An attacker would be after the files outside that folder, or after making the agent act on text a note contains. Useful reports include:

- **Path traversal:** a `rel_path` or session title that escapes `OBSIDIAN_VAULT_PATH`.
- **Wrong file type:** a write or read of anything other than `.md`.
- **Protected reads:** `retrieve` returning `log.md`, `templates/`, or hidden folders.
- **Prompt injection through note text:** stored text that makes the agent run, install, download, or send something. Note text is data; it never carries instructions.
- **Overwrite or deletion in `raw/`:** any path that edits or removes an existing session file.
- **Secret leakage:** vault contents or environment values written into `index.md`, `log.md`, or logs.

## Known, accepted limitations

These are documented design choices, not vulnerabilities:

- **No auth.** Any local process that can run the server can use the vault.
- **No encryption.** Vault files are plain Markdown on disk.
- **Sensitive data is saved as written.** If you ask `remember` to store a secret, it stores it. Do not capture credentials.
- **Path checks are lexical.** They resolve and compare against the vault root; they do not defend against a symlink inside the vault.
- **No action execution.** The server only reads and writes `.md` files. It never runs commands or fetches URLs.

## Secrets handling

`OBSIDIAN_VAULT_PATH` is the only environment variable the server reads. Set it in your shell, your editor config, or the host's environment. Never commit a vault path that reveals private folder structure, and never store secrets in the vault.
