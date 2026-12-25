# Quality floor for landings

The landing must hold up at 320 px, with a keyboard, with reduced motion, without JavaScript and on a slow connection — and it must sell and look designed, not just render. These checks are scoped: run all of them for a new page, only the affected ones for a local fix. Stack setup and motion wiring: `stack.md`; selling structure: `landing-structure.md`; template tells: `anti-template.md`; required pre-code decisions: `design-contract.md`; reference craft moves: `design-cases.md`.

## 0. Design contract and visual craft

- **Contract:** `DESIGN.md` exists with §1–§10 filled; palette hex and type pair are mirrored in CSS tokens; each section matches its composition-map row; default audit lists five concrete replacements; the default-plan check ticks at most one canonical default; three directions were sketched.
- **Tiers:** treat accessibility, honest states, real facts and banned AI chrome as Floor (never ship); any pattern from `anti-template.md` kept on purpose is a Reflex waiver with a recorded reason; finish details (line breaks at 375 px, optical spacing, caption baselines) are answered, not ignored.
- **Pre-emit critique:** the planned page was scored 1–5 on philosophy, hierarchy, execution, specificity, restraint and variety; anything under 3 was revised before code.
- **Hero and mass:** the hero was built and reviewed cold in isolation; H1 + one supporting sentence + primary action fit 1440×900 and 390×844; 6–9 sections, each built around something worth looking at (a head and a paragraph is unfinished); no two neighbours share a skeleton; padding is not one repeated value across the page.
- **Type:** display face + Onest body actually loaded (check `document.fonts` for both families); no banned default faces; no all-caps headings; no single-family default-weight hero.
- **Palette:** 4–6 subject-derived roles; no Tailwind indigo/violet/blue defaults, no purple/violet gradient, no cream + terracotta or black + acid green unless documented as a brand requirement; every text pair measured.
- **Gates:** `<skill-dir>/scripts/slop_audit.py <url>` exit 0 (or each finding explained in `DESIGN.md` §2) and `<skill-dir>/scripts/template_gate.py <src>` clean; no gradient text, colored glow, colored card stripe, glass on cards, identical icon-card rows, placeholder images, emoji, centered hero + badge.
- **Visual QA loop:** at least two rounds — screenshot 1440 and 390, compare with `DESIGN.md` §1–§7 and the reference mechanics, fix decisions (not only pixels), re-render. For animated scenes verify motion in the browser rather than judging a still.
- **5-second test, thumbnail test and fresh-context review:** a stranger can say what is sold, for whom and what to click in 5 seconds; at 320 px wide (or squinting/desaturating) one signature idea leads the page; a reviewer with no memory of the brief gets the last word and the builder fixes the screen rather than explaining it.
- **No slop residuals:** no fade-up on every section, no bounce on every hover, no four-column link-farm footer, no stat-banner filler, no numbered-step filler, no hero-stat-FAQ skeleton by reflex, no photo-only/empty-frame sections, no fake dashboard/logo wall, no fake success state, no email signup band at the end unless the offer is a newsletter.

## 1. Accessibility

- **Semantics:** `<html lang="…">` matching the content, one `<h1>`, logical `h2`/`h3` order, `<header>`, `<nav aria-label>`, `<main id="main">`, `<footer>`, `<section aria-labelledby>`. Skip link as the first focusable element ("Skip to content"), visible on focus, no transition.
- **Focus:** `:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px }` — never animated, never hidden under the sticky header (`scroll-padding-top: calc(header + 1rem)`). Pointer clicks on text fields do not add the generic outer ring; keyboard focus does (track input modality in JS: set `data-input="keyboard"` on Tab, `"pointer"` on pointerdown), or use `:focus-visible` only.
- **Contrast:** body text ≥ 4.5:1, large ≥ 3:1, required field borders and focus rings ≥ 3:1 against neighbours. Measure with `<skill-dir>/scripts/contrast.py` for flat pairs and in the browser for media/scrims (sample the lightest pixel under the text). Muted text only via measured tokens, never `opacity` on text.
- **Targets:** 44×44 CSS px for all interactive controls (icon buttons, carousel arrows, checkbox row, menu trigger, phone link). Spacing ≥ 8 px between adjacent targets. WCAG 2.2 AA sets 24 × 24 as the minimum; 44 px is this skill's floor (`best-practices.md` §2).
- **Images:** informative `alt` in context; decorative `alt=""`; SVG icons `aria-hidden="true"`; icon-only buttons labelled on the button.
- **Media:** muted autoplay only; a visible pause control when the video plays (labelled text toggle, not a floating round play icon); poster alternative; no audio autoplay.
- **Forms:** labels, errors, `aria-invalid`, `aria-describedby`, `aria-busy`, focus to first error, live status; consent checkbox. See `references/forms.md`.
- **Motion:** `prefers-reduced-motion: reduce` removes transforms, scrubs, pins, reveals, Lenis inertia and smooth scrolling, and video autoplay; colour/opacity crossfades ≤ 200 ms remain. The curtain footer (position-based) stays. `prefers-reduced-transparency` / `prefers-contrast` where glass or scrims are used.
- **Smooth scroll:** Lenis or equivalent must not break keyboard scrolling (Space, PageDown, Home/End, arrows), focus, anchors or browser find-in-page. In-page anchors move focus to the target heading/section when appropriate; without JS plain anchors work. Do not hijack touch (`syncTouch: false`).
- **Zoom & reflow:** 200 % text enlargement and 320 CSS px width (≈ 400 % zoom at 1280) show all text and controls, no clipping, no two-dimensional scroll except deliberate code/map regions.
- **Not color-only:** active states, errors, success, required fields carry text/icon/shape in addition to color.

