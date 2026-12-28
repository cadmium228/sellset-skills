# Color and contrast

### 5.1 Proportions

- Start with the real brand, images and environment. Quiet surfaces and strong text contrast keep the product legible. Media can carry most of the color. A functional interface may need very little.
- For unbranded work, choose one family for interactive emphasis and adapt the tones for fills, links and focus. The blue set below is a tested fallback. Keep meaningful brand, status and visualization colors distinct.
- Let related sections share a continuous field. A change of lightness can mark a change in task, isolate a comparison or improve the outline of a product. Repeated rows can rely on alignment or a fine rule.
- The sample neutrals are slightly cool. For warm photography, paper, textiles or daylight, try matching the temperature of the lightest neutral to the subject. Preserve believable whites and check every changed pair again.

### 5.2 Tokens and verified contrast (WCAG 2.x)

| Token | Light | Dark | Role | Contrast (light / dark) |
|---|---|---|---|---|
| `--bg` | `#ffffff` | `#000000` | canvas | — |
| `--bg-2` | `#f5f5f7` | `#161617` | alternate section | — |
| `--surface` | `#ffffff` | `#1d1d1f` | card, field, panel | — |
| `--surface-2` | `#fafafc` | `#272729` | nested surface, hover tone | — |
| `--ink` | `#1d1d1f` | `#f5f5f7` | primary text | 16.83 on #fff, 15.46 on #f5f5f7 / 19.29 on #000, 15.46 on #1d1d1f |
| `--ink-2` | `#6e6e73` | `#a1a1a6` | secondary text, placeholders | 5.07 on #fff, 4.66 on #f5f5f7 / 8.16 on #000, 6.54 on #1d1d1f, 5.80 on #272729 |
| `--ink-3` | `#86868b` | `#86868b` | disabled, large secondary figures | 3.62 on #fff (≥ 24 px only) / 5.80 on #000, 4.65 on #1d1d1f |
| `--hairline` | `rgb(0 0 0 / .08)` | `rgb(255 255 255 / .10)` | dividers (rare) | — |
| `--fill` | `rgb(0 0 0 / .04)` | `rgb(255 255 255 / .08)` | secondary buttons, chips, hover | — |
| `--fill-2` | `rgb(0 0 0 / .08)` | `rgb(255 255 255 / .14)` | pressed, selected segment | — |
| `--accent` | `#0071e3` | `#0071e3` | primary fill | white text 4.70 |
| `--accent-hover` | `#006edb` | `#006edb` | primary hover (darker, not lighter) | white text 4.94 |
| `--accent-pressed` | `#0066cc` | `#0066cc` | primary pressed | white text 5.57 |
| `--on-accent` | `#ffffff` | `#ffffff` | label on primary fill | check resting, hover and pressed colors in both themes |
| `--accent-text` | `#0066cc` | `#2997ff` | links, text buttons | 5.57 on #fff, 5.11 on #f5f5f7 / 6.96 on #000, 5.58 on #1d1d1f, 4.94 on #272729 |
| `--focus` | `#0071e3` | `#2997ff` | focus ring | 4.70 on #fff / 6.96 on #000 |
| `--danger` | `#d70015` | `#ff6961` | error, delete | 5.38 on #fff, 4.94 on #f5f5f7 / 7.45 on #000, 5.97 on #1d1d1f |
| `--success` | `#207a39` | `#30d158` | success | 5.38 / 10.39 |
| `--warning` | `#c93400` | `#ff9f0a` | warning | 5.28 / 10.22 |
| `--on-media` | `#ffffff` | `#ffffff` | text over photo and video | verify final contrast across the crop and fallback |
| `--on-media-2` | `rgb(255 255 255 / .8)` | same | subtitle over media | background beneath no lighter than `#555` |

**Traps found during verification:**

- Apple's hover `#0077ed` with white text gives **4.32** (fails AA). Make the primary hover **darker**: `#006edb`.
- In dark theme the `#0a84ff` fill with white text gives **3.65**. The primary fill stays `#0071e3` in both themes; `#2997ff` is for text and focus only.
- `--ink-2` on `--fill-2` (`#6e6e73` on `#e8e8ed`) gives **4.15**. Labels on filled controls are always `--ink`.
- `--ink-3` on a light background is only for text from 24 px or for disabled.

### 5.3 Rules

- Body text always in full `--ink`. Secondary only via `--ink-2`, not `opacity` (opacity without a contrast measurement is banned).
- Semantic colors only for states and always paired with an icon or text (never color alone).
- On a colored or photo surface, secondary text takes that surface's hue or `--on-media-2` with verified contrast. No gray on color.
- Hover, active and focus **increase** contrast, never decrease it.
- Don't recolor photos to the brand color. The UI around media stays neutral.
- `<meta name="theme-color">` matches the page's first field (with a separate one for dark).

