# Visual language · shared floor

This file is the common visual floor for all landing-master styles: palette rules, display + Onest typography, surfaces, buttons, cards, media treatment, icons and motion tokens — with measured values. Style-specific recipes live in `references/styles/` — one spec per style (Pulse, Vitrine, Stage, Frame, Terminal, Ledger, Orbit, Contour, Folio, Broadsheet, Atelier, Raw, Arcade, Arbor). The first three are summarised here; the other eleven carry everything in their spec, including their tokens. Adapt the values to the brand and re-measure.

## 1. Palette sets

Four measured sets are included. Sets A–C are single-theme light pages (dark media hero or dark cards); Set D is a dark-canvas page with white sheets. Do not add a theme switch unless the brand already ships one. Set A (reference blue) is the default for Pulse; Set B (chalk & jade) is a verified cool clinical swap illustrated by the Warm Nose example; Set C (lime contour) is the default for Contour; Set D (vitrine) is the default for Vitrine. Sets E–O (Ledger, Frame, Terminal, Raw, Arcade, Atelier, Stage, Arbor, Folio, Orbit, Broadsheet) are measured inside their own specs under "Palette"; derive from the subject and never ship any set as a new kit.

### Set A — Reference blue (commercial · energetic · automotive/local service)

| Token | Value | Role | Measured contrast |
|---|---|---|---|
| `--bg` | `#ffffff` | page canvas | — |
| `--bg-2` | `#f9f9f9` | tinted band (promos, works) | — |
| `--surface` | `#ffffff` | cards on tinted fields | — |
| `--surface-tint` | `#f2f7fc` | tinted button fill, soft chips | — |
| `--ink` | `#333333` | primary text | 12.00 on `#f9f9f9`, 12.63 on `#fff` |
| `--ink-strong` | `#000000` | display headings (optional) | — |
| `--ink-2` | `#707070` | secondary text, labels | 4.70 on `#f9f9f9`, 4.95 on `#fff` |
| `--ink-3` | `#bebebe` | disabled, footer fine print | large/decorative only |
| `--hairline` | `#f3f3f3` | dividers | decorative |
| `--field-border` | `#707070` | input/select boundary | 4.70 on `#fff` (≥ 3:1) |
| `--accent` | `#0564c6` | primary fill, links, heading phrase | white on fill 5.76 |
| `--accent-hover` | `#1e74cd` | hover fill | white 4.74 |
| `--accent-pressed` | `#0b5aae` | pressed fill | white 6.80 |
| `--accent-text` | `#0564c6` | links/text on light | 5.76 on `#fff`, 5.47 on `#f9f9f9` |
| `--accent-tint` | `#f2f7fc` | tinted button bg | `#0564c6` on tint 5.35 |
| `--focus` | `#0564c6` | focus ring | 5.76 on `#fff` |
| `--danger` | `#d70015` | errors | 5.38 on `#fff` |
| `--success` | `#207a39` | success | 5.38 on `#fff` |
| `--brand-deep` | `#0b2f5c` | dark hero scrim base / dark panel if needed | cream/white on it > 10 |

### Set B — Chalk & jade (cool · humane · clinic/studio/cafe)

| Token | Value | Role | Measured contrast |
|---|---|---|---|
| `--bg` | `#f4f5f1` | cool chalk canvas | — |
| `--bg-2` | `#e6ebe4` | pale sage band (promos) | — |
| `--surface` | `#ffffff` | cards, form fields | — |
| `--surface-tint` | `#e3efec` | tinted button fill, icon chips | accent-text 6.75; accent 5.40 |
| `--ink` | `#14211f` | primary text | 15.14 on `#f4f5f1`, 13.71 on `#e6ebe4`, 16.57 on `#fff` |
| `--ink-2` | `#53625e` | secondary text | 5.85 on `#f4f5f1`, 6.41 on `#fff`, 5.30 on `#e6ebe4` |
| `--ink-3` | `#87948f` | disabled only, never body text on white | 3.15 on `#fff` |
| `--hairline` | `rgb(20 33 31 / .10)` | dividers | decorative |
| `--field-border` | `#788782` | field boundary | 3.43 on `#f4f5f1`, 3.76 on `#fff`, 3.11 on `#e6ebe4` |
| `--accent` | `#0f6b63` | primary fill | white 6.36; on `--surface-tint` 5.40 |
| `--accent-hover` | `#0b5852` | hover fill | white 8.29 |
| `--accent-pressed` | `#084742` | pressed fill | white 10.55 |
| `--accent-text` | `#0c5b54` | links, heading phrase | 7.26 on `#f4f5f1`, 7.95 on `#fff`, 6.58 on `#e6ebe4` |
| `--accent-tint` | `#e3efec` | tinted button bg | `--accent-text` 6.75 |
| `--focus` | `#0c5b54` | focus ring | 7.26 on `#f4f5f1` |
| `--brand-deep` | `#0c2b2c` | form panel, header on scroll, footer bar | `#fff` 15.03, `#f4f5f1` 13.72 |
| `--brand-deep-ink` | `#cfe0dc` | muted text on `--brand-deep` | 10.98 on `#0c2b2c` |
| `--focus-on-dark` | `#9fe3d4` | focus ring on `--brand-deep` | 10.31 on `#0c2b2c` |
| `--danger` | `#b3261e` | errors on light | 5.97 on `#f4f5f1`, 5.41 on `#e6ebe4`; on dark panel `#ffb4ab` 8.85 |
| `--success` | `#166a41` | success on light | 6.05 on `#f4f5f1`, 5.48 on `#e6ebe4`, 6.62 on `#fff` |
| `--success-on-dark` | `#9be3bd` | success on `--brand-deep` | 10.10 on `#0c2b2c` |

