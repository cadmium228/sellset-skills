# Responsive layout and surfaces

## 6. Grid, spacing, rhythm, responsive

### 6.1 Spacing scale (base 8, step 4 for small things)

| Token | rem | px | Use |
|---|---|---|---|
| `--space-1` | 0.25 | 4 | icon ↔ text gap in tight spots |
| `--space-2` | 0.5 | 8 | icon ↔ text gap, between chips |
| `--space-3` | 0.75 | 12 | inside compact controls |
| `--space-4` | 1 | 16 | field padding, gap within groups |
| `--space-5` | 1.5 | 24 | card padding (mobile), between paragraph and CTA |
| `--space-6` | 2 | 32 | card padding (desktop) |
| `--space-7` | 3 | 48 | section heading ↔ content |
| `--space-8` | 4 | 64 | air above a heading |
| `--space-9` | 5 | 80 | tile padding |
| `--space-10` | 6 | 96 | small section rhythm |
| `--space-11` | 7.5 | 120 | section rhythm |
| `--space-12` | 10 | 160 | large rhythm |
| `--space-13` | 12.5 | 200 | dramatic pause (at most once per page) |

Reuse the project scale where available. The values above illustrate a range. Choose tighter intervals for controls that belong together and larger gaps between groups. Preserve readable spacing as the type grows.

### 6.2 Containers

```css
--container: 80rem;            /* 1280: main grid */
--container-wide: 90rem;       /* 1440: media, tiles */
--measure: 65ch;               /* text */
--gutter: clamp(1.25rem, 4vw, 4rem);   /* 20 → 64 px */
--grid-gap: clamp(1rem, 2vw, 1.5rem);  /* 16 → 24 px */
```

- Keep a few stable alignment lines across the page. A reading column, an editing surface and a photograph may need different widths. Align a shared edge or baseline so they still belong together.
- On a wide display, limit line length and expand the preview, reveal a useful companion pane or fit more comparable results when their size stays legible. Extra width can also remain empty.

### 6.3 Section rhythm

These are sample intervals for spacious sections. For app controls, reading and related groups use the smaller steps above.

```css
--section-sm: clamp(4rem, 3rem + 4vw, 7.5rem);
--section:    clamp(5rem, 3rem + 7vw, 10rem);
--section-lg: clamp(6rem, 3rem + 10vw, 12.5rem);
```

Keep related elements close and comparable items evenly spaced. Let a new question change the pace. A surface change may already create enough separation. Place a heading closer to the content it introduces and keep the heading hierarchy meaningful.

### 6.4 Opening and density

Show enough to recognize the subject and understand the next useful action. For a short task, keep the control in reach. For a long article, let the reader begin. For an image, allocate the width or height that reveals its distinguishing detail. Size by content first. Check short screens, slow media and longer translations.

### 6.5 Choosing an opening

Consult `art-direction.md` before choosing a layout. When an approved photograph has a quiet area that survives every crop, text may share the frame. If the subject fills the frame, give text a separate strip or column. If the task starts with comparing, searching or editing, the first useful view can carry the title itself. See `hero.md` for media-led cases.

### 6.6 Grid

```css
.grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  column-gap: var(--grid-gap);
}
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr)); gap: var(--grid-gap); }
```

- Use the fewest tracks that express the relationship. The 12-track example supports spans on wide screens. A single flow, an intrinsic pair or a list can fit better. Use `min-width: 0` on shrinking children and wrap long content.
- Let equally important items share a stable size. An incomplete last row is fine. Give one item more space only when its role warrants it.

### 6.7 Responsive

- Start with the narrow task and widen until the content benefits from a change. Test on both sides of each break and between them. Useful samples include 320, 390, 768, 1024, 1280×800 and 1440×900.
- Preserve the information and actions. A wide list and detail pane can become two linked views. Keep the selected record, filters, scroll position and return focus. A wide photo can take a portrait crop while retaining its subject.
- Let content set the height. Consider `min-block-size: 100svh` for an intentional immersive stage and `100dvh` for full-screen overlays with accessible internal scrolling. Avoid bare `100vh`.
- `html, body { overflow-x: clip; }` is an acceptable last-resort guard **after** the overflowing element, track or unbreakable string is fixed; it is not a substitute for the fix. Never use `overflow-x: hidden` globally (it breaks `position: sticky`) and never `width: 100vw` (horizontal scroll because of the scrollbar).
- `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`; fixed elements respect `env(safe-area-inset-*)`.

