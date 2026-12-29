"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const dataDir = path.join(root, "data");
const registry = JSON.parse(fs.readFileSync(path.join(dataDir, "utsav-source-registry.json"), "utf8"));
const sourceIds = new Set(registry.sources.map((source) => source.id));
const datasets = fs.readdirSync(dataDir)
  .filter((name) => /^utsav-.*-2027\.json$/.test(name))
  .map((name) => ({ name, data: JSON.parse(fs.readFileSync(path.join(dataDir, name), "utf8")) }));

test("every 2027 Utsav dataset has unique event IDs and valid ISO calendar dates", () => {
  assert.ok(datasets.length > 0, "Expected regional Utsav datasets");
  for (const { name, data } of datasets) {
    assert.equal(data.year, 2027, name + " must identify the 2027 calendar year");
    assert.ok(Array.isArray(data.events), name + " must contain an events array");
    const ids = new Set();
    for (const event of data.events) {
      assert.ok(event.id && typeof event.id === "string", name + " event requires an ID");
      assert.ok(!ids.has(event.id), name + " contains duplicate event ID: " + event.id);
      ids.add(event.id);
      assert.ok(event.name && typeof event.name === "string", name + " event requires a name");
      assert.ok(event.category && typeof event.category === "string", name + " event requires a category");
      assert.match(event.date, /^2027-\d{2}-\d{2}$/, name + " event date must be a 2027 ISO date");
      const parsed = new Date(event.date + "T00:00:00Z");
      assert.equal(parsed.toISOString().slice(0, 10), event.date, name + " contains an impossible date: " + event.date);
    }
  }
});

test("every event source ID resolves to the shared source registry", () => {
  for (const { name, data } of datasets) {
    for (const event of data.events) {
      for (const sourceId of event.sourceIds || []) {
        assert.ok(sourceIds.has(sourceId), name + " event " + event.id + " references unknown source " + sourceId);
      }
    }
  }
});

test("regional Utsav events are ordered chronologically for predictable list rendering", () => {
  for (const { name, data } of datasets) {
    for (let index = 1; index < data.events.length; index += 1) {
      assert.ok(
        data.events[index - 1].date <= data.events[index].date,
        name + " events must be chronological: " + data.events[index - 1].id + " precedes " + data.events[index].id
      );
    }
  }
});
