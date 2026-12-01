# Mamarracho! — Landing page design

Date: 2026-12-01 · Size: small (one static page, two sections)

## Intent

Give visitors a quick picture of what Mamarracho is, then tell them where and when the next pop up is.
Cookies are sold only at pop ups for now. There are no orders, no online sales and no catalog.

- **Goal:** someone lands on the page, understands the business in about 5 seconds and finds out the next
  pop up's date, time and place.
- **Non-goals:** ordering, payments, a cookie catalog, a CMS or an admin panel.
- **Anti-goals:** promising orders that don't exist; a page that hides the brand's loud personality behind
  a generic template.

## Constraints

- The owner updates the pop up by hand by editing the code. Data stays hard-coded.
- The page follows `docs/style-guide.md` (colors, fonts and components).
- It must work at 320 px, 390 px and on desktop, with no horizontal scroll.

## Approaches

| Option | Trade-off | Decision |
|---|---|---|
| Plain HTML + CSS | Zero build, no dependencies, deploys anywhere; navbar and footer would repeat if more pages are added | **Chosen** |
| Astro + `popup.json` | Components and separate data that scale with more pages; adds Node and a build step | Rejected for now. Migrating later means mostly copying markup, since the styles live in `styles.css` |
| Vite + React | Ships JavaScript for a page with no interaction | Discarded |

## Structure

```
index.html
styles.css
assets/  logo.svg, logo-lettering.svg, mono.png
```

1. **Navbar:** a rounded violet bar floating inside the page margin, with the white lettering
   (`logo-lettering.svg`) on the left. Its only link points to Instagram (see "Builder's calls").
2. **Hero:** two columns on desktop and stacked on mobile, with the text first.
   - Left column: headline, a one-line description of the business, the primary button
     **"Ver el próximo pop up"** (violet; jumps to the pop up section) and the secondary button
     **"Instagram"** (neutral; opens @mamarracho.ar in a new tab).
   - Right column: an orange box with a 4px ink border and the monkey.
3. **Next pop up:** the date and time are the largest element, followed by the place. Below them come the
   cookie count and a **"Cómo llegar"** link (a Google Maps search for the place).
   - The pop up details live in a single block of `index.html` between `<!-- POPUP:START -->` and
     `<!-- POPUP:END -->` comments.
   - The block also includes an alternative "no pop up announced" state, commented out, that reads
     "Pronto anunciamos el próximo. Seguinos en Instagram." Switching to it is a matter of swapping comments.
4. **Footer:** a minimal one, with the Instagram handle and the year.

## Builder's calls (to check)

- **Copy:** hero copy is a placeholder ("Cookies gordas, hechas a mano." / "Salimos con pop ups por la
  ciudad."). The owner will replace it.
- **Pop up data:** it starts with the Pop Up #1 flyer (07/11 · 14:00 · Parque Chacabuco · 300 cookies),
  even though that date has already passed. The owner will update it.
- **Navbar:** it has no section links, because two sections don't need navigation; it shows only the logo
  and an Instagram link.
- **Monkey image:** `mono.png` is a low-resolution crop that should be replaced with the original artwork.
- **Paper texture:** a subtle SVG noise sits over the `#FEF8E9` background. It is decorative and kept in CSS.
- **Fonts:** they load from Google Fonts with `display=swap`.

## Addendum (2026-12-01): The series + who we are

Approved in conversation. It goes right after the next pop up section, because many visitors arrive from the series.

**Section `#serie`: "La serie"**
- A lead line, "Cómo armamos Mamarracho, capítulo a capítulo.", followed by the 6 chapters from `docs/series-videos.md`, oldest first, labelled "Cap. 1" through "Cap. 6".
  The newest one also carries a "¡nuevo!" sticker.
- Each chapter is a thumbnail (`https://i.ytimg.com/vi/<ID>/hqdefault.jpg`) with its title.
  - Without JS, the thumbnail is a plain link to the video on YouTube that opens in a new tab.
  - With JS (`series.js`, progressive enhancement), clicking it swaps the thumbnail for a
    `youtube-nocookie.com` iframe that autoplays. The player only loads when someone asks for it.
- The layout is a 3-column grid on desktop and 2 columns on tablet. On mobile it becomes a horizontal row with
  scroll-snap inside its own container; the page itself never scrolls horizontally.
- The "Ver el canal" link points to https://www.youtube.com/@FranquiTWO and is a neutral secondary button.

**Section `#equipo`: "Quiénes somos"**
- Sebi, Julian, Vitu and Franqito, in that order. Franqito goes last, matching the video's order.
- Each one is a photo cutout with a white border, slightly rotated as if pasted into the notebook, with the name
  handwritten above it in Gochi Hand.
- No roles and no social links, because neither has been confirmed. Only Franqito's name links out, to
  https://www.youtube.com/@FranqitoM.
- The photos in `assets/team/*.jpg` are low-resolution placeholders cropped from a video frame, and
  Franqito's has glare. **Replace them before publishing.**

Ruling: the spec said "no runtime JS". It now allows one small progressive-enhancement script, because
loading six YouTube players up front would make the page heavy. Without the script the page still works,
with every chapter linking out to YouTube.
