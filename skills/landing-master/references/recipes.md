# Wiring recipes — framework islands

Use these patterns with the project’s existing components and libraries. `stack.md` covers framework setup, `tokens.md` covers the CSS variables. React islands are examples for server-rendered sites. Static pages can implement the same behavior with native HTML and small scripts. Keep shared information in one place. For example, both a purchase panel and header can read the selected size, quantity and cart count from the same store.

## 1. Page shell

```text
body
├── skip link → #main (first focusable, visible on focus, no transition)
├── header (fixed, z-index header)
├── main#main (position: relative; z-index: 1; opaque background)
│   ├── sections with ids, aria-labelledby, scroll-margin-block-start
├── footer#contacts (sticky bottom, z-index: 0 — revealed as a curtain in Contour)
└── dialogs (menu, specs, cart) — native <dialog> in the DOM
```

- One `<h1>`; sections `aria-labelledby`; real `<a href="#id">` anchors, real `<button type="button">` actions.
- `html { scroll-padding-top: calc(var(--header-h) + 1rem); }` so anchors clear the fixed header.
- Head script (inline, before paint) sets `html.js` and a 2.5 s motion failsafe if CSS-gated reveals are used:

```html
<script>
  document.documentElement.classList.replace("no-js", "js");
  setTimeout(function () { if (!window.__motionReady) document.documentElement.classList.add("motion-failsafe"); }, 2500);
</script>
```

In Next.js, add `suppressHydrationWarning` to `<html>` when the inline script mutates its `class` before hydration (the script must run before paint, e.g. in the root layout with `dangerouslySetInnerHTML`), or set a `data-js` attribute before paint and key the CSS off that. In Astro put the script in `<head>`; set `window.__motionReady = true` after the motion island mounts. With Motion-based reveals the failsafe is the server-visible default (see §3).

## 2. Header state (transparent over hero → solid on scroll)

CSS: the header is solid by default (readable without JS). Only when `html.js` is present and the page is at the top does it become transparent:

```css
.site-header {
  position: fixed; inset-block-start: 0; inset-inline: 0; z-index: var(--z-header);
  background: var(--panel-bg); color: var(--on-media);
  transition: background-color var(--dur-ui) var(--ease-out);
}
html.js .site-header[data-scrolled="false"] { background: transparent; }
```

Hook (rAF-throttled, passive; works with Lenis because Lenis scrolls the window):

```tsx
"use client";
import { useEffect, useState } from "react";

export function useScrolled(threshold = 24) {
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => {
    let ticking = false;
    const update = () => {
      ticking = false;
      setScrolled(window.scrollY > threshold);
    };
    const onScroll = () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [threshold]);
  return scrolled;
}
```

Use `<header className="site-header" data-scrolled={scrolled}>`. The inline head script must add `js` before first paint; otherwise the solid state flashes on the hero. `styles/contour.md` uses a transparent header that gains a lime capsule on scroll — same hook, capsule radius always set.

## 3. Reveal on scroll without hiding content from no-JS visitors

Prefer CSS-gated reveals for static markup, or Motion for orchestration. Never leave content `opacity: 0` in server HTML unless a failsafe restores it.

CSS transition with an observer for Astro or server-rendered sections

```css
@media (prefers-reduced-motion: no-preference) {
  html.js [data-reveal] {
    opacity: 0; transform: translateY(20px);
    transition: opacity var(--dur-reveal) var(--ease-out-expo), transform var(--dur-reveal) var(--ease-out-expo);
    transition-delay: calc(var(--i, 0) * var(--stagger-item));
  }
  html.js [data-reveal][data-inview] { opacity: 1; transform: none; }
}
html.motion-failsafe [data-reveal], html.js [data-reveal]:focus-within { opacity: 1 !important; transform: none !important; transition: none !important; }
```

```ts
// one small client script/island
const nodes = document.querySelectorAll<HTMLElement>("[data-reveal]");
const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
if (reduce || !("IntersectionObserver" in window)) {
  nodes.forEach((n) => n.setAttribute("data-inview", ""));
} else {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      (e.target as HTMLElement).setAttribute("data-inview", "");
      io.unobserve(e.target);
    });
  }, { rootMargin: "0px 0px -10% 0px" });
  nodes.forEach((n) => io.observe(n));
}
(window as Window & { __motionReady?: boolean }).__motionReady = true;
```

