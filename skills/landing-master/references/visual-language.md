# Visual language

Use these palettes, type scales and interaction recipes as starting points. The brand and real product come first. Preserve the intent of the chosen direction across screen sizes and measure contrast after changing any colors. See [the main instructions](../SKILL.md) for priority and scope.

## 1. Palette sets

Use A or B as Pulse examples, C for Contour and D for Vitrine. For other directions see the palette in the selected style specification. Draw colours from the subject and preserve the contrast relationships. Each contrast value here belongs to the stated pair.

Keep the current surface and its text, controls, focus and status colours together. [tokens.md](tokens.md) defines the shared roles. For example, [Stage](styles/stage.md) starts with dark text on paper. Its blue `[data-surface="poster"]` uses light text and an acid-yellow action with a dark label. Keep paper sections outside that scope so their normal roles apply.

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
| `--ink-3` | `#bebebe` | disabled or decorative only | use `--ink-2` for fine print |
| `--hairline` | `#f3f3f3` | dividers | decorative |
| `--field-border` | `#707070` | input/select boundary | 4.95 on `#fff`, 4.70 on `#f9f9f9` |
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

Use a dark capsule on light backgrounds and on `[data-surface="lime"]`. Keep text dark over lime and use `--ink-2-lime` for secondary text. The difference between `--lime-2` and `--lime` is decorative. On `[data-surface="dark"]`, use light text with a lime capsule and a dark label. See [Contour](styles/contour.md) for geometry and motion.

### Set D — Vitrine (dark canvas + white sheets · product showcase)

| Token | Value | Role | Measured contrast |
|---|---|---|---|
| `--canvas` | `#1b1b1b` | constant page canvas and dark lettering on white sheets | white on it 17.22 |
| `--bg` | `var(--canvas)` or `var(--sheet)` | current background | — |
| `--ink` | `#ffffff` on canvas, `#1b1b1b` on sheets | primary text | 17.22 in both scopes |
| `--sheet` | `#ffffff` | white sheets / cards on dark | — |
| `--sheet-2` | `#f5f5f5` | soft panel, striped stage | ink on it 15.80, muted 6.23 |
| `--card-dark` | `#242424` | text cards on the dark canvas | white 15.52, `#b5b5b5` 7.57 |
| `--on-dark` | `#ffffff` | headings on dark | 17.22 |
| `--on-dark-2` | `#b5b5b5` | body text on dark | 8.40 on `#1b1b1b` |
| `--on-dark-3` | `#9d9d9d` | fine print on dark | 6.35 on `#1b1b1b` |
| `--ink-2` | `#b5b5b5` on canvas, `#5b5b5b` on sheets | secondary text | 8.40 on canvas, 6.79 on white, 6.23 on `#f5f5f5` |
| `--ink-3` | `#8a8a8a` | disabled only | — |
| `--hairline` | `#e6e6e6` | dividers on white, stage stripes | decorative |
| `--line-dark` | `rgb(255 255 255 / .16)` | dividers on dark cards / accordion | decorative |
| `--accent` on canvas | `#ff8562` | coral fills with dark labels, focus rings on dark | on `#1b1b1b` 7.20, on `#242424` 6.49 |
| `--accent-strong` | `#f95d51` | coral pressed / emphasis | on `#1b1b1b` 5.51 |
| `--green` | `#62c584` | positive status on dark only | on `#1b1b1b` 8.07 |
| `--focus` | `#1b1b1b` on sheets / `#ff8562` on dark | focus ring | 17.22 / 7.20 |
| `--danger` | `#b3261e` on white / `#ffb4ab` on dark | errors | 6.54 / 10.14 |
| `--watermark` | `#e0e0e0` | outlined footer wordmark (decorative) | — |

Keep the canvas dark. For a white product sheet or light dialog, apply `[data-surface="sheet"]` to its own container and use a dark outline button with dark text and focus. The coral has only 2.39:1 against white, unsuitable for text, focus or essential icons there. Set text and background when entering a new scope so an inherited computed colour cannot carry across from the previous surface. See [Vitrine](styles/vitrine.md) for the composition.

### Swapping the accent

Pair the fill with its label in every state, including hover and press. A lighter hover may need a darker label. Review links, tinted backgrounds, focus and controls on each surface. Aim for 4.5:1 for ordinary labels and 3:1 for meaningful control boundaries. For solid colour checks see [quality.md](quality.md).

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

## 2. Typography and hierarchy

