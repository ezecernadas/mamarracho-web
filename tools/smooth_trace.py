"""Re-trace a flat-color RGBA illustration with smooth curves.

Each palette color becomes its own smoothed mask traced with potrace. The darkest color (the outline) is drawn
first as a silhouette of the whole drawing, so outlines show through the gaps between fills with an even width.

Usage: smooth_trace.py <flat.png> <out.svg> [blur_px]
"""
import sys

import numpy as np
import potrace
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
BLUR = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
UPSCALE = 2

img = Image.open(SRC).convert("RGBA")
img = img.resize((img.width * UPSCALE, img.height * UPSCALE), Image.NEAREST)
a = np.asarray(img)
rgb, alpha = a[..., :3], a[..., 3] > 127
W, H = img.size


def smooth(mask, radius):
    im = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im) > 127


def path_d(mask, turdsize=40):
    curves = potrace.Bitmap(~mask).trace(turdsize=turdsize, alphamax=1.15, opticurve=True, opttolerance=0.4)
    parts = []
    s = 1 / UPSCALE
    for curve in curves:
        p = curve.start_point
        parts.append(f"M{p.x * s:.1f},{p.y * s:.1f}")
        for seg in curve.segments:
            if seg.is_corner:
                parts.append(f"L{seg.c.x * s:.1f},{seg.c.y * s:.1f}L{seg.end_point.x * s:.1f},{seg.end_point.y * s:.1f}")
            else:
                parts.append(f"C{seg.c1.x * s:.1f},{seg.c1.y * s:.1f} {seg.c2.x * s:.1f},{seg.c2.y * s:.1f} "
                             f"{seg.end_point.x * s:.1f},{seg.end_point.y * s:.1f}")
        parts.append("Z")
    return "".join(parts)


colors, counts = np.unique(rgb[alpha].reshape(-1, 3), axis=0, return_counts=True)
colors = colors[counts > 200]
outline = colors[colors.sum(axis=1).argmin()]

EDGE = 4 * UPSCALE  # the art always has an outline at its edge: no fill may touch the outside
interior = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * EDGE + 1))) > 127

layers = [(outline, smooth(alpha, BLUR * 2), 40)]
# Fills, biggest first, so small details (eyes, tongue) end up on top.
fills = [c for c in colors if not np.array_equal(c, outline)]
fills.sort(key=lambda c: -np.all(rgb == c, axis=2)[alpha].sum())
for c in fills:
    print("#%02x%02x%02x" % tuple(int(v) for v in c), end=" ")
    # Shading is the anti-aliasing step between outline and body: drop its thin slivers, keep real shadows.
    is_shading = int(c.sum()) < int(fills[0].sum()) and not np.array_equal(c, fills[0]) and c[2] > c[0]
    layers.append((c, smooth(np.all(rgb == c, axis=2) & interior, BLUR), 1500 if is_shading else 120))

body = "\n".join(
    f'<path fill="#{int(c[0]):02x}{int(c[1]):02x}{int(c[2]):02x}" fill-rule="evenodd" d="{path_d(m, t)}"/>'
    for c, m, t in layers
)
w, h = W / UPSCALE, H / UPSCALE
with open(OUT, "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" '
            f'aria-label="Mono Mamarracho en skate">\n<title>Mono Mamarracho en skate</title>\n{body}\n</svg>\n')
print(len(layers), "layers")
