# Style Terminal · developer, monospace

**First-screen example (Proof-led).** A log tailer named heron. Use a short command and Copy button as the main interaction. Keep the session readable without animation. Label this fictional brief as a demo beside the command.

A page that reads like a well-kept engineering document: monospace as the display voice, an exposed 1 px grid, keyboard hints, code as the hero image and a status line that tells the truth. Nothing glows. It has to be legible to an engineer in thirty seconds and must never mistake terminal theatre for documentation. Built from the developer-tool pages galleries file (Lapa Ninja "Dev Tools", Httpster "Grid" / "Dark") and the cases in `../design-cases.md` §2 (LocalCan, Rerun, Deck), and from Evil Martians' study of 100 dev-tool landing pages.

Use for developer tools, APIs, SDKs, CLIs, hosting and infrastructure, open-source projects, data pipelines and AI tools aimed at engineers. The visitor is an engineer: solution- to product-aware, sceptical of marketing, looking for the quickest honest evaluation. See [page structure](../landing-structure.md) and [gallery observations](../best-practices.md) §1 (Terminal / monospace) and [offer examples](../offer-types.md) (Developer tool).

## When to pick it

- The product is installed, configured or called from code — there is a real command, snippet or API to show.
- The audience reads technical documentation and will check the GitHub repository before trusting a word.
- Honesty beats polish: version, licence, stability and limits can be stated plainly.

Not when the product is a visual app with no code surface (Frame), or the buyer is non-technical (Ledger).

## Palette · Set G (measured, two skins)

| Token | "Carbon & amber" (default) | "Blueprint" (light) | Role |
|---|---|---|---|
| `--bg` | `#0d1014` | `#f6f8fb` | page field |
| `--surface` | `#14181d` | `#ffffff` | code windows, panels |
| `--surface-2` | `#1b2026` | `#eef2f7` | `<kbd>`, chips, table heads |
| `--ink` | `#d9e0e6` (14.31 on bg) | `#0f1b2d` (16.25 on bg) | text |
| `--ink-2` | `#98a3ad` (7.43 on bg, 6.94 on surface) | `#52627a` (5.83 on bg, 6.20 on surface) | muted text, comments, captions |
| `--hairline` | `rgb(255 255 255 / .10)` | `#d9e1ec` | the exposed grid |
| `--accent` | `#ffb224` (10.57 both ways with bg; 9.88 on surface) | `#1a47c9` (7.53 both ways with surface) | prompt, primary action, keywords, focus |
| `--on-accent` | `#0d1014` | `#ffffff` | label on the accent |
| `--sky` | `#8ec5ff` (9.83 on surface) | `#0b5fa8` (6.53 on surface) | types, function names |
| `--ok` | `#4fd18b` (9.83 on bg) | `#1a7a3c` (5.39 on surface) | strings, passing status |
| `--err` | `#ff7b72` (7.56 on bg) | `#b3170f` | errors, flags |
| `--focus` | `#ffb224` | `#0f1b2d` | 2 px focus ring |

**Choose the surface from the product.** Carbon uses an amber accent and reserves green for status. Blueprint can echo light documentation. Keep status text visible, including when colour is unavailable. Skip decorative glow and CRT flicker.

## Typography example (mono display + Onest)

- **Display face** — a mono with real coverage: **JetBrains Mono** 500–600 (variable 100–800), **IBM Plex Mono** (static), **Source Code Pro** (variable 200–900), **Martian Mono** (wide; display only), **Fira Code**. Latin-only monos (Space Mono, Red Hat Mono, Azeret Mono, Chivo Mono, Spline Sans Mono, Reddit Mono) must not serve a Cyrillic page; check the actual glyphs before choosing a face. Coverage: `../design-cases.md` §5.
- **Hero H1:** mono 500–600, `clamp(2rem, 1.3rem + 3.4vw, 4.25rem)` · 32 → 68 px, leading 1.08, tracking -0.02em. Mono is wide (≈ 0.6 em per character): at 68 px a 1180 px column holds about 28 characters, so the H1 is 8–14 words over at most three lines ("One binary. Every log line, tailed live.").
- **Section H2:** mono 500 `clamp(1.4rem, 1.2rem + 1.2vw, 2.25rem)` with a comment-style marker: `// quickstart` or `## quickstart` as a real heading with a functional prefix — the prefix is the style's index, not decoration, when it mirrors the docs' own anchors.
- **Code:** mono 14–15 px, `white-space: pre`, a horizontally scrollable region with `tabindex="0"` and an accessible name; four syntax roles at most: keyword `--accent`, type/function `--sky`, string `--ok`, comment `--ink-2`, punctuation `--ink` — all measured above.
- **Body/UI (e.g. Onest):** prose 16–17 px / 400, leading 1.55–1.6, in short paragraphs (≤ 60ch) — the human explanation next to the machine text. Buttons and navigation are Onest 500; `<kbd>` is mono 12–13 px.

