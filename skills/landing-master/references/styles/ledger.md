# Style Ledger · Swiss typographic grid

**First-screen example (Proof-led):** Northline, a freight visibility platform. Expose the column grid and anchor the opening with a sourced number. This is a fictional brief; mark any mockup as a demo in plain fine print.

A white page ruled by a visible 12-column grid: heavy grotesque headlines set flush-left, one signal colour used as a flat block (never as a tinted word), facts in hairline tables with tabular numerals, a black chapter for the numbers that matter, no radius, no shadows, no cards. It reads as engineering competence — the argument is made with type, numbers and alignment, not with photographs of people smiling. Built from the International Typographic Style as galleries file it (Land-book "Grid" / "Big Type", Httpster "Grid" / "Typographic") and from the cases in `../design-cases.md` §2 (United Carriers, Spade, Deck).

Use when the offer is sold by facts: B2B SaaS, fintech, logistics, consulting, data platforms, insurance, legal, enterprise software, architecture. The visitor is solution- to product-aware and has to justify the decision to someone else. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Swiss typographic) and [offer examples](../offer-types.md) (B2B SaaS, Enterprise lead-gen, Fintech).

## When to pick it

- The visitor needs a comparison, specification or measured result with a source.
- A table, interface crop or diagram can show the relationship more clearly than a general illustration.
- The brand wants sober authority more than personality.

Not when the sale is emotional or local (Pulse), one hero product carries the page (Vitrine), or there is no real data — a Ledger page with invented numbers is a lie; pick Contour.

## Palette · Set E "paper & signal red" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--paper` | `#ffffff` | canvas | ink on it 18.88 |
| `--paper-2` | `#f2f2f0` | zebra rows, header on scroll | `--ink-2` on it 6.35 |
| `--ink` | `#111111` | all text, 2 px rules, dark chapter field | on paper 18.88 |
| `--ink-2` | `#585858` | muted text, captions, sources | 7.11 on paper |
| `--hairline` | `#d4d4d1` | 1 px rules, table lines | decorative |
| `--grid-line` | `#e6e6e3` | visible column guides | decorative |
| `--field-border` | `#767672` | form field boundaries | 4.56 on paper |
| `--signal` | `#e2231a` | flat block: primary button fill, one marker, one chart bar | white on it 4.68; ink on it 4.04 (large text only) |
| `--signal-ink` | `#b3170f` | the signal as small text or link | 6.89 on paper |
| `--on-dark` / `--on-dark-2` | `#ffffff` / `#b9b9b9` | text on the `--ink` chapter | 18.88 / 9.62 |
| `--focus` / `--focus-on-dark` | `#111111` / `#ffffff` | 2 px focus rings | — |
| `--success` / `--danger` | `#1a7a3c` / `#b3170f` | status only | 5.39 / 6.89 on paper |

Rules: the signal appears as a block or as `--signal-ink` text — never `#e2231a` at body size (4.04:1 on white) and never as text on the dark chapter. Swap the signal to the brand's hue only with the same two measured roles (a fill carrying a white or ink label at ≥ 4.5:1, and a darker text twin). The palette stays paper, ink and one signal: no second accent, no tinted band except `--paper-2`.

## Typography example (display + Onest)

