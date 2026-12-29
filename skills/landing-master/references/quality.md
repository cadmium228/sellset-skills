# Quality review for landing pages

Use this guide selectively. Follow the user’s limits on verification. For a local edit consider the changed state and its most likely regression. For a new landing prioritize the primary action, its failure path, the opening view and the point where the layout changes. Skip irrelevant controls and checks. A review request does not authorize editing or submitting a real lead.

## 0. Design decisions

- Compare the page with the project brief and, when present, `DESIGN.md`. Can a visitor identify the offer, who it serves, the strongest evidence and the next action?
- At ordinary text size aim for the headline, key condition and main action to fit the first screen on phone and desktop. Prioritize readability and natural reflow under zoom. Check the actual action, including whether a sticky element obscures it.
- Trace each section to a real question. Cut filler, keep useful comparisons aligned and vary the rhythm when the visitor’s task changes. A short signup may need very little supporting content.
- Check rendered glyphs in the actual language, legibility, and hierarchy with the intended font files. One family can carry distinct roles.
- Check the composition independently of the copy. Hide the name and imagine swapping in an unrelated product. If the scene, framing and next step could all stay the same, revise the relationship between the subject and the headline. For a fresh direction compare with any available previous opening. Preserve an explicit reference, a series and the scope of a local edit.
- Separate an independent first impression from a self-review. Report a five-second test only if it happened. A still image cannot establish motion or interaction quality.

## 1. Accessibility

- **Semantics:** `<html lang="…">` matching the content, one `<h1>`, logical `h2`/`h3` order, `<header>`, `<nav aria-label>`, `<main id="main">`, `<footer>`, `<section aria-labelledby>`. Skip link as the first focusable element ("Skip to content"), visible on focus, no transition.
- **Focus.** Use a visible `:focus-visible` outline for controls. For text fields use a high-contrast inset outline on `:focus` for mouse, keyboard, programmatic and assistive focus. Keep it immediate, visible with JS off and clear of sticky UI. Avoid inferring input mode from Tab presses.
- **Contrast:** body text ≥ 4.5:1, large ≥ 3:1, required field borders and focus rings ≥ 3:1 against neighbours. Measure with `<skill-dir>/scripts/contrast.py` for flat pairs and in the browser for media/scrims (sample the lightest pixel under the text). Muted text only via measured tokens, never `opacity` on text.
- **Targets.** Aim for 44×44 CSS px on touch controls. WCAG 2.2 AA specifies a 24×24 CSS px minimum with exceptions, including spacing. Preserve a generous target around icons and checkbox labels.
- **Images:** informative `alt` in context; decorative `alt=""`; SVG icons `aria-hidden="true"`; icon-only buttons labelled on the button.
- **Media:** muted autoplay only; a visible pause control when the video plays (labelled text toggle, not a floating round play icon); poster alternative; no audio autoplay.
- **Forms:** labels, errors, `aria-invalid`, `aria-describedby`, `aria-busy`, focus to first error, live status and any required consent controls. See [forms.md](forms.md).
- **Motion:** `prefers-reduced-motion: reduce` removes transforms, scrubs, pins, reveals, Lenis inertia and smooth scrolling, and video autoplay; colour/opacity crossfades ≤ 200 ms remain. Keep a positional footer only if every link remains reachable without the effect. `prefers-reduced-transparency` / `prefers-contrast` where glass or scrims are used.
- **Smooth scroll:** Lenis or equivalent must not break keyboard scrolling (Space, PageDown, Home/End, arrows), focus, anchors or browser find-in-page. In-page anchors move focus to the target heading/section when appropriate; without JS plain anchors work. Do not hijack touch (`syncTouch: false`).
- **Zoom & reflow:** 200 % text enlargement and 320 CSS px width (≈ 400 % zoom at 1280) show all text and controls, no clipping, no two-dimensional scroll except deliberate code/map regions.
- **Not color-only:** active states, errors, success, required fields carry text/icon/shape in addition to color.

### Keyboard path for applicable controls

1. Load, press Tab once: the skip link appears fully; Enter moves focus to `<main>`.
2. Tab through the header in visual order; every link and button has a visible ring not hidden under the header.
3. Open the menu with Enter or Space. A modal keeps focus inside until closed. A disclosure exposes its links in normal tab order.
4. Escape closes the menu, focus returns to the trigger, the page scrolls again (no stuck scroll lock).
5. Tab through hero CTAs, service cards, gallery arrows (buttons work with Enter/Space), promo buttons.
6. Activate a service action: the page reaches the form (smoothly, then settles), the service is selected, focus lands on the form heading/field.
7. Inspect invalid input and error recovery. With an authorized test destination only, check submission by Enter and verify the resulting state. A demo must keep data local, including before hydration.
8. Trigger the video pause/play toggle with keyboard; state and label change.
9. Scroll the whole page with the keyboard only (Space/PageDown, Tab to the footer links, Enter): every control reachable, the curtain footer is not covering content, footer links clickable once revealed.
10. Zoom to 200 %: repeat 1–4; nothing clipped or covered. A real screen reader (NVDA / VoiceOver) pass is separate; if unavailable report NOT RUN.