### Keyboard pass (10 steps)

1. Load, press Tab once: the skip link appears fully; Enter moves focus to `<main>`.
2. Tab through the header in visual order; every link and button has a visible ring not hidden under the header.
3. At a narrow width open the menu with Enter/Space: focus moves into the dialog, cannot leave it while open.
4. Escape closes the menu, focus returns to the trigger, the page scrolls again (no stuck scroll lock).
5. Tab through hero CTAs, service cards, gallery arrows (buttons work with Enter/Space), promo buttons.
6. Activate a service action: the page reaches the form (smoothly, then settles), the service is selected, focus lands on the form heading/field.
7. Submit empty: focus reaches the first invalid field, errors are announced; fill and submit with Enter.
8. Trigger the video pause/play toggle with keyboard; state and label change.
9. Scroll the whole page with the keyboard only (Space/PageDown, Tab to the footer links, Enter): every control reachable, the curtain footer is not covering content, footer links clickable once revealed.
10. Zoom to 200 %: repeat 1–4; nothing clipped or covered. A real screen reader (NVDA / VoiceOver) pass is separate; if unavailable report NOT RUN.

## 2. Responsive

- Test at 320, 390, 768, 1024, 1440 CSS px and between them. Check `document.documentElement.scrollWidth <= window.innerWidth` at each width. Fix the offending element (min-width, long unbreakable string, oversized media, negative margin) — never mask with global `overflow-x: hidden` (it breaks sticky and therefore the curtain footer); `overflow-x: clip` on `html, body` only after the source is fixed, and re-test sticky.
- Breakpoints belong where content breaks: header collapses when real labels crowd; 3-col card grid drops to 2 or 1 when the description gets narrower than ~28–32ch; hero becomes single column; form goes 1 column under 40 rem.
- Hero: `min-height: clamp(38rem, 92svh, 54rem)`; overlays and mobile sheets use `100dvh`; avoid `100vh`. Respect `env(safe-area-inset-*)` for fixed controls and sticky CTAs.
- Mobile menu: native `<dialog>` + `showModal()`; sheet fills the viewport, header with close button, links ≥ 48 px tall, phone + CTA visible; drive scroll lock from the `toggle` event or `:has(dialog[open])`; body scroll restored when closed.
- Sticky header height is a CSS variable (`--header-h`); `html { scroll-padding-top: calc(var(--header-h) + 1rem) }`; active section anchors aren't hidden. The curtain footer anchor lands at the footer's top.
- Long content: test the longest service name, the longest price, a 40-char name, a 2-line error. Text wraps, cards grow, nothing truncates essential info.
- Images: `max-width: 100%; height: auto;` media boxes with `aspect-ratio`; `object-fit: cover` with a per-image `object-position`.

## 3. Performance

Targets: LCP ≤ 2.5 s, CLS ≤ 0.1, INP ≤ 200 ms at p75 in the field; for a local landing, lab sanity is enough but must be measured, not assumed.

- **LCP:** the hero poster/image is the LCP asset; give it `fetchpriority="high"` and preload it if it is a CSS background; never lazy-load above-the-fold media. The hero video is not the LCP; it starts after the poster.
- **Fonts:** Onest variable (body/UI) + one display face, both with `font-display: swap`, self-hosted; preload only the file(s) needed for the first paint (usually the display face used in the hero, or Onest + display if both render above the fold); fallback stacks; check the rendered faces after load (`document.fonts.ready` + `document.fonts` status). Subset to the scripts in the content when possible.
- **Images:** WebP/AVIF, right-sized variants, `srcset`/`sizes`, `width`/`height`; lazy-load below the fold. Budgets: cards 15–60 KB, gallery 20–70 KB, about ≤ 80 KB, poster ≤ 60 KB.
- **Video:** ≤ 1.5 MB, 10–15 s, 720p, no audio, faststart, `preload="none"` + JS attach so no-JS visitors never download it; pause off-screen.
- **JS (framework):** static sections render on the server; only interactive/motion parts are client islands. Heavy libraries (GSAP, ScrollTrigger, SplitType, Lenis, canvas scenes, 3D) are imported only in client components and loaded where used; check the build output for initial JS size and code-split below-the-fold scenes. No whole-library icon imports. A landing should not ship the whole app's JS.
- **CSS:** tokens + framework CSS; no unused resets; no animating `backdrop-filter` over large areas; no `content-visibility` on sections with anchor targets unless tested.
- **Motion cost:** animate transform/opacity/clip-path, not layout properties; ScrollTrigger/rAF work is scoped to visible elements; Lenis initialised once; no scroll listeners doing layout reads per pixel without rAF.
- **Third parties:** maps/reviews widgets only when necessary; lazy-load or click-to-load them, reserve space, prefer a static link in offline demos. No analytics by default; consent before tracking.