### Set C — Lime contour (light editorial · studios, agencies, B2B, tech)

| Token | Value | Role | Measured contrast |
|---|---|---|---|
| `--bg` | `#ffffff` | canvas | — |
| `--bg-2` | `#fafafa` | light twin card, watermark base | — |
| `--lime` | `#adf28c` | lime field, capsule header, lime button, icons on dark | `#242424` on it 11.72 |
| `--lime-2` | `#b2f991` | pale feature cards on the lime field | `#242424` on it 12.46 |
| `--lime-hover` | `#9de874` | lime button hover | `#242424` ~10.5 |
| `--ink` | `#242424` | text, dark card, outline pill borders | on white 15.52, on lime 11.72 |
| `--ink-hover` | `#3a3a3a` | dark pill hover | white on it 11.37 |
| `--ink-2` | `#6b6b6b` | muted text on white only | 5.33; **fails on lime (4.02)** |
| `--ink-2-lime` | `#3d4a36` | muted text on the lime field | 7.11 |
| `--ink-3` | `#8a8a8a` | disabled only, never body text on white | — |
| `--hairline` | `#e8e8e8` | decorative dividers on light | decorative |
| `--line-dark` | `rgb(255 255 255 / .42)` | field underlines on `#242424` (effective ≈ `#7c7c7c`) | boundary ≈ 3.6:1 |
| `--deep` | `#002013` | deep accent (pressed dark, deep text on lime) | white 17.27, lime 13.04 |
| `--focus` | `#242424` | focus ring on light & lime | 15.52 / 11.72 |
| `--focus-on-dark` | `#adf28c` | focus ring on `#242424` | 11.72 |
| `--danger` | `#b3261e` | errors on white / lime | 6.54 / 4.94 |
| `--danger-on-dark` | `#ffb4ab` | errors on the dark card | 9.14 |
| `--success-on-dark` | `#adf28c` | success on the dark card | 11.72 |

Rules for Set C: ink on lime, **never white on lime**; muted text on the lime field only via `--ink-2-lime`; `--lime-2` cards on `--lime` are a decorative tone difference (all text is ink); lime text only on ink/deep. Geometry, radii and motion for this style: `styles/contour.md`.

### Set D — Vitrine (dark canvas + white sheets · product showcase)

