# `DESIGN.md` — MB Memory Bridge (`Md-memory-bridge`)

## 1. Visual Direction & Theme Philosophy
* **Core Aesthetic:** **Monochrome Halftone Print & Tactile Archival Paper** — inspired directly by the supplied high-contrast, halftone-dithered anatomical brain graphic (`Brain.png`) with a subtle die-cut sticker outline[cite: 1].
* **Vibe:** Tactile, analog-meets-terminal engineering. Instead of generic neon AI gradients, the page treats persistent AI memory like an inked anatomical plate printed onto crisp archival paper—sharp 1px hairlines, dotted halftone shading, brutalist sticker borders, and monospace precision.
* **Key Links & Brand Anchors:**
  * **Display Title:** `MB Memory Bridge` (`Md-memory-bridge`)
  * **GitHub Repository:** `https://github.com/MeghPatel-007/Md-memory-bridge`
  * **Glama Registry Listing:** `https://glama.ai/mcp/servers/MeghPatel-007/Md-memory-bridge`
  * **Primary Runners:** `uvx` (PyPI primary) + `npx` / `bunx` (npm wrapper)

---

## 2. Color System (Strict 1-Bit Ink & Paper)

| Token | Hex | Role | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-paper` | `#FFFFFF` | Primary Canvas | Main page background, matching the pure white cutout backdrop of `Brain.png`[cite: 1] |
| `--bg-surface` | `#F7F7F7` | Card / Terminal Fill | Subtle off-white surface for code blocks, terminal previews, and bento panels |
| `--bg-halftone` | `#EDEDED` | Halftone Dot / Grid | CSS radial-gradient halftone dot patterns and architectural grid lines |
| `--ink-primary` | `#0A0A0A` | Primary Ink & Borders | Headlines, primary buttons, 1.5px–2px structural borders, dark code block mode |
| `--ink-secondary` | `#4A4A4A` | Body Copy | Paragraphs, architectural descriptions, secondary labels |
| `--ink-muted` | `#7A7A7A` | Metadata & Captions | Version tags (`v0.1.0`), file paths (`~/.config/opencode`), line numbers |
| `--border-hairline` | `#D4D4D4` | Divider Lines | Section separators, table rules, and subtle sticker-edge contours |
| `--accent-invert-bg` | `#0A0A0A` | High-Contrast Inversion | Active tab pills, hover states, and the "Quickstart CLI" terminal card |
| `--accent-invert-fg` | `#FFFFFF` | Inverted Ink | Text and icons inside `#0A0A0A` inverted blocks |

### Surface Treatments
* **Halftone Pattern Overlay:** Use a subtle CSS halftone dot background (`radial-gradient(#0A0A0A 0.75px, transparent 0.75px)` at `8px × 8px` spacing, `6%` opacity) behind the Hero visual stage so `Brain.png` feels embedded in a printmaker's grid[cite: 1].
* **Die-Cut Sticker Elevation:** Wrap `Brain.png` and key interactive badges in a double-contour border (`4px` solid `#FFFFFF` inner padding + `1px` solid `#D4D4D4` outer outline + subtle `0 8px 24px rgba(0, 0, 0, 0.08)` drop shadow) to echo the physical sticker trim visible around the artwork[cite: 1].

---

## 3. Typography & Hierarchy

* **Display / Headings:** `'Space Grotesk'` or `'Inter Tight'` (`700` Bold, tight tracking `-0.03em`) — crisp neo-grotesque geometry that balances the organic stippling of the brain illustration[cite: 1].
* **Body Copy:** `'Inter'` (`400` Regular / `500` Medium, `16px` base, `1.6` line-height) — clean readability for documentation and architecture explanations.
* **Code, CLI & Badges:** `'JetBrains Mono'` (`400` / `600`, `13px–14px`) — used for `uvx` / `npx` / `bunx` commands, MCP JSON configs, file trees, and `/remember` skill syntax.

| Element | Font | Size (Desktop / Mobile) | Weight | Tracking |
| :--- | :--- | :--- | :--- | :--- |
| Hero H1 | Display | `56px` / `38px` | `700` | `-0.035em` |
| Section H2 | Display | `32px` / `26px` | `700` | `-0.025em` |
| Card Title H3 | Display | `18px` / `17px` | `600` | `-0.01em` |
| Body Lead | Body | `18px` / `16px` | `400` | `0em` |
| CLI / Code | Mono | `14px` / `13px` | `500` | `0em` |

---

## 4. Single-Page Layout & Section Architecture

### Section 0: Minimal Top Navigation (Sticky, `64px` height, `1px` bottom border)
* **Left:** Mini halftone brain icon (`28px`) + **`MB Memory Bridge`** in bold monospace/grotesque + `v0.1.0` pill badge[cite: 1].
* **Center:** Anchor links (`Architecture`, `Quickstart`, `Workflow`, `Registry`).
* **Right:** Two compact icon/text links:
  1. **Glama Verified** (`https://glama.ai/mcp/servers/MeghPatel-007/Md-memory-bridge`)
  2. **GitHub** (`https://github.com/MeghPatel-007/Md-memory-bridge`)

---

