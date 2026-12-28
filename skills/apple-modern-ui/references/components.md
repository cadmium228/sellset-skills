# Icons and components

## 8. Icons (Lucide)

### 8.1 Packages (re-check the installed release)

| Stack | Package |
|---|---|
| React / Next.js | `lucide-react` |
| Vue | `@lucide/vue` (the old `lucide-vue-next` is stuck at 1.0.x) |
| Svelte | `@lucide/svelte` |
| Angular | `@lucide/angular` |
| Astro | `@lucide/astro` |
| Vanilla JS | `lucide` (`createIcons`) |
| Static SVG / sprite | `lucide-static` |

Lucide defaults: 24 px, `strokeWidth` 2, round caps and joins, `currentColor`. Lucide has no brand icons (GitHub, X, etc.): use the brands' official SVGs.

**Unicode emoji are banned.** Never use emoji as icons, avatars, status badges, bullets, flags, media placeholders, CTA decoration or UI copy. Do not substitute an emoji font when an icon is missing. Use Lucide or another open-licensed vector set with `currentColor`; hide decorative SVG from assistive technology and label icon-only controls on the button, not the SVG.

### 8.2 Size and stroke

| Context | Size | `strokeWidth` |
|---|---|---|
| Inside small text 13–15 px | 16 | 1.5 |
| Buttons, fields, 17 px text | 18–20 | 1.75 |
| Navigation, 44 px icon button | 20–24 | 1.75 (next to 600: 2) |
| Large 32–48 px | 32–48 | `absoluteStrokeWidth` + 1.5 |

- Match stroke to the weight of adjacent text: thinner next to 400, thicker next to 600.
- An inline icon is about 1–1.25 em; its center aligns with the center of the lowercase letters, not the baseline.
- One icon set for the whole product. Two libraries side by side are banned.

```tsx
import { LucideProvider } from "lucide-react";

export function Providers({ children }: { children: React.ReactNode }) {
  return <LucideProvider size={20} strokeWidth={1.75}>{children}</LucideProvider>;
}
```

Without the provider, CSS is enough: `.lucide { stroke-width: 1.75; }` (CSS beats the attribute).

### 8.3 Imports

- Named imports only: `import { Copy, Check } from "lucide-react"`. `import * as Icons` breaks tree-shaking.
- `DynamicIcon` from `lucide-react/dynamic` only for names coming from a CMS (icons load lazily).
- In 1.x some names became aliases: `Loader2` → `LoaderCircle`, `Trash2` → `Trash`, `AlertTriangle` → `TriangleAlert`. New code uses the canonical names.

### 8.4 Accessibility

- `lucide-react` marks decorative icons `aria-hidden="true"` itself, as long as the icon has no `aria-*`, `title`, `role` or children.
- Icon-only button: `aria-label` on the `<button>`, not on the icon. The visible area may be 32–36 px; the hit area is at least 44×44 (pseudo-element `::before { inset: -6px }`).
- An icon is never the only carrier of meaning for an important action: add text, or a tooltip plus `aria-label`.

### 8.5 Choosing by meaning

| Meaning | Icon |
|---|---|
| Copy → copied | `Copy` → `Check` |
| External link | `ArrowUpRight` |
| Dropdown | `ChevronDown` (14–16 px) |
| Go to, expand a row | `ChevronRight` |
| Mobile menu → close | `Menu` → `X` |
| Search, download, share | `Search`, `Download`, `Share` |
| Media | `Play`, `Pause`, `Volume2`, `VolumeX` |
| Settings, filters | `Settings2`, `SlidersHorizontal` |
| States | `Info`, `TriangleAlert`, `CircleAlert`, `CircleCheck` |
| Theme | `Sun`, `Moon`, `Monitor` (system) |
| Terminal, command | `SquareTerminal` |
| Delete, add | `Trash`, `Plus` |
| Loading | `LoaderCircle` + CSS rotation (only while loading) |

### 8.6 Styling

- Color only via `currentColor` and CSS. Outline by default; a fill (`fill="currentColor"`) on closed-shape icons (`Heart`, `Bookmark`, `Star`) means the active state.
- Disabled: muted `--ink-3` color + the `disabled` attribute, not opacity alone.
- Optical alignment: a button with a leading icon gets 2 px less padding on the icon side; shift the `Play` triangle 1 px right.
- In RTL, mirror directional icons (`ChevronRight`, `ArrowUpRight`).

### 8.7 Icon motion

- **Icon swap** (Copy → Check, Menu → X, Play → Pause): a short opacity transition or light scale change (see R5 in `motion.md`). Under reduced motion, switch icons and chevron direction immediately and skip stroke drawing.
- **Menu chevron:** `rotate(180deg)` over `--dur-ui` when `aria-expanded="true"`. For nested `<path>` / `<g>` set `transform-box: fill-box; transform-origin: center`.
- **Stroke drawing** only for a rare success moment (payment went through, form sent): recipe R10.
- Icons never move at rest: no wiggles, pulses or spins.

