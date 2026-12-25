# Style Contour · lime editorial with scroll-driven motion

A light, airy editorial style: white canvas, one saturated lime field, graphite ink, thin geometric display type, a live wireframe sphere, and a deep scroll scene — desktop inertia smooth scrolling, a footer that rises from under the page content, giant statements revealed line by line with masks, a capsule header. The page feels like an engineering drawing that moves. Derived from the mechanics of `mayasourcing.com` (Tilda build with GSAP + ScrollTrigger + SplitType + Vanta + a custom wheel smooth-scroll): the atmosphere and scroll craft, not its brand, texts, photos or code.

Use when the brand wants to feel modern, premium and "designed": studios, agencies, B2B services, tech products, architecture, 3D, consulting, education.

## When to pick it

- The offer is explained by a few big statements and real work/cases, not by a long price list.
- The brand can carry a bold two-colour palette (lime + graphite on white) and lots of white space.
- Scroll-driven motion is welcome: inertia wheel scroll, a curtain footer, masked giant lines, one live hero visual.

If the visitor's main need is price / time / booking with 5+ service cards — pick Pulse instead or add its service-card logic in a calm way. A landing that is a plain stack of boxes is not this style.

## Palette · Set C "lime contour" (measured)

| Token | Value | Role | Contrast (measured) |
|---|---|---|---|
| `--bg` | `#ffffff` | canvas, main content sheet | — |
| `--bg-2` | `#fafafa` | light card (contacts), soft panels | — |
| `--lime` | `#adf28c` | lime field, header capsule, buttons, accents on dark, default curtain footer field | `#242424` on it 11.72 |
| `--lime-2` | `#b2f991` | pale cards on the lime field | `#242424` on it 12.46 |
| `--lime-hover` | `#9de874` | lime button hover | `#242424` ~10.5 |
| `--ink` | `#242424` | text, dark card, outline pills, alternative curtain footer field | on white 15.52, on lime 11.72 |
| `--ink-hover` | `#3a3a3a` | dark pill hover | white on it 11.37 |
| `--ink-2` | `#6b6b6b` | muted text on white only | 5.33; **fails on lime (4.02)** |
| `--ink-2-lime` | `#3d4a36` | muted text on the lime field | 7.11 |
| `--ink-3` | `#8a8a8a` | disabled only (never body text on white) | — |
| `--hairline` | `#e8e8e8` | decorative dividers on light | decorative |
| `--line-dark` | `rgb(255 255 255 / .42)` | field underlines on `#242424` (effective ~`#7c7c7c` → ~3.6:1) | boundary |
| `--deep` | `#002013` | deep accent (dark hover, active text on lime) | white 17.27, lime 13.04 |
| `--focus` | `#242424` | focus ring on light & lime | 15.52 / 11.72 |
| `--focus-on-dark` | `#adf28c` | focus ring on `#242424` | 11.72 |
| `--danger` | `#b3261e` | errors on light & lime | 6.54 / 4.94 |
| `--danger-on-dark` | `#ffb4ab` | errors on dark card | 9.14 |
| `--success-on-dark` | `#adf28c` | success on dark card | 11.72 |

Rules: ink on lime, never white on lime; lime text only on ink/deep; muted text on the lime field uses `--ink-2-lime`; hairline borders are decorative — anything that identifies a control is ink, lime or `--line-dark`.

**Curtain footer surface:** the revealed footer is either `--lime` (ink content, muted ink `--ink-2-lime`) or `--ink` (white content, muted `rgb(255 255 255 / .62)`, lime accents). Pick one per page; the watermark is a decorative tone of that field (ink at 8–12 % on lime, white at 8–10 % on ink).

## Typography (display + Onest)