Preserve the project’s approved type system. For a new direction, match the face to the writing, the space and the reading task. Try the longest title, the widest price with its unit and the full primary action together. Choose one family when scale, weight, spacing and alignment can express the hierarchy. For a second voice, consult [design-cases.md](design-cases.md) §5. The bundled Onest variable is a fallback for body and UI when no suitable face is available. Keep its licence with the font if used.

Declare the real weight range and styles of each local file. Use `font-display: swap` for readable text while loading, and supply the actual italic or bold cut where needed. Choose a fallback stack with similar proportions. Check text coverage by role with [quality.md](quality.md). Glyph coverage cannot establish the rendered face, line breaks, shaping or weight.

### Cyrillic typography in use

| Symptom | How to resolve it |
|---|---|
| The Latin logo looks distinctive but the Russian headline looks generic, or only «Ё», «№» or «₽» changes weight | Inspect the file used for that role, its CSS `unicode-range` and the loaded weights. Include the appropriate subset or choose a companion face covering the full phrase. Preserve the approved wordmark. |
| The dots of «Ё» or the breve on «Й» are clipped, or «Д», «Ц», «Щ» collide with the line below | Give the line box more leading and remove fixed heights or tight masks. Check the final line of an animated title too. Keep the letters intact. |
| «ШИРОКАЯ» or «ЖИВОПИСЬ» looks crowded in a display cut | Start with the face’s native spacing. Ease tight negative tracking and adjust measure or weight before reducing size. A short Latin sample can underestimate the width of a Russian title. |
| «от 4 500 ₽» splits at the currency sign or a button overflows | Join only the amount and currency (`4&nbsp;500&nbsp;₽`). Allow the rest of the line to wrap. Use a minimum height for the control and let the label grow at 200% text size. |
| A short English button fits but «Договориться о выезде» is cut off | Keep real text in normal flow. Reflow adjacent controls and allow another line. Avoid forced desktop line breaks, ellipses on essential actions and cropped label animations. |

Use the actual document language for hyphenation and local forms. For other Cyrillic languages, include their own characters in the sample, such as «І», «Ї», «Є» and «Ґ» for Ukrainian. For aligned prices and specifications try `font-variant-numeric: tabular-nums` if supported.

### Example scale

Start with these values, then fit real copy at each breakpoint. Tune the line height and tracking for the chosen face and script.

| Role | Size (390 → 1440) | Weight | Leading | Tracking |
|---|---|---|---|---|
| Hero H1 (display face) | `clamp(2.1rem, 1.35rem + 3.1vw, 3.75rem)` · 34 → 60; display faces may go 56–96 px for a short line | 400–700 | 1.0–1.08 | -0.02…-0.03em (retune per face) |
| Display H2 | `clamp(1.75rem, 1.25rem + 2.2vw, 2.75rem)` · 28 → 44 | 400–600 | 1.05–1.1 | -0.015…-0.025em |
| Card title H3 | `clamp(1.075rem, 1rem + 0.35vw, 1.25rem)` · 17 → 20 | 600 | 1.25 | -0.01em |
| Lead | `clamp(1.0625rem, 1rem + 0.4vw, 1.25rem)` · 17 → 20 | 400 | 1.45 | -0.005em |
| Body | `1.0625rem` · 17 | 400 | 1.55 | 0 |
| Small / UI | `0.9375rem` · 15 | 400/500 | 1.45 | 0 |
| Caption | `0.8125rem` · 13 | 400 | 1.4 | +0.005em |
| Functional micro-label (form labels, spec labels, table heads) | `0.6875rem` · 11–12 | 500–600 | 1.2 | +0.08em, uppercase |

- Body 17 px, measure `65ch` max; hero sub 35–45ch.
- **Examples by style**
  - Pulse can use a single sans with bold service names and aligned prices, or Literata 500–600 for a more personal heading. Keep the terms in an easy-to-read face.
  - Contour can pair a high-contrast serif such as Cormorant Garamond 500–600 with a quiet sans for captions. Let the project name set the width of statement lines. A starting scale is `clamp(2.75rem, 0.6rem + 8.4vw, 9rem)`.
  - Vitrine can use Playfair Display for a large wordmark and a compact sans for the price, navigation and button labels. Scale the wordmark behind the object to its actual letter count. Keep the product name readable elsewhere if that treatment obscures it.