## 10. Components and states

### 10.1 States and base rules

- Design the states each control can actually enter. Cover default, hover where applicable, focus-visible and active. For asynchronous actions distinguish pending, confirmed failure, unknown outcome and completion where relevant. Distinguish a first visit, a filtered empty result and a disconnected service. Mark the current page with `aria-current="page"`.
- Hover, active and focus never rely on color alone: background tone, contrast, underline or icon changes.

```css
button, [role="button"], a[href], summary, label[for], select, [role="tab"], [role="option"] { cursor: pointer; }
:disabled, [aria-disabled="true"] { cursor: not-allowed; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }   /* instant, no transition */
```

- Actions are `<button>`, navigation is `<a href>`. Accessible primitives (Base UI, Radix, React Aria) from one system; don't mix.

### 10.2 Buttons

| Variant | Look | Where |
|---|---|---|
| **Primary** | `--accent` fill and a tested `--on-accent` label | dominant action in a decision region |
| **Secondary** | subtle fill or plain text with adequate contrast | supporting action, when needed |
| **Text** | `--accent-text` and a clear link affordance | related navigation, "View specs" |
| **Over media** | short label or accessible icon on a compact opaque surface, without blur or a circular backplate | controls that must stay on the media |
| **Destructive** | `--danger` paired with explicit wording | destructive actions |

- Reuse the product's control shape. A capsule suits a short standalone action. A modest radius can align grouped actions with adjacent inputs. Text links work well in a reading flow.
- Aim for 44 px touch targets and let longer labels wrap and grow. Use the fewest words that still predict the outcome. Keep paired actions distinct in weight without inventing a secondary action.
- Loading: the label stays, a spinner appears next to it, `aria-busy="true"`, the button is disabled only while submitting (no double submit).

```css
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: var(--space-2);
  box-sizing: border-box; min-block-size: 44px; max-inline-size: 100%;
  padding: .625rem 1.25rem; border: 0; border-radius: var(--radius-field);
  font: 500 var(--text-callout) / 1.25 var(--font-sans); white-space: normal; overflow-wrap: anywhere;
}
.btn--primary   { background: var(--accent); color: var(--on-accent); }
.btn--secondary { background: var(--fill); color: var(--ink); }
.btn--lg        { min-block-size: 52px; padding-inline: 1.75rem; font-size: var(--text-body); }
.btn--pill      { border-radius: var(--radius-pill); }
.btn:disabled   { background: var(--fill); color: var(--ink-3); }
```

### 10.3 Header

- Shape the header around real destinations. A short page may need only a wordmark and one link. A workspace can lead with the current document and its commands. A full-width bar around 56 px tall is one option for deeper navigation.
- Over media, keep contrast at every crop and scroll position. Use an opaque bar if the background competes. Consider glass only when content moving underneath gives useful context.
- Keep primary links visible while they fit. When they crowd, use a labeled disclosure or a 44×44 menu trigger. For a modal sheet, support focus containment, visible close, Escape, focus return and scroll lock with reliable release. Keep the background usable for a non-modal disclosure.
- The first focusable element is a "Skip to content" link.
- Current section: `aria-current="page"` and `--ink` instead of `--ink-2` (weight unchanged).

### 10.4 Menus and popovers

- Radius `--radius-md` (16), padding 6, items with radius 10, item height 36–40 px (44 on touch), `--shadow-float`; Regular glass optional.
- Animation R6, origin at the trigger. Keyboard opening: no animation or at most 120 ms.
- For an application menu, support arrows, Home / End, first-letter typeahead and Escape with focus return. Ordinary site navigation uses a disclosure button and links in the tab order. Preserve the keyboard behavior of the actual popover content.
- Mega menu: item = title + one line of description. No icon coins.

### 10.5 Inputs

- Use the field shape and density of the existing form. Around 44–48 px is a useful starting height for touch. Keep inputs aligned with adjacent actions and let text areas grow.
- Keep the border width stable between states. If a boundary identifies the control, check 3:1 contrast against adjacent colors. The decorative `--hairline` alone is insufficient for this role.
- Give a focused text field a distinct inner edge and visible caret. A field can match `:focus-visible` after a click. Use the same immediate, high-contrast inset ring for every focus path, including validation errors and assistive technology. Keep error messages and invalid indicators visible.
- Visible label above the field (15 px / 500). The placeholder is only an example (`name@example.com`, "Search…"), never a label replacement.
- Hint below the field, 13 px `--ink-2`; a line is reserved for it (`min-height: 1lh`) so an error doesn't shift the layout.
- Error: `CircleAlert` + `--danger` text below the field, `aria-invalid="true"`, `aria-describedby`. Validate on `blur`, not per keystroke; on submit, focus the first error; entered data is never lost.
- Input font at least 16 px (ours is 17), correct `type`, `inputmode`, `autocomplete`, `enterkeyhint`; `spellcheck="false"` for e-mails and codes.
- Never block paste, support password managers, passwords get a "Show" toggle (`Eye` / `EyeOff`).