### 5.4 Dark theme, when shipped

Do not add a dark theme or a theme switch merely to satisfy this reference. Preserve the brief and existing product policy. When a dark theme is requested or already shipped:

- **Derived, not inverted.** `color-scheme: light dark` on `:root`, colors via `light-dark()` where supported by the project's browser policy.
- **Depth via lighter surfaces:** `#000` → `#161617` → `#1d1d1f` → `#272729`. Not via glow or shadows.
- Check `--ink-2` on every surface (min 4.5:1). Accent for text `#2997ff`, fill `#0071e3`.
- Give product screenshots dark variants when their legibility or truthful representation requires them: `<picture><source srcset="…-dark.avif" media="(prefers-color-scheme: dark)">`. Do not manufacture dark-only imagery for a product that has no dark UI.
- If a "Light / Dark / System" switch is part of the product, persist the choice and apply it before first paint (inline script in `<head>`), with no flash. The theme change may be softened with a 200–300 ms crossfade via View Transitions; no abrupt brightness jumps. The runnable three-way implementation, including `meta theme-color` sync, is in `references/static-starter.md` §22.3.

### 5.5 Text over photo and video

- The lightest point of the background under white text is no lighter than `#767676` (white on `#767676` = 4.54:1). Under `--on-media-2` (80 % white), no lighter than `#555`.
- If contrast varies, look for a quieter crop, place copy on a stable surface or add a neutral scrim where needed. Measure the brightest point behind the text and the fallback during loading. The sample below assumes text near the edges. Adapt it to the actual crop.

```css
.media-scrim {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    radial-gradient(120% 85% at 50% 42%, transparent 35%, rgb(0 0 0 / .55) 100%),
    linear-gradient(to bottom, rgb(0 0 0 / .35), transparent 28%, transparent 58%, rgb(0 0 0 / .6));
}
```

- While media loads, choose a stable background that keeps the copy legible. Use a color from the photograph when it passes contrast.
- Measure contrast across the whole area under the text (at its lightest spot), not at the center.

### 5.6 Browser surfaces

```css
:root {
  accent-color: var(--accent);
  caret-color: var(--accent);
  scrollbar-color: color-mix(in srgb, var(--ink) 28%, transparent) transparent;
}
::selection { background: color-mix(in srgb, var(--accent) 24%, transparent); color: inherit; }
```

Also style the focus ring (see `quality-passes.md`), link underlines (see `typography.md`), `<meta name="theme-color">` and the favicon in both themes.

### 5.7 Swapping the accent

For a new accent, keep the fill, its label, the link and focus colors together. Preserve the rest of the theme when the brief only requests a color change.

```css
:root {
  --on-accent:      #ffffff;
  --accent:         #0f766e;   /* primary fill, selected control */
  --accent-hover:   #0c635c;   /* darker; white text must still pass */
  --accent-pressed: #0a554f;
  --accent-text:    light-dark(#0b5f58, #5eead4);  /* links and text */
  --focus:          light-dark(#0b5f58, #5eead4);
}
```

- Test `--on-accent` against every fill state at ≥4.5:1. With white text use darker hover and pressed colors. A brand system with dark labels needs its own measured combinations.
- The text token needs a light-mode and a dark-mode value; check both on their actual surfaces.
- Share a fill between themes only when the text and surrounding cues remain clear on both surfaces.
- One accent for all interactive states. Semantic colors and chart series are not part of the swap.
- Measure with `scripts/contrast.py`; a hue picked from a screenshot is not evidence.

Verified swaps (white on fill / text on `#ffffff` / text on `#000000`):

| Accent | Fill | Hover / pressed | Text light / dark | Ratios |
|---|---|---|---|---|
| Blue (default) | `#0071e3` | `#006edb` / `#0066cc` | `#0066cc` / `#2997ff` | 4.70 / 5.57 / 6.96 |
| Teal | `#0f766e` | `#0c635c` / `#0a554f` | `#0b5f58` / `#5eead4` | 5.47 / 7.52 / 14.20 |
| Terracotta | `#b0472a` | `#9c3e24` / `#87351f` | `#9c3e24` / `#f0a184` | 5.55 / 6.71 / 10.14 |
| Violet | `#6d28d9` | `#5b21b6` / `#4c1d95` | `#5b21b6` / `#c4b5fd` | 7.10 / 8.98 / 11.38 |
