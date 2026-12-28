# Style Arcade · playful pop

**First-screen example (Character-led):** Piggy, a children’s savings app. Pair the mascot with a scribbled underline and use a native dialog for the interactive preview. This is a fictional brief; mark any mockup as a demo in plain fine print.

Bright flat colour, chunky rounded shapes, friendly illustration drawn for the brand and controls that feel like toys — while the page still reads like a product. Fun is the voice; clarity is still the job. Built from the playful and illustrated pages galleries file (Lapa Ninja "Illustration", Awwwards "Illustration" / "Colorful", Land-book "Pastel Colors") and the flat-minimal discipline that keeps them legible.

Use for consumer apps, kids and education, fitness, food and snack DTC, pets, travel activities, games, family events and fintech for young users. The visitor is unaware or problem-aware, arrives from social on a phone, and decides in seconds. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Playful / illustrated, Retro / Y2K, Memphis) and [offer examples](../offer-types.md) (Mobile app).

## When to pick it

- The product has a friendly job (save, learn, move, snack, play) and a real benefit stated in plain words.
- An illustration style can be commissioned or drawn for the brand — flat vector, one stroke logic, four colours.
- The audience is consumer and mobile-first.

Not for security, precision, medical, legal or enterprise products — playfulness reads as untrustworthy there (use Ledger, Frame, Terminal). Not a substitute for a missing illustration system: without one, Arcade collapses into coloured cards.

## Palette · Set I "lemon & ink" (measured)

| Token | Value | Job | Contrast (measured) |
|---|---|---|---|
| `--bg` | `#ffffff` | reading field | `--ink` on it 18.42; `--ink-2` 8.86 |
| `--lemon` | `#ffe33d` | hero stage, highlight chips, focus ring on ink | ink on it 14.31 |
| `--ink` | `#141414` | text, outlines, the dark stage | white on it 18.42 |
| `--ink-2` | `#4a4a4a` | secondary text on white only | 8.86 |
| `--teal` | `#0f9b8e` | secondary fills, tiles — ink text only | ink on it 5.35 (white on it 3.44: never white text) |
| `--teal-ink` | `#0f7f75` | teal as a button or link | white on it 4.87; as text on white 4.87 |
| `--coral` | `#ff6b57` | playful accent, badges, the mascot's colour | ink on it 6.57 |
| `--on-ink` | `#ffffff` | text on the dark stage | 18.42 |

Rules: the text on every fill is ink; white only on the dark stage; never white on `--teal`. Four colours plus white: lemon, teal, coral and the illustration's line colour. The retro skin swaps to pink, baby blue and lilac **only for a brand that owns them** — lilac is a violet the audits flag, so record it or choose a non-violet pastel.

## Typography example (display + Onest)

