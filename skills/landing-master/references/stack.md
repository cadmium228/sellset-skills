# Choosing a stack and integrating interactions

Keep an existing project's tooling and versions. For new work choose the smallest setup that supports the content, the deployment target and the interaction. For an explicit standalone deliverable, retain that format.

Use [design-contract.md](design-contract.md) for substantial design decisions, [recipes.md](recipes.md) for individual interactions and [forms.md](forms.md) for the action and its result. Treat the following stacks as options. A style never requires a package by itself.

## 1. Choose the stack

| Situation | Stack | Why |
|---|---|---|
| **Existing project** | Its framework, router, styling, package manager, component library, test tools | Never rewrite a stack unasked; follow its conventions |
| **New content/marketing landing** (default recommendation) | **Astro + React islands + TypeScript** | Ships HTML by default, zero JS for static sections, interactive/motion parts become islands, excellent LCP/SEO, simple static deploy |
| **New landing that will grow into an app** (auth, CMS, personalization, A/B, server actions, dashboards) | **Next.js (App Router) + TypeScript** | Server components, route handlers, middleware, mature ecosystem |
| **New SPA-like interactive product page** | **Vite + React + TypeScript** | Fast build, no server framework needed |
| **Vue / Svelte / Nuxt / SvelteKit project or team** | Nuxt or SvelteKit with the same principles | Keep ecosystem fit; do not mix React into a Vue shop |
| **Single-file, embedded or no-build delivery** | HTML, CSS and JavaScript scoped to the document | For one offline HTML file, inline CSS and JS and embed any required media and licensed fonts. Prefer system fonts if the brief allows. Keep attribution in the document. No CDN, build or runtime fetch is needed to read the page |

If a required runtime is unavailable, state the impact and continue independent work. Keep the agreed deliverable format.

## 2. Default stack matrix

| Concern | Default | Notes |
|---|---|---|
| Language | **TypeScript strict** | Typed content, form values, component props; no `any` |
| Styling | **Tailwind CSS v4** mapped to the project tokens, or **CSS Modules + `tokens.css`** | No default Tailwind palette, fonts, shadows or radii (`indigo-500`, `blue-600`, `rounded-xl` everywhere, `shadow-md` are slop). Define tokens once as CSS variables (or `@theme` in Tailwind v4) from `DESIGN.md` §4 / `references/tokens.md` and use them everywhere |
| Components | Own small components (`Section`, `Button`, `ServiceCard`, `Dialog`, `Field`) | Do not copy a UI kit look unskinned; shadcn/ui defaults are an explicit AI tell. A library is fine only if its colour, radius, border, shadow, type and focus ring are overridden to the tokens — or skip it for a small landing |
| Icons | Custom inline SVG components, or one chosen set restyled to the style's stroke/weight | No whole-library default look on every card; no emoji; no icon fonts |
| UI motion | CSS transitions or an existing motion engine | For complex React sequences consider Motion. Respect reduced motion and keep focus immediate. |
| Scroll and timelines | Native scroll and CSS first. For coordinated scenes, consider GSAP + ScrollTrigger and line splitting as needed. | Use Lenis only for intentional desktop inertia. Keep touch and keyboard native, check nested scroll, anchors, modals and reduced motion. Import in client islands and clean up. |
| Forms | Native HTML or the project's form layer | Consider react-hook-form and zod if justified. Match fields and confirmation to the specific action in [forms.md](forms.md). |
| Content | Typed module (`src/content/landing.ts`) or CMS | One source of truth for services, prices, FAQ, contacts so card CTAs and form options cannot drift |
| Fonts | Keep approved faces or choose by content and script. Bundled fallback available at `<skill-dir>/assets/Onest.ttf` with its licence. | Tune size, weight and tracking. Check the actual font file for the language in use. |
| Images / video | Optimized WebP/AVIF + `srcset`, `width`/`height`, lazy below the fold, poster-first video | Framework image components only when they work with the deploy target (static export / self-hosted); otherwise plain `<picture>` + prepared files |
| Quality | Existing build, framework checker, lint or focused tests | Choose by risk. See §6 for supported claims. |
| Deploy | Static output for landings (Astro static / Next static export) or the project's host | No secrets in client code; env in host settings; analytics only with consent |

**Do not add by default:** jQuery, Bootstrap, AOS/ScrollReveal, fullPage.js, template UI kits, shadcn blocks dropped unskinned, CSS frameworks with default looks, carousel libraries for a native scroll rail, icon fonts, analytics scripts without consent, heavy 3D libraries when CSS/canvas-2D does the job.

## 3. Project anatomy

Astro (content landing with islands):