### Section 1: Hero — "Local-First Memory for AI Agents"
* **Layout:** 2-column split (`55%` copy & CLI launcher / `45%` interactive halftone brain stage) inside a `1200px` max-width container.
* **Left Column:**
  * **Eyebrow Pill:** `[ MCP SERVER • LOCAL STDIO • ZERO CLOUD ]`
  * **Headline:** **Give your AI agents a persistent Markdown brain.**
  * **Subheadline:** Scaffold a local Obsidian vault MCP bridge in seconds. Store, index, and recall structured context across OpenCode, Claude Code, and Cursor—100% on your own filesystem.
  * **Interactive Runner Switcher + Copy Box (Inverted `#0A0A0A` Terminal Pill):**
    * Tabs: `uvx (Recommended)` | `npx` | `bunx`
    * Command display with one-click copy button:
      * `uvx md-memory-bridge`
      * `npx @meghpatel-007/md-memory-bridge`
      * `bunx @meghpatel-007/md-memory-bridge`
  * **CTA Row:**
    * Primary Solid Button (`#0A0A0A` fill, `#FFFFFF` text): `View on Glama Registry ↗` → `https://glama.ai/mcp/servers/MeghPatel-007/Md-memory-bridge`
    * Secondary Outline Button (`#FFFFFF` fill, `1.5px solid #0A0A0A`): `GitHub Source ↗` → `https://github.com/MeghPatel-007/Md-memory-bridge`
* **Right Column (The Focal Visual):**
  * Halftone dot-grid backdrop frame containing `Brain.png` (`360px–420px`) styled with its signature die-cut white border and subtle float/tilt hover interaction (`transform: translateY(-4px) rotate(-1deg)`)[cite: 1].
  * Three floating monospace callout tags pinned around the brain with `1px` leader lines:
    * `01 / /remember skill`
    * `02 / mcp_vault_server.py`
    * `03 / Local .md Vault`

---

### Section 2: How It Works — 3-Step Pipeline Strip
* **Layout:** 3 equal-width cards separated by `1px` solid `#0A0A0A` borders (connected horizontally with `→` ASCII/SVG arrows).
* **Cards:**
  1. **01. Scaffold (`CLI`)** — Run one command to generate your MCP server, `/remember` skill instructions, and client config without overwriting existing files.
  2. **02. Capture (`/remember`)** — Trigger memory writes naturally during coding sessions; facts, decisions, and architecture notes save as clean human-readable Markdown.
  3. **03. Recall (`MCP stdio`)** — Every fresh session queries your local Obsidian vault over `stdio`—zero cloud latency, zero API lock-in, full Git/Drive backup control.

---

### Section 3: Core Architecture & Feature Bento Grid
* **Layout:** 2×2 asymmetric grid with sharp `1.5px solid #0A0A0A` borders and `0px–4px` crisp corners.
* **Card A (Large — Left): Live Vault & `stdio` Inspector**
  * Split mockup showing a `.md` memory note on the left (`memory/projects/md-bridge.md` with YAML frontmatter) and the JSON-RPC `tools/call` output on the right.
* **Card B (Top Right): Zero-Cloud Privacy**
  * No external vector databases, no OAuth gateways, no telemetry. Your notes stay plain `.md` files you own forever.
* **Card C (Bottom Right): Universal Client & Runner Support**
  * Works out of the box with OpenCode, Claude Desktop/Code, Cursor, and Windsurf via `uvx`, `npx`, or `bunx`.

---

### Section 4: Interactive Configuration Snippet ("Drop-In MCP Config")
* **Layout:** Single full-width dark ink card (`#0A0A0A` background, `#FFFFFF` text) with client selector tabs (`OpenCode`, `Claude Desktop`, `Cursor`).
* **Content:** Ready-to-copy JSON configuration block showing the `mcp` server entry pointing to the local vault path, paired with a `Copy JSON` button and a link to the Glama inspector page.

---

### Section 5: Registry & Open-Source Footer
* **Layout:** Clean 2-row horizontal footer separated by a `1px solid #D4D4D4` rule.
* **Top Row:** Small halftone brain mark (`32px`) + *"Built for local-first developers. Indexed on Glama & Open Source on GitHub."*[cite: 1]
* **Bottom Row:**
  * Left: `MIT License • Megh Patel (MeghPatel-007)`
  * Right Links: `Glama MCP Server` | `GitHub Repository` | `PyPI Package` | `Report an Issue`

---

## 5. Motion, Borders & Micro-Interactions
* **Zero Soft Blur Gradients:** Do not use colored drop shadows or glassmorphism blur. Keep shadows hard-edged or subtle neutral monochrome (`0 4px 0 #0A0A0A` on primary CTA press for a tactile mechanical-key feel).
* **Button Press Physics:**
  * Resting state: `transform: translate(0, 0); box-shadow: 3px 3px 0px #0A0A0A;`
  * Active/Hover state: `transform: translate(2px, 2px); box-shadow: 1px 1px 0px #0A0A0A;`
* **Brain Artwork Treatment:** Render `Brain.png` with `mix-blend-mode: normal` on `#FFFFFF` surfaces (or extract transparent PNG background so the white sticker rim sits cleanly over the subtle `#EDEDED` halftone dot grid)[cite: 1].
* **Responsive Breakpoints:**
  * `>= 1024px`: 2-column Hero, 3-column Pipeline, 2×2 Bento.
  * `< 1024px`: Single-column stack; Hero places `Brain.png` (`240px`) centered above the headline so the visual identity hits immediately on mobile[cite: 1].