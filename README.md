# Mamarracho! — landing

Static page built with plain HTML and CSS. It has no build step.

## Preview

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

Serve the page over HTTP. If you open `index.html` straight from disk (`file://`), Chrome blocks the CSS
mask that draws the navbar logo.

## Update the next pop up

Edit the block between `<!-- POPUP:START -->` and `<!-- POPUP:END -->` in `index.html`.
When the address changes, update it in three places: the visible text, the "Cómo llegar" link and the
map `<iframe>` (`q=` parameter, with spaces as `+`). The "no pop up announced" version is in the same block,
commented out.

## Tests

```bash
python3 -m unittest discover -s tests
```
