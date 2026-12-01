import { test } from "node:test";
import assert from "node:assert/strict";
import { replayBoil, enhanceSticker } from "../sticker.js";

function fakeImg(animationCount = 1) {
  const animations = Array.from({ length: animationCount }, () => ({ plays: 0, play() { this.plays += 1; } }));
  return { animations, getAnimations: () => animations };
}

function fakeArt(img) {
  const listeners = {};
  return {
    listeners,
    querySelector: (sel) => (sel === "img" ? img : null),
    addEventListener: (type, fn) => { listeners[type] = fn; },
  };
}

test("replayBoil restarts every animation on the image", () => {
  const img = fakeImg(1);
  assert.equal(replayBoil(img), 1);
  assert.equal(img.animations[0].plays, 1);
});

test("replayBoil is a no-op when reduced motion removed the animation", () => {
  assert.equal(replayBoil(fakeImg(0)), 0);
});

test("enhanceSticker replays on mouse hover and on tap, not on touch hover", () => {
  const img = fakeImg(1);
  const art = fakeArt(img);
  const root = { querySelector: (sel) => (sel === ".hero__art" ? art : null) };

  assert.equal(enhanceSticker(root), true);
  art.listeners.pointerenter({ pointerType: "touch" });
  assert.equal(img.animations[0].plays, 0, "touch pointerenter is followed by a click; don't double-trigger");
  art.listeners.pointerenter({ pointerType: "mouse" });
  assert.equal(img.animations[0].plays, 1);
  art.listeners.click();
  assert.equal(img.animations[0].plays, 2);
});

test("enhanceSticker returns false when there is no sticker", () => {
  assert.equal(enhanceSticker({ querySelector: () => null }), false);
});
