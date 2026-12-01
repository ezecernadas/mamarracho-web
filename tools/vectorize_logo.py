"""Vectorize the Mamarracho logo: purple badge + white lettering."""
import sys
from collections import deque

import numpy as np
import potrace
from PIL import Image, ImageFilter

SRC, OUT_DIR = sys.argv[1], sys.argv[2]
SCALE = 3
VIOLET, CREAM = "#8D00FF", "#FFFFFF"

img = Image.open(SRC).convert("RGB")
img = img.resize((img.width * SCALE, img.height * SCALE), Image.LANCZOS)
a = np.asarray(img).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]

purple = (b > 170) & (g < 90) & (r > 80) & (r < 200)

# Flood-fill the non-purple area from the borders; what is not reached is inside the badge.
h, w = purple.shape
outside = np.zeros_like(purple)
q = deque()
for x in range(w):
    for y in (0, h - 1):
        if not purple[y, x]:
            outside[y, x] = True; q.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if not purple[y, x] and not outside[y, x]:
            outside[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= ny < h and 0 <= nx < w and not outside[ny, nx] and not purple[ny, nx]:
            outside[ny, nx] = True; q.append((ny, nx))
badge = ~outside

white = badge & (r > 170) & (g > 170) & (b > 170)

def clean(mask, radius=2):
    im = Image.fromarray((mask * 255).astype(np.uint8))
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im) > 127

def trace(mask):
    bmp = potrace.Bitmap(~mask)
    path = bmp.trace(turdsize=60 * SCALE, alphamax=1.0, opticurve=True, opttolerance=0.2)
    parts = []
    for curve in path:
        s = curve.start_point
        parts.append(f"M{s.x / SCALE:.2f},{s.y / SCALE:.2f}")
        for seg in curve.segments:
            if seg.is_corner:
                parts.append(f"L{seg.c.x / SCALE:.2f},{seg.c.y / SCALE:.2f}"
                             f"L{seg.end_point.x / SCALE:.2f},{seg.end_point.y / SCALE:.2f}")
            else:
                parts.append(f"C{seg.c1.x / SCALE:.2f},{seg.c1.y / SCALE:.2f} "
                             f"{seg.c2.x / SCALE:.2f},{seg.c2.y / SCALE:.2f} "
                             f"{seg.end_point.x / SCALE:.2f},{seg.end_point.y / SCALE:.2f}")
        parts.append("Z")
    return "".join(parts)

badge_d = trace(clean(badge, 3))
letters_mask = clean(white, 2)
letters_d = trace(letters_mask)

ys, xs = np.nonzero(badge)
pad = 2
x0, y0 = xs.min() / SCALE - pad, ys.min() / SCALE - pad
bw, bh = (xs.max() - xs.min()) / SCALE + 2 * pad, (ys.max() - ys.min()) / SCALE + 2 * pad
ly, lx = np.nonzero(letters_mask)
lx0, ly0 = lx.min() / SCALE - pad, ly.min() / SCALE - pad
lw, lh = (lx.max() - lx.min()) / SCALE + 2 * pad, (ly.max() - ly.min()) / SCALE + 2 * pad

def svg(vb, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}" '
            f'role="img" aria-label="{title}">\n<title>{title}</title>\n{body}\n</svg>\n')

with open(f"{OUT_DIR}/logo.svg", "w") as f:
    f.write(svg((x0, y0, bw, bh),
                f'<path fill="{VIOLET}" d="{badge_d}"/>\n'
                f'<path fill="{CREAM}" fill-rule="evenodd" d="{letters_d}"/>', "Mamarracho!"))
with open(f"{OUT_DIR}/logo-lettering.svg", "w") as f:
    f.write(svg((lx0, ly0, lw, lh),
                f'<path fill="currentColor" fill-rule="evenodd" d="{letters_d}"/>', "Mamarracho!"))
print("ok", len(badge_d), len(letters_d))