- Retune tracking, line height and breaks after a font change. Pay particular attention to real labels and long words around layout transitions.
- **Highlighted phrase** in H1/H2 (Pulse): wrap in `<span class="accent">` → `color: var(--accent-text)`. One phrase, 2–4 words, only on 1–3 key headings per page — colouring a word in every heading is a template tell. Contour and Vitrine do not use accent phrases.
- Use sentence case for sustained reading. Uppercase display type can suit a short poster headline, as in Raw or Stage. Check readability in the actual script.
- Omit a badge or eyebrow that repeats the headline. Keep a meaningful label, date or location if it helps the visitor decide.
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
| Primary | `--accent` / `--on-accent` with scoped hover and press states, or the style's outline treatment | the dominant action per region |
| Secondary | tinted `--accent-tint` / `--accent-text`, or ink outline on light | adjacent action, card actions where a full button fits |
| Ghost on media | transparent + 1 px `rgb(255 255 255 / .45)` border, white text; hover white 12 % fill | secondary action over hero |
| Text action | `--accent-text` / ink label, underline draws in on hover, small 16 px arrow only when it signals navigation (e.g. card action → form) | inline paths, cards, "All services" only if it leads somewhere |
| Media toggle | labelled text button ("Pause" / "Play") with a custom two-bar/play mark on a solid or scrimmed surface | hero video control |
| Destructive | measured danger fill and contrasting label, explicit wording | rare, only real destructive actions |

- Height 48–56 px for hero/form CTAs; aim for at least 44 px on touch controls. Padding `0.75rem 1.5rem`; labels 15–16 px, 500–600, sentence case (short uppercase labels are allowed only where the style defines them, e.g. Vitrine). Labels are **verb + object** — "Book an appointment", "Buy headphones", "Get an estimate"; never "Submit", "Learn more", "View details", "Send request" as the default.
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

- **Cards.** Give each independent item, such as a SKU, plan or article, a clear boundary when that helps selection. For comparable services or prices, try aligned rows. If another grid repeats the same drawing without helping the reader compare or choose, use a direct explanation, photo or table instead.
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
- **Hero video.** Provide a poster, labelled playback toggle and reduced-motion fallback. See [media-stock.md](media-stock.md). Identify the actual largest visible content before making performance claims.
- **Distinctive detail.** Use the strongest material available, such as a real cutout, a product result, a route, an excerpt or a field drawing. For a concise text-led offer, content can carry the whole visual idea.
- **Credits.** Record sources and licences in `assets/credits.md` and include public attribution where required by the licence.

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

Use motion to explain a change or reveal a useful detail. Preserve approved effects and keep the subject and action available under reduced motion and without JavaScript. A static composition can be complete.

- **Stack.** Start with native scrolling, CSS, scroll snap and `<details>`. Reuse the project's libraries for more elaborate effects. Import browser-only code on the client, clean up on unmount and load heavy scenes separately. See [stack.md](stack.md) for integration.
- **Header state:** background/border/backdrop 240 ms; `data-scrolled` from scroll/sentinel. No-JS default is readable.
- **Reveals:** opacity 0 → 1 + translateY 16–24 px, 600–700 ms `--ease-out-expo`, 60 ms stagger, once; gate so content is visible without JS / reduced motion / hydration failure (CSS `.js` gate + 2.5 s failsafe, or render-visible Motion pattern). Reveal **selected blocks only** (1–3 per page, e.g. a card group or a photo strip), never every section and never reading text or controls. "Every section fades up from below" is itself an AI tell. NN/g's measured guidance is 100–500 ms for most interface motion (about 100 ms for toggles, 200–300 ms for modals) and 100–400 ms for scroll fades, once and not on mobile; the 600–700 ms here is the upper end for one signature entrance — anything that delays reading text is too long (`best-practices.md` §4).
- **Hover and press:** authored 120–200 ms transitions; press `translateY(1px)` or `scale(.98)`; no bounce/elastic easing on every hover (springy overshoot is reserved for one specific gesture if needed); focus is never animated or delayed.
- **Rails:** native scroll + snap; buttons `scrollBy({ left: cardWidth + gap })`; no autoplay; arrows disabled at ends; reduced motion jumps.
- **Hero video:** JS-gated playback, labelled text toggle ("Pause" / "Play"), paused off-screen; reduced motion / Save-Data → poster only.
- **Motion budget.** Start with working controls and readable content. Keep a static composition if it already communicates the offer. Add a scene when it explains a change or shows a distinguishing detail.

### Optional interaction recipes by style