- **Display face** — rounded and bold. Cyrillic pages: **Comfortaa** 700, **Nunito** 900, **Shantell Sans** (variable, with bounce axes), **M PLUS Rounded 1c** 800, **Rubik** 800–900. Latin-only: **Baloo 2** 800, **Quicksand** 700, **Varela Round**, **Lilita One**, **Chango**. Retro / pixel skin: **Press Start 2P**, **Pixelify Sans**, **Handjet**, **Tiny5** (Cyrillic) or **Silkscreen**, **Jersey 10**, **Micro 5** (Latin) — display only, never below 28 px. Coverage: `../design-cases.md` §5.
- **Hero H1:** `clamp(2.4rem, 1.4rem + 4.6vw, 6rem)` · 38.4 → 96 px, weight 800–900, leading 1.0–1.04, tracking -0.02em, sentence case. One phrase may carry a hand-drawn underline (an SVG path with `stroke-dasharray`, drawn once on reveal).
- **Section H2:** `clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem)`, weight 800. **H3:** 20–22 px / 700.
- **Body/UI (e.g. Onest):** 17 px / 400, leading 1.55–1.6; buttons Onest 700; captions 14 px `--ink-2`.
- **Handwritten notes are illustrations, not a third typeface:** arrows, circles and short notes are drawn as inline SVG (paths or outlined text) in the ink line colour.

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-control` | `16px` (`999px` for small buttons) | buttons, inputs |
| `--radius-card` | `28px` | cards, panels, quote bubbles |
| `--radius-arch` | `999px 999px 24px 24px` | arch-topped photo and illustration masks |
| `--radius-blob` | `42% 58% 55% 45% / 48% 40% 60% 52%` | colour blobs behind the hero and section marks |
| `--radius-pill` | `999px` | chips and badges |

- **Stage:** a full-bleed colour field (lemon, teal with ink text, or ink with white text) holds the hero and one chapter per page; blobs sit behind the product and the mascot.
- **Illustration system:** flat vector, one stroke logic everywhere (2.5 px round-capped ink stroke, or no stroke and flat fills), four colours from the palette, simple characters. No 3D clay people, no gradient blobs, no sparkles — those are the AI-illustration tells.
- **Cards:** fill or white, radius 28, no border (2 px ink border in the "sticker" skin), no shadow — or one soft `0 10px 24px rgb(20 20 20 / .08)`.
- **Buttons:** pill or 16 px radius. Primary: ink fill, white label, weight 700, 48–52 px; hover `scale(1.03)` 160 ms (the one springy gesture on the screen); press `scale(.97)`. Secondary: lemon fill with an ink label. Focus: 2 px ink ring, offset 3 px; lemon ring on ink.
- **Icons:** rounded 2.5 px stroke, round caps, drawn from the product's world.
- **Chips:** real UI states floating around the phone ("Goal reached +$10") — pill, white, soft shadow, each a fact the app really shows.

## Page structure (example: a kids' savings app called Piggy)

1. **Header:** white or the stage colour; wordmark in the display face with a simple SVG mark; 3–4 anchors; primary pill "Get the app".
2. **Hero — one stage, one axis:** lemon field; H1 centred or left over a blob, one sentence, store badges (official) or the primary pill, a rating line with its source; the phone frame rises behind the blob on the same axis, with two UI chips and the mascot peeking from behind it. Nothing sits above the H1. H1 + one sentence + primary action fit 1440×900 and 390×844.
3. **How it works — the path:** one SVG dotted path connects three illustrated nodes with short text; the path is a single illustration, so the numbers live inside it. Vertical on mobile.
4. **Feature splits:** alternating UI crops in rounded masks beside an H3 and two lines, with small illustrations.
5. **For the grown-up:** a calm white section with a real ledger of controls and limits — credibility for whoever pays.
6. **Proof:** the store rating with its source and three short real reviews as speech bubbles (rounded cards with a small tail).
7. **Pricing:** free and premium as two rounded cards; a family plan as a third.
8. **FAQ + final stage + footer:** `<details>` list; a closing stage on ink with a lemon button; a compact footer.

## Optional motion

- **Signature scene — the path draws:** as it enters the viewport the dotted path draws itself (`stroke-dashoffset` → 0, 900 ms) and each node pops (`scale(.6 → 1)`, 320 ms, a slight overshoot once); the mascot blinks (a two-frame CSS animation, paused off-screen).
- **Supporting:** button scale on hover and press; cards lift 4 px; chips float ≤ 6 px on a slow loop — one gesture per screen, all off under reduced motion.
- **Budget:** one springy gesture per screen, no bounce on every hover, no confetti loop (one burst on a real success event is fine), no sound, no autoplay video with sound.

## Responsive

- **1440:** H1 88–96 px, phone 320–360 px wide at the right or centre, chips around it.
- **768:** H1 ≈ 56 px; phone under the text, centred; path horizontal if it fits, else vertical.
- **390 / 320:** H1 37–40 px; the phone is cropped at the bottom of the stage; chips stack under the CTAs or hide (they are decoration, the CTAs are not); path vertical; tap targets ≥ 44 px.

## Adapt to the material

Illustrate the actual change. A savings app can fill a drawn outline of the child’s chosen goal as a contribution is added. A language app can turn a learner’s own sentence into an illustrated scene. Use approved examples and make the result readable as text. A mascot or path is optional.

A centred stage can work when the product remains the focus. On a phone keep the real control next to its result. Move floating chips away from text and touch targets.

## Anti-copy rules

- No emoji as icons or copy; no clay 3D people; no gradient blobs; no sparkle marks; no fourth colour.
- No identical icon-card rows — illustrations sit in splits and on the path.
- No baby talk: the copy is warm and plain, with real numbers (interest, price, age range).
- Never white text on bright teal, never low-contrast pastel pairs.

## Research notes

- Playful / illustrated pages explain through custom illustration, rounded type, bright or pastel flat fills and springy micro-interactions; they fail on an inconsistent finish and for security, precision and medical products (§1 #13).
- Retro / Y2K: pick three tropes at most, or it looks dated instead of intentional (§1 #12). Memphis: clutter is the risk (§1 #20).
- Mobile app: a concise benefit, real in-app footage, official badges, trial length and renewal stated ([offer examples](../offer-types.md), Mobile app).

## Tokens · Set I

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: light;

  --bg: #ffffff;  --lemon: #ffe33d;  --ink: #141414;  --ink-2: #4a4a4a;
  --teal: #0f9b8e;  --teal-ink: #0f7f75;  --coral: #ff6b57;  --on-ink: #ffffff;
  --focus: #141414;  --focus-on-ink: #ffe33d;
  --danger: #b3170f;  --success: #1a7a3c;
  --bg-2: var(--lemon);  --surface: var(--bg);
  --accent: var(--ink);  --on-accent: var(--on-ink);  --accent-hover: #303030;
  --accent-tint: var(--lemon);  --panel-bg: var(--ink);  --focus-on-dark: var(--focus-on-ink);

  --font-display: "Nunito", "Onest", system-ui, sans-serif;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2.25rem, 1.4rem + 4.6vw, 6rem);         /* 36 → 96 px; 37 at 320, 40 at 390 */
  --text-display: clamp(1.6rem, 1.2rem + 1.8vw, 2.5rem);    /* 25.6 → 40 px */
  --text-card: 1.3125rem;  --text-lead: clamp(1.125rem, 1rem + 0.45vw, 1.375rem);
  --text-body: 1.0625rem;  --text-small: 0.9375rem;  --text-caption: 0.875rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 76rem;  --gutter: clamp(1.25rem, 3.2vw, 2.75rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4rem;

  --radius-control: 16px;  --radius-card: 28px;  --radius-arch: 999px 999px 24px 24px;
  --radius-blob: 42% 58% 55% 45% / 48% 40% 60% 52%;  --radius-pill: 999px;
  --shadow-soft: 0 10px 24px rgb(20 20 20 / .08);

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 160ms;  --dur-ui: 240ms;  --dur-reveal: 700ms;  --stagger-item: 80ms;

  --z-raised: 10;  --z-header: 40;  --z-overlay: 100;
}
```