- **Display face** — for example, **Cormorant Garamond** 500–600 (alternatives: Playfair Display, Literata, Unbounded). Use it for H1, H2, giant lines, contact values and the footer watermark. Re-tune tracking/leading for the face; serif x-heights differ, so check wrapping at 320/390/768/1440.
- **Hero H1:** `clamp(1.85rem, 1.15rem + 3.2vw, 4rem)` · 30 → 64 px in the display face, **weight 500**, leading 1.0–1.02, tracking -0.015em, narrow column (~13–15ch) so it wraps into 4–6 airy lines. No caps. Lower the minimum if the longest word would break at 320 px (never hyphenate a heading).
- **Section heading:** `clamp(1.9rem, 1.2rem + 2.4vw, 3.25rem)` · 30 → 52 px display face, weight 500, leading 1.05.
- **Giant lines:** `clamp(2.75rem, 0.6rem + 8.4vw, 9rem)` · 44 → 144 px display face, **weight 500**, leading 1.0–1.06, tracking -0.02em, ink `#242424` on white; staggered indents (line 2 ~30 %, line 3 ~58 % on desktop, no stagger on mobile).
- **Onest body/UI:** card title 22–24 px / 500; body 16–17 px / 400, leading 1.55; functional labels 12–13 px / 500 uppercase + 0.08em tracking (form labels on dark, card specs, table heads) — never decorative section eyebrows.
- **Big contact values:** phone/email 28–40 px in the display face / 500, `overflow-wrap: anywhere` for the email.
- **Strip words** ("Interiors · Architecture · Products"): 15–16 px Onest / 400, `--ink-2`, normal style — Onest has no italic, do not fake it.
- No bracketed micro-labels above headings, no descriptor under the wordmark, no small tracked-out category lines, no all-caps headings. The H1/H2 carries the meaning.

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-pill` | `999px` | capsule buttons, tabs, chips, strip, footer nav bar; round icon buttons |
| `--radius-card` | `36px` | dark/light twin cards, feature cards, work tiles, tab corner |
| `--radius-tab` | `36px 0 36px 0` | lime corner tab at the card's top-left (leaf shape) |
| `--radius-field` | `56px` | bottom corners of the lime field, the header capsule, the main sheet above the curtain footer, hero canvas |
| `--radius-media` | `28px` | photos inside work tiles |

- **Twin cards:** dark `#242424` (form) + light `#fafafa` (contacts), both radius 36, padding 32–40, each with a lime tab at the top-left. On dark: labels `rgb(255 255 255 / .62)`, white inputs, underline borders `rgb(255 255 255 / .42)`.
- **Principle rows (not feature cards):** on the lime field, no pale card boxes. Four principles sit in a 2×2 hairline grid (or stacked rows): top border `1px solid rgb(36 36 36 / .22)`, padding 24–28, optional black 56 px icon circle or large index, title 22 / 500 Onest, text 15 px ink. The field itself is the container; this deliberately avoids the "four identical pale cards with icon on top" cliché. Use fewer rows if the facts are fewer.
- **Buttons — capsule family with authored motion:** dark pill (`#242424`, white label), lime pill (`#adf28c`, ink label), ink-outline pill (`1px solid #242424`, ink label). 56–64 px tall on the hero, 44–48 px compact, radius 999. Hover: label roll (label slides up, duplicate slides in) or a lime/ink fill sweep; arrows sit in a 24 px contrasting dot or are omitted on the primary submit. Icon buttons 48–56 px circle, dark + lime icon or lime + ink icon.
- **Cursor and focus:** pointer cursor only on real controls; focus ring `--focus` / `--focus-on-dark`, 2 px, immediate.

## Page structure

1. **Capsule header.** Transparent/white over the hero with ink text; once scrolling starts it becomes a full-width lime bar with `border-end-start-radius: 56px; border-end-end-radius: 56px` (70 px tall). Wordmark, 3–4 anchors, outline-pill CTA "Discuss a project". Under 64 rem: wordmark + burger (CTA may stay longer) → full-screen dialog sheet (white, big links, lime pill CTA, plain demo note if demo).
2. **Hero (white).** Live wireframe sphere canvas behind the content (see Motion), H1 top-left, dark primary pill + ink-outline secondary pill, a caption badge (black 64 px circle with lime icon + 1–2 lines of text) beside the sphere, a white pill strip with 2–3 capability words. Plain demo fine print if demo. Height `clamp(40rem, 92svh, 56rem)`, content aligned bottom-left, canvas right.
3. **Lime field** (`--lime`, bottom corners 56 px, padding-block 72–120 px): big display heading about the studio + 2 short paragraphs on the left; on the right a line-art diagram (axonometric wireframe SVG) with 2–3 floating white pill chips (categories / facts); below, 2–4 **principle rows** in a 2×2 hairline grid (no pale boxes, no four identical cards) with real proof: quality, speed, process, deliverables. Muted text on lime uses `--ink-2-lime`. No "[ ABOUT THE STUDIO ]" eyebrow.
4. **Works / showcase** (white): heading + 6 photo tiles in a 3-column grid (4:3, radius 28), caption under each: name · type · scope. Photos reveal inside an overflow-clipped mask (scale 1.06 → 1) on scroll. Plain stock note in demos. Optional block — keep it if real projects exist.
5. **Giant statement** (white, padding-block 120–180 px): three enormous lines with staggered indents, e.g. "Light. / Material. / Frame." + one small supporting line. Each line is uncovered left→right with a mask as it crosses the viewport centre, and recovers when scrolling back (Motion). Real text, no `aria-label` needed.
6. **Contact** (white): centered heading "Let's start with an idea" + sub-line; twin cards — dark form card (tab "Write to us", 3–4 underline fields, consent, lime pill submit, plain demo note) and light contacts card (tab "Contacts", label + huge phone, label + huge email, two real icon links, short address line). Under 64 rem they stack, form first.
7. **Footer curtain** (revealed under the main sheet): the `main` is the white `--bg` sheet with `border-end-start-radius: 56px; border-end-end-radius: 56px` and `position: relative; z-index: 1`; the footer is its sibling, `position: sticky; bottom: 0; z-index: 0`, filled with `--lime` or `--ink`. Inside: brand + "Back to top ↑", pill nav bar with `/` separators, legal / plain demo line, contacts repeat if useful, and the giant watermark wordmark (weight 500, decorative 8–12 % tone of the field, `aria-hidden`, `user-select: none`) with a big © circle bleeding off the bottom edge. As the visitor scrolls to the end, the white sheet slides up and the footer is uncovered — like a curtain.

