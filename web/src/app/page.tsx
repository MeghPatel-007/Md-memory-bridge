"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";
import Image from "next/image";

const GITHUB_URL = "https://github.com/MeghPatel-007/Md-memory-bridge";
const GLAMA_URL = "https://glama.ai/mcp/servers/MeghPatel-007/Md-memory-bridge";
const PYPI_URL = "https://pypi.org/project/md-memory-bridge/";

const RUNNERS = [
  { id: "uvx", label: "uvx · recommended", command: "uvx md-memory-bridge install" },
  {
    id: "npx",
    label: "npx",
    command: "npx --yes --package md-memory-bridge md-memory-bridge install",
  },
  {
    id: "bunx",
    label: "bunx",
    command: "bunx --package md-memory-bridge md-memory-bridge install",
  },
] as const;

type RunnerId = (typeof RUNNERS)[number]["id"];

const MCP_CONFIG = `{
  "mcpServers": {
    "memory-bridge": {
      "command": "uvx",
      "args": ["md-memory-bridge"],
      "env": { "OBSIDIAN_VAULT_PATH": "/path/to/your/vault" }
    }
  }
}`;

const CLIENTS = ["OpenCode", "Claude Desktop", "Cursor"] as const;

const STEPS = [
  {
    num: "01",
    title: "Scaffold",
    body: "One command prompts for scope and vault path, copies the skills + templates, and merges the MCP config with a backup, never overwriting your files.",
  },
  {
    num: "02",
    title: "Capture",
    body: "Say remember during a session. The dense record (context, decisions, files, evidence) is written to locked raw/<slug>.md as clean Markdown.",
  },
  {
    num: "03",
    title: "Recall",
    body: "A fresh session searches the vault first, then retrieves the best hit over stdio. Zero cloud latency, plain .md you own, Git/Drive backup friendly.",
  },
];

function Eyebrow({
  children,
  className = "",
  style,
}: {
  children: React.ReactNode;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <span
      style={style}
      className={`inline-flex w-fit rounded-full border border-ink px-2.5 py-1 font-mono text-[11px] font-bold tracking-wide text-ink ${className}`}
    >
      {children}
    </span>
  );
}

function SectionHead({ eyebrow, title }: { eyebrow: string; title: string }) {
  return (
    <div className="flex flex-col gap-2.5">
      <Eyebrow>{eyebrow}</Eyebrow>
      <h2 className="font-display text-[26px] font-bold leading-[1.1] tracking-[-0.025em] text-ink lg:text-[32px]">
        {title}
      </h2>
    </div>
  );
}