## 2. Responsive

- Choose relevant widths around layout transitions and content extremes, e.g. 320, 390, 768 or 1440 CSS px. Check `document.documentElement.scrollWidth <= window.innerWidth` at each width. Fix the offending element (min-width, long unbreakable string, oversized media, negative margin) — never mask with global `overflow-x: hidden` (it breaks sticky and therefore the curtain footer); `overflow-x: clip` on `html, body` only after the source is fixed, and re-test sticky.
- Breakpoints belong where content breaks: header collapses when real labels crowd; 3-col card grid drops to 2 or 1 when the description gets narrower than ~28–32ch; hero becomes single column; form goes 1 column under 40 rem.
- Hero: `min-height: clamp(38rem, 92svh, 54rem)`; overlays and mobile sheets use `100dvh`; avoid `100vh`. Respect `env(safe-area-inset-*)` for fixed controls and sticky CTAs.
- Mobile navigation can use a disclosure or native modal `<dialog>`. Keep the real links reachable before hydration. A modal needs a visible close button, space to scroll and reliable scroll unlock. When widening hides an open sheet, return focus to the corresponding visible link.
- Sticky header height is a CSS variable (`--header-h`); `html { scroll-padding-top: calc(var(--header-h) + 1rem) }`; active section anchors aren't hidden. The curtain footer anchor lands at the footer's top.
- Long content: test the longest service name, the longest price, a 40-char name, a 2-line error. Text wraps, cards grow, nothing truncates essential info.
- Images: `max-width: 100%; height: auto;` media boxes with `aspect-ratio`; `object-fit: cover` with a per-image `object-position`.

## 3. Performance

Field targets at the 75th percentile are LCP ≤ 2.5 s, CLS ≤ 0.1 and INP ≤ 200 ms. Distinguish actual field results from lab observations and estimates from resource sizes.

- **LCP.** Identify the likely largest visible element. Prioritize the appropriate image or poster when it is critical. Avoid competing preloads and lazy loading of the hero image. Measure before claiming an actual LCP element or time.
- **Fonts.** Use approved local fonts or choose by role and language. Onest is an available fallback. Preload only files needed for the opening view. Supply compatible fallbacks and confirm actual glyphs if rendering can be inspected. A successful font load alone does not prove the text used it.
- **Images:** WebP/AVIF, right-sized variants, `srcset`/`sizes`, `width`/`height`; lazy-load below the fold. Budgets: cards 15–60 KB, gallery 20–70 KB, about ≤ 80 KB, poster ≤ 60 KB.
- **Video:** ≤ 1.5 MB, 10–15 s, 720p, no audio, faststart, `preload="none"` + JS attach so no-JS visitors never download it; pause off-screen.
- **JS (framework):** static sections render on the server; only interactive/motion parts are client islands. Heavy libraries (GSAP, ScrollTrigger, SplitType, Lenis, canvas scenes, 3D) are imported only in client components and loaded where used; check the build output for initial JS size and code-split below-the-fold scenes. No whole-library icon imports. A landing should not ship the whole app's JS.
- **CSS:** tokens + framework CSS; no unused resets; no animating `backdrop-filter` over large areas; no `content-visibility` on sections with anchor targets unless tested.
- **Motion cost:** animate transform/opacity/clip-path, not layout properties; ScrollTrigger/rAF work is scoped to visible elements; Lenis initialised once; no scroll listeners doing layout reads per pixel without rAF.
- **Third parties:** maps/reviews widgets only when necessary; lazy-load or click-to-load them, reserve space, prefer a static link in offline demos. No analytics by default; require explicit authorisation and applicable consent before tracking.

## 4. Resilience

- Content is in the server-rendered HTML; reveals are gated so nothing stays invisible if JS fails or hydration breaks (CSS `.js` gate + 2.5 s failsafe, or render-visible Motion pattern). Verify with JS disabled in the browser or by blocking the bundle.
- Without JS, navigation, offer, product facts and a useful contact path stay available. Preserve native form fallback where supported. Demo inputs stay disabled, optional scroll effects revert to readable content, and video shows its poster.
- Broken image: the section still reads (real `alt`, solid background, reserved size).
- Forms: failed request shows an error and keeps values; double submit prevented while pending; no sensitive data in storage.
- Console clean: no 404s, no errors, no hydration mismatch warnings, no passive-listener warnings that point to real bugs.

## 5. Verification matrix

Choose evidence for the actual risk. A row is a guide to what can support a claim.