| Token | Value | Role | Measured contrast |
|---|---|---|---|
| `--bg` | `#1b1b1b` | page canvas (dark), text on white, outline buttons | on white 17.22; white on it 17.22 |
| `--sheet` | `#ffffff` | white sheets / cards on dark | — |
| `--sheet-2` | `#f5f5f5` | soft panel, striped stage | ink on it 15.80, muted 6.23 |
| `--card-dark` | `#242424` | text cards on the dark canvas | white 15.52, `#b5b5b5` 7.57 |
| `--on-dark` | `#ffffff` | headings on dark | 17.22 |
| `--on-dark-2` | `#b5b5b5` | body text on dark | 8.40 on `#1b1b1b` |
| `--on-dark-3` | `#9d9d9d` | fine print on dark | 6.35 on `#1b1b1b` |
| `--ink-2` | `#5b5b5b` | muted text on white | 6.79 on white, 6.23 on `#f5f5f5` |
| `--ink-3` | `#8a8a8a` | disabled only | — |
| `--hairline` | `#e6e6e6` | dividers on white, stage stripes | decorative |
| `--line-dark` | `rgb(255 255 255 / .16)` | dividers on dark cards / accordion | decorative |
| `--accent` | `#ff8562` | coral: focus ring on dark, small labels, icon fills, hover shapes | on `#1b1b1b` 7.20, on `#242424` 6.49; ink on coral 7.20 |
| `--accent-strong` | `#f95d51` | coral pressed / emphasis | on `#1b1b1b` 5.51 |
| `--green` | `#62c584` | positive status (delivery window, in stock) | on `#1b1b1b` 8.07 |
| `--focus` | `#1b1b1b` on sheets / `#ff8562` on dark | focus ring | 17.22 / 7.20 |
| `--danger` | `#b3261e` on white / `#ffb4ab` on dark | errors | 6.54 / 10.14 |
| `--watermark` | `#e0e0e0` | outlined footer wordmark (decorative) | — |

Rules for Set D: **coral never carries text on white** (`#ff8562` on white 2.39 — fail); coral works on `#1b1b1b`/`#242424`, as a shape/icon fill, or with ink text on a coral chip. One token family, two scopes: `:root { --focus: #ff8562; }` for the dark canvas and `.sheet { --focus: #1b1b1b; }` inside white sheets (inherited by `:focus-visible`). Geometry, sheets and the cutout recipe: `styles/vitrine.md`.

### Swapping the accent

Move the whole family together: `--accent`, `--accent-hover`, `--accent-pressed`, `--accent-text`, `--focus`, `--accent-tint`. Hover and pressed get **darker**; the text token is measured on every field it appears on. White on the fill must pass 4.5:1. Never pick an accent from a screenshot without running `<skill-dir>/scripts/contrast.py`.

### Dark media overlay

The hero scrim uses the brand's deep tone, not neutral black: e.g. `rgb(11 47 92 / …)` for Set A, `rgb(12 43 44 / …)` for Set B. Build it as a directional gradient plus a bottom gradient:

```css
.hero__scrim {
  position: absolute; inset: 0; pointer-events: none;
  background:
    linear-gradient(90deg, rgb(12 31 25 / .92) 0%, rgb(12 31 25 / .74) 34%, rgb(12 31 25 / .30) 68%, rgb(12 31 25 / .48) 100%),
    linear-gradient(0deg, rgb(10 24 20 / .90) 0%, rgb(10 24 20 / .35) 34%, transparent 62%);
}
```

Measure the result: the lightest pixel under white text must be no lighter than `#767676` (white text) or `#555` (80 % white). Check the poster and the brightest video frame, desktop and mobile crops.

## 2. Typography: Onest body + one display face

**Body and UI are always Onest** (variable, weights 100–900, `font-display: swap`, `font-synthesis: none`): body copy, navigation, controls, forms, labels, captions, tables. **Display is one second face** chosen for the subject and recorded in `DESIGN.md` §3: H1, H2, giant lines, price, review score and/or wordmark. Load it self-hosted with its licence, verify coverage for every script in the content, and expose it as `--font-display`. Never let headings and body share one default-weight sans; never choose Inter, Roboto, Space Grotesk, Instrument Serif, Geist, Poppins, Montserrat or Open Sans as the default. Serif italic accent words inside sans headlines are banned. A one-family Onest page is allowed only as a documented exception (brand owns only Onest) and then scale/weight/case/wordmark must be extreme.

Curated display directions are tabulated with verified Latin/Cyrillic coverage in `design-cases.md` §5; check a face with `<skill-dir>/scripts/font_coverage.py` before committing (Bricolage Grotesque has no Cyrillic; Geist Mono is a banned default). Two families maximum: display + Onest.

Numbers in prices and specs: `font-variant-numeric: tabular-nums` where the face supports it.

