# Style Stage · event and launch poster

**First-screen example (Offer-led):** Grid/26, a conference. Set the date and venue at poster scale and give the marquee a Pause button. This is a fictional brief; mark any mockup as a demo in plain fine print.

One saturated field, type at poster scale, and the date and place as the loudest facts after the headline. A Stage page reads like a printed playbill: lineup, schedule, venue and tickets — each block a column of a poster, not a row of a dashboard. Built from the kinetic-typography and maximalist pages galleries file (Lapa Ninja "Typography" / "Creative", Awwwards "Experimental", Land-book "Big Type") with the discipline of a theatre poster.

Use for conferences, festivals, product launches, exhibitions, webinars, album and game releases, parties. The visitor is problem- to solution-aware and decides on four things: when, where, who is on, and what it costs. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Kinetic typography, Maximalism / collage) and [offer examples](../offer-types.md) (Event / conference, Gaming).

## When to pick it

- There is a real date, a real place (or platform) and a real lineup or programme.
- One saturated brand colour can carry the whole first screen.
- A concise poster or longer programme can answer the practical questions visitors need before registering.

Not for evergreen offers without a date (use Frame or Pulse), or for events whose audience needs tables of data before anything else (Ledger).

## Palette · Set K "poster blue & acid" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--field` | `#1428c8` | the poster field: hero, dividers, final call | white on it 9.69 |
| `--paper` | `#ffffff` | reading sections | `--ink` on it 19.69; `--ink-2` 6.54 |
| `--ink` | `#0a0a14` | text on paper and on acid; ink sections | paper on it 19.69 |
| `--acid` | `#e8ff3d` | type and buttons on the field | ink on it 17.63; acid on field 8.68 |
| `--on-field` | `#ffffff` | text on the field | 9.69 |
| `--on-field-2` | `rgb(255 255 255 / .78)` (≈ `#cbd0f3`) | muted text on the field — short lines only | 6.39 |
| `--ink-2` | `#5c5c6e` | muted text on paper | 6.54 |
| `--focus` | double ring: `outline: 2px solid var(--paper); box-shadow: 0 0 0 4px var(--ink)` | reads on field, paper and photos | — |

Swap rule: the field is the event's identity — one saturated hue that carries white text at ≥ 4.5:1 and a partner colour that carries ink at ≥ 4.5:1 (acid, paper or black). Re-measure both pairs. `#1428c8` is an example ultramarine, not a default; the audits do not confuse it with Tailwind's blue, but two Stage pages for different events must not share it by habit.

## Typography example (display + Onest)

- **Display face** — condensed caps or a wide heavy grotesque. Cyrillic pages: **Oswald** 600–700, **Sofia Sans Extra Condensed** 700–900, **Yanone Kaffeesatz** 600–700, **Tektur**, **Unbounded** 800–900 (wide), **Dela Gothic One**. Latin-only: **Anton**, **Bebas Neue**, **League Gothic** (variable width), **Archivo** 800–900 at wide widths, **Bricolage Grotesque** 800. Coverage: `../design-cases.md` §5.
- **Hero H1** (event name or promise): `clamp(3rem, 1rem + 11vw, 13rem)` · 48 → 208 px, uppercase, leading .86–.92, tracking -0.01em; keep the full name visible in the H1, wrapping as needed. Only an additional decorative copy (`aria-hidden="true"`) can bleed past the viewport (P2 / P7). A date-place lockup stands beside it: three stacked lines (day · month · city) in the display face at `clamp(1.5rem, 1rem + 2.4vw, 3.5rem)`.
- **Section H2:** `clamp(1.5rem, 1.2rem + 1.8vw, 2.75rem)`, uppercase 700, on a 2–3 px rule.
- **Body/UI (e.g. Onest):** 17 px / 400 on paper; on the field only short white lines (a sentence or two). Times and prices: tabular numerals; button labels uppercase + .06em.

## Surfaces, rules, buttons

| Token | Value | Where |
|---|---|---|
| `--radius` | `0px` | poster: square edges everywhere |
| `--rule` | `2px solid var(--ink)`; `3px` for section heads | rules on paper |
| `--peel` | hero `position: sticky; top: 0; z-index: 0`; the next section `position: relative; z-index: 1; background: var(--paper)` | the paper slides over the poster |

- **Buttons:** on the field — acid fill, ink label, square, 56 px, uppercase tracked; on paper — ink fill, paper label. Hover inverts (acid ↔ ink) in 140 ms; press `translateY(2px)`.
- **Speaker tiles:** square portrait crops in a strict grid, no radius; name and talk title as a caption row; hover or focus adds a 2 px acid outline on the field, or a 2 px ink outline on paper. No card frames.
- **Tickets as stubs (P4 + cards):** two or three paper cards with a 2–3 px ink rule, a dashed perforation between the body and the price stub, price in the display face. They are independent purchasable units, so cards are allowed. The recommended tier gets an acid tab and a fact ("Early bird until 14 Feb"), never a "Most popular" ribbon.
- **Schedule:** a ledger table — time in the display face, tracks as columns, 2 px rules; track names label the columns (no coloured top stripes).
- **Marquee (P7):** one line of facts crossing the viewport ("2 DAYS · 24 TALKS · 1 ROOFTOP") as a section divider; `aria-hidden` duplicate copy with a 44 px Pause button (`aria-pressed`); static under reduced motion.

## Page structure (example: a design conference called GRID/26)