Motion version: render visible by default; add a small client wrapper that sets `initial` only after hydration, or animate with CSS as above. If using `motion.div initial={{opacity: 0}}`, verify with JS disabled — content must not vanish. **Reveal 1–3 selected blocks only (e.g. one card group or photo strip) — never every section, never the hero, reading paragraphs or controls.** "Every section fades up" is an AI tell. Stagger 60 ms; duration 600–700 ms; ease `[0.16, 1, 0.3, 1]`.

## 4. Mobile menu — native `<dialog>` in a client component

```tsx
"use client";
import { useEffect, useRef } from "react";

export function MenuDialog({ open, onOpenChange, children }: {
  open: boolean; onOpenChange: (v: boolean) => void; children: React.ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }, [open]);

  return (
    <dialog
      id="menu"
      ref={ref}
      className="menu-sheet"
      aria-label="Site menu"
      onClose={(e) => { if (!e.currentTarget.open) onOpenChange(false); }}
      onClick={(e) => {
        const dialog = e.currentTarget;
        if (e.target !== dialog) return;
        const r = dialog.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX >= r.right || e.clientY < r.top || e.clientY >= r.bottom) dialog.close();
      }}
    >
      <button type="button" onClick={() => ref.current?.close()}>Close menu</button>
      {children}
    </dialog>
  );
}
```

- Localize both labels. Connect the trigger with `aria-haspopup="dialog"`, `aria-controls="menu"` and `aria-expanded={open}`. Use a unique pair of IDs for multiple menus. Preserve native focus return to a visible trigger. When a breakpoint removes the trigger, close the dialog, release the lock and move focus to the matching visible link if focus was in the menu. Preserve unrelated focus.
- Links inside the menu close the dialog on click; after scrolling to the anchor, move focus to the section heading (`tabIndex={-1}`) and account for the fixed header (`scroll-margin`).
- Scroll lock: `html:has(dialog[open]) { overflow: hidden; }` or a class toggled from open state; verify it releases on Escape and backdrop click.
- No-JS fallback: hide the burger trigger until JS is ready (`html.menu-ready` class) and let the header nav wrap into a second row under the breakpoint. In React, add `menu-ready` after mount; CSS `html:not(.menu-ready) .header__nav { display: flex; flex-wrap: wrap; }`.

```css
html:has(.menu-sheet[open]) { overflow: hidden; }
.menu-sheet { inline-size: 100%; max-inline-size: 100%; block-size: 100dvh; max-block-size: 100dvh; margin: 0; padding: 0; border: 0; background: var(--bg); color: var(--ink); }
.menu-sheet[open] { display: flex; flex-direction: column; }
.menu-sheet::backdrop { background: rgb(10 24 20 / .55); }
```

## 5. Hero video — JS-gated, pausable, poster without JS