| Role | Size (390 → 1440) | Weight | Leading | Tracking |
|---|---|---|---|---|
| Hero H1 (display face) | `clamp(2.1rem, 1.35rem + 3.1vw, 3.75rem)` · 34 → 60; display faces may go 56–96 px for a short line | 400–700 | 1.0–1.08 | -0.02…-0.03em (retune per face) |
| Display H2 | `clamp(1.75rem, 1.25rem + 2.2vw, 2.75rem)` · 28 → 44 | 400–600 | 1.05–1.1 | -0.015…-0.025em |
| Card title H3 | `clamp(1.075rem, 1rem + 0.35vw, 1.25rem)` · 17 → 20 | 600 | 1.25 | -0.01em |
| Lead | `clamp(1.0625rem, 1rem + 0.4vw, 1.25rem)` · 17 → 20 | 400 | 1.45 | -0.005em |
| Body (Onest) | `1.0625rem` · 17 | 400 | 1.55 | 0 |
| Small / UI (Onest) | `0.9375rem` · 15 | 400/500 | 1.45 | 0 |
| Caption (Onest) | `0.8125rem` · 13 | 400 | 1.4 | +0.005em |
| Functional micro-label (form labels, spec labels, table heads) | `0.6875rem` · 11–12 | 500–600 | 1.2 | +0.08em, uppercase |

- Body 17 px, measure `65ch` max; hero sub 35–45ch.
- **Three style pairs (example faces in parentheses):**
  - Pulse — serif or expressive display for H1/H2/price/review score, Onest body/UI (example: **Literata** 500–600; alternatives: Lora, PT Serif, Unbounded). An accent phrase on 1–3 key headings at most, sentence case by default.
  - Contour — high-contrast serif or wide display for H1/H2/giant lines, Onest body/UI (example: **Cormorant Garamond** 500–600; alternatives: Playfair Display, Unbounded). Giant statement lines `clamp(2.75rem, 0.6rem + 8.4vw, 9rem)`; ink only, no accent phrase; functional micro-labels only.
  - Vitrine — fashion serif or display for wordmark/title/price/FAQ headings, Onest body/UI (example: **Playfair Display** 500–800; alternatives: Cormorant Garamond, Literata). Weight-800 wordmark wall `clamp(3.4rem, 0.5rem + 19.5vw, 18rem)`, price 48–72 px, uppercase 15–17 px Onest nav/button labels. Ink on white, no accent phrase.
- After switching a display face, re-tune optical size, tracking, leading and line breaks; serif x-heights vary, so test 320, 390, 768 and 1440 before freezing the scale.
- **Highlighted phrase** in H1/H2 (Pulse): wrap in `<span class="accent">` → `color: var(--accent-text)`. One phrase, 2–4 words, only on 1–3 key headings per page — colouring a word in every heading is a template tell. Contour and Vitrine do not use accent phrases.
- **No all-caps headings.** Sentence case for H1–H3; uppercase is reserved for the wordmark concept, short functional labels and button labels where the style defines them (Vitrine). Never serif italic on one word.
- **Eyebrows are banned by default.** No bracketed labels ("[ SERVICES ]", "[ REVIEWS ]", "[ ABOUT ]"), no tracked-out category labels above headings, no tiny descriptor under the wordmark ("veterinary clinic"), no pill/badge above the H1, no "concept · 2026", no leading-zero numbering. The H1/H2 does the work; if a category word is needed, write it into the heading or sub-line. See `anti-template.md` §2.
- **Localized details:** use the document language's punctuation and currency format (for example `$1,220` in en-US or `1 220 ₽` in ru-RU with a non-breaking space), ranges with an en dash (`10:00–21:00`), digits for numbers, no exclamation marks. Use `&nbsp;` only for short pairs (number + unit), never the whole headline.
- Avoid: gradient text, weight change on hover, all-caps paragraphs, decorative 01/02/03, filler eyebrows, tracked-out category labels above every section.

## 3. Surfaces, radii, borders

| Token | Value | Use |
|---|---|---|
| `--radius-control` | `10px` (Set A reference uses 4px; 8–12 is the house range) | buttons, inputs, chips, icon boxes |
| `--radius-media` | `16px` | photos inside cards |
| `--radius-card` | `24px` (20–28) | service, promo, review cards |
| `--radius-panel` | `28px` | form panel, big cards, dialogs |
| `--radius-pill` | `999px` | optional pill variant, round icon chips |