## 4. Resilience

- Content is in the server-rendered HTML; reveals are gated so nothing stays invisible if JS fails or hydration breaks (CSS `.js` gate + 2.5 s failsafe, or render-visible Motion pattern). Verify with JS disabled in the browser or by blocking the bundle.
- Without JS: header links work, mobile nav wraps as a visible fallback row, form/demo notes are present, carousel is a native scroll rail, video shows the poster, curtain footer still pins, lines are plain visible text.
- Broken image: the section still reads (real `alt`, solid background, reserved size).
- Forms: failed request shows an error and keeps values; double submit prevented while pending; no sensitive data in storage.
- Console clean: no 404s, no errors, no hydration mismatch warnings, no passive-listener warnings that point to real bugs.

## 5. Verification matrix

| Area | Minimum evidence | How |
|---|---|---|
| Selling structure | Strategy brief filled (Rule of One, awareness stage); block order matches type; default-plan check passes; primary CTA above the fold; hero fits 1440×900 and 390×844; 5-second test passed or NOT RUN | `landing-structure.md` §8 checklist + a stranger/self 5-second test + fold measurements |
| Design contract | `DESIGN.md` §1–§10 filled; tokens match; composition map followed; default audit has 5 concrete replacements; pre-emit critique scored | Read the file + compare tokens/components/sections |
| Fresh-context review | A reviewer with no brief answers: what is sold, to whom, why believe, what to click, what is remembered; verdict acted on | New session/person or screenshots-only read |
| Anti-template & slop | No demo pill/eyebrows/initials/footer credits/template copy; no default fonts/palette/gradients/glow/glass/icon-card rows/placeholder media; display + body pair active with script coverage checked; one signature asset | `anti-template.md` §8 + `<skill-dir>/scripts/template_gate.py src/` + `<skill-dir>/scripts/slop_audit.py <url>` + visual pass |
| Visual QA loop | Two screenshot rounds at 1440 and 390 compared with contract/references; fixes re-rendered; 5-second and thumbnail tests | Saved screenshots + notes; browser at both widths |
| Stack / build | Framework project; `lint`, `typecheck`, `build`, `test` pass; bundle checked; no hydration warnings | Terminal output + browser console on the built site |
| Layout & type | 320 / 390 / 768 / 1440: screenshots, no horizontal scroll, no clipped text, hero readable | Browser tab, `setViewportSize`, `scrollWidth <= innerWidth`, screenshots |
| Media | Every image loads (no broken), crops keep the subject, poster present, video plays/pauses, reduced-motion shows poster | Network/console, screenshots, toggle emulation |
| Interaction | Header state, mobile menu (open/Escape/focus return/scroll lock), carousel arrows & ends, service preselect, form states, back-to-top, cart/FAQ where present | Click/keyboard + DOM checks |
| Motion depth | Style signature works: Contour inertia wheel scroll eases (desktop), curtain footer revealed under opaque main, lines mask/unmask, sphere runs only in view; Pulse hero depth + cards + rail; Vitrine cutouts + dialogs + FAQ; the later styles: each spec's Motion section; reduced motion kills transforms/inertia/autoplay | Browser at desktop + mobile, DevTools media emulation or code + visual check; no-JS run |
| Keyboard & a11y | Skip link, tab order, focus visible, errors announced, labels bound, contrast pairs | Keyboard pass + `contrast.py` + DOM assertions; screen reader separate |
| Performance | LCP asset identified, poster preloaded, JS/CSS/media sizes, font loaded | Network panel / build output / file sizes / `document.fonts` |
| Honesty | Demo notes plain and visible; placeholder phone/email; form success says demo; reviews/gallery noted; no dead links | Text search + click every CTA |
| Code | `gate.sh`, `template_gate.py`, `slop_audit.py`, console clean, valid HTML structure | `bash "<skill-dir>/scripts/gate.sh" src/`, `python "<skill-dir>/scripts/template_gate.py" src/`, `python "<skill-dir>/scripts/slop_audit.py" <url>`, browser console |

Evidence contract: **PASS** needs an observed result; **NOT RUN** is honest, not a pass. Record the viewport, theme, state and screenshot path. A clean `gate.sh` is pattern review, not proof of rendering or accessibility. A screenshot proves only the captured state. Hallmark's tiers apply to the verdict: a Floor failure blocks release even if every other check is green; an unexplained Reflex finding is fixed or waived on the record; a Finish finding is answered.