| Question | Evidence and limits |
|---|---|
| Can the reader act? | Follow the promised step through the actual control, target and response. Going to an external calendar only demonstrates navigation. |
| Is the form safe to use? | Inspect native submission, keyboard errors, validation, pending, duplicate attempts, recovery, preserved values, confirmation and the demo or offline path. Never send real personal data during checks. |
| Does the opening fit? | Inspect the intended CTA and heading on both layouts. `slop_audit.py` supports `--cta-selector` and `data-primary-cta`. To include the supporting sentence in geometry checks mark it with `data-hero-lead`. Otherwise assess it visually. Interpret ambiguous controls in context. |
| Is content accessible? | Keyboard, focus, dialog return, text enlargement, reflow, motion preferences and measured contrast. Text over images, translucent layers and assistive technology need separate evidence. |
| Do facts and media hold up? | Source, licence, price units, real conditions, duplicate data, captions, crops, dimensions, load failure and truthful state labels. |
| Does the implementation fit? | Use a relevant existing project command if warranted. A successful build says nothing about layout or conversion. Compare motion, no-JS and interaction only where implemented. |
| Is the design specific? | Review `STYLE` hints against the brand, the job of the section and the assets. Color, font names, card count and page length alone cannot establish quality. |

Use **PASS**, **FAIL**, **NOT RUN** or **NOT APPLICABLE** for formal reporting. Name the actual method, observed viewport and important gaps. A broken action, inaccessible control, false claim, unintended submission or unresolved public placeholder blocks release. Investigate `REVIEW` hits before drawing conclusions. Choose only the tools that can clarify an unresolved question.

## Optional tools

Follow the project's verification limits. Run project commands from its root. Substitute the absolute skill directory for `<skill-dir>` in the examples. For [source and browser command examples](anti-template.md#8-optional-checks) use the actual source directory and an authorised local preview.

| Tool under `scripts/` | When useful | Limits |
|---|---|---|
| `template_gate.py` and optional `gate.sh` | Source directory scan for recurring Russian and English clichés and markup patterns. The shell helper uses Bash and ripgrep. | Check each hit in context. The scan cannot see the final layout or prove an action works. |
| `slop_audit.py` | Rendered opening geometry, sampled styles and text contrast at 1440×900 and 390×844 by default. Requires Python Playwright and Chromium. Use `--cta-selector` or `data-primary-cta` to identify a control. Screenshots are opt-in with `--shots` plus a directory. | Reports measured and skipped pairs. Scans the current DOM for matching ordinary in-page targets by `id` or `a[name]`. It never activates the CTA to confirm navigation, submission or an external service. Interpret client-side routes separately. |
| `contrast.py` | Check hex or CSS layers, e.g. `python "<skill-dir>/scripts/contrast.py" "rgb(255 255 255 / 88%)" "#0006" --backdrop "#0c2b2c" --min 4.5`. | A translucent background requires an opaque `--backdrop`. The comparison uses the unrounded ratio. Group opacity, blur and media require separate evidence. |
| `font_coverage.py` | Check a specific local file as described below. | The separate family lookup uses Google Fonts and may be used only where such network access is allowed, with public family names. |
| `prepare_media.py` | Prepare [local WebP variants or a silent MP4](media-stock.md). | Images need Pillow. Video needs ffmpeg. ffprobe reports video dimensions when available. Use only the sizes listed in a successful run. |

In the opening block, mark the supporting sentence with `data-hero-lead` when measuring it. One visible match gives bounds per viewport. A marked but hidden sentence or multiple visible matches produce `REVIEW`. An absent marker yields `NOT RUN` for that sentence, even when the measured checks are clear. A single sentence that wraps is still one element.

For `template_gate.py`, `gate.sh` and `slop_audit.py`, exit 0 means no `REVIEW` findings in the inspected scope. `STYLE` is advisory. Exit 1 means inspect findings. Exit 2 means an argument or runtime error. A clean audit cannot stand in for a keyboard path, a successful operation or a visual comparison.

## Local font coverage

Use plain UTF-8 copy for the role each file renders. Include actual punctuation, spaces, digits and currency. For multiple weights or language subsets, check the assigned text against its respective file. Local mode uses fontTools, plus Brotli for WOFF2, and makes no network request.

```text
python "<skill-dir>/scripts/font_coverage.py" --file "<skill-dir>/assets/Onest.ttf" --text "Ёж 1 250 ₽"
python "<skill-dir>/scripts/font_coverage.py" --file "assets/fonts/display.woff2" --text-file "headlines.txt"
```

Choose one input option. A file's Unicode character map describes encoded glyphs. It cannot establish shaping, the font selected by the browser or visual line fit. Exit 0 indicates coverage of the checked characters, 1 lists missing characters and code points, 2 indicates an invalid input, missing dependency or unreadable font. For a missing glyph, try a licensed file with the needed coverage or an intentional fallback. Check rendered text if claiming visual success.
