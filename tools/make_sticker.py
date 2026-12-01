"""Wrap an SVG illustration in a white sticker border.

The border is the illustration's silhouette (taken from a high-res PNG of the same art), dilated, smoothed and
traced as a single path placed underneath the original SVG content.

Usage: make_sticker.py <art.svg> <art-hires.png> <out.svg> [border_ratio]
"""
import re
import sys

import numpy as np
import potrace
from PIL import Image, ImageFilter

SVG_IN, PNG_IN, SVG_OUT = sys.argv[1:4]
BORDER = float(sys.argv[4]) if len(sys.argv) > 4 else 0.035  # border width as a fraction of the art's width

svg = open(SVG_IN, encoding="utf-8").read()
vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
vb_w, vb_h = vb[2], vb[3]

# Work at viewBox scale x2 for a smooth trace.
k = 2
art = Image.open(PNG_IN).convert("RGBA").resize((round(vb_w * k), round(vb_h * k)), Image.LANCZOS)
border_px = round(vb_w * k * BORDER)
pad = border_px * 2
canvas = Image.new("L", (art.width + 2 * pad, art.height + 2 * pad), 0)
canvas.paste(art.getchannel("A"), (pad, pad))

mask = canvas.point(lambda v: 255 if v > 40 else 0)
# Dilate fast: blur by the border width and keep everything the blur reaches (low threshold).
mask = mask.filter(ImageFilter.GaussianBlur(border_px * 0.5)).point(lambda v: 255 if v > 8 else 0)
# Round the outer shape off.
mask = mask.filter(ImageFilter.GaussianBlur(border_px * 0.3)).point(lambda v: 255 if v > 127 else 0)
bitmap = np.asarray(mask) > 0

# Fill interior holes (gaps between limbs) so the sticker is one solid shape: flood the outside from the edges.
h, w = bitmap.shape
outside = np.zeros_like(bitmap)
stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
while stack:
    y, x = stack.pop()
    if 0 <= y < h and 0 <= x < w and not outside[y, x] and not bitmap[y, x]:
        outside[y, x] = True
        stack.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
bitmap = ~outside

curves = potrace.Bitmap(~bitmap).trace(turdsize=200, alphamax=1.2, opticurve=True, opttolerance=0.5)
parts = []
for curve in curves:
    s = 1 / k
    o = pad / k
    p = curve.start_point
    parts.append(f"M{p.x * s - o:.1f},{p.y * s - o:.1f}")
    for seg in curve.segments:
        if seg.is_corner:
            parts.append(f"L{seg.c.x * s - o:.1f},{seg.c.y * s - o:.1f}L{seg.end_point.x * s - o:.1f},{seg.end_point.y * s - o:.1f}")
        else:
            parts.append(f"C{seg.c1.x * s - o:.1f},{seg.c1.y * s - o:.1f} {seg.c2.x * s - o:.1f},{seg.c2.y * s - o:.1f} "
                         f"{seg.end_point.x * s - o:.1f},{seg.end_point.y * s - o:.1f}")
    parts.append("Z")
border_d = "".join(parts)

m = pad / k
new_vb = f"{vb[0] - m:.0f} {vb[1] - m:.0f} {vb_w + 2 * m:.0f} {vb_h + 2 * m:.0f}"
svg = re.sub(r'viewBox="[^"]+"', f'viewBox="{new_vb}"', svg, count=1)
svg = re.sub(r'\swidth="[\d.]+"', f' width="{vb_w + 2 * m:.0f}"', svg, count=1)
svg = re.sub(r'\sheight="[\d.]+"', f' height="{vb_h + 2 * m:.0f}"', svg, count=1)
# Border goes right after the <title>, i.e. underneath all of the art's paths.
svg = svg.replace("</title>", f'</title>\n<path class="sticker-border" fill="#FFFFFF" fill-rule="nonzero" d="{border_d}"/>', 1)
open(SVG_OUT, "w", encoding="utf-8").write(svg)
print("viewBox", new_vb, "border units", round(border_px / k))
