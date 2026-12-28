# Style Broadsheet · text-led editorial

**First-screen example (Craft-led):** Signal & Noise, a markets newsletter. Lead with the masthead, headline and deck, then an explicitly labelled disabled signup preview that sends nothing. This is a fictional brief; mark any mockup as a demo in plain fine print.

A page that reads like a well-set magazine: a masthead, a strong serif headline with a deck, columns under hairline rules, pull quotes, drop caps and figures with captions. For offers sold by argument — a newsletter, a publication, a course, research, advice. Built from the editorial and magazine pages galleries file (Httpster "Print" / "Typographic", Siteinspire "Typographic", Eleken's "editorial" examples such as Stripe Press) and the print tradition they borrow from.

Use for newsletters and media subscriptions, publications, think tanks and research, courses and education, legal and financial advisory, essays and long-form sales pages. The visitor is problem- to solution-aware and needs to be convinced in prose. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Editorial / magazine) and [offer examples](../offer-types.md) (Newsletter / media, Course / education).

## When to pick it

- The product is writing, teaching or analysis: the page proves it by being well written.
- There is a real author or institution with credentials, and a real sample of the work.
- The reader will spend minutes, not seconds.

Not for visual products (Vitrine, Orbit, Folio), local services sold on speed (Pulse), or anything whose visitor will not read a paragraph.

## Palette · Set O "paper & editorial blue" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--paper` | `#ffffff` | field | `--ink` on it 18.88; `--ink-2` 7.46 |
| `--band` | `#f3f3f1` | pull-quote and sample-issue panels | `--ink` 17.00; `--ink-2` 6.71 |
| `--ink` | `#111111` | text, heavy rules, the primary button | white on it 18.88 |
| `--ink-2` | `#555555` | captions, bylines, footnotes | 7.46 on paper |
| `--hairline` | `#d2d2d0` | column rules, table lines | decorative |
| `--rule` | `2–3px solid var(--ink)` | masthead and section-head rules | — |
| `--mark` | `#1436a8` | the publication's colour: links, the rubric rule, the button hover | white on it 9.89; as text on paper 9.89 |
| `--focus` | `#111111` | 2 px focus ring | — |

Swap rule: the mark is the publication's one colour (red for a traditional paper, the brand's hue otherwise); everything else is paper and ink. The paper is white or a neutral light grey — not the cream-and-terracotta AI default.

## Typography example (serif display + Onest)

- **Display face** — a text serif with weight and optical sizes. Cyrillic pages: **Literata** 400–700 (optical size 7–72), **Source Serif 4** 400–700 (optical size 8–60), **Lora**, **Alegreya**, **Bitter** (a sturdier masthead), **Spectral**, **Piazzolla**. Latin-only: **Fraunces**, **Newsreader** (optical size), and **Bricolage Grotesque** for a modern sans masthead. Coverage: `../design-cases.md` §5.
- **Hero H1 (the headline):** `clamp(2.4rem, 1.4rem + 4.6vw, 6rem)` · 38.4 → 96 px, weight 600–700 — a headline weight, not a light display — leading 1.02–1.06, tracking -0.01em, **sentence case**, at most three lines.
- **Deck (standfirst):** display italic 400 at 22–28 px, or Onest 20 px `--ink-2`; one or two lines that say what the reader gets.
- **Section H2:** `clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem)`, weight 700. **Pull quote:** display italic 400, `clamp(1.75rem, 1.2rem + 2.4vw, 3.25rem)`.
- **Body (e.g. Onest):** 18 px / 400, leading 1.65, measure 60–66ch. One column under 64 rem; `columns: 2` only at ≥ 64 rem and only for continuous prose, with `break-inside: avoid` on figures.
- **Rubric line:** Onest 12–13 px over a 2 px `--mark` rule, carrying a fact the heading does not — "No. 128 · 20 December 2026", "Module 3 of 8". It is never a bracketed decoration ("[ NEWSLETTER ]").
- **Drop cap:** `.lede::first-letter` in the display face, weight 700, `font-size: 3.4em`, floated — once, on the lead.

## Surfaces, rules, buttons

| Token | Value | Where |
|---|---|---|
| `--radius` | `0px` | print: square edges |
| `--column-rule` | `1px solid var(--hairline)` | between columns |
| `--table-rule` | `2px solid var(--ink)` top and bottom, `1px` `--hairline` inside | tables |
| `--quote-rule` | `3px solid var(--ink)` | the left edge of a block quote |

- **No cards.** Content is columns, rules, figures and tables. A "panel" is a `--band` block between rules (the sample issue).
- **Figure:** an image with a caption line (Onest 13 px `--ink-2`) under a hairline; `break-inside: avoid`.
- **Buttons:** primary — ink fill, square, Onest 600, paper label, 48–52 px; hover `--mark` (160 ms). Secondary — a text link with a 2 px ink underline.
- **Form fields:** underline inputs — a 1 px `--ink` bottom border that becomes 2 px on focus — with the label above (Onest 13 px / 500); the inline subscribe field sits directly after the deck.
- **Footnotes:** Onest 13 px `--ink-2`, numbered, with real links.

