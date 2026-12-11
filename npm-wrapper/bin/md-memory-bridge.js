#!/usr/bin/env node
"use strict";

/**
 * Thin npx/bunx launcher for the Python md-memory-bridge package.
 *
 * Order of attempts:
 *   1. uvx on PATH (or ~/.local/bin)  -> run the PyPI package
 *   2. Prompt: install uv now, or fall back to Python/pip
 *   3. Python >= 3.14 via pip into an isolated venv under ~/.cache
 *
 * All launcher chatter goes to stderr so MCP protocol stdout stays clean.
 * Force a path non-interactively with MD_MEMORY_BRIDGE_LAUNCHER=uv|pip.
 */

const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const readline = require("node:readline/promises");

const IS_WIN = process.platform === "win32";
const PACKAGE = "md-memory-bridge";

function log(...args) {
  console.error(...args);
}

function pathDirs() {
  return (process.env.PATH || "").split(path.delimiter).filter(Boolean);
}

function exeNames(base) {
  if (!IS_WIN) return [base];
  const exts = (process.env.PATHEXT || ".EXE;.CMD;.BAT").split(";").filter(Boolean);
  return [base, ...exts.map((ext) => base + ext.toLowerCase())];
}

function findOnPath(base) {
  for (const dir of pathDirs()) {
    for (const name of exeNames(base)) {
      const full = path.join(dir, name);
      if (fs.existsSync(full)) return full;
    }
  }
  return null;
}

function localBin() {
  return path.join(os.homedir(), ".local", "bin");
}

function findTool(base) {
  const onPath = findOnPath(base);
  if (onPath) return onPath;
  for (const dir of [localBin(), path.join(os.homedir(), ".cargo", "bin")]) {
    for (const name of exeNames(base)) {
      const full = path.join(dir, name);
      if (fs.existsSync(full)) return full;
    }
  }
  return null;
}

function findUvx() {
  const direct = findTool("uvx");
  if (direct) return direct;
  const uv = findTool("uv");
  if (!uv) return null;
  for (const name of exeNames("uvx")) {
    const sibling = path.join(path.dirname(uv), name);
    if (fs.existsSync(sibling)) return sibling;
  }
  return uv; // `uv tool run` is the same entry point
}

function uvxArgs(uvxPath) {
  return path.basename(uvxPath).toLowerCase().startsWith("uvx")
    ? [uvxPath, PACKAGE]
    : [uvxPath, "tool", "run", PACKAGE];
}

function run(cmd, args) {
  const result = spawnSync(cmd, args, { stdio: "inherit" });
  if (result.error) {
    log(`error: failed to run ${cmd}: ${result.error.message}`);
    return 1;
  }
  if (result.signal) return 1;
  return result.status ?? 1;
}

function runUv(argv) {
  const uvx = findUvx();
  if (!uvx) return null;
  const [cmd, ...prefix] = uvxArgs(uvx);
  return run(cmd, [...prefix, ...argv]);
}

function installUv() {
  log("Installing uv (https://docs.astral.sh/uv/) ...");
  let result;
  if (IS_WIN) {
    result = spawnSync(
      findOnPath("powershell") || "powershell.exe",
      ["-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
       "irm https://astral.sh/uv/install.ps1 | iex"],
      { stdio: "inherit" },
    );
  } else {
    result = spawnSync(
      findOnPath("sh") || "/bin/sh",
      ["-c", "curl -LsSf https://astral.sh/uv/install.sh | sh"],
      { stdio: "inherit" },
    );
  }
  if (result.error || result.status !== 0) {
    log("error: uv installation failed. Install it manually: https://docs.astral.sh/uv/getting-started/installation/");
    return null;
  }
  return findUvx();
}

function parseVersion(text) {
  const m = /(\d+)\.(\d+)(?:\.(\d+))?/.exec(text || "");
  if (!m) return null;
  return [Number(m[1]), Number(m[2]), Number(m[3] || 0)];
}

function versionAtLeast(version, min) {
  for (let i = 0; i < 3; i++) {
    if (version[i] !== min[i]) return version[i] > min[i];
  }
  return true;
}