```text
project/
├── DESIGN.md                      ← design decisions for new work or substantial redesign
├── src/
│   ├── pages/index.astro          ← static sections, SEO head, JSON-LD if real
│   ├── components/
│   │   ├── sections/              ← Header, Hero, Services, Proof, Faq, Contact,
│   │   │                            Footer (mostly .astro/.tsx server HTML)
│   │   └── islands/               ← SmoothScroll, FooterReveal, LineMask, HeroMedia,
│   │                                GalleryRail, BookingForm ("use client" React)
│   ├── content/landing.ts         ← typed facts: services, prices, FAQ, contacts
│   ├── styles/tokens.css          ← Set A/B/C/D tokens or brand tokens
│   ├── styles/global.css
│   └── lib/{motion,validation}.ts
├── public/assets/{fonts,img,video}
├── tests/                         ← Playwright scenarios + Vitest
├── astro.config.mjs
├── package.json
└── tsconfig.json
```

Next.js App Router:

```text
project/
├── DESIGN.md                      ← design contract (design-contract.md) — read before every section
├── app/
│   ├── layout.tsx                 ← approved faces via next/font/local, metadata, page language
│   ├── page.tsx                   ← server component composing sections
│   ├── globals.css + tokens.css
│   └── api/lead/route.ts          ← only if the project has a backend
├── components/{sections,ui,motion}
├── content/landing.ts
├── lib/{motion,validation}.ts
├── public/assets/{fonts,img,video}
├── tests/
└── package.json
```

Rules: sections are server-rendered HTML; only motion-dependent and interactive pieces are client components. The page must read without JS (SSG/SSR) and with JS before hydration: reveal-hidden content is gated so it never stays invisible if hydration fails.

## 4. Motion wiring recipes

### 4.1 Optional Lenis + GSAP ScrollTrigger integration

Use this recipe only for a chosen inertia effect. Keep native scrolling for ordinary reading and let users reach all content with keyboard, touch and motion reduction. Verify APIs against installed versions.

```ts
// lib/smooth-scroll.ts — client only
import Lenis from "lenis";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);

export function initSmoothScroll() {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced) return () => {};

  const lenis = new Lenis({
    lerp: 0.09,          // lower = heavier inertia; 0.08–0.12 reads as premium
    smoothWheel: true,
    syncTouch: false,    // keep native touch scrolling on phones
    wheelMultiplier: 1,
  });

  lenis.on("scroll", ScrollTrigger.update);
  const raf = (time: number) => lenis.raf(time * 1000);
  gsap.ticker.add(raf);
  gsap.ticker.lagSmoothing(0);

  // anchor links: use lenis.scrollTo(target, { offset: -headerHeight }) instead of native jump
  return () => {
    gsap.ticker.remove(raf);
    lenis.destroy();
  };
}
```

