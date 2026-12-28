"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");

test("all local HTML src and href assets exist", () => {
  const references = [...html.matchAll(/(?:src|href)=["']([^"']+)["']/g)]
    .map((match) => match[1])
    .filter((value) => !/^(?:[a-z]+:|#|\/|data:)/i.test(value));
  for (const reference of references) {
    const localPath = decodeURIComponent(reference.split(/[?#]/, 1)[0]);
    assert.ok(fs.existsSync(path.join(root, localPath)), "Missing local asset: " + reference);
  }
});

test("every declared manifest icon exists", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));
  for (const icon of manifest.icons || []) {
    assert.ok(fs.existsSync(path.join(root, icon.src)), "Missing manifest icon: " + icon.src);
  }
});

test("every registered service worker points to an existing file", () => {
  const registrations = [...html.matchAll(/serviceWorker\.register\(["']([^"']+)["']/g)];
  for (const registration of registrations) {
    assert.ok(fs.existsSync(path.join(root, registration[1])), "Missing service worker: " + registration[1]);
  }
});

test("inline application scripts parse successfully", () => {
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((match) => match[1]);
  assert.ok(scripts.length > 0, "Expected at least one inline application script");
  for (const source of scripts) assert.doesNotThrow(() => new Function(source));
});

test("selection feedback uses an in-control pulse instead of a pointer focus box", () => {
  assert.match(html, /:focus:not\\(:focus-visible\\)\\{outline:none!important\\}/);
  assert.match(html, /\\.kd-selection-wave\\{[^}]*animation:kd-selection-wave/);
  assert.match(html, /@keyframes kd-selection-wave/);
  assert.match(html, /prefers-reduced-motion:reduce\\)\\{\\.kd-selection-wave/);
  assert.match(html, /installSelectionFeedback/);
  assert.match(html, /addEventListener\\('pointerdown'/);
  assert.match(html, /addEventListener\\('keydown'/);
});