```css
/* Place after the base focus rule. Leave room inside the field for the ring. */
.field:focus {
  outline: 2px solid var(--focus);
  outline-offset: -3px;
}
@media (forced-colors: active) {
  .field:focus { outline-color: Highlight; }
}
```

Check the ring against the field's actual fill (at least 3:1). Keep it clear of text, icons and the invalid border. A visible indicator must survive disabled JavaScript and focus changes without a preceding Tab key.

### 10.5.1 Select fields

- Keep the native `<select>` for keyboard, form and screen-reader behavior; remove only the platform arrow with `appearance: none`.
- Put the chevron in a wrapper, use a Lucide `ChevronDown` 16 px at `inset-inline-end: 1rem`, and reserve enough trailing padding for text. The icon's **outer edge must stay at least 16 px from the field's trailing edge**; a platform arrow hugging the border is a defect.
- Use logical properties so RTL mirrors correctly. The icon is `pointer-events: none`; the whole select remains the target.

```html
<label class="field-label" for="plan">Plan</label>
<div class="select-field">
  <select class="field" id="plan" name="plan">
    <option>Starter</option>
    <option>Pro</option>
  </select>
  <svg class="select-field__chevron" viewBox="0 0 24 24" aria-hidden="true">…Lucide ChevronDown…</svg>
</div>
```

```css
.select-field { position: relative; }
.select-field select {
  appearance: none;
  inline-size: 100%;
  min-block-size: 44px;
  padding-block: .625rem;
  padding-inline: 1rem 3rem; /* 16px gap + 16px icon + 16px inset */
}
.select-field__chevron {
  position: absolute;
  inset-block-start: 50%;
  inset-inline-end: 1rem;
  inline-size: 1rem;
  block-size: 1rem;
  translate: 0 -50%;
  pointer-events: none;
  color: var(--ink-2);
}
```

### 10.6 Command field for actual CLI instructions

- Pick a surface that keeps the command easy to select. A short command can share an inline group with a copy button. Let longer instructions grow.
- Use a readable mono face and `translate="no"`. Keep any shell prompt separate from the copied command.
- A labeled copy button can switch from `Copy` to `Check` when writing succeeds. Provide visible, announced feedback on failure. See `hero.md` for an optional implementation.
- Preserve the whole command. Allow wrapping or use a locally scrollable code area with a visible indication of overflow.

### 10.7 Tooltips

- Only for unlabeled icons and truncated text. The first appears after 600–800 ms of hover, subsequent ones within a second appear instantly; instantly on keyboard focus.
- Short text, no interactive content. Esc hides it; the pointer can move onto the tooltip (WCAG 1.4.13).

### 10.8 Dialogs and sheets

- A modal only for a short task with an obvious exit; if it can be done inline, do it inline.
- Scrim `rgb(0 0 0 / .4–.5)`, **solid** panel (not glass), radius 28, padding 24–32 px, width up to 30–36 rem. Title, description, actions (on the right on desktop, full-width stacked on mobile).
- Closing: Esc, an `X` button with `aria-label="Close"`, scrim click (except with unsaved data). Focus trap and focus return; `<dialog>` + `showModal()` or a primitive; `overscroll-behavior: contain`.
- Irreversible action: "Delete project "Alpha"? This can't be undone." Buttons "Cancel" and "Delete" (danger); default focus on Cancel. For reversible actions, offer "Undo" in a toast instead of a confirmation.
- Mobile sheet: from the bottom, up to 90 % height, top corners 28, an optional 36×5 grabber when draggable. Keep a visible close button. Skip the `spring.sheet` fling and slide under reduced motion.

### 10.9 Toast

- One location per product (bottom center or bottom right), at most 3 at once.
- 3–5 s (longer with an action), paused on hover and focus, `aria-live="polite"`, doesn't steal focus.
- No toast for a result that's already visible on screen.

### 10.10 Loading

- Something appears immediately: the skeleton mirrors the final layout (no jump on swap).
- Spinner with a 150–300 ms show delay and a 300–500 ms minimum display (no flicker).
- Roll back reversible optimistic updates on confirmed failure. For longer waits, show progress as a percentage only if it can be computed.
- Skeleton shimmer is soft (opacity 0.6 ↔ 1, ~1.6 s), off under reduced motion, and stops right after loading.