## Surfaces, radii, buttons

| Token | Value | Where |
|---|---|---|
| `--radius-control` | `6px` | buttons, inputs |
| `--radius-frame` | `8px` | code windows, panels |
| `--radius-kbd` | `4px` | keyboard hints |
| `--radius-pill` | `999px` | version and status chips only |

- **Exposed grid:** sections are divided by full-bleed 1 px hairlines; the container has vertical hairlines at both edges; a sticky step list on the left is divided by a hairline. The page looks like ruled engineering paper.
- **Code window:** `--surface`, hairline border, radius 8, a 36 px title bar with a real tab label ("quickstart.sh") — never traffic-light dots on content that is not a window.
- **Buttons:** primary `--accent` fill with the `--on-accent` label (amber with carbon text, 10.57), radius 6, Onest 600, 44–48 px; hover uses the selected theme’s accent hover colour; press `translateY(1px)`. Secondary: transparent, 1 px hairline, ink label. Text link: accent with a 1 px underline.
- **Copy control:** an install command sits in a code line with a "Copy" button that really copies and announces "Copied" (`aria-live="polite"`).
- **Status row:** plain mono facts that link somewhere real — version, licence, API reference, build status. A star count only if it is fetched live or current; otherwise omit it.
- No cards. A "panel" is a bordered region on the grid. No shadows.

## Page structure (example: a log tailer called heron)

1. **Header:** `$ heron` wordmark in mono 600; anchors: Docs, Examples, Pricing, GitHub (a real link); primary "Get started" (44 px). Hairline under.
2. **Hero.** Set a concise mono H1 and a sentence explaining the result above a selectable command. Use a labelled illustrative invocation such as `heron --help` for the fictional brief. For a real tool, use a documented command for the relevant platform. Include a Copy button, an existing documentation link and a status line with verified version and licence when available. Keep the explanation close to the command on small screens.
3. **Output window:** a real terminal transcript of the command running — static by default.
4. **Quickstart:** sticky step list (`1 install`, `2 point it at a file`, `3 filter`) beside three code blocks with comments and the real expected output. The numbers are the actual order of operations.
5. **Surface as content:** a ledger table of commands and flags — `--follow  Replay the tail on change` — the product's own interface as the feature list.
6. **Live session:** the transcript types itself (see Motion) with "Pause" and "Replay" controls.
7. **Benchmarks:** a real SVG bar chart with its methodology caption and a link to the script. Omit the block if there is no benchmark.
8. **Quotes:** two or three named engineers with a link to the post or issue.
9. **Pricing / licence:** a ledger table (free core, paid hosted tier); "Open source, MIT" with the licence link. FAQ split, then a closing command row and a footer with real links (Docs, GitHub, API, Discord) and the plain demo note in a demo.

## Optional motion

- **Signature scene — the typed session:** a real session types itself character by character (18–28 ms per character, a pause at each line end); static full transcript by default; typing only with JS and `prefers-reduced-motion: no-preference`; "Pause" / "Replay" are labelled controls; the animated layer is `aria-hidden` and the real text stays in the `<pre>`.
- **Supporting:** header state; the copy button's "Copied" state; table-row hover band; `<details>` for FAQ; a cursor blink in code (animation, removed under reduced motion).
- **Budget:** no matrix rain, no particles, no scanlines, no glow, no CRT flicker, no scroll-jacking. Reduced motion / no JS: the transcript is complete and static.

## Responsive