function pythonCandidates() {
  return IS_WIN
    ? [["py", ["-3.14"]], ["python3.14", []], ["python", []], ["python3", []]]
    : [["python3.14", []], ["python3", []], ["python", []]];
}

function findPython() {
  for (const [cmd, prefix] of pythonCandidates()) {
    const found = cmd === "py" ? findOnPath("py") : findTool(cmd);
    if (!found) continue;
    const res = spawnSync(found, [...prefix, "--version"], { encoding: "utf8" });
    const version = parseVersion(res.stdout || res.stderr || "");
    if (version && versionAtLeast(version, [3, 14, 0])) {
      return { cmd: found, prefix, version };
    }
    if (version) {
      log(`note: ${cmd} is Python ${version.join(".")}, need >= 3.14, skipping`);
    }
  }
  return null;
}

function venvPaths() {
  const dir = path.join(os.homedir(), ".cache", PACKAGE, "venv");
  const bin = IS_WIN ? path.join(dir, "Scripts") : path.join(dir, "bin");
  const exe = IS_WIN ? "md-memory-bridge.exe" : "md-memory-bridge";
  const py = IS_WIN ? "python.exe" : "python";
  return { dir, python: path.join(bin, py), exe: path.join(bin, exe) };
}

function runPip(argv) {
  const py = findPython();
  if (!py) {
    log("error: no Python >= 3.14 found for the pip fallback.");
    log("Install Python 3.14+ (https://www.python.org/downloads/) or choose the uv option.");
    return 1;
  }
  const venv = venvPaths();
  if (!fs.existsSync(venv.exe)) {
    log(`Creating isolated environment with ${py.cmd} ${py.version.join(".")} ...`);
    if (run(py.cmd, [...py.prefix, "-m", "venv", venv.dir]) !== 0) return 1;
    log(`Installing ${PACKAGE} from PyPI with pip ...`);
    if (run(venv.python, ["-m", "pip", "install", "--upgrade", PACKAGE]) !== 0) return 1;
  }
  return run(venv.exe, argv);
}

async function promptChoice() {
  const rl = readline.createInterface({ input: process.stdin, output: process.stderr });
  try {
    log("uv was not found on this machine.");
    log("  1) Download and install uv now (recommended, one-time)");
    log("  2) Use Python/pip instead (needs Python >= 3.14)");
    log("  3) Exit");
    const answer = (await rl.question("Choose [1/2/3] (default 1): ")).trim().toLowerCase();
    if (answer === "2" || answer === "pip") return "pip";
    if (answer === "3" || answer === "exit" || answer === "q") return "exit";
    return "uv";
  } catch {
    return "uv";
  } finally {
    rl.close();
  }
}

async function main(argv) {
  const forced = (process.env.MD_MEMORY_BRIDGE_LAUNCHER || "").toLowerCase();

  if (forced === "pip") return runPip(argv);

  const viaUv = runUv(argv);
  if (viaUv !== null) return viaUv;

  if (!process.stdin.isTTY && forced !== "uv") {
    log("error: uv/uvx not found and stdin is not interactive.");
    log("Install uv: https://docs.astral.sh/uv/getting-started/installation/");
    log("Or set MD_MEMORY_BRIDGE_LAUNCHER=pip to use Python >= 3.14 with pip.");
    return 1;
  }

  const choice = forced === "uv" ? "uv" : await promptChoice();
  if (choice === "exit") return 1;
  if (choice === "pip") return runPip(argv);

  const uvx = installUv();
  if (!uvx) return 1;
  const [cmd, ...prefix] = uvxArgs(uvx);
  return run(cmd, [...prefix, ...argv]);
}

if (require.main === module) {
  main(process.argv.slice(2)).then(
    (code) => process.exit(code),
    (err) => {
      log(`error: ${err.message}`);
      process.exit(1);
    },
  );
}

module.exports = {
  parseVersion,
  versionAtLeast,
  findUvx,
  uvxArgs,
  findPython,
  promptChoice,
};