- **Pulse:** (1) media-led hero — full-bleed photo/video with brand-tinted scrim; optionally one authored scroll depth on the media (scale 1.04 → 1 or translate ≤ 6 %), disabled under reduced motion; (2) one staggered entrance for the opening content group + one service-list/photo reveal — not every section; (3) service CTA preselects the service and scrolls/focuses the form; (4) gallery rail with arrows; (5) header turns solid deep brand on scroll. No scroll-jacking, no parallax stacks; keep the hero media calm.
- **Contour.** Choose the parts that support the project. Prefer native scroll and adapt the line graphic to the actual work. A drawing of a building or a mesh from a real render can replace the sphere.
  1. **Desktop inertia smooth scroll** via Lenis (`lerp` 0.08–0.12, `syncTouch: false`, native touch on phones), synced with ScrollTrigger (`lenis.on('scroll', ScrollTrigger.update)` + `gsap.ticker`), anchors via `lenis.scrollTo`, disabled entirely under `prefers-reduced-motion: reduce`. The reference uses a custom ~600 ms wheel smooth-scroll on desktop only; Lenis is the modern equivalent. Native fallback without JS.
  2. **Curtain footer reveal:** the footer is pinned at the viewport bottom behind the opaque main (`main { position: relative; z-index: 1; background: var(--bg); }`, `footer { position: sticky; bottom: 0; z-index: 0; }`) and is uncovered as the page content scrolls up and away. Pure CSS, no JS, no height script; works on mobile with min-height. Recipe: `stack.md` §4.2.
  3. **Line-mask scroll typography:** giant statement lines split into lines and uncovered left→right as each line crosses the viewport centre (`start: "top center"`, `end: "bottom center"`, `scrub: 1`; GSAP + SplitType or Motion `useScroll`), recovering on scroll back. Default state visible without JS / reduced motion. Recipe: `stack.md` §4.3.
  4. **Optional wireframe sphere:** canvas 2D in the hero — orthographic meridians/parallels in `--lime`, slow longitude drift (~0.2 rad/s), front alpha ~0.85 / back ~0.22, DPR ≤ 2, rAF only while visible, one static frame under reduced motion, cleanup on unmount; no Vanta/three.js dependency by default.
  5. **Supporting motion:** capsule header turns lime on scroll (bottom corners 56 px); works photos reveal inside `overflow: clip` (scale 1.06 → 1); pill label-roll/fill-sweep hover; no parallax stacks, no cursor followers, no more than this scene.
- **Vitrine (for example, use Playfair Display for the wordmark, product title, price and headings):** (1) product cutouts rise in front of the wordmark — `translateY(100px) → 0` + fade, 480–560 ms `--ease-out-expo`, 80–120 ms stagger, only under `prefers-reduced-motion: no-preference` (default visible, no JS needed); optional scroll depth: wordmark scales 1 → 0.96 and cutouts drift −24 px over the first hero scroll; (2) CSS dot texture on the hero sheet — `radial-gradient(#dcdcdc 1.4px, transparent 1.5px)` at `46px 46px`, zero bytes, no Vanta/three.js; (3) gallery rail with arrows and disabled ends; (4) native `<details>` FAQ with a `+` rotating 45°; (5) product cutouts overlapping in the striped stage, cart/specs `<dialog>`s with real state and honest "checkout not connected" copy. Full spec: `styles/vitrine.md`.
- **Later styles:** examples in the individual specs — Frame's pinned frame, Terminal's typed session, Ledger's rule-draw, Raw's press, Arcade's path draw, Atelier's slow reveals, Stage's kinetic poster, Arbor's arch reveal, Folio's index preview, Orbit's scroll-driven camera, Broadsheet's section index.
- **Reduced motion.** Stop autoplay, inertia, decorative transforms and pinned reveals. Show the final text, a static illustration and a normally flowing footer. Keep keyboard focus and status changes visible.

## 9. Design review

- Do the most visible details come from this particular offer, its evidence or the user’s brand?
- Does the typographic hierarchy survive a narrow view, text enlargement and font load failure?
- Do the final color pairs retain contrast in ordinary, hover, focus and error states, including over media?
- Do related items line up for comparison? Does each change of composition support a change of topic?
- Can the visitor distinguish the main action, understand its result and recover from a failed attempt?
- Are interactive states available to keyboard and touch users? Does the page remain useful with reduced motion or failed media?
- Are real claims and permissions traceable and fictional material visible as such?

For a focused review see [anti-template.md](anti-template.md) and [quality.md](quality.md).