- **1440:** container with ruled edges, quickstart split 4/8, tables full width.
- **768:** step list becomes a horizontal row of anchors; code windows full-width; tables scroll in a named focusable region.
- **390 / 320:** H1 32 px; code 13–14 px with horizontal scroll inside the window (never page scroll); the command row wraps with the Copy button on its own line at 44 px; tap targets ≥ 44 px.

## Adapt to the material

Prefer a command that demonstrates the result the visitor needs. For a log tool, show one relevant line before and after filtering. For a client library, pair a documented call with its real response shape. Use safe public examples and a static transcript that can be selected and read immediately.

Keep the copied command free of prompts, decorative symbols and sample output. Report success only after a successful copy. Provide a manual selection fallback. If `template_gate.py` reports a phrase inside a code sample, verify the context before editing a correct API example.

## Anti-copy rules

- No fake stars, downloads, benchmarks or "used by" logos; a status badge must link to the thing it claims.
- No matrix/green-on-black cliché, no glow, no pixel-art mascot, no emoji in code or UI.
- No marketing prose longer than three sentences before the next code block; no "blazingly fast" without a benchmark beside it.
- Never paste a command that has not been run; expected output is the real output.
- The typed session replays a real command and its real output — never a loop of marketing keywords typed into the hero, which is a recognised AI tell (`../best-practices.md` §4).

## Research notes

- Developer-tool examples often lead with code or UI, link to docs, and offer a quickstart. Use real project activity or a reproducible benchmark where helpful ([offer examples](../offer-types.md), Developer tool; Evil Martians 2025).
- Monospace body text is a legibility risk — keep a legible text face for prose (§1 #18).
- Dark tech is now the average look of AI sites (§1 "The measured AI SaaS look"): Terminal earns its dark page with real code, not with atmosphere.

## Tokens · Set G

Use the [shared defaults and components](../tokens.md) with this set.

```css
:root {
  color-scheme: dark;                  /* Blueprint skin: color-scheme: light and the light column */

  --bg: #0d1014;  --surface: #14181d;  --surface-2: #1b2026;
  --ink: #d9e0e6;  --ink-2: #98a3ad;  --hairline: rgb(255 255 255 / .10);
  --accent: #ffb224;  --on-accent: #0d1014;  --sky: #8ec5ff;  --ok: #4fd18b;  --err: #ff7b72;
  --focus: #ffb224;
  --bg-2: var(--surface-2);  --accent-text: var(--accent);
  --accent-hover: #efa521;  /* Blueprint: change to #153cab */
  --danger: var(--err);  --success: var(--ok);

  --font-display: "JetBrains Mono", "Cascadia Mono", ui-monospace, "SF Mono", Consolas, monospace;
  --font-sans: "Onest", "Onest Variable", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-hero: clamp(2rem, 1.3rem + 3.4vw, 4.25rem);         /* 32 → 68 px */
  --text-display: clamp(1.4rem, 1.2rem + 1.2vw, 2.25rem);    /* 22.4 → 36 px */
  --text-code: 0.9375rem;  --text-body: 1rem;  --text-small: 0.9375rem;  --text-caption: 0.8125rem;
  --text-kbd: 0.8125rem;

  --section: clamp(4rem, 2.5rem + 5vw, 7.5rem);
  --container: 80rem;  --gutter: clamp(1.25rem, 3.4vw, 3rem);  --grid-gap: clamp(1rem, 1.6vw, 1.5rem);
  --header-h: 4rem;

  --radius-control: 6px;  --radius-frame: 8px;  --radius-kbd: 4px;  --radius-pill: 999px;

  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-press: 120ms;  --dur-hover: 160ms;  --dur-ui: 240ms;
  --type-char: 22ms;  --type-line: 420ms;

  --z-header: 40;  --z-overlay: 100;
}
/* Blueprint skin: swap the colour block
--bg: #f6f8fb;  --surface: #ffffff;  --surface-2: #eef2f7;
--ink: #0f1b2d;  --ink-2: #52627a;  --hairline: #d9e1ec;
--accent: #1a47c9;  --accent-hover: #153cab;  --on-accent: #ffffff;  --sky: #0b5fa8;  --ok: #1a7a3c;  --err: #b3170f;
--focus: #0f1b2d;
*/
```