1. **Header:** transparent over the field; wordmark in the display face; anchors Speakers, Schedule, Venue, Tickets; acid CTA "Get tickets".
2. **Hero — the poster:** on the field: H1 giant, the date-place lockup, one white line on what the event is for, acid primary + quiet "See the lineup"; optionally the key visual or a photograph masked behind the type. H1 + one line + the primary action fit 1440×900 and 390×844.
3. **Marquee divider.**
4. **Speakers:** on paper — a strict portrait grid (3–4 columns), name and talk; "and 14 more" links to the full list.
5. **Schedule:** ledger table with real sessions; per-day switcher when the event runs several days.
6. **Why attend:** editorial split with real photographs from past events (plainly labelled in a demo) and three outcomes with numbers.
7. **Venue:** a real map (loaded on consent or behind a link), a city photograph, travel facts.
8. **Tickets:** two or three stubs with what each includes and the **total price including fees**; a real early-bird date — no countdown.
9. **Partners, FAQ, final call, footer:** partner logos only with permission, in one row; split FAQ; a closing block on the field repeating the CTA; a compact paper footer.

## Optional motion

- **Signature scene — the kinetic poster:** decorative lettering slides behind the fully visible H1 (800 ms, expo) on load; the paper then slides over the pinned poster as the visitor scrolls (CSS sticky, no JS); one marquee.
- **Supporting:** speaker photo hover; schedule row hover band; ticket hover lift.
- **Budget:** three seconds of motion, not thirty — a long intro is a loading screen (§1 #17). No countdowns, no confetti, no particles, no scroll-jacking. The marquee pauses on hover and has a 44 px Pause button (`aria-pressed`); reduced motion / no JS: H1 visible where it lands, marquee static, the poster simply scrolls away.

## Responsive

- **1440:** H1 176–208 px, lockup in the right 3 columns, schedule four columns.
- **768:** H1 ≈ 96 px; lockup under the H1; speakers 2–3 columns; schedule becomes one column per track with the time repeated.
- **390 / 320:** try H1 48–64 px and adapt to the actual name. Allow wrapping and enough height for enlarged text; speakers 2 columns; schedule stacks by time; tickets one column; marquee 40 px; tap targets ≥ 44 px.

## Adapt to the material

For a one-session webinar, the presenter, topic, time zone and registration link can fit in a single poster. For a festival, let the real running order and venue map shape the page. Use a marquee only for supplementary information with a pause control.

When `slop_audit.py` flags poster capitals, inspect word wrapping and the hierarchy of date and place. Expose full names and essential details in readable text. Use transforms for an optional entrance and keep the static poster complete.

## Anti-copy rules

- No invented attendee numbers, speaker names or sponsor logos; no countdown timers; no "sold out" without a real sold-out state.
- No rotating stickers, second marquees or collage layers without a job — one headline, one CTA (§1 #15).
- No long copy on the saturated field; no text in a colour other than white, ink or acid.
- Follow [local pricing rules](../regulation.md) for the total and any fee breakdown.

## Research notes

- Kinetic typography: viewport-scale type, variable fonts animated on scroll, marquees and mask reveals, extremely short copy; fails content sites and accessibility-first audiences (§1 #17).
- Put date, place and registration in easy reach. Add programme, previous editions, sponsors or ticket tiers only where relevant and documented ([offer examples](../offer-types.md), Event / conference).
- For US live-event tickets, check the [scope of the fee disclosure rule](../regulation.md) before publishing.

## Tokens · Set K

Use the [shared defaults and components](../tokens.md) with this set. Use `data-surface="poster"` for each blue field. Keep paper sections as siblings so the ink and button roles return to their paper values.

```css
:root {
  color-scheme: light;

  --field: #1428c8;  --paper: #ffffff;  --ink: #0a0a14;  --acid: #e8ff3d;
  --on-field: #ffffff;  --on-field-2: rgb(255 255 255 / .78);  --ink-2: #5c5c6e;
  --danger: #b3170f;  --success: #1a7a3c;
  --bg: var(--paper);  --poster-ink: var(--ink);
  --focus: var(--ink);  --focus-halo: var(--paper);
  --accent: var(--ink);  --on-accent: var(--paper);  --action-border: var(--ink);
  --accent-hover: var(--acid);  --on-accent-hover: var(--ink);

  --font-display: "Oswald", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(3rem, 1rem + 11vw, 13rem);              /* 48 → 208 px */
  --text-lockup: clamp(1.5rem, 1rem + 2.4vw, 3.5rem);        /* 24 → 56 px */
  --text-marquee: clamp(2.5rem, 1.2rem + 5.4vw, 7rem);       /* 40 → 112 px */
  --text-display: clamp(1.5rem, 1.2rem + 1.8vw, 2.75rem);    /* 24 → 44 px */
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 84rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4rem;

  --radius: 0px;  --rule: 2px solid var(--ink);  --rule-strong: 3px solid var(--ink);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 140ms;  --dur-ui: 240ms;  --dur-hero: 800ms;  --marquee: 26s;

  --z-poster: 0;  --z-sheet: 1;  --z-header: 40;  --z-overlay: 100;
}
[data-surface="poster"] {
  color-scheme: dark;
  --bg: var(--field);  --ink: var(--on-field);  --ink-2: var(--on-field-2);
  --focus: var(--paper);  --focus-halo: var(--poster-ink);  --danger: var(--paper);
  --accent: var(--acid);  --on-accent: var(--poster-ink);  --action-border: var(--acid);
  --accent-hover: var(--poster-ink);  --on-accent-hover: var(--acid);
}
```