- Initialize once in a client island/component (`useEffect` / `useGSAP` with cleanup). Do not create a new Lenis on every route change or re-render. `useGSAP` from `@gsap/react` handles revert of animations/ScrollTriggers created inside it; register it with `gsap.registerPlugin(useGSAP, ScrollTrigger)`.
- **Reduced motion:** do not initialize (or let Lenis's `respectReducedMotion: true` fall back to instant scrolling); native instant scrolling stays.
- **Touch:** `syncTouch: false` — phones keep native momentum; do not hijack touch.
- **Anchors and focus:** intercept only in-page anchors and call `lenis.scrollTo(target, { offset: -headerOffset, onComplete: () => target.focus({ preventScroll: true }) })` when focus must move. Without JS, plain `href="#id"` still works.
- **Keyboard:** Lenis keeps native keyboard scrolling; verify Space/PageDown/arrows and that focus is not trapped.
- The reference (`mayasourcing.com`) implements its own wheel smooth-scroll (~600 ms animation, desktop only, touch off) and overscroll-behavior none. Lenis is the modern equivalent: same feel, maintained, no custom wheel loop.

### 4.2 Curtain footer reveal (CSS first, no JS needed)

The page content scrolls up and away while the footer, pinned under it, is uncovered like a curtain. The reference pins a fixed footer under the content and reserves its height with an inline script. The house recipe uses `position: sticky` — responsive, no height script, works without JS:

```css
.site-main {
  position: relative;
  z-index: 1;                    /* above the footer */
  background: var(--bg);         /* opaque: hides the footer under it */
  border-end-start-radius: var(--radius-field, 0);
  border-end-end-radius: var(--radius-field, 0);
}
.site-footer {
  position: sticky;              /* pins to the viewport bottom */
  bottom: 0;
  z-index: 0;
  background: var(--lime, var(--bg-2));  /* footer field that gets revealed */
  min-block-size: clamp(28rem, 70svh, 44rem);
}
```

```html
<body>
  <a class="skip-link" href="#main">…</a>
  <header>…</header>
  <main id="main" class="site-main">…all sections…</main>
  <footer class="site-footer" id="contacts">…</footer>
</body>
```

- `main` must be an opaque block with a higher stacking context (`position: relative; z-index: 1`); the footer is its sibling with `position: sticky; bottom: 0; z-index: 0`. The footer is pinned at the viewport bottom from the start and is uncovered as the opaque main scrolls past its end.
- Find the actual scroll ancestor. An unexpected scroll container created by overflow settings can change the sticky boundary. Fix the source of horizontal overflow and scope clipping to the decorative element.
- Keep the footer content (contacts, legal, watermark) inside the footer block; give it `scroll-margin-block-start` so anchor `#contacts` is not hidden.
- Do not animate the reveal with JS; it is a scroll-position effect. Reduced motion needs no change; it is not a transform animation. Check at 320/390 that the footer can grow taller than the viewport on mobile — `min-block-size` not fixed height; if content exceeds viewport, it simply scrolls in normally.
- For browsers without sticky? All supported browsers have it; no fallback script needed.

### 4.3 Per-line masked typography scrub (GSAP + SplitType)

The reference splits its big lines with SplitType, wraps each line in a mask and animates the mask width 0 % with ScrollTrigger `scrub: 1`, `start: "top center"`, `end: "bottom center"`. House version:

```ts
// components/islands/LineMask.tsx ("use client") — or a client script in Astro
import { useGSAP } from "@gsap/react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import SplitType from "split-type";

gsap.registerPlugin(useGSAP, ScrollTrigger);

export function useLineMask(root: React.RefObject<HTMLElement>) {
  useGSAP(() => {
    const el = root.current;
    if (!el) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) return;

    const split = new SplitType(el, { types: "lines" });
    const lines = split.lines ?? [];
    lines.forEach((line) => line.classList.add("line-mask"));
    // Hidden state = zero visible width at the left edge; animate to the full line.
    lines.forEach((line) => {
      gsap
        .timeline({
          scrollTrigger: {
            trigger: line,
            start: "top center",
            end: "bottom center",
            scrub: 1,
          },
        })
        .fromTo(
          line,
          { clipPath: "inset(0 100% 0 0)" },
          { clipPath: "inset(0 0% 0 0)", ease: "none" }
        );
    });

    // useGSAP reverts tweens and ScrollTriggers created here on unmount; SplitType needs its own revert.
    return () => { split.revert(); };
  }, { scope: root });
}
```

```css
.line-mask { display: block; overflow: clip; }
```

- Use the style's own approach if it already has a scrub scene (the Contour alternative scales a background-coloured overlay with `transform: scaleX(var(--veil))` and `transform-origin: right`; both are valid — the visible result is the line being uncovered left→right as it crosses the viewport centre and recovering on scroll back).
- **Default state must be visible** without JS or with reduced motion: only apply masks once JS has initialised (a `.js-mask-ready` class or set `clip-path` only after setup). Never ship HTML whose text is hidden waiting for JS. The recipe above creates the tween only after the reduced-motion check, so reduced motion keeps plain visible lines.
- `SplitType` re-splits on resize and font swap; call `split.revert()` before re-splitting or on resize, and re-run after `document.fonts.ready`.
- Prefer transform/clip-path reveals over animating `width`; `clip-path` and transforms stay on the compositor. `<skill-dir>/scripts/gate.sh` flags animated `width/height/top/left`, so the recipe uses `clip-path`.

### 4.4 Entrances and interactive motion in React (Motion)

```tsx
"use client";
import { motion, useReducedMotion } from "motion/react";

export function Reveal({ children, delay = 0 }: { children: React.ReactNode; delay?: number }) {
  const reduce = useReducedMotion();
  if (reduce) return <div>{children}</div>;
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.7, ease: [0.16, 1, 0.3, 1], delay }}
    >
      {children}
    </motion.div>
  );
}
```

- **Use entrances on selected blocks only (1–3 per page), never on every section**; the page should already feel designed without motion. Server HTML keeps content; if JS never hydrates, do not leave content at `opacity: 0`. Options: render visible by default and animate from a CSS class added after hydration, or use CSS-only animation under `@media (prefers-reduced-motion: no-preference)` with a failsafe, or Motion's `initial` gated on a mounted/reduced flag. Whichever you choose, test with JS disabled.
- One signature scene per style, not fade-up on every element. See `visual-language.md` §8.
- Dialogs/menus: native `<dialog>` in React (ref + `showModal()`) or a headless primitive restyled; focus return, Escape, backdrop click, scroll lock from the `toggle` event. Forms: see `forms.md`.

### 4.5 Native CSS first, libraries second (platform status, late 2026)

Sources and dates are in `best-practices.md` §4. Prefer what the platform does without a library; take a library when the scene needs it (pinned timelines, line splitting, 3D).

| Need | Native | Library when | Notes |
|---|---|---|---|
| Reveal once on entry | `animation-timeline: view()` inside `@supports` and `@media (prefers-reduced-motion: no-preference)` — Baseline newly available since October 2026 (Chrome/Edge 115, Firefox 159, Safari 26) | An IntersectionObserver and a `.js` class for older engines | Declare `animation-timeline` after the `animation` shorthand; keep the base state visible; `animation-range: entry 0% entry 100%` |
| View or state change | Same-document View Transitions (`document.startViewTransition`, Baseline 2025); cross-document transitions for multi-page navigation (newly available, same-origin) | Motion for React layout animations | `if (!document.startViewTransition) { update(); return; }` |
| Dialog or drawer | `<dialog>` with `@starting-style` and `transition-behavior: allow-discrete` (Chrome 117, Firefox 129, Safari 17.5) | Motion inside the island | Firefox does not transition `display`; animate opacity and transform |
| Popover | Popover API (widely available) | — | Light dismiss and focus handling come with it |
| Responsive component | Container queries and `:has()` (widely available) | `matchMedia` in an island | Use container queries and `cqw` type tokens for first-screen studies that fit different containers |
| Heading wrapping | `text-wrap: balance` (widely available) | — | `text-wrap: pretty` has no Firefox yet |
| Smooth scroll | Native anchors, optional `scroll-behavior: smooth` under no-preference | Lenis for deliberate desktop inertia | Respect focus, touch and reduced motion |
| Scrubbed or pinned scenes | Scroll-driven animations for simple scrubs | GSAP ScrollTrigger for pinned timelines and staged camera moves | Clean up; disable under reduced motion |
| Line masks | — | SplitType or GSAP SplitText with `aria: "auto"` on plain headings; `aria: "none"` plus a visually hidden duplicate when the heading contains a link or emphasis; `autoSplit` so masks survive zoom | Keep `auto` on the H1 so it is not indexed in pieces |
| 3D | — | Three.js or React Three Fiber as a client-only island | OffscreenCanvas, batched strokes, no `shadowBlur`, DPR ≤ 2, paused off-screen |

Use a suitable font loading strategy with metric-matched fallbacks. Verify language coverage and layout shifts. Platform support above is time-sensitive, so confirm the target browsers before depending on a feature.

## 5. Commands and conventions

- Detect the package manager from the lockfile (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `bun.lock*` → bun, `package-lock.json` → npm). Do not introduce a second one.
- Read the manifest and existing CLI conventions. A project may offer `check` instead of separate lint and typecheck commands. Avoid adding scripts or dependencies to satisfy a generic checklist.
- Check the installed framework/package versions in `package.json`/docs before using an API; do not rely on memory. Run installs only when needed, and never add a dependency for something native (`<dialog>`, `<details>`, scroll-snap, CSS clamp).
- Keep `content/landing.ts` as the single source for facts referenced by multiple components (services → card CTA → form select → success message).
- No secrets in client code; lead endpoints via server routes/actions, rate-limit and validate server-side as well.
- Accessibility is part of the stack: `eslint-plugin-jsx-a11y` (or equivalent for the framework), Playwright + `@axe-core/playwright` if available, keyboard pass in a real browser.

## 6. Verification choices

Respect the project and user’s verification budget. For a markup-only correction, code review may suffice. For an integration, select a relevant command already declared by the package such as `npm run check` for a project with an Astro check script, or the corresponding command for its actual package manager. Use a build when bundling, routing or generated HTML is at risk. Use relevant existing tests for state and validation.

For an authorized rendering review, the production preview can reveal missing assets or hydration differences. Inspect the relevant state only. Keep device, no-JS, keyboard and screen-reader evidence distinct. See [quality.md](quality.md).

## 7. Stack review checklist

- [ ] Stack, types, package manager and deployment format fit this project.
- [ ] Tokens and content have a single maintained source. Repeated prices, service choices and form options agree.
- [ ] Interactive islands load only where used. Optional motion initializes once, cleans up and respects input and reduced motion.
- [ ] Essential copy, links and fallback states remain available before hydration. No native demo submission can send personal data.
- [ ] Report the checks performed, observed failures and important gaps.
