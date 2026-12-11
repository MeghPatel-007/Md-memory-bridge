"use strict";

const { test } = require("node:test");
const assert = require("node:assert/strict");
const path = require("node:path");

const launcher = require("../bin/md-memory-bridge.js");

test("parseVersion extracts major.minor.patch", () => {
  assert.deepEqual(launcher.parseVersion("Python 3.14.2"), [3, 14, 2]);
  assert.deepEqual(launcher.parseVersion("Python 3.9"), [3, 9, 0]);
  assert.equal(launcher.parseVersion("no version here"), null);
});

test("versionAtLeast compares numerically", () => {
  assert.equal(launcher.versionAtLeast([3, 14, 0], [3, 14, 0]), true);
  assert.equal(launcher.versionAtLeast([3, 13, 9], [3, 14, 0]), false);
  assert.equal(launcher.versionAtLeast([3, 15, 0], [3, 14, 0]), true);
  assert.equal(launcher.versionAtLeast([4, 0, 0], [3, 14, 0]), true);
});

test("uvxArgs routes uvx directly and uv via tool run", () => {
  const uvx = launcher.uvxArgs(path.join("bin", "uvx"));
  assert.equal(path.basename(uvx[0]), "uvx");
  assert.equal(uvx[1], "md-memory-bridge");

  const uv = launcher.uvxArgs(path.join("bin", "uv"));
  assert.equal(path.basename(uv[0]), "uv");
  assert.deepEqual(uv.slice(1), ["tool", "run", "md-memory-bridge"]);
});