```tsx
"use client";
import { useEffect, useRef, useState } from "react";

export function HeroVideo({ src, poster }: { src: string; poster: string }) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);
  const [available, setAvailable] = useState(false);
  const userPaused = useRef(false);
  const reconcile = useRef<(() => void) | null>(null);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;
    setAvailable(false);
    setPlaying(false);
    if (!src || !("IntersectionObserver" in window)) return;

    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    const connection = (navigator as Navigator & {
      connection?: EventTarget & { saveData?: boolean };
    }).connection;
    let active = true, ready = false, inView = false, failed = false;
    const showPoster = () => {
      video.pause();
      if (video.hasAttribute("src")) {
        video.removeAttribute("src");
        video.load();
      }
    };
    const sync = () => {
      if (!active) return;
      if (failed || reduce.matches || connection?.saveData) {
        setAvailable(false);
        showPoster();
        return;
      }
      if (!ready || !inView || document.hidden) {
        video.pause();
        return;
      }
      setAvailable(true);
      if (userPaused.current) {
        video.pause();
        return;
      }
      if (video.getAttribute("src") !== src) video.src = src;
      if (video.paused) {
        void video.play().catch(() => {
          // A blocked autoplay still leaves a user-operated Play button.
          if (active && video.paused) setPlaying(false);
        });
      }
    };
    reconcile.current = sync;
    const io = new IntersectionObserver((entries) => {
      const last = entries[entries.length - 1];
      if (!last) return;
      inView = last.isIntersecting && last.intersectionRatio >= 0.05;
      sync();
    }, { threshold: 0.05 });
    io.observe(video);
    const onError = () => {
      if (video.error && video.hasAttribute("src")) { failed = true; sync(); }
    };
    video.addEventListener("error", onError);
    document.addEventListener("visibilitychange", sync);
    reduce.addEventListener("change", sync);
    connection?.addEventListener("change", sync);
    const onReady = () => { ready = true; sync(); };
    let cancel: () => void;
    if (typeof window.requestIdleCallback === "function") {
      const id = window.requestIdleCallback(onReady, { timeout: 1200 });
      cancel = () => window.cancelIdleCallback(id);
    } else {
      const id = window.setTimeout(onReady, 350);
      cancel = () => window.clearTimeout(id);
    }
    return () => {
      active = false;
      reconcile.current = null;
      cancel();
      io.disconnect();
      video.removeEventListener("error", onError);
      document.removeEventListener("visibilitychange", sync);
      reduce.removeEventListener("change", sync);
      connection?.removeEventListener("change", sync);
      showPoster();
    };
  }, [src]);

  return (
    <div className="hero__media">
      <video
        ref={videoRef}
        muted loop playsInline preload="none" poster={poster}
        width={1280} height={720} aria-hidden="true" tabIndex={-1}
        onPlaying={(event) => setPlaying(!event.currentTarget.paused)}
        onPause={(event) => setPlaying(!event.currentTarget.paused)}
      />
      <div className="hero__scrim" aria-hidden="true" />
      {available && (
        <button
          className="media-toggle" type="button"
          aria-label={playing ? "Pause background video" : "Play background video"}
          onClick={() => {
            userPaused.current = playing;
            reconcile.current?.();
          }}
        >
          <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <path d={playing ? "M3 2h4v12H3zM9 2h4v12H9z" : "M3 2v12l10-6z"} />
          </svg>
          <span>{playing ? "Pause" : "Play"}</span>
        </button>
      )}
    </div>
  );
}
```

- The poster stays visible with reduced motion, Save-Data, missing IntersectionObserver, media failure or no JS. A user pause survives tab and viewport changes.
- The toggle is a **labelled text button with a custom icon** (not a floating generic round play icon): solid surface, 44 px tall, placed at a corner. The label changes; `aria-label` says what it does.
- All starts use the same checks, including the idle callback. Compare the raw `src` attribute so a relative URL does not reload when playback resumes. Use `preload="none"` and measure the poster's effect on LCP. A starting budget for a decorative loop is ≤ 1.5 MB, 10–15 s, 720p, no audio (`media-stock.md`).
- Contrast: measure the scrim over the poster and the brightest video frame; the copy needs a stable surface or a measured scrim.

## 6. Gallery rail — native scroll-snap + arrows

```tsx
"use client";
import { useCallback, useEffect, useRef, useState } from "react";

export function Rail({ children, label }: { children: React.ReactNode; label: string }) {
  const rail = useRef<HTMLUListElement>(null);
  const [ends, setEnds] = useState({ start: true, end: false });

  const update = useCallback(() => {
    const el = rail.current; if (!el) return;
    setEnds({ start: el.scrollLeft <= 2, end: el.scrollLeft >= el.scrollWidth - el.clientWidth - 2 });
  }, []);

  useEffect(() => {
    update();
    const el = rail.current;
    el?.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });
    return () => { el?.removeEventListener("scroll", update); window.removeEventListener("resize", update); };
  }, [update]);

  const go = (dir: 1 | -1) => {
    const el = rail.current; if (!el) return;
    const first = el.querySelector<HTMLElement>(".rail__item");
    const gap = parseFloat(getComputedStyle(el).columnGap || getComputedStyle(el).gap) || 24;
    const step = (first?.getBoundingClientRect().width ?? 280) + gap;
    const from = el.scrollLeft;
    const to = Math.max(0, Math.min(el.scrollWidth - el.clientWidth, from + dir * step));
    if (Math.abs(to - from) < 1) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) { el.scrollLeft = to; return; }
    el.scrollTo({ left: to, behavior: "smooth" });
    // Embedded/hidden panes can freeze smooth element scrolling: jump if nothing moved.
    window.setTimeout(() => { if (Math.abs(el.scrollLeft - from) < 2) el.scrollLeft = to; }, 220);
  };

  return (
    <div className="rail-wrap">
      <button type="button" className="rail-btn" onClick={() => go(-1)} disabled={ends.start} aria-label="Previous photos">←</button>
      <ul ref={rail} className="rail" tabIndex={0} role="region" aria-label={label}>{children}</ul>
      <button type="button" className="rail-btn" onClick={() => go(1)} disabled={ends.end} aria-label="Next photos">→</button>
    </div>
  );
}
```