- Cards are separated by **tone**, not by borders or shadows: white on cream/sand, or tinted on white. Shadow belongs to floating layers only (dialog sheet, sticky popover): `0 16px 40px rgb(0 0 0 / .12)`. No colored glows.
- **Contour radii:** twin/feature cards and work tiles 36 px (media 28 px), lime corner tab on the top-left of a card `36px 0 36px 0` (leaf shape: top-left follows the card corner, bottom-right rounds into the card), lime field and sticky header capsule bottom corners 56 px, every button/tab/chip/pill 999 px.
- **Vitrine radii & sheets:** page canvas `#1b1b1b`; light content on full-width white sheets with 72 px corners (hero `0 0 72px 72px`, product sheet all corners, FAQ+footer `72px 72px 0 0`); cards/photos 24 px (text cards on dark 30 px), thumbs 16 px, outline buttons **4 px** (crisp, nearly square — the style's signature), everything chip-like 999 px. No shadows on cards; a `drop-shadow` is allowed only under alpha product cutouts standing over the wordmark.
- Hairline dividers inside cards: 1 px `--hairline`.
- Field boundaries must reach 3:1 against adjacent colors (`--field-border` above), not the decorative hairline.
- Image outline: photos in light cards get `outline: 1px solid rgb(0 0 0 / .06); outline-offset: -1px` so light edges do not dissolve.
- Concentric radii: photo inside a card with 20 px padding → media radius ≈ card radius − padding.

## 4. Buttons

Buttons are a designed family, not a kit default. Each decision region gets a hierarchy: **one primary action**, at most one secondary, and quiet text/icon actions. The same filled button cloned in hero, cards, promos and footer is a template tell.

| Variant | Fill / text | Use |
|---|---|---|
| Primary | `--accent` / `#fff`; hover `--accent-hover`; pressed `--accent-pressed` | the one dominant action per region |
| Secondary | tinted `--accent-tint` / `--accent-text`, or ink outline on light | adjacent action, card actions where a full button fits |
| Ghost on media | transparent + 1 px `rgb(255 255 255 / .45)` border, white text; hover white 12 % fill | secondary action over hero |
| Text action | `--accent-text` / ink label, underline draws in on hover, small 16 px arrow only when it signals navigation (e.g. card action → form) | inline paths, cards, "All services" only if it leads somewhere |
| Media toggle | labelled text button ("Pause" / "Play") with a custom two-bar/play mark on a solid or scrimmed surface | hero video control |
| Destructive | `--danger` fill / white, explicit wording | rare; only real destructive actions |

- Height 48–56 px for hero/form CTAs; 44 px minimum everywhere. Padding `0.75rem 1.5rem`; labels 15–16 px, 500–600, sentence case (short uppercase labels are allowed only where the style defines them, e.g. Vitrine). Labels are **verb + object** — "Book an appointment", "Buy Volna One", "Get an estimate"; never "Submit", "Learn more", "View details", "Send request" as the default.
- **Arrows:** only where direction explains the action (a card CTA that scrolls to the form, "Back to top", an external link). No `→` on every button, no arrow-in-circle on every card; the primary submit/buy button needs no arrow.
- **Radius belongs to the style:** Pulse 8–10 px crisp; Contour 999 px capsule (the capsule echoes the header capsule — it is a system, not a default pill); Vitrine 4 px crisp outline. Pills on everything (buttons, inputs, cards, chips) are banned.
- **Hover and press are authored**, not just a colour swap: fill sweep, label roll (two stacked labels sliding), underline draw, invert-to-ink, 1 px offset, arrow nudge. 120–200 ms; press `translateY(1px)` or `scale(.98)`. Never animate focus; never `transition: all`.
- **Focus and states:** `:focus-visible` 2 px `--focus`, offset 2–3 px, immediate; disabled uses the style's disabled token; pending keeps the label + spinner + `aria-busy`; selected/pressed states have a non-colour cue where they matter.
- **Icon-only buttons** only for universal symbols (close, bag, gallery arrows, phone in compact header) with `aria-label` and 44×44 hit area. **No generic floating round play button with a triangle over the hero video** — use the labelled media toggle above, anchored to a corner in the style's surface.
- **Style families:**
  - **Pulse:** primary accent fill (radius 8–10 px, label 600) with a subtle inner highlight/sweep on hover; tinted secondary; card actions are text actions with an underline that draws in and a 14–16 px arrow that shifts 3 px — not a cloned filled button; media toggle is a labelled text button, not a circle.
  - **Contour:** dark pill (`#242424` fill, white label), lime pill (`#adf28c` fill, ink label), ink-outline pill (`1px solid #242424` on white, ink label), all radius 999 px, 56–64 px on the hero and 44–48 px compact. Hover: label roll (the label slides up and a duplicate slides in) and/or fill sweep; the arrow sits in a 24 px contrasting dot or is omitted on submit. Icon buttons: 48–56 px circle, dark circle + lime icon or lime circle + ink icon (only for real icon actions).
  - **Vitrine:** hairline outline buttons — `1px solid #1b1b1b`, transparent fill, ink label, uppercase 17 px / 300 +0.04em, 60 px tall, **radius 4 px**, hover fills ink from the leading edge with a white label; active `translateY(1px)`. Round icon buttons 44–48 px only for rail arrows (white circle + ink icon) and contacts (ink circle + white icon, coral circle + ink icon). No filled primary CTA on white sheets.

## 5. Cards

```text
┌────────────────────────────┐
│  16:10 photo, radius 16    │
│  (padding 8–10 inside card)│
│  title (20/600)            │
│  description 2–3 lines     │
│  ───────── hairline ────── │
│  Time:       from 40 min   │  ← label muted / value ink, tnum
│  Price:      from $35      │
│  [ tinted action ]         │
└────────────────────────────┘
```

- **Cards are a component, not a layout.** Use them only for clickable or independent units (a SKU, a plan, an article, a result). Default services, promos and benefits to ledger rows, hairline tables or editorial splits; **never** a row of three identical icon-top cards. **At most one card group per page** — a second grid of equal boxes makes the page read as a template.
- White card, radius 24, padding 24–28; no border at rest; no colored left/top stripe; no nested card. Hover only if the whole card is a link (not needed when the action is separate).
- **Vary by hierarchy when cards are real:** a flagship offer can be wide with a full-bleed photo; supporting items can be compact rows or a 2-up. Equal cards only for genuinely equal items, and then give them a style-specific anatomy (photo + spec rows + text action), not icon-circle + bold title + two lines. Every card in a row aligns title, divider, specs and action.
- Icon chip (optional): 44–48 px rounded square `--accent-tint` with a custom 22 px inline SVG in `--accent-text`; only where the icon adds recognition, not on every card.
- Promo card: benefit block on tinted field 4:3 or meaningful icon chip, benefit title, conditions, action pinned bottom; or a promo ledger row. Only for real, clickable offers.
- Never nest a card inside a card; a photo inside a card is media, not a card.

## 6. Media treatment

- **Consistency beats quantity.** Use one shoot (or one stock series with the same people/light/room) for hero and cards; gallery may mix subjects but keep the same crop ratio and corner radius.
- **Avoid stock clichés:** handshake close-ups, arms-crossed teams, laptops with charts, generic open-plan offices, thumbs-up, white-coat portraits on blue backgrounds, posed "satisfied customer" pointing at nothing. Prefer a specific action, place or result from the product's world.
- **Crops:** cards 16:10, gallery 4:5, about portrait 4:5, about main 4:3, hero 16:9 video/poster. Use `prepare_media.py --focus X,Y` to place the crop on the face/subject.
- **Cutouts / 3D illustrations** (product/service objects): place on a soft accent-tinted ellipse, as the reference does with blue ellipses for auto parts. If you have photos, use photos.
- **Reviewer portraits:** real reviews use the reviewer's photo only with permission. In a demo, invented reviews carry a plain-text demo note and either a licensed stock portrait (consistent crop, alt, labelled as demo) or **no avatar**; never initials circles (OK, JD, MB), silhouettes or emoji. A typographic quote with name/date/source is a complete design.
- **Do not** recolor photos to the brand, add arbitrary duotone overlays or stickers, or stretch images. A subtle consistent contrast is fine.
- **Hero video:** see `references/media-stock.md` → Video. Poster is the LCP; video loads only when autoplay is allowed; the control is a labelled text toggle, not a floating round play icon.
- **Signature asset (mandatory):** every page has one ownable visual: a real product cutout/object study, framed real UI, route map, custom illustration/diagram, rendered scene, or a typographic wall cropped by the hero. It must be built from the subject (own render, real screenshot, licensed photo series, inline SVG/canvas) and be recognisable at 200 px thumbnail. Describe it in `DESIGN.md` §6; if it cannot be made, say what is missing and resolve it before release.
- **Credits:** record every asset in `assets/credits.md`; never print stock/font credits in the visible footer.

## 7. Iconography

- Inline SVG components authored for the project, or one chosen open set restyled to the style's stroke weight, cap and join so it does not read as the default icon-kit look; 20–24 px, `fill="none"`, `stroke="currentColor"`, `aria-hidden="true"` when decorative.
- Draw icons from the product's world (a paw, a wrench, a headphones silhouette) rather than a generic sparkle/diamond/cube/robot. If an icon would just repeat the label, omit it.
- Round outline chip: 44–48 px, border 1 px `--field-border`-tinted or `--hairline` + accent icon; or tinted fill without border. One style everywhere; not on every card.
- Icon-only controls: `aria-label` on the button, 44×44 hit area.
- No Unicode emoji in copy, buttons, badges, bullets or placeholders. No icon fonts. No whole-library import into the client bundle.

## 8. Motion and depth

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);
--ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
--dur-press: 120ms; --dur-hover: 180ms; --dur-ui: 240ms; --dur-reveal: 700ms;
```

Principle: motion explains change and creates one memorable scroll scene, not wallpaper. Fade-up on every section, pulsing dots, floating cards and hover wobble on everything are AI defaults. Choreograph one signature scene per style, keep supporting motion quiet, and make every effect survive reduced motion and no-JS.

- **Stack:** Motion (`motion/react`) for entrances, dialogs, hover/press and layout transitions; GSAP + ScrollTrigger for scrubbed timelines and pinned scenes; Lenis for inertia smooth scroll; SplitType for line/word splitting. Import client-side only, clean up on unmount, code-split heavy scenes. Native scroll-snap for rails; native `<details>` for FAQ. See `stack.md` for wiring.
- **Header state:** background/border/backdrop 240 ms; `data-scrolled` from scroll/sentinel. No-JS default is readable.
- **Reveals:** opacity 0 → 1 + translateY 16–24 px, 600–700 ms `--ease-out-expo`, 60 ms stagger, once; gate so content is visible without JS / reduced motion / hydration failure (CSS `.js` gate + 2.5 s failsafe, or render-visible Motion pattern). Reveal **selected blocks only** (1–3 per page, e.g. a card group or a photo strip), never every section and never reading text or controls. "Every section fades up from below" is itself an AI tell. NN/g's measured guidance is 100–500 ms for most interface motion (about 100 ms for toggles, 200–300 ms for modals) and 100–400 ms for scroll fades, once and not on mobile; the 600–700 ms here is the upper end for one signature entrance — anything that delays reading text is too long (`best-practices.md` §4).
- **Hover and press:** authored 120–200 ms transitions; press `translateY(1px)` or `scale(.98)`; no bounce/elastic easing on every hover (springy overshoot is reserved for one specific gesture if needed); focus is never animated or delayed.
- **Rails:** native scroll + snap; buttons `scrollBy({ left: cardWidth + gap })`; no autoplay; arrows disabled at ends; reduced motion jumps.
- **Hero video:** JS-gated playback, labelled text toggle ("Pause" / "Play"), paused off-screen; reduced motion / Save-Data → poster only.
- **Depth floor (all styles):** a finished page has at least one signature scene + two quiet supporting behaviours (header state, card/photo reveals, rail, dialog transitions, form states). A page of static boxes with only a fade-in is not done.

### Style signatures

- **Pulse:** (1) media-led hero — full-bleed photo/video with brand-tinted scrim; optionally one authored scroll depth on the media (scale 1.04 → 1 or translate ≤ 6 %), disabled under reduced motion; (2) one staggered entrance for the opening content group + one service-list/photo reveal — not every section; (3) service CTA preselects the service and scrolls/focuses the form; (4) gallery rail with arrows; (5) header turns solid deep brand on scroll. No scroll-jacking, no parallax stacks; keep the hero media calm.
- **Contour — the scroll craft (mandatory):**
  1. **Desktop inertia smooth scroll** via Lenis (`lerp` 0.08–0.12, `syncTouch: false`, native touch on phones), synced with ScrollTrigger (`lenis.on('scroll', ScrollTrigger.update)` + `gsap.ticker`), anchors via `lenis.scrollTo`, disabled entirely under `prefers-reduced-motion: reduce`. The reference uses a custom ~600 ms wheel smooth-scroll on desktop only; Lenis is the modern equivalent. Native fallback without JS.
  2. **Curtain footer reveal:** the footer is pinned at the viewport bottom behind the opaque main (`main { position: relative; z-index: 1; background: var(--bg); }`, `footer { position: sticky; bottom: 0; z-index: 0; }`) and is uncovered as the page content scrolls up and away. Pure CSS, no JS, no height script; works on mobile with min-height. Recipe: `stack.md` §4.2.
  3. **Line-mask scroll typography:** giant statement lines split into lines and uncovered left→right as each line crosses the viewport centre (`start: "top center"`, `end: "bottom center"`, `scrub: 1`; GSAP + SplitType or Motion `useScroll`), recovering on scroll back. Default state visible without JS / reduced motion. Recipe: `stack.md` §4.3.
  4. **Wireframe sphere:** canvas 2D in the hero — orthographic meridians/parallels in `--lime`, slow longitude drift (~0.2 rad/s), front alpha ~0.85 / back ~0.22, DPR ≤ 2, rAF only while visible, one static frame under reduced motion, cleanup on unmount; no Vanta/three.js dependency by default.
  5. **Supporting motion:** capsule header turns lime on scroll (bottom corners 56 px); works photos reveal inside `overflow: clip` (scale 1.06 → 1); pill label-roll/fill-sweep hover; no parallax stacks, no cursor followers, no more than this scene.
- **Vitrine (the Volna example uses Playfair Display for the wordmark, product title, price and headings):** (1) product cutouts rise in front of the wordmark — `translateY(100px) → 0` + fade, 480–560 ms `--ease-out-expo`, 80–120 ms stagger, only under `prefers-reduced-motion: no-preference` (default visible, no JS needed); optional scroll depth: wordmark scales 1 → 0.96 and cutouts drift −24 px over the first hero scroll; (2) CSS dot texture on the hero sheet — `radial-gradient(#dcdcdc 1.4px, transparent 1.5px)` at `46px 46px`, zero bytes, no Vanta/three.js; (3) gallery rail with arrows and disabled ends; (4) native `<details>` FAQ with a `+` rotating 45°; (5) product cutouts overlapping in the striped stage, cart/specs `<dialog>`s with real state and honest "checkout not connected" copy. Full spec: `styles/vitrine.md`.
- **Later styles:** one signature each, specified in their specs — Frame's pinned frame, Terminal's typed session, Ledger's rule-draw, Raw's press, Arcade's path draw, Atelier's slow reveals, Stage's kinetic poster, Arbor's arch reveal, Folio's index preview, Orbit's scroll-driven camera, Broadsheet's section index.
- **Reduced motion:** removes transforms/scrubs/pins, disables Lenis and smooth scrolling, stops video autoplay, shows static sphere frame/plain lines; colour/opacity crossfades ≤ 200 ms remain. The curtain footer is a scroll position effect and stays. No global `* { animation: none !important }`.

## 9. Anti-template checklist

- [ ] `DESIGN.md` §1–§9 exists and the page follows it; default audit lists five real replacements.
- [ ] Display + Onest body pair active (or documented exception); no Inter/Roboto/Space Grotesk/Instrument Serif/Geist/Poppins/Montserrat default; no all-caps headings (Raw and Stage by recorded waiver); no serif italic accent word; a display face with the page's script (`font_coverage.py`).
- [ ] Palette of 4–6 subject-derived roles; no Tailwind indigo/violet/blue defaults, no purple/violet gradient, no cream + terracotta or black + acid green without a brand reason; contrast measured.
- [ ] No gradient text, colored glow, colored shadow, glass on cards, gradient chrome, soft shadow on every card.
- [ ] Hero is a deliberate composition, not centered-default-plus-badge; no pill/badge directly above the H1.
- [ ] No forced row of three identical icon cards; cards only for clickable/independent units (max one group per page); no colored left/top card stripes; no bento without content reason; no three-tier pricing with "Most popular"; no three numbered circles for steps; no stat banner filler; no four-column link farm.
- [ ] One layout primitive repeats; adjacent sections differ in composition; density varies intentionally.
- [ ] One signature asset is present and visible at 200 px thumbnail; real media/screenshot/render/diagram — no placeholders or fake dashboards.
- [ ] Motion: one signature scene, selected reveals only (not every section), no bounce everywhere, purposeful hover/active/focus; reduced motion and JS-off work.
- [ ] No pill/badge/ribbon "DEMO" or "Demo data"; demo marking is plain fine print in the hero and footer.
- [ ] No bracketed section eyebrows, tracked-out category labels, descriptor under the wordmark, or filler meta.
- [ ] Buttons are a bespoke family: one primary per region, verb + object labels, no arrow on every CTA, no generic round play button, no "Learn more / Submit".
- [ ] No fake reviews, metrics, logos, ratings, guarantees, scarcity or countdowns; demo reviews labelled, avatars are photos or absent — never initials.
- [ ] No stock/font credits in the footer; credits live in `assets/credits.md`.
- [ ] Icons are a deliberate custom/restyled set; no default Lucide clone everywhere, no emoji, no sparkle/robot decoration.
- [ ] No stock clichés (handshake, arms crossed, laptop charts, white coat on blue).
- [ ] No `transition: all`, no `outline: none` without replacement, no global `overflow-x: hidden`, no `100vh` on mobile.
- [ ] Everything works at 320 px and 200 % zoom; nothing clipped.
