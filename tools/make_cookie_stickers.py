"""Draw the five cookie stickers as SVG, in the brand's style: wobbly shapes, thick ink outline, white sticker border.

Placeholders until there are real photos. Usage: make_cookie_stickers.py <out_dir>
"""
import math
import random
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
INK = "#2A0A4A"
STROKE = 5
VIEW = 220
C = VIEW / 2


def blob(cx, cy, r, wobble, points, rng, squash=1.0):
    """A closed, smooth, slightly irregular shape (Catmull-Rom through noisy polar points)."""
    pts = []
    for i in range(points):
        angle = 2 * math.pi * i / points + rng.uniform(-0.12, 0.12)
        radius = r * (1 + rng.uniform(-wobble, wobble))
        pts.append((cx + radius * math.cos(angle), cy + radius * squash * math.sin(angle)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d + "Z"


def shape(d, fill, stroke=INK, width=STROKE, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" {extra}/>'


def sticker_border(d):
    return f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="26" stroke-linejoin="round"/>'


def crumbs(rng, color, count=5):
    out = []
    for _ in range(count):
        a, dist = rng.uniform(0, 2 * math.pi), rng.uniform(15, 55)
        x, y = C + dist * math.cos(a), C + dist * math.sin(a)
        out.append(f'<path d="M{x:.1f},{y:.1f}l{rng.uniform(4, 8):.1f},{rng.uniform(-3, 3):.1f}" stroke="{color}" '
                   f'stroke-width="3" stroke-linecap="round" fill="none"/>')
    return "".join(out)


def chips(rng, fill, spots, size=(9, 13)):
    return "".join(shape(blob(x, y, rng.uniform(*size), 0.22, 6, rng), fill, width=4) for x, y in spots)


SPOTS = [(78, 78), (132, 70), (150, 118), (112, 112), (72, 128), (118, 152)]


def svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW} {VIEW}" width="{VIEW}" height="{VIEW}">'
            f'<title>{title}</title>{body}</svg>\n')


def clasica(rng):
    d = blob(C, C, 76, 0.07, 11, rng)
    return sticker_border(d) + shape(d, "#E2A765") + crumbs(rng, "#C4853F") + chips(rng, "#4A2412", SPOTS)


def red_velvet(rng):
    d = blob(C, C, 76, 0.07, 11, rng)
    return sticker_border(d) + shape(d, "#B8222F") + crumbs(rng, "#8E1522") + chips(rng, "#FFF6E6", SPOTS)


def nutella(rng):
    # A cookie pulled apart in two halves, with the filling showing in the gap.
    whole = blob(C, C, 74, 0.07, 11, rng)
    cut_left = f"M{C - 3},0 L{C - 9},70 L{C - 1},110 L{C - 8},150 L{C - 2},{VIEW}"
    cut_right = f"M{C + 3},0 L{C + 9},70 L{C + 1},110 L{C + 8},150 L{C + 2},{VIEW}"
    defs = (f'<defs><clipPath id="whole"><path d="{whole}"/></clipPath>'
            f'<clipPath id="l"><path d="{cut_left} H0 V0Z"/></clipPath>'
            f'<clipPath id="r"><path d="{cut_right} H{VIEW} V0Z"/></clipPath></defs>')

    def half(side, dx, rot, spots):
        cut = cut_left if side == "l" else cut_right
        move = f'transform="translate({dx} 0) rotate({rot} {C} {C})"'
        cookie = shape(whole, "#D99A58") + crumbs(rng, "#B97C3C", 3) + chips(rng, "#4A2412", spots, (8, 11))
        edge = f'<path d="{cut}" fill="none" stroke="{INK}" stroke-width="{STROKE * 2}" stroke-linejoin="round" clip-path="url(#whole)"/>'
        return f'<g {move}><g clip-path="url(#{side})">{cookie}{edge}</g></g>'

    borders = "".join(f'<g transform="translate({dx} 0) rotate({rot} {C} {C})">{sticker_border(whole)}</g>'
                      for dx, rot in ((-15, -8), (15, 8)))
    filling = shape(blob(C, C + 2, 30, 0.06, 9, rng, squash=1.95), "#5E2F14")
    shine = f'<path d="M{C - 6},70 C{C - 9},92 {C - 8},112 {C - 5},130" fill="none" stroke="#A8683A" stroke-width="5" stroke-linecap="round"/>'
    return (defs + borders + filling + shine
            + half("l", -15, -8, [(64, 84), (58, 128), (82, 152)])
            + half("r", 15, 8, [(154, 80), (162, 126), (140, 154)]))


def kinder(rng):
    d = blob(C, C, 76, 0.07, 11, rng)
    bars = ""
    for x, y, rot in [(74, 96, -62), (124, 70, 14), (146, 126, 70), (96, 148, -12)]:  # scattered, so they don't read as a face
        bars += (f'<g transform="rotate({rot} {x} {y})">'
                 f'<rect x="{x - 20}" y="{y - 11}" width="40" height="22" rx="6" fill="#FFF6E6" stroke="{INK}" stroke-width="4"/>'
                 f'<path d="M{x - 20},{y} h40 v-5 a6,6 0 0 0 -6,-6 h-28 a6,6 0 0 0 -6,6 z" fill="#6B3A1E"/>'
                 f'<rect x="{x - 20}" y="{y - 11}" width="40" height="22" rx="6" fill="none" stroke="{INK}" stroke-width="4"/>'
                 f'<path d="M{x},{y - 9} v18" stroke="{INK}" stroke-width="3"/></g>')
    return sticker_border(d) + shape(d, "#DDA05C") + crumbs(rng, "#BE8240") + bars


def cookies_and_cream(rng):
    d = blob(C, C, 76, 0.07, 11, rng)
    oreos = ""
    for x, y, r, rot in [(72, 100, 17, -70), (122, 70, 15, 150), (146, 124, 18, 60), (98, 148, 16, -160)]:
        oreos += (f'<g transform="rotate({rot} {x} {y})">'
                  f'<circle cx="{x}" cy="{y}" r="{r}" fill="#231515" stroke="{INK}" stroke-width="4"/>'
                  f'<circle cx="{x}" cy="{y}" r="{r - 7}" fill="none" stroke="#5B4646" stroke-width="2.5" stroke-dasharray="3 4"/>'
                  f'<path d="M{x - r + 2},{y + 3} a{r - 2},{r - 2} 0 0 0 {2 * r - 4},0 z" fill="#FFF6E6" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
                  f'</g>')
    bits = chips(rng, "#231515", [(110, 108), (160, 88), (64, 138)], (4, 7))
    return sticker_border(d) + shape(d, "#EFE0C8") + crumbs(rng, "#CDB995") + oreos + bits


COOKIES = {
    "clasica": (clasica, "Cookie clásica con chips de chocolate"),
    "nutella": (nutella, "Cookie partida con relleno de Nutella"),
    "kinder": (kinder, "Cookie con trozos de chocolate Kinder"),
    "red-velvet": (red_velvet, "Cookie red velvet con chips blancos"),
    "cookies-and-cream": (cookies_and_cream, "Cookie con trozos de Oreo"),
}

OUT.mkdir(parents=True, exist_ok=True)
for seed, (slug, (draw, title)) in enumerate(COOKIES.items(), start=7):
    (OUT / f"{slug}.svg").write_text(svg(draw(random.Random(seed)), title), encoding="utf-8")
    print(slug)
