"""Cut the skate monkey off its orange sticker, flatten it to a palette and vectorize it.

Usage: skate_extract.py <skate.png> <out.png> <out.svg>
"""
import sys
from collections import deque

import numpy as np
import vtracer
from PIL import Image, ImageFilter

SRC, OUT_PNG, OUT_SVG = sys.argv[1:4]
CROP = (336, 804, 592, 1062)
SCALE = 4
ORANGE = np.array([254, 92, 26])
# Fixed palette sampled from the illustration (k-means drops tiny areas like the eye whites).
PALETTE = np.array([
    [0x4E, 0x0F, 0x70],  # outline / pupils
    [0xAA, 0x50, 0xF7],  # body purple
    [0x83, 0x3B, 0xB4],  # purple shading
    [0x86, 0x08, 0xE8],  # wheels
    [0xFB, 0xD1, 0xB3],  # skin
    [0x98, 0xD5, 0xFC],  # shorts
    [0xDB, 0x86, 0xCA],  # tongue
    [0xFF, 0xFF, 0xFF],  # eye whites
    [0xFA, 0xCA, 0x59],  # yellow (rail, deck pattern)
    [0xDF, 0x60, 0x1F],  # deck
], dtype=float)

NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def components(mask):
    """Label 4-connected components of a boolean mask. Returns (labels, sizes)."""
    h, w = mask.shape
    lab = np.zeros((h, w), int)
    sizes = {}
    n = 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                lab[y, x] = n
                q = deque([(y, x)])
                size = 0
                while q:
                    cy, cx = q.popleft()
                    size += 1
                    for dy, dx in NEIGHBOURS:
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n
                            q.append((ny, nx))
                sizes[n] = size
    return lab, sizes


def touches(lab_a, label, mask_b):
    """True if component `label` of lab_a is 4-adjacent to any pixel of mask_b."""
    region = lab_a == label
    grown = region.copy()
    grown[1:] |= region[:-1]; grown[:-1] |= region[1:]
    grown[:, 1:] |= region[:, :-1]; grown[:, :-1] |= region[:, 1:]
    return bool((grown & ~region & mask_b).any())


# --- 1. Segment at native resolution -------------------------------------
img = Image.open(SRC).convert("RGB").crop(CROP)
a = np.asarray(img).astype(int)
h, w, _ = a.shape
orangeish = np.sqrt(((a - ORANGE) ** 2).sum(axis=2)) < 70

# Outside the sticker: flood from the image border through non-orange pixels.
outside = np.zeros((h, w), bool)
q = deque([(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)])
for y, x in q:
    outside[y, x] = True
while q:
    y, x = q.popleft()
    for dy, dx in NEIGHBOURS:
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and not outside[ny, nx] and not orangeish[ny, nx]:
            outside[ny, nx] = True
            q.append((ny, nx))

# Orange regions: the biggest is the sticker background. Small pockets enclosed by the purple body/shorts
# are background gaps; pockets that contain the skate's pattern (they touch yellow) are the deck.
olab, osizes = components(orangeish & ~outside)
by_size = sorted(osizes, key=lambda k: -osizes[k])
background = olab == by_size[0]
yellow = (a[..., 0] > 200) & (a[..., 1] > 150) & (a[..., 2] < 140)
for label in by_size[1:]:
    if osizes[label] >= 20 and not touches(olab, label, yellow):
        background |= olab == label

# The lettering beside the skate is white on orange, so its pixels (and their anti-aliased edges) are blends
# along the orange->white line. Grow the background through such blends; the eyes are enclosed by outline.
WHITE = np.array([255, 255, 255])
seg = WHITE - ORANGE
t = np.clip(((a - ORANGE) * seg).sum(axis=2) / (seg * seg).sum(), 0, 1)
blend = np.sqrt(((a - (ORANGE + t[..., None] * seg)) ** 2).sum(axis=2)) < 45
q = deque(zip(*np.nonzero(background)))
while q:
    y, x = q.popleft()
    for dy, dx in NEIGHBOURS:
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and not background[ny, nx] and blend[ny, nx] and not outside[ny, nx]:
            background[ny, nx] = True
            q.append((ny, nx))

keep = ~(background | outside)
# Drop loose specks (leftovers of the lettering): keep only the main drawing.
klab, ksizes = components(keep)
main = max(ksizes, key=ksizes.get)
keep = np.isin(klab, [k for k, v in ksizes.items() if k == main or v >= 400])

# --- 2. Upscale and flatten to a palette ----------------------------------
big = np.asarray(img.resize((w * SCALE, h * SCALE), Image.LANCZOS)).astype(float)
keep_big = np.asarray(Image.fromarray((keep * 255).astype(np.uint8)).resize((w * SCALE, h * SCALE), Image.BILINEAR)
                      .filter(ImageFilter.GaussianBlur(1.5))) > 127

centers = PALETTE
flat_idx = ((big.reshape(-1, 3)[:, None, :] - centers[None]) ** 2).sum(2).argmin(1).reshape(h * SCALE, w * SCALE)
# Smooth label noise: majority filter via mode filter on the index image.
flat_idx = np.asarray(Image.fromarray(flat_idx.astype(np.uint8)).filter(ImageFilter.ModeFilter(5)))
flat = centers[flat_idx].round().astype(np.uint8)

rgba = np.dstack([flat, (keep_big * 255).astype(np.uint8)])
ys, xs = np.nonzero(keep_big)
pad = 8
box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, w * SCALE), min(ys.max() + pad, h * SCALE))
Image.fromarray(rgba, "RGBA").crop(box).save(OUT_PNG)

# --- 3. Vectorize ---------------------------------------------------------
config = vtracer.Config(
    clustering="color-cluster", hierarchical="stacked", mode="spline",
    filter_speckle=24, color_precision=8, layer_difference=8,
    corner_threshold=60, length_threshold=4.0, max_iterations=10,
    splice_threshold=45, path_precision=2,
)
vtracer.convert_file(OUT_PNG, OUT_SVG, config)
print("palette:", " ".join("#%02x%02x%02x" % tuple(int(v) for v in c) for c in centers))