### 6.8 Layers and sticky

```css
--z-raised: 10;  --z-sticky: 20;  --z-header: 40;  --z-popover: 60;  --z-overlay: 100;  --z-toast: 1000;
```

- Only one `position: sticky; top: 0` element at a time. Two sticky elements at the same offset conflict.
- `html { scroll-padding-top: calc(var(--header-h) + 1rem); }`: anchors and focus don't hide under the header (WCAG 2.4.11).

## 7. Surfaces, radii, shadows, glass

### 7.1 Surface ladder

Air → tone change (`--bg-2`) → surface (`--surface` + radius) → floating layer (shadow, glass if needed).

- A card is separated by **tone**, not by a border or shadow. A `--hairline` border only for structure: tables, lists, inputs.
- One means per surface: tone, border **or** shadow, never two. Exception: floating layers in dark theme (1px ring + shadow, otherwise the edge is invisible).
- In light theme a raised surface is never darker than the canvas; in dark it is always lighter.

### 7.2 Radii

| Token | px | Use |
|---|---|---|
| `--radius-xs` | 6 | `kbd`, inline tags, small previews |
| `--radius-sm` | 10 | menu items, thumbnails, tooltips |
| `--radius-field` | 12 | form fields, `textarea`, `select` |
| `--radius-md` | 16 | menus, popovers |
| `--radius-card` | 22 | cards, media inside a grid |
| `--radius-panel` | 28 | large panels, dialogs, sheet top |
| `--radius-pill` | 999 | buttons, search and command field, chips, segments, toast |

- **Concentric:** inner radius = outer − padding. Menu 16 with padding 6 → item 10. Card 22 with padding 8 → image 14. With padding over 24 px the surfaces are independent.
- Full-bleed media and full-width tiles: radius 0.
- Pill shape only for controls. Cards and panels are never pills.

### 7.3 Shadows

```css
--shadow-float:   0 1px 1px rgb(0 0 0 / .04), 0 4px 12px rgb(0 0 0 / .06), 0 16px 40px rgb(0 0 0 / .10); /* menu, popover, glass bar */
--shadow-modal:   0 2px 4px rgb(0 0 0 / .04), 0 12px 32px rgb(0 0 0 / .12), 0 40px 80px rgb(0 0 0 / .16); /* dialog, sheet */
--shadow-product: drop-shadow(3px 5px 30px rgb(0 0 0 / .22));  /* filter: only under a product render */
/* dark theme */
--shadow-float-dark: 0 0 0 1px rgb(255 255 255 / .08), 0 16px 40px rgb(0 0 0 / .5);
```

- Shadow means elevation: menu, popover, dialog, sheet, floating bar. Plus one product shadow under a render.
- At rest, cards, buttons and text have no shadow. No colored shadows or glow.
- Shadows are layered (contact + ambient), not one big blur.
- Animating a shadow is expensive: animate the `opacity` of a pseudo-element carrying the shadow, or `filter: drop-shadow`.
- Images inside light surfaces get a thin outline so light edges don't dissolve:
  `img { outline: 1px solid rgb(0 0 0 / .1); outline-offset: -1px; }` (in dark theme `rgb(255 255 255 / .1)`).

### 7.4 Glass: where it is allowed

| Allowed (functional layer) | Not allowed (content layer) |
|---|---|
| header after scrolling starts and over media | cards, sections, page backgrounds |
| sticky submenu, floating toolbar | text blocks, tables |
| dropdown menus and popovers over content | buttons on a flat background (use a solid fill) |
| non-modal sheet / drawer | modal dialog (it gets a scrim + solid panel) |
| controls over photo and video (play, mute, close) | glass on glass |
| pill CTA and command field over hero media | "everything at once" |