- **Display face** — a neutral-to-wide grotesque. Cyrillic pages: **Golos Text** 600–800 (neutral) or **Unbounded** 500–700 (wide, loud). Latin-only pages: **Archivo** (variable `wdth` 62–125 — declare `font-stretch: 62% 125%` in the `@font-face` and set the H1 at `font-stretch: 112%`, weight 700–800), Schibsted Grotesk, Host Grotesk. Coverage and axes: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.5rem, 1.2rem + 5.2vw, 6.5rem)` · 40 → 104 px, weight 700–800, leading .96–1.0, tracking -0.03em, flush-left, ragged right, never justified, 3–5 words per line, at most 3 lines.
- **Section H2:** `clamp(1.75rem, 1.2rem + 2.6vw, 3.25rem)` · 28 → 52 px, weight 700, tracking -0.02em, sitting on a 2 px rule.
- **Statement number** (dark chapter): `clamp(3.5rem, 1.5rem + 8.6vw, 10rem)` · 56 → 160 px in the display face, tabular numerals.
- **Body/UI (e.g. Onest):** 17 px / 400, leading 1.5–1.55, measure 60–68ch; captions and source lines 13 px `--ink-2`; functional labels 12 px / 600 uppercase + 0.08em (table heads, column indexes, units, form labels) — never a label above a heading.
- Numbers are digits with a unit and a source line under them: "−11 days", "38 %", "as of Q3 2026 · 412 shipments" (`font-variant-numeric: tabular-nums`).

## Grid, surfaces, buttons

| Token | Value | Where |
|---|---|---|
| `--cols` / `--gutter` / `--margin` | `12` / `clamp(1rem, 1.8vw, 1.5rem)` / `clamp(1.25rem, 4vw, 4rem)` | the 12-column grid; vertical guides in `--grid-line` on ≥ 64 rem only |
| `--radius` | `0px` | images, frames, panels, table corners — nothing is rounded |
| `--radius-control` | `2px` | buttons and inputs only |
| `--rule` | `1px solid var(--hairline)`; `2px solid var(--ink)` under section heads | rules replace cards |

- **No cards.** A rule is the container: sections open with a full-width rule, items are rows between rules, a figure gets a rule under its caption. Depth comes from the black chapter and from scale, never from shadows.
- **Product frame:** square corners, 1 px `--ink` border, no shadow, a title bar carrying the real route ("app.northline.dev/lanes"), a real screenshot or a live embed.
- **Tables (P4):** 2 px `--ink` rule above the header and 1 px under it, rows on 1 px `--hairline`, numerals right-aligned and tabular; row hover `--paper-2` and the row index turns `--signal-ink`. Under 48 rem each row becomes a stacked definition row (`td::before { content: attr(data-label) }`) or the table scrolls inside a focusable region with its name.
- **Buttons:** square. Primary `--signal` fill with a white label (4.68), Onest 600, 48–52 px; hover `--signal-ink` (120 ms); press `translateY(1px)`. Secondary: 1 px `--ink` border, ink label; hover inverts to an ink fill. Text action: `--signal-ink` with a 1 px underline that thickens to 2 px on hover. Labels are verb + object; no arrow on every action.
- **Dark chapter (P5):** `--ink` field, white display numbers, `--on-dark-2` captions, one `--signal` marker (a rule or a square) — one statement per screen, each with its source.
- **Sticky chapter rail (P8):** the section name and index stay in columns 1–2 while columns 3–12 scroll.
- Focus ring 2 px `--focus`, immediate; `--focus-on-dark` inside the dark chapter.

## Page structure (example: a freight visibility platform)

1. **Header:** paper, 2 px rule under it; wordmark in the display face; 4 anchors; "Sign in" text link + square primary "Book a 20-min demo".
2. **Hero — type over the grid, not a split:** the H1 spans columns 1–8 at the top ("Every shipment, on one line."); the sub (Onest 18–20 px, 36–44ch) and the CTA row sit under it in columns 1–5; the product frame starts in column 6 and bleeds past the right margin, its top tucked 64–96 px under the H1's last line; one sourced fact sits in columns 10–12 above the frame. H1 + one sentence + primary action are visible at 1440×900 and 390×844.
3. **Facts row:** three sourced facts under one 2 px rule (label · number · source).
4. **Problem in numbers — dark chapter:** two or three display-size statistics, each with a one-line source and a rule. No count-up.
5. **How it works — sticky rail + editorial splits:** the rail keeps "Platform workflow"; each step is a real UI crop on the grid with a two-line caption and a text action.
6. **Ledger table:** use cases, plans or integrations as hairline rows; the text action scrolls to the form and preselects the row.
7. **Comparison:** a real table (yours against the status quo) with ink check/cross glyphs — only facts you can defend.
8. **Proof:** pull-quotes in the display face at 28–40 px with full name, role, company and a link; client logos only with permission, in one row under a rule; case numbers with sources.
9. **FAQ + closing:** split FAQ (sticky heading, `<details>`); then a two-column form block under a 2 px rule (request only what the team needs to respond) with microcopy saying what happens next. Footer compact on paper: contacts, legal links that exist, demo note, "Back to top".

## Optional motion

- **Signature scene — rule-draw:** as a section enters, its 2 px rule draws from the left (`transform: scaleX(0 → 1)`, 650 ms, `--ease-out-expo`) and the heading is uncovered by a clip-path wipe from its baseline; once per section, never on body text or controls.
- **Supporting:** header turns to `--paper-2` + rule on scroll (240 ms); table-row hover band; button invert; the dark chapter's statistics rise 16 px once.
- **Budget:** no parallax, no marquee, no cursor followers, no pinned scrubbing, no fade-up on every paragraph. Reduced motion / no JS: rules and headings are plain and visible.

## Responsive

- **1440:** 12 columns, H1 96–104 px, frame in columns 6–12 bleeding right, guides visible.
- **768:** H1 ≈ 60 px over all 12 columns; frame full-width under the CTA row; guides hidden; the rail becomes a caption line; tables stack.
- **390 / 320:** H1 40 px; one column; facts stack as rows; the frame is 16:10 and uncropped; tap targets ≥ 44 px; no horizontal scroll — clip just the decorative overflow of the media wrapper, keeping the H1 and focus rings outside it, never `overflow-x: hidden` on the page.

## Adapt to the material

Make the comparison defensible. For freight, line up planned and actual arrivals on the same route with time zones and source. For a consultancy, show comparable deliverables, price units and exclusions. Put definitions next to the value. Let useful alignment repeat as long as the comparison lasts.

Grid lines may trigger a gradient or texture note in `slop_audit.py`. Check whether they clarify alignment without competing with the data. Decorative rules can be faint. Essential control boundaries need sufficient contrast.

## Anti-copy rules

- No number without a source line; no "revolutionary", "seamless", "next-gen"; no invented logos, ratings or customer counts.
- No fake dashboards: the frame shows the real product or a prototype labelled as one.
- No bento, no icon-card rows, no stat banner (a number without a unit and a source is decoration), no three numbered circles (the rail index is a position marker; steps carry real artefacts).
- No rounded corners, no shadows, no tinted words, no gradient text, no grey label above a heading.

## Research notes

- Swiss style: flush-left ragged-right, heavy display, strict asymmetric grid, no shadows or radius, photography over illustration; avoid period pastiche and coldness (`../best-practices.md` §1 #1).
- Consider showing the actual interface and sourced customer outcomes. Keep one main action and state what happens next ([offer examples](../offer-types.md), B2B SaaS, Enterprise lead-gen).
- The measured AI-SaaS average is a 60 px heading, a 10 px radius and a shadow (§1 "The measured AI SaaS look"). Ledger's 104 px flush-left H1, zero radius and rules leave that median on every axis.

## Tokens · Set E

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: light;

  --paper: #ffffff;  --paper-2: #f2f2f0;
  --ink: #111111;  --ink-2: #585858;
  --hairline: #d4d4d1;  --grid-line: #e6e6e3;  --field-border: #767672;
  --signal: #e2231a;  --signal-ink: #b3170f;  --on-signal: #ffffff;
  --on-dark: #ffffff;  --on-dark-2: #b9b9b9;
  --focus: #111111;  --focus-on-dark: #ffffff;
  --success: #1a7a3c;  --danger: #b3170f;
  --bg: var(--paper);  --bg-2: var(--paper-2);
  --accent: var(--signal);  --on-accent: var(--on-signal);
  --accent-text: var(--signal-ink);  --accent-hover: var(--signal-ink);
  --container: 90rem;  --header-h: 4rem;  --panel-bg: var(--ink);

  /* Match the project display face. Confirm coverage in the actual font file. */
  --font-display: "Golos Text", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.5rem, 1.3rem + 5.2vw, 6.5rem);        /* 40 → 104 px; 96 at 1440 */
  --text-display: clamp(1.75rem, 1.2rem + 2.6vw, 3.25rem);   /* 28 → 52 px */
  --text-stat: clamp(3.5rem, 1.5rem + 8.6vw, 10rem);         /* 56 → 160 px */
  --text-lead: clamp(1.125rem, 1rem + 0.5vw, 1.375rem);
  --text-body: 1.0625rem;  --text-caption: 0.8125rem;  --text-fine: 0.75rem;

  --cols: 12;  --gutter: clamp(1rem, 1.8vw, 1.5rem);  --margin: clamp(1.25rem, 4vw, 4rem);
  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --radius: 0px;  --radius-control: 0px;

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 120ms;  --dur-ui: 240ms;  --dur-reveal: 650ms;
  --z-header: 40;  --z-overlay: 100;
}
```
