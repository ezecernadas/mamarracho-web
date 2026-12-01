// Replays the hero sticker's stop-motion "boil" (defined in CSS) when someone hovers it with a mouse or taps it.
// The CSS animation runs a few seconds on load and then rests; under reduced motion there is no animation at all.

export function replayBoil(img) {
  const animations = img.getAnimations();
  // play() on a finished CSS animation rewinds it to the start.
  for (const animation of animations) animation.play();
  return animations.length;
}

export function enhanceSticker(root) {
  const art = root.querySelector(".hero__art");
  if (!art) return false;
  const img = art.querySelector("img");
  art.addEventListener("pointerenter", (event) => {
    // Touch fires pointerenter right before click; let the click handle it.
    if (event.pointerType === "mouse") replayBoil(img);
  });
  art.addEventListener("click", () => replayBoil(img));
  return true;
}

if (typeof document !== "undefined") {
  enhanceSticker(document);
}