- At most **two glass roles** per viewport. Example: header + hero command field.
- **Regular** (header, menus; lots of text): fill 72–80 %, `blur(20–30px)`, `saturate(1.4–1.6)`.
- **Clear** (over media): white fill 12–20 %, `blur(8–16px)`. Check the brightest crop underneath after compositing. A fixed dimming percentage cannot guarantee contrast. Keep the opaque version if the backdrop varies too much.
- Labels on glass are monochrome and only in the primary color (`--ink` or `--on-media`). `--ink-2` on light glass fails contrast.
- Color highlights the background of the main action, not the text. At most 1–2 tinted glass buttons per screen, never adjacent.

### 7.5 Glass: recipes and fallbacks

Use this block for plain CSS and Tailwind v4 (see `tokens.md`). Begin with opaque surfaces. Enable translucency only after checking the backdrop, controls and fallback. The nested conditions belong to their own class. Older engines without CSS nesting keep the solid base.

```css
/* Regular: header, menus, toolbar */
.glass {
  color: var(--ink);
  background-color: var(--surface);
  @supports (background-color: color-mix(in srgb, white 72%, transparent)) and
            ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
    background-color: color-mix(in srgb, var(--bg) 72%, transparent);
    -webkit-backdrop-filter: blur(24px) saturate(1.5);
    backdrop-filter: blur(24px) saturate(1.5);
  }
  @media (prefers-reduced-transparency: reduce), (prefers-contrast: more), (forced-colors: active) {
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    background-color: var(--surface);
    border-color: currentColor;
  }
  @media (forced-colors: active) {
    background: Canvas;
    color: CanvasText;
    border: 1px solid CanvasText;
  }
}
.glass--panel {                       /* standalone floating panel */
  border: 1px solid var(--glass-border);
  box-shadow: inset 0 1px 0 var(--glass-highlight), var(--shadow-float);
  @media (prefers-contrast: more), (forced-colors: active) {
    border-color: currentColor;
    box-shadow: none;
  }
}

/* Clear: controls and command field over media */
.glass-media {
  color: var(--on-media);
  background-color: var(--media-solid);
  border: 1px solid var(--glass-media-border);
  @supports (backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)) {
    background-color: var(--glass-media-fill);
    -webkit-backdrop-filter: blur(12px) saturate(1.4);
    backdrop-filter: blur(12px) saturate(1.4);
  }
  @media (prefers-reduced-transparency: reduce), (prefers-contrast: more), (forced-colors: active) {
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    background-color: var(--media-solid);
    border-color: currentColor;
  }
  @media (forced-colors: active) {
    background: Canvas;
    color: CanvasText;
    border-color: CanvasText;
  }
}
```

Pair `.glass--panel` with `.glass`. Keep opaque color tokens available on the oldest target (see Support baseline and fallback in `tokens.md`). Preserve existing focus outlines on interactive surfaces.

**Legibility thresholds (computed):**

- Dark glass with white text over white content needs a fill **≥ 60 %** (4.81:1; at 55 % only 4.06). 80 % white on dark glass needs **≥ 70 %** (5.11:1). Hence the 72 % default.
- Light glass at 60 %+ with `--ink` reads even over black (5.91:1). `--ink-2` on light glass never passes (≤ 3.16 even at 80 %).
- Clear glass (12 % white) with white text passes only over backgrounds darker than about `#555` (over `#666` it's 4.42).

**Performance:** glass areas are small and few; don't animate the blur radius over large areas; `-webkit-backdrop-filter` is mandatory for Safari; after the production build, check that the minifier didn't drop the prefix or the property itself.

### 7.6 Header edge on scroll (scroll-edge)

Instead of a permanent border, a soft edge appears under the header only when content is beneath it.

```css
.site-header::after {
  content: "";
  position: absolute;
  inset-inline: 0;
  top: 100%;
  height: 1.5rem;
  pointer-events: none;
  background: linear-gradient(to bottom, color-mix(in srgb, var(--bg) 55%, transparent), transparent);
  opacity: 0;
}
@media (prefers-reduced-motion: no-preference) {
  .site-header::after { transition: opacity var(--dur-hover) var(--ease-out); }
}
.site-header[data-scrolled="true"]::after { opacity: 1; }
```

Alternative: `border-bottom: 1px solid var(--hairline)` that appears only after scrolling starts.