## Motion — the scroll craft (mandatory)

The reference uses four mechanisms; reproduce the feel with the framework stack (`../stack.md` §4, `../recipes.md` §8):

### 1. Desktop inertia smooth scroll (Lenis)

- `Lenis({ lerp: 0.09, smoothWheel: true, syncTouch: false })` on desktop; native touch on phones; no smooth scroll without JS; fully disabled under `prefers-reduced-motion: reduce` (do not even initialise).
- Sync with GSAP: `lenis.on("scroll", ScrollTrigger.update)`; drive `lenis.raf(time * 1000)` from `gsap.ticker`, `gsap.ticker.lagSmoothing(0)`; clean up `ticker.remove`, `lenis.destroy()` on unmount.
- In-page anchors call `lenis.scrollTo(target, { offset: -headerHeight })`; without Lenis the plain `href="#id"` works. Keyboard (Space/PageDown/Home/End) and focus behavior stay native; verify focus is not trapped.
- The reference's own wheel smooth-scroll is ~600 ms per wheel animation on screens > 767 px with acceleration/pulse and keyboard support; Lenis is the modern equivalent. Do not copy the custom wheel loop.

### 2. Curtain footer reveal (pure CSS)

```css
.site-main {
  position: relative; z-index: 1;               /* above the footer */
  background: var(--bg);                        /* opaque: hides the footer */
  border-end-start-radius: var(--radius-field); /* 56 px */
  border-end-end-radius: var(--radius-field);
}
.site-footer {
  position: sticky; bottom: 0; z-index: 0;      /* pinned under the main */
  background: var(--lime, var(--bg-2));         /* or --ink with light text */
  min-block-size: clamp(28rem, 70svh, 44rem);
}
```

- Footer is a direct sibling after `<main>`; no ancestor with `overflow: hidden/auto/clip` or a transform (it breaks `sticky`).
- No JS, no inline height script (the reference sets a wrapper height from the footer height; sticky avoids that).
- On mobile the footer grows with its content (`min-block-size`, not fixed height) and scrolls in normally if taller than the viewport. Anchor `#contacts` must land at the footer start, not under the fixed header.
- Works with reduced motion (position-based, not a transform animation).

### 3. Giant-line mask scrub (GSAP + SplitType)

Split the statement into lines, hide each line at the left with `clip-path: inset(0 100% 0 0)`, and scrub to `inset(0 0% 0 0)` as the line moves through the viewport centre; reverse on scroll back:

```ts
const split = new SplitType(el, { types: "lines" });
const lines = split.lines ?? [];
lines.forEach((line) => {
  gsap.timeline({
    scrollTrigger: { trigger: line, start: "top center", end: "bottom center", scrub: 1 },
  }).fromTo(line, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", ease: "none" });
});
```

- **Default state visible:** create masks only after JS init and only when motion is allowed; without JS or with reduced motion the lines are plain ink text (contrast 15.5:1). Revert SplitType on cleanup/resize; re-run after fonts load.
- Equivalent approaches are fine: Motion `useScroll` + `useTransform` per line, or a background-coloured overlay with `transform-origin: right` and `transform: scaleX(var(--veil))`. Reduce `--veil` from 1 to 0 as the line crosses the viewport centre; reverse on scroll back. Only add the overlay when motion is permitted and JS is active. Do not animate `width/height/top/left` (`gate.sh` flags it); transforms/clip-path only.
- Keep the lines real text; no canvas/SVG text substitution.

### 4. Wireframe sphere (canvas 2D)

