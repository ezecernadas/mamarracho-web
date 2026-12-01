import { test } from "node:test";
import assert from "node:assert/strict";
import { embedUrl, enhanceChapters } from "../series.js";

function fakeChapter(id, title) {
  const listeners = {};
  const chapter = {
    dataset: { videoId: id, title },
    replacedWith: null,
    addEventListener: (type, fn) => { listeners[type] = fn; },
    replaceWith(node) { this.replacedWith = node; },
    click() {
      let prevented = false;
      listeners.click?.({ preventDefault: () => { prevented = true; } });
      return prevented;
    },
  };
  return chapter;
}

function fakeRoot(chapters) {
  return {
    querySelectorAll: (selector) => (selector === "a.chapter[data-video-id]" ? chapters : []),
    ownerDocument: undefined,
    createElement: (tag) => ({ tagName: tag.toUpperCase(), attrs: {}, setAttribute(k, v) { this.attrs[k] = v; } }),
  };
}

test("embedUrl builds a privacy-enhanced autoplay URL", () => {
  assert.equal(embedUrl("abc"), "https://www.youtube-nocookie.com/embed/abc?autoplay=1&rel=0");
});

test("enhanceChapters swaps a clicked chapter for an iframe", () => {
  const a = fakeChapter("eOMyIJAJUNY", "Voy a Abrir mi Propio Restaurante");
  const b = fakeChapter("lGNFnWwWsOw", "Buscando la Mejor Cookie");
  const root = fakeRoot([a, b]);

  assert.equal(enhanceChapters(root, root), 2);
  assert.equal(a.click(), true, "click should prevent navigation");

  const iframe = a.replacedWith;
  assert.equal(iframe.tagName, "IFRAME");
  assert.equal(iframe.attrs.src, embedUrl("eOMyIJAJUNY"));
  assert.equal(iframe.attrs.title, "Voy a Abrir mi Propio Restaurante");
  assert.match(iframe.attrs.allow, /autoplay/);
  assert.equal(b.replacedWith, null, "other chapters stay untouched");
});
