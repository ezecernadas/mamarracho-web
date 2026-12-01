# Mamarracho! — Style Guide

Approved on 2026-12-01. Visual identity for the Mamarracho cookie shop website.

## Direction

Minimal structure, loud identity. Layouts stay simple, with plenty of whitespace and flat color blocks.
The character comes from the brand assets (lettering and monkey), thick ink outlines and slightly
"careless" hand-made details such as tilted buttons, crayon scribbles and handwritten notes.

## Colors

| Token        | Hex       | Use                                        |
|--------------|-----------|--------------------------------------------|
| `--violet`   | `#8D00FF` | Brand, navbar, primary buttons             |
| `--orange`   | `#F85B19` | Impact blocks, highlights, prices          |
| `--bg`       | `#FEF8E9` | Page background (soft cream)               |
| `--sky`      | `#61D1F9` | Accent, secondary buttons, stickers        |
| `--skin`     | `#FFC599` | Warm accent                                |
| `--ink`      | `#1E0A2E` | Body text, borders, hard shadows           |
| `--white`    | `#FFFFFF` | Logo on violet, cards                      |

Contrast rules:
- Cream or white text on orange only for large headings, never for body text.
- On orange, small text uses `--ink`.

## Typography

| Role              | Font        | Notes                          |
|-------------------|-------------|--------------------------------|
| Headings, buttons | Lilita One  | Closest to the flyer lettering |
| Body              | Nunito      | 400 / 700 / 800                |
| Handwritten notes | Gochi Hand  | Prices, notes, small accents   |

All three are on Google Fonts. The logo is never typeset; always use the SVG.

## Components

- **Buttons:** pill shape, 4px `--ink` border, hard offset shadow `5px 5px 0 var(--ink)`,
  rotated about ±1.5°. On hover, the button moves 2px toward its shadow.
- **Boxes and cards:** 4px `--ink` border with 14–24px radius. Use hard shadows, never soft ones.
- **Navbar:** a rounded `--violet` bar floating inside the page margin, with the white lettering on the left.

## Assets (`assets/`)

- `logo.svg`: violet badge (straight rounded rectangle) with white lettering.
- `logo-lettering.svg`: lettering only, filled with `currentColor` so it can take any brand color.
- `mono.png`: low-resolution crop of the monkey from Instagram. **Replace it with the original file (SVG if possible).**
- `flyer-popup-1.png`: reference flyer for Pop Up #1.