### 10.11 Empty states and errors

- Match the empty state to the cause. A new workspace can offer "Create project". A filter with no matches can offer "Clear filters". If a service is disconnected, explain the missing connection and offer only an available action. Keep unconnected prototypes clearly labeled and avoid simulated success.
- Explain what happened, why if known and the next safe action. Preserve input. Offer "Retry" only when repeating the action is safe. If a submission may have succeeded, follow the [interaction contract](production-ui.md#211-interaction-contract).
- 404: a short phrase, search and a link home.

### 10.12 Cards

- Choose a card when the information forms an independent unit. A list, table, unframed image or uninterrupted paragraph can better support scanning and comparison. Keep equivalent items aligned. An incomplete last row is fine.
- For a single destination, a stretched link can make the whole card clickable. Keep focus visible on the whole card. Use ordinary links and separate controls when the card has multiple actions. Skip hover effects on static content.

```css
.card { position: relative; background: var(--bg-2); border-radius: var(--radius-card); transition: background-color var(--dur-hover) ease; }
.card a::after { content: ""; position: absolute; inset: 0; border-radius: inherit; }
.card:has(a:focus-visible) { outline: 2px solid var(--focus); outline-offset: 2px; }
@media (hover: hover) and (pointer: fine) { .card:hover { background: var(--surface-2); } }
```

- Keep equal cards consistent when users compare. A genuinely different priority may warrant a larger image, earlier position or a separate feature.

### 10.13 Tables and data

- Figures are tabular and right-aligned, text left-aligned. Column headers 13 px / 500 `--ink-2`, sentence case.
- Rows 44–52 px, `--hairline` dividers between rows (never zebra and borders together). For sticky headers see Header edge on scroll in `layout-glass.md`.
- A chart title states a question or a conclusion ("Failures by hour, last 24 h"). No decorative sparklines. A chart has a table alternative and data contrast of at least 3:1.

### 10.14 Footer

- Fit the ending to the real destinations. A short contact line, a link to the next article or the last working control may be enough. Use columns when there are distinct destinations to group.
- Include language, region and theme controls only when supported. Keep necessary legal links accessible.
- If there is sign-up, there are "Terms" and "Privacy".

### 10.15 Segmented control (native radios)

Use native radios for arrow keys, focus and form state. Keep selection and focus independently visible. An optional moving thumb (R7 in `motion.md`) is decorative.

```html
<fieldset class="segmented">
  <legend class="sr-only">Duration</legend>
  <label><input type="radio" name="duration" value="15"><span>15 min</span></label>
  <label><input type="radio" name="duration" value="25" checked><span>25 min</span></label>
  <label><input type="radio" name="duration" value="50"><span>50 min</span></label>
</fieldset>
```

```css
.segmented {
  display: inline-flex; gap: 4px; margin: 0; padding: 4px; border: 0;
  border-radius: var(--radius-pill); background: var(--fill); min-inline-size: 0; max-inline-size: 100%;
}
.segmented label { position: relative; display: block; }
.segmented input { position: absolute; inline-size: 1px; block-size: 1px; opacity: 0; }
.segmented input + span {
  display: grid; place-items: center; box-sizing: border-box;
  min-block-size: 44px; min-inline-size: 44px; padding: .5rem .625rem;
  border: 2px solid transparent; border-radius: var(--radius-pill);
  color: var(--ink); font: 500 var(--text-callout) / 1.25 var(--font-sans);
  white-space: nowrap; cursor: pointer;
}
.segmented input:checked + span {
  border-color: currentColor;
  background: light-dark(var(--surface), var(--fill-2));
}
.segmented input:focus-visible + span { outline: 2px solid var(--focus); outline-offset: 2px; }
@media (forced-colors: active) {
  .segmented { flex-wrap: wrap; }
  .segmented label { display: flex; align-items: center; }
  .segmented input { position: static; opacity: 1; appearance: auto; inline-size: 1em; block-size: 1em; }
  .segmented input + span, .segmented input:checked + span { border: 0; background: Canvas; color: CanvasText; }
  .segmented input:focus-visible + span { outline-color: Highlight; }
}
```

- Keep labels at `--ink`. Use a solid inner border for selection and an outer ring for focus. Forced colors restore the native checked dot. Keep space for the focus ring and avoid clipping it at the group edge.
- `--fill-2` on dark keeps the selected thumb lighter than the track; do not reuse the light-theme `--surface` there.
- If the translated labels or enlarged text no longer fit, use stacked native radios or a labeled `<select>` before the row overflows.
- Announce programmatic changes (`aria-live` or a status line) when the control changes data behind the user's back. A native user change needs no announcement.