- Canvas absolutely fills the hero (`z-index: 0`, content above); draw a sphere of meridians + parallels in `--lime` on white: project points `(cos lat · sin lon, sin lat, cos lat · cos lon)` orthographically; advance longitude slowly (~0.2 rad/s); front segments alpha ~0.85, back ~0.22.
- DPR capped at 2; center/radius by breakpoint (desktop: 72 % x, 47 % y, R = min(40 % h, 24 % w); mobile: 50 % x, 26 % y, R = min(46 % w, 210 px)).
- `requestAnimationFrame` only while the hero is in view and the tab is visible (IntersectionObserver + `visibilitychange`); one static frame under `prefers-reduced-motion: reduce`; clean up on unmount. When JS is off, draw nothing — the H1 and layout carry the hero (optionally a static SVG fallback).
- No Vanta or three.js dependency by default; optional pointer parallax ≤ 12 px, disabled on touch and reduced motion.

### 5. Supporting motion

- **Capsule header:** `data-scrolled` from scroll/sentinel; `background-color: var(--lime)` 240 ms; bottom radius 56 px is always set (invisible while transparent).
- **Works reveal:** tile `overflow: clip`; inner image `scale(1.06) → scale(1)` + `translateY(≤ 6 %)` on scroll (ScrollTrigger or Motion), once; disabled under reduced motion.
- **Pill hover:** label roll or fill sweep 180–220 ms; arrow dot shifts 3 px; focus ring immediate.
- **Soft entrances:** optional, and only on selected blocks (e.g. the contact head or a work tile) — not on every section. If used: `data-reveal` → opacity 0 → 1 + translateY 14 px, 600–700 ms `--ease-out-expo`, 60 ms stagger, once; gated by `.js` + `prefers-reduced-motion: no-preference` + 2.5 s failsafe. "Every section fades up" is an AI tell.
- **Budget:** the scroll scene above is the whole carnival. No scroll-jacking beyond the inertia scroll, no parallax stacks, no auto-playing carousels, no cursor followers, no bounce on every hover.

## Responsive

- **1440:** H1 60–72 px display face in a ~560 px column, sphere on the right (R ≈ 270–300 px), caption badge right-bottom above the strip, lime field 2 columns, principle rows 2×2, works 3 columns, twin cards 1:1, curtain footer pinned at the bottom.
- **768:** header links hide → dialog sheet; hero H1 ~44 px; sphere moves behind the top-right, smaller; lime section single column (visual under the text), principle rows 2×2; works 2 columns; giant lines un-staggered ~72 px; twin cards stacked; footer grows with content.
- **390 / 320:** H1 32–34 px; buttons stack or wrap; sphere top-centre behind text with lower opacity or reduced density; lime section padding-block 56 px, principle rows single column; giant lines 44–48 px, left-aligned; contact heading 32 px; footer watermark 56–72 px; native touch scroll only; no horizontal overflow; tap targets ≥ 44 px.

## Anti-copy rules

- Do not reuse the reference's name, texts ("Big Brands. Small Brands. Your Brands."), map with country pins and flags, LinkedIn/WhatsApp brand colours, Manrope, or its exact section copy.
- Do not ship Vanta/three.js for the sphere by default — the canvas-2D sphere is the house implementation. GSAP + ScrollTrigger + SplitType + Lenis are the expected motion stack; do not copy the reference's scripts or parameters.
- Do not copy the lime palette into a brand that has its own colour: the *structure* (white field → saturated field → giant type → twin cards → curtain footer) is the style; the lime is the default skin. Keep contrast measured if you swap.
- Do not add more than this one scroll scene; no parallax stacks, no cursor followers, no extra pinning.
- Do not fake metrics/logos in the lime cards or works captions — in a demo every invented project is labelled; real reviews only in real projects.
- No AI chrome: no "[ ABOUT THE STUDIO ]" eyebrows, no descriptor under the wordmark, no "DEMO" pill, no initials avatars, no credits in the footer, no default Inter/Roboto, no purple/violet gradient, no glass cards, no four identical pale icon cards, no fade-up on every section, no gradient text or neon glow.

## Worked example

Karkas (fictional 3D-visualization studio, Cormorant Garamond display + Onest body): capsule header, sphere hero, lime field with wireframe diagram + four hairline principle rows, 6 works, giant lines "Light. / Material. / Frame." with the veil wipe, dark/light twin cards, pill footer with a watermark. Use the static layout as the fallback. For the overlay-veil variant, Lenis inertia scroll, curtain footer reveal and line-mask scrub, see Motion above and `../stack.md`.