## Page structure (example: an independent finance newsletter)

1. **Masthead header:** the wordmark in the display face 700; under a 2–3 px rule, an issue line with real facts ("No. 128 · 20 December 2026"); navigation: Archive, About, and a boxed ink "Subscribe".
2. **Lead story — the hero:** rubric (category), headline, deck, byline ("By <name> · 6 min read" — real), then the inline subscribe field, then a figure with a caption. Headline + deck + the field fit 1440×900 and 390×844.
3. **What you get each week:** three signed text columns under hairline column rules (column name · type · one line) — a newspaper row of text, not cards.
4. **Sample issue:** a clipping on `--band` — a hairline box with a serif headline, a drop cap and two short paragraphs from a real issue — and "Read the full issue".
5. **The author:** a portrait at the margin beside one wide column: a short biography and real credentials (roles, years, published in).
6. **Numbers, sourced:** subscriber count, issues published, open rate if published — each "as of <date>", in one row under a rule.
7. **Letters:** short reader quotes in italic serif with full name and role; no avatars.
8. **Pricing:** free against paid as a two-column ledger — features as rows, ink check marks; a monthly/annual toggle with real prices.
9. **FAQ and a second subscribe module:** split FAQ; the field repeats at the end; a compact paper footer (links, legal, the plain demo note — never a typeface credit).

**Course variant:** the same skeleton with modules in place of the columns, the instructor as the author, a curriculum table by module outcome, and price plus guarantee.

## Optional motion

- **Signature scene — the section index:** a narrow rail lists the sections and marks the current one as the reader scrolls (scrollspy) — a quiet reading aid.
- **Supporting:** the headline and deck fade up once; pull quotes slide in 12 px; the header shrinks to the masthead rule; underline links.
- **Budget:** a reading page is quiet — no parallax, no marquee, no line-mask scrub (that is Contour). Reduced motion / no JS: the index is a plain list of anchors.

## Responsive

- **1440:** headline 80–96 px over 10 columns, deck 28 px, prose in two columns at ≥ 64 rem.
- **768:** headline ≈ 56 px; one column; the portrait moves above the biography.
- **390 / 320:** headline 38–40 px; body 17 px, one column; the field and button stack at 48–52 px; the pricing ledger becomes stacked definition rows; tap targets ≥ 44 px.

## Adapt to the material

For a short free newsletter, lead with the promise, cadence and one email field. A real excerpt and byline may complete the argument. For a course, lead with the outcome and an actual lesson. Show the curriculum and cost when visitors need them. Add a section index only if it improves navigation.

Keep headings meaningful without decorative rubrics. For a disconnected demo, label the example beside the form and disable entry and submission (see `../forms.md`).

## Anti-copy rules

- No lorem-feature lists: the sample must be real writing. No income promises (courses), no "guaranteed returns" (finance).
- No multi-column body on phones; no wall of text without a pull quote or figure every 250–350 words.
- No cards, no rounded corners, no shadows, no gradient.
- No placeholder bylines or invented subscriber counts; dates on every number.

## Research notes

- Editorial / magazine: masthead, columns and pull quotes on one page, a heavy display serif over a text serif, drop caps, no cards, multi-column grids; avoid multi-column body on phones and heavy payloads (§1 #2).
- A newsletter opening can bring together the promise, signup field, sample issue, author and cadence ([offer examples](../offer-types.md), Newsletter / media). A course may need the outcome, intended learner, instructor, curriculum and price ([offer examples](../offer-types.md), Course / education).
- The [readability benchmarks](../best-practices.md) in §2 describe observed samples. Match prose to the reader and explain unfamiliar terms.

## Tokens · Set O

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: light;

  --paper: #ffffff;  --band: #f3f3f1;  --ink: #111111;  --ink-2: #555555;  --hairline: #d2d2d0;
  --mark: #1436a8;  --on-mark: #ffffff;
  --focus: #111111;  --danger: #b3170f;  --success: #1a7a3c;
  --bg: var(--paper);  --bg-2: var(--band);
  --accent: var(--ink);  --on-accent: var(--paper);  --accent-text: var(--mark);
  --accent-hover: var(--mark);  --on-accent-hover: var(--on-mark);

  --font-display: "Literata", Georgia, serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.4rem, 1.4rem + 4.6vw, 6rem);          /* 38.4 → 96 px */
  --text-deck: clamp(1.375rem, 1.1rem + 1.2vw, 1.75rem);     /* 22 → 28 px */
  --text-display: clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem);    /* 25.6 → 40 px */
  --text-pull: clamp(1.75rem, 1.2rem + 2.4vw, 3.25rem);     /* 28 → 52 px */
  --text-body: 1.125rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 80rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --grid-gap: clamp(1.5rem, 2.4vw, 2.5rem);
  --header-h: 4.5rem;

  --radius: 0px;  --rule: 2px solid var(--ink);  --rule-strong: 3px solid var(--ink);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-hover: 160ms;  --dur-ui: 240ms;  --dur-reveal: 650ms;

  --z-header: 40;  --z-overlay: 100;
}
```
