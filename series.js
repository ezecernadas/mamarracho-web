// Progressive enhancement for the series section: each chapter is a link to YouTube.
// With JS, clicking it plays the video in place instead (the player loads only on demand).

export function embedUrl(id) {
  return `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?autoplay=1&rel=0`;
}

export function enhanceChapters(root, doc = root.ownerDocument ?? root) {
  const chapters = root.querySelectorAll("a.chapter[data-video-id]");
  for (const chapter of chapters) {
    chapter.addEventListener("click", (event) => {
      event.preventDefault();
      const iframe = doc.createElement("iframe");
      iframe.setAttribute("class", "chapter__player");
      iframe.setAttribute("src", embedUrl(chapter.dataset.videoId));
      iframe.setAttribute("title", chapter.dataset.title);
      iframe.setAttribute("allow", "autoplay; encrypted-media; picture-in-picture");
      iframe.setAttribute("allowfullscreen", "");
      chapter.replaceWith(iframe);
    });
  }
  return chapters.length;
}

if (typeof document !== "undefined") {
  enhanceChapters(document);
}