export default function Home() {
  const [runner, setRunner] = useState<RunnerId>("uvx");
  const [client, setClient] = useState<(typeof CLIENTS)[number]>("OpenCode");
  const [copied, setCopied] = useState<"runner" | "config" | null>(null);
  const [cmdVisible, setCmdVisible] = useState(true);
  const switchToken = useRef(0);

  const activeCommand = RUNNERS.find((r) => r.id === runner)?.command ?? "";

  // Runner switch: fade out, swap command, fade in. Transitions retarget on
  // rapid clicks (token cancels stale swaps), unlike keyframe restarts.
  function selectRunner(id: RunnerId) {
    if (id === runner) return;
    const token = ++switchToken.current;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    setCmdVisible(false);
    window.setTimeout(() => {
      if (switchToken.current !== token) return;
      setRunner(id);
      requestAnimationFrame(() =>
        requestAnimationFrame(() => {
          if (switchToken.current === token) setCmdVisible(true);
        }),
      );
    }, reduced ? 0 : 120);
  }

  // One-shot scroll reveals for below-fold sections.
  useEffect(() => {
    const targets = document.querySelectorAll<HTMLElement>("[data-reveal]");
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add("revealed");
            observer.unobserve(entry.target);
          }
        }
      },
      { threshold: 0.15 },
    );
    targets.forEach((t) => observer.observe(t));
    return () => observer.disconnect();
  }, []);

  async function copy(text: string, which: "runner" | "config") {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(which);
      window.setTimeout(() => setCopied(null), 1600);
    } catch {
      setCopied(null);
    }
  }

  return (
    <div className="flex min-h-full flex-col bg-paper text-ink">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            name: "MB Memory Bridge",
            description:
              "Obsidian-backed MCP server that captures coding sessions as Markdown and recalls them in any MCP client. 100% local, zero cloud.",
            url: "https://md-memory-bridge-web.vercel.app",
            applicationCategory: "DeveloperApplication",
            operatingSystem: "Windows, macOS, Linux",
            softwareVersion: "0.2.1",
            license: "https://github.com/MeghPatel-007/Md-memory-bridge/blob/main/LICENSE",
            author: { "@type": "Person", name: "Megh Patel" },
            offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
          }),
        }}
      />
      {/* NAV */}
      <header className="sticky top-0 z-10 border-b border-hairline bg-paper">
        <div className="mx-auto flex h-16 w-full max-w-[1440px] items-center justify-between px-6 lg:px-12">
          <div className="flex items-center gap-2.5">
            <Image src="/brain.png" alt="" width={28} height={28} />
            <span className="font-mono text-sm font-bold">MD Memory Bridge</span>
            <span className="rounded-full border border-ink px-2 py-0.5 font-mono text-[11px]">
              v0.2.1
            </span>
          </div>
          <nav className="hidden items-center gap-7 text-sm font-medium text-ink-2 md:flex">
            <a className="hover:text-ink" href="#architecture">Architecture</a>
            <a className="hover:text-ink" href="#quickstart">Quickstart</a>
            <a className="hover:text-ink" href="#workflow">Workflow</a>
            <a className="hover:text-ink" href="#registry">Registry</a>
          </nav>
          <div className="flex items-center gap-5 font-mono text-xs">
            <a className="hover:underline" href={GLAMA_URL} target="_blank" rel="noreferrer">
              Glama Verified ↗
            </a>
            <a className="hover:underline" href={GITHUB_URL} target="_blank" rel="noreferrer">
              GitHub ↗
            </a>
          </div>
        </div>
      </header>

      <main className="flex flex-col">
        {/* HERO */}
        <section className="mx-auto grid w-full max-w-[1440px] items-center gap-14 px-6 py-14 lg:grid-cols-[55%_45%] lg:px-[120px] lg:py-[72px]">
          <div className="flex flex-col gap-6">
            <Eyebrow
              className="hero-in"
              style={{ "--rise": "0px", "--d": "0ms" } as CSSProperties}
            >
              [ MCP SERVER • LOCAL STDIO • ZERO CLOUD ]
            </Eyebrow>
            <h1
              className="hero-in font-display text-[38px] font-bold leading-[1.04] tracking-[-0.035em] lg:text-[56px]"
              style={{ "--rise": "10px", "--d": "0ms" } as CSSProperties}
            >
              Give your AI agents a persistent Markdown brain.
            </h1>
            <p
              className="hero-in text-lg leading-[1.6] text-ink-2"
              style={{ "--rise": "6px", "--d": "70ms" } as CSSProperties}
            >
              Capture every coding session into a local Obsidian vault. Search
              it, recall it, cite it in OpenCode, Claude Code, Cursor, or any
              MCP client. 100% on your own filesystem.
            </p>

            <div
              className="hero-in hard-shadow rounded border border-ink bg-ink text-paper"
              style={{ "--rise": "6px", "--d": "130ms" } as CSSProperties}
            >
              <div className="flex flex-wrap gap-2 px-3.5 py-2.5" role="tablist" aria-label="Runner">
                {RUNNERS.map((r) => (
                  <button
                    key={r.id}
                    role="tab"
                    aria-selected={runner === r.id}
                    onClick={() => selectRunner(r.id)}
                    className={`tab-pill rounded-full border border-paper px-2.5 py-1 font-mono text-xs font-bold ${
                      runner === r.id
                        ? "bg-paper text-ink"
                        : "bg-ink text-paper hover:bg-[#1a1a1a]"
                    }`}
                  >
                    {r.label}
                  </button>
                ))}
              </div>
              <div className="flex items-center justify-between gap-3 border-t border-hairline px-4 py-3.5">
                <code className="break-all font-mono text-sm font-bold">
                  <span className={`cmd-swap ${cmdVisible ? "" : "cmd-swap-out"}`}>
                    $ {activeCommand}
                  </span>
                </code>
                <button
                  onClick={() => copy(activeCommand, "runner")}
                  className="pressable shrink-0 rounded-sm border border-paper px-2.5 py-1 font-mono text-[11px] font-bold hover:bg-paper hover:text-ink"
                >
                  {copied === "runner" ? "COPIED" : "COPY"}
                </button>
              </div>
            </div>

            <div
              className="hero-in flex flex-wrap gap-3.5"
              style={{ "--rise": "6px", "--d": "190ms" } as CSSProperties}
            >
              <a
                href={GLAMA_URL}
                target="_blank"
                rel="noreferrer"
                className="hard-shadow-press rounded-sm bg-ink px-5 py-3 text-[15px] font-medium text-paper"
              >
                View on Glama Registry ↗
              </a>
              <a
                href={GITHUB_URL}
                target="_blank"
                rel="noreferrer"
                className="hard-shadow-press rounded-sm border-[1.5px] border-ink bg-paper px-5 py-3 text-[15px] font-medium text-ink"
              >
                GitHub Source ↗
              </a>
            </div>
          </div>

          <div
            className="hero-in halftone-dots border border-dashed border-hairline p-7"
            style={{ "--rise": "0px", "--d": "40ms" } as CSSProperties}
          >
            <div className="motion-safe:transition-transform motion-safe:duration-200 motion-safe:hover:-translate-y-1 motion-safe:hover:-rotate-1 border border-hairline bg-paper p-2.5 shadow-[0_8px_24px_rgba(0,0,0,0.08)]">
              <Image
                src="/brain.png"
                alt="Halftone anatomical brain illustration"
                width={400}
                height={400}
                priority
                className="h-auto w-full"
              />
            </div>
            <p className="mt-3.5 flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11px] text-ink">
              <span>01 / remember captures</span>
              <span>02 / raw/&lt;slug&gt;.md locked</span>
              <span>03 / search → retrieve</span>
            </p>
          </div>
        </section>

        {/* PIPELINE */}
        <section id="workflow" className="mx-auto flex w-full max-w-[1440px] flex-col gap-7 px-6 py-16 lg:px-[120px]">
          <SectionHead eyebrow="[ WORKFLOW ]" title="How it works" />
          <div data-reveal className="flex flex-col items-stretch gap-4 lg:flex-row lg:items-center">
            {STEPS.map((s, i) => (
              <div key={s.num} className="contents">
                <article className="flex flex-1 flex-col gap-3 rounded border-[1.5px] border-ink bg-paper px-[22px] py-[22px]">
                  <span className="font-mono text-[13px] font-bold text-muted-ink">{s.num}</span>
                  <h3 className="font-display text-xl font-bold text-ink">{s.title}</h3>
                  <p className="text-[15px] leading-[1.55] text-ink-2">{s.body}</p>
                </article>
                {i < STEPS.length - 1 && (
                  <span aria-hidden className="hidden font-display text-xl font-bold lg:block">→</span>
                )}
              </div>
            ))}
          </div>
        </section>

        {/* BENTO */}
        <section id="architecture" className="mx-auto flex w-full max-w-[1440px] flex-col gap-7 px-6 py-16 lg:px-[120px]">
          <SectionHead eyebrow="[ ARCHITECTURE ]" title="Core architecture" />
          <div data-reveal className="grid gap-4 lg:grid-cols-[5fr_4fr]">
            <article className="flex flex-col gap-4 rounded border-[1.5px] border-ink bg-paper px-6 py-6">
              <h3 className="font-display text-xl font-bold">Live vault &amp; stdio inspector</h3>
              <div className="grid gap-3.5 sm:grid-cols-2">
                <div className="flex flex-col gap-2 rounded-sm border border-hairline bg-surface px-4 py-4 font-mono text-xs leading-relaxed">
                  <span className="font-bold text-muted-ink">raw/uvx-test-session.md</span>
                  <span className="font-display text-base font-bold text-ink"># Uvx Test Session</span>
                  <span className="text-ink-2">
                    The uvx end-to-end test saved this dense record: context,
                    decisions, files touched, evidence.
                  </span>
                  <span className="text-muted-ink">Session ID: ses_example</span>
                </div>
                <div className="flex flex-col gap-2 rounded-sm bg-ink px-4 py-4 font-mono text-xs leading-relaxed text-paper">
                  <span className="font-bold">tools/call → search</span>
                  <span className="text-halftone">&quot;uvx end to end&quot;</span>
                  <span>→ raw/uvx-test-session.md</span>
                  <span className="text-halftone">The uvx end-to-end test…</span>
                </div>
              </div>
            </article>

            <div className="flex flex-col gap-4">
              <article className="flex flex-1 flex-col gap-2.5 rounded border-[1.5px] border-ink bg-paper px-6 py-[22px]">
                <h3 className="font-display text-xl font-bold">Zero-cloud privacy</h3>
                <p className="text-[15px] leading-[1.55] text-ink-2">
                  No vector database, no OAuth gateway, no telemetry. Your notes
                  stay plain .md files you own forever: readable in Obsidian,
                  greppable in your terminal, versionable in git.
                </p>
              </article>
              <article className="flex flex-1 flex-col gap-3 rounded border-[1.5px] border-ink bg-paper px-6 py-[22px]">
                <h3 className="font-display text-xl font-bold">Universal client &amp; runner support</h3>
                <p className="text-[15px] leading-[1.55] text-ink-2">
                  Works out of the box with OpenCode, Claude Code, Cursor, and
                  Windsurf, launched via uvx, npx, or bunx.
                </p>
                <div className="flex flex-wrap gap-2">
                  {["uvx", "npx", "bunx", "pip fallback"].map((chip) => (
                    <span key={chip} className="rounded-full border border-ink px-2.5 py-1 font-mono text-xs font-bold">
                      {chip}
                    </span>
                  ))}
                </div>
              </article>
            </div>
          </div>
        </section>

        {/* CONFIG */}
        <section id="quickstart" className="mx-auto flex w-full max-w-[1440px] flex-col gap-6 px-6 py-16 lg:px-[120px]">
          <SectionHead eyebrow="[ QUICKSTART ]" title="Drop-in MCP config" />
          <div data-reveal className="hard-shadow flex flex-col gap-[18px] rounded border border-ink bg-ink px-7 py-[26px] text-paper">
            <div className="flex flex-wrap gap-2" role="tablist" aria-label="MCP client">
              {CLIENTS.map((c) => (
                <button
                  key={c}
                  role="tab"
                  aria-selected={client === c}
                  onClick={() => setClient(c)}
                  className={`tab-pill rounded-full border border-paper px-3 py-1 font-mono text-xs font-bold ${
                    client === c ? "bg-paper text-ink" : "bg-ink text-paper hover:bg-[#1a1a1a]"
                  }`}
                >
                  {c}
                </button>
              ))}
            </div>
            <pre className="overflow-x-auto rounded-sm border border-hairline bg-[#111111] px-[18px] py-4 font-mono text-[13px] leading-relaxed">
              {MCP_CONFIG}
            </pre>
            <div className="flex items-center gap-[18px]">
              <button
                onClick={() => copy(MCP_CONFIG, "config")}
                className="pressable rounded-sm border border-paper px-3.5 py-2 font-mono text-xs font-bold hover:bg-paper hover:text-ink"
              >
                {copied === "config" ? "COPIED" : "COPY JSON"}
              </button>
              <a
                href={GLAMA_URL}
                target="_blank"
                rel="noreferrer"
                className="font-mono text-xs hover:underline"
              >
                Inspect it on Glama ↗
              </a>
            </div>
          </div>
        </section>
      </main>

      {/* FOOTER */}
      <footer id="registry" className="border-t border-hairline">
        <div className="mx-auto flex w-full max-w-[1440px] flex-wrap items-center justify-between gap-4 px-6 py-[30px] lg:px-[120px]">
          <span className="font-mono text-xs text-ink-2">
            MIT License • Megh Patel (MeghPatel-007)
          </span>
          <nav className="flex flex-wrap gap-x-[22px] gap-y-2 font-mono text-xs">
            <a className="hover:underline" href={GLAMA_URL} target="_blank" rel="noreferrer">Glama MCP Server ↗</a>
            <a className="hover:underline" href={GITHUB_URL} target="_blank" rel="noreferrer">GitHub Repository ↗</a>
            <a className="hover:underline" href={PYPI_URL} target="_blank" rel="noreferrer">PyPI Package ↗</a>
            <a className="hover:underline" href={`${GITHUB_URL}/issues`} target="_blank" rel="noreferrer">Report an Issue ↗</a>
          </nav>
        </div>
      </footer>
    </div>
  );
}
