"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const { create } = require("../assets/frame-pacer.js");

function countFrames(refreshHz, seconds = 1) {
  const pacer = create(120);
  const frameCount = Math.round(refreshHz * seconds);
  let rendered = 0;
  for (let i = 0; i < frameCount; i += 1) {
    if (pacer.shouldRender(i * 1000 / refreshHz)) rendered += 1;
  }
  return rendered;
}

test("renders on every 120 Hz display frame", () => {
  assert.equal(countFrames(120), 120);
});

test("does not invent frames on a 60 Hz display", () => {
  assert.equal(countFrames(60), 60);
});

test("renders at the display limit on a 90 Hz device", () => {
  assert.equal(countFrames(90), 90);
});

test("paces 144 Hz displays near 120 updates per second", () => {
  assert.equal(countFrames(144), 120);
});

test("paces 165 Hz displays near 120 updates per second", () => {
  assert.equal(countFrames(165), 120);
});

test("paces 240 Hz displays near 120 updates per second", () => {
  assert.equal(countFrames(240), 120);
});

test("reset starts a fresh frame interval after visibility changes", () => {
  const pacer = create(120);
  assert.equal(pacer.shouldRender(0), true);
  assert.equal(pacer.shouldRender(4), false);
  pacer.reset();
  assert.equal(pacer.shouldRender(5000), true);
});

test("rejects invalid target rates and ignores invalid timestamps", () => {
  assert.throws(() => create(0), RangeError);
  assert.throws(() => create(Infinity), RangeError);
  const pacer = create(120);
  assert.equal(pacer.shouldRender(NaN), false);
});