```css
.rail { display: grid; grid-auto-flow: column; grid-auto-columns: clamp(14.5rem, 26vw, 20.5rem); gap: var(--grid-gap); overflow-x: auto; overscroll-behavior-x: contain; scroll-snap-type: x mandatory; padding-block: .25rem .85rem; }
.rail__item { scroll-snap-align: start; }
```

- Rail focusable, scroll-snap, no autoplay; arrows are real `<button disabled>` at the ends. Use the style's own arrow shape (not a generic floating circle unless the style defines it).

## 7. Forms and service preselection

Start with the action and available channel in `forms.md`. Link directly to an existing calendar for external bookings. For a service request with a working integration, apply the following patterns as needed.

- **Content module:** `export const services = [{ slug, title, priceFrom, duration, desc, includes }] as const;` — service cards, the `<select>` options and promo CTAs all read from it. No string drift.
- **Preselect.** Keep cards and form in one island, share typed in-memory state or send a typed custom event after the receiver is ready. Keep service selections and personal data out of URLs. Use a real section link with a manual selection fallback. Scroll to the form using native behavior or the existing scroll integration, focus the heading (`tabIndex={-1}`) or the select, and announce the selected title via `role="status"`.
- **Validation.** Use native validation or the project’s form layer. Check on blur and submit, associate error text using `aria-describedby`, set `aria-invalid`, focus the first invalid field and preserve values.
- **Phone.** Only request a number for a flow that needs it. Use the input and validation guidance in `forms.md` §2.
- **Submit.** POST to the existing route or server action. Guard against duplicates, announce progress and distinguish rejection from missing confirmation. Follow [forms.md §4](forms.md#4-confirmed-outcomes-and-demos) before retrying. A callback request and a confirmed booking are different outcomes.
- **No backend.** For a real business, use a verified alternative channel and report any missing required integration. For a requested demo, server-render `<fieldset disabled>` around inputs and submit. Bind the local submit handler before enabling the fieldset. Include a visible explanation for unavailable scripts and prevent network requests, URL serialization and persistence. See the complete local example in `forms.md` §4.
- **Consent.** Use approved disclosures for the purpose and jurisdiction. Keep optional marketing separate.

## 8. Contour islands

- **Optional Lenis, footer curtain and line mask.** See `stack.md` and `styles/contour.md`. Preserve native scrolling by default and retain access when animation is disabled.
- **Capsule header:** `useScrolled()` sets `data-scrolled`; CSS gives the header `background: var(--lime)` and 56 px bottom corners when `true`; radius is always on so no JS fallback is needed.
- **Wireframe sphere:** client component with a canvas; orthographic projection of meridians/parallels, longitude drift ~0.2 rad/s, front alpha ~0.85 / back ~0.22, DPR capped at 2, rAF only while in view and tab visible, one static frame under reduced motion, cleanup on unmount. For a function such as `initGlobe`, use the projection, responsive radius and visibility rules in `styles/contour.md` → Motion → Wireframe sphere.
- **Works reveal:** photo tile inside `overflow: clip`; inner image scales 1.06 → 1 and translates ≤ 6 % on scroll via ScrollTrigger or Motion `useScroll`; disabled under reduced motion.

## 9. Vitrine islands

- **Cutouts over the wordmark:** server-rendered `<img>` with alpha WebP; CSS positions them over the decorative wordmark (`aria-hidden`; real `<h1>` is `.sr-only`). Rise-in animation via CSS under `prefers-reduced-motion: no-preference`; optional depth: wordmark scales 1 → 0.96 and cutouts translate 0 → −24 px over the first hero scroll via Motion/ScrollTrigger; disabled under reduced motion. Keep product edges clear of the tagline/CTA at every width.
- **Demo cart / specs:** native `<dialog>` component as in §4; cart state in React memory (`items` / `count`), badge count and `aria-label` derived from it; "Clear" returns the empty state and focuses the close button; checkout is not simulated — text says so. In a real shop wire the cart API/product page/checkout.
- **FAQ:** native `<details>/<summary>`; style the `+` rotation with `[open]`; multiple rows may be open.

## 9b. Islands for the later styles

Use header state (§2), selected reveals (§3), dialog menu (§4), rail (§6) and forms (§7) where useful. Add interactive components only for behaviors that need them.

- **Frame — pinned story:** the frame is `position: sticky`; an `IntersectionObserver` on each step sets `data-active`; the highlighted region crossfades (opacity and transform only). Without JS or under reduced motion the steps stack with static crops.
- **Terminal — typed session:** the full transcript is server-rendered in a `<pre>`; a client island rebuilds it character by character into an `aria-hidden` mirror, only under `prefers-reduced-motion: no-preference`; labelled "Pause" / "Replay" buttons; Copy announces "Copied" only after the Clipboard API resolves. If unavailable or rejected, keep the command selectable for manual copying.
- **Ledger, Stage, Atelier — rule-draw, poster peel, slow reveals:** CSS only under `prefers-reduced-motion: no-preference`, gated by a `.js` class when an initial hidden state is involved; the peel is sticky positioning, like the curtain footer in `stack.md` §4.2.
- **Stage, Raw — marquee:** an `overflow: hidden` track, a `transform` animation, an `aria-hidden` duplicate copy, paused on `hover` and `:focus-within`, static under reduced motion.
- **Orbit — 3D stage:** a client-only, code-split island (Three.js or React Three Fiber); the poster `<img>` underneath with reserved dimensions; the model loads after first interaction or when idle; the render loop pauses off-screen and on `visibilitychange`; the whole island is skipped under reduced motion, Save-Data or when WebGL is missing.
- **Folio — index preview:** rows are plain links in server HTML; the island adds a preview thumbnail on `pointerenter` and `focus`, never a cursor follower.
- **Arcade, Arbor — path draw and arch reveal:** SVG `stroke-dashoffset` and `transform` inside `overflow: clip` masks, driven by the reveal recipe (§3).

## 10. Reduced motion, transparency, forced colors

- Every transform/scroll-linked animation and Lenis init checks `prefers-reduced-motion: reduce`; default state is visible content, no smooth scroll, no autoplay, instant rail jumps.
- Keep media buttons opaque and blur-free in every mode. For translucent panels, provide a solid fallback when transparency is reduced or backdrop filters are unsupported.
- `forced-colors: active`: controls keep borders and `Canvas`/`CanvasText`.
- Never `* { animation: none !important }` — colour/opacity feedback ≤ 200 ms remains.
- Smooth scrolling must not trap keyboard focus or break Space/PageDown/Home/End; test with Lenis active and disabled.

## 11. Recipe checklist

Select applicable checks by risk and permissions. Report only observed behavior as verified.

- [ ] Content readable with JS off (SSR/SSG), no hidden-by-default reveal in server HTML; reveals only on selected blocks, not every section.
- [ ] Header state works before paint (inline `js` class) and without JS (solid fallback).
- [ ] Menu: open, focus in dialog, Escape, backdrop, focus return, scroll lock released.
- [ ] Video: poster first, no autoplay without JS, labelled text toggle, paused off-screen, reduced motion leaves poster.
- [ ] Rail: arrows disable at ends, smooth scroll has an instant fallback, reduced motion jumps.
- [ ] Form fields match the action. Errors are accessible, selection carries through, retry preserves input, and success describes the confirmed outcome. Demo controls are inert before JS binds.
- [ ] Contour effects in scope preserve keyboard navigation, footer access and readable lines without JS. Pause any canvas off-screen.
- [ ] Vitrine: cutouts overlap letters at 320–1440, demo cart state real, FAQ native.
- [ ] Chosen interactive components retain useful fallbacks without JS and under reduced motion.
- [ ] Address observed console errors, hydration warnings and failures of the relevant project checks.
