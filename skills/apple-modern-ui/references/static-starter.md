> **apple-modern-ui** skill · `references/static-starter.md` · holds §22. A dependency-free starting point for a static page or demo. It is a skeleton, not a content template: every section must earn its place.

## 22. Static HTML starter (no build step)

Use when the deliverable is plain HTML/CSS/JS: a demo, a one-page landing or a prototype with no framework. If the project already has a brand, stack or components, keep those and borrow only the behavior patterns. Visual recipes live in `layout-glass.md`, `components.md` and `tokens.md`; this file covers the wiring that is easy to forget.

### 22.1 Files and ground rules

```text
site/
├── index.html
├── tokens.css      ← tokens.md: tokens.css
├── styles.css      ← tokens.md: Base + page rules
└── app.js          ← deferred classic script, no bundler
```

- Identify the first useful content and its relationship to the next action. See `art-direction.md` for open briefs.
- Give the page a meaningful `h1`, one `<main id="main">`, a skip link, real `<a href>` navigation and `<button type>` actions.
- Load Onest using `typography.md`. Use the bundled variable font and license. For standalone HTML embed both in the document. Check actual rendering offline on headings, buttons and body text. Only add the theme, menu and motion code used by this page.
- A fictional product or demo must say so in visible copy, not only in a footer or comment.
- No fake metrics, reviews, prices, contacts or “it works” claims. If a backend is absent, say it is absent.

### 22.2 Page shell

```html
<!doctype html>
<html lang="en" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>Page title</title>
  <meta name="description" content="One sentence about what is here.">
  <meta name="theme-color" id="theme-color" content="#ffffff">

  <!-- If the site supports themes, insert the inline setup from Theme here. -->
  <link rel="stylesheet" href="tokens.css">
  <link rel="stylesheet" href="styles.css">
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>
  <div id="top-sentinel" class="sentinel" aria-hidden="true"></div>

  <header class="site-header">
    <div class="container header__inner">
      <a class="wordmark" href="#top">Brand</a>
      <nav class="header__nav" aria-label="Main navigation">
        <!-- Add real destinations here. Keep them reachable without JS. -->
      </nav>
      <!-- Include the trigger and dialog together only for a collapsing menu. -->
      <button class="icon-button" id="menu-btn" type="button" hidden
              aria-haspopup="dialog" aria-controls="menu">Menu</button>
    </div>
  </header>

  <main id="main">
    <h1>Page title</h1>
    <!-- Place the actual content or working view here. -->
  </main>

  <dialog class="sheet" id="menu" aria-label="Menu">
    <div class="sheet__head">
      <button class="icon-button" type="button" data-close>Close menu</button>
    </div>
    <nav class="sheet__body" aria-label="Mobile navigation">
      <!-- Use the same real destinations as the header. -->
    </nav>
  </dialog>

  <script src="app.js" defer></script>
</body>
</html>
```

- Replace all sample titles and metadata. Adapt the language, shell, order of media and placement of the heading. Remove unused menu, navigation and sentinel markup.
- Pick a navigation breakpoint by testing the real labels. Once the menu is wired, use `.menu-ready` to switch between visible links and the menu trigger at that breakpoint. Keep the trigger hidden at wide widths. Preserve a 44×44 target.
- `.sentinel { position: absolute; top: 0; left: 0; width: 1px; height: 1px; }`
- Make the skip link visible on focus and check it lands on the main content. See `tokens.md` for base styles and the focus ring.

### 22.3 Theme: persistent, before first paint

Include theme logic only when the project supports switching. For a single-theme page, keep its existing scheme. If using the optional reveal without theme switching, include just the `no-js` class replacement and failsafe from the inline script. Content should remain visible when those are omitted.

```html
<script>
  (function () {
    var root = document.documentElement;
    root.classList.replace("no-js", "js");

    var saved = null;
    try { saved = localStorage.getItem("theme"); } catch (error) {}
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;

    var prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var isDark = root.dataset.theme === "dark" || (!root.dataset.theme && prefersDark);
    document.getElementById("theme-color").setAttribute("content", isDark ? "#000000" : "#ffffff");

    setTimeout(function () {
      if (!window.__motionReady) root.classList.add("motion-failsafe");
    }, 2500);
  })();
</script>
```

```html
<div class="segmented" role="radiogroup" aria-label="Theme">
  <label><input type="radio" name="theme" value="light"><span>Light</span></label>
  <label><input type="radio" name="theme" value="dark"><span>Dark</span></label>
  <label><input type="radio" name="theme" value="system" checked><span>System</span></label>
</div>
```

```js
const THEME_KEY = "theme";
const root = document.documentElement;
const themeInputs = Array.from(document.querySelectorAll('input[name="theme"]'));
const themeMeta = document.getElementById("theme-color");

function readTheme() {
  try {
    const value = localStorage.getItem(THEME_KEY);
    return value === "light" || value === "dark" ? value : "system";
  } catch (error) {
    return "system";
  }
}

function applyTheme(value) {
  if (value === "light" || value === "dark") root.dataset.theme = value;
  else delete root.dataset.theme;

  const dark = value === "dark" ||
    (value === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  themeMeta.setAttribute("content", dark ? "#000000" : "#ffffff");
}

const initialTheme = readTheme();
themeInputs.forEach((input) => {
  input.checked = input.value === initialTheme;
  input.addEventListener("change", () => {
    if (!input.checked) return;
    try {
      if (input.value === "system") localStorage.removeItem(THEME_KEY);
      else localStorage.setItem(THEME_KEY, input.value);
    } catch (error) {}
    applyTheme(input.value);
  });
});

applyTheme(initialTheme);
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if (!root.dataset.theme) applyTheme("system");
});
```

- The inline script runs before CSS so the first paint is already in the right theme; the deferred code only syncs controls and `meta theme-color`.
- A manual choice wins over the system one. "System" removes `data-theme`, it does not pin the current value.
- If the project must support browsers without `light-dark()`, read **Support baseline and fallback** in `tokens.md` first; this recipe assumes the modern palette.

### 22.4 Header edge, mobile sheet, scroll lock

Use the parts that fit the page. If skipping the theme code, define `const root = document.documentElement` once at the top of `app.js`.

```js
const header = document.querySelector(".site-header");
const sentinel = document.getElementById("top-sentinel");
if (header && sentinel && "IntersectionObserver" in window) {
  new IntersectionObserver(([entry]) => {
    header.dataset.scrolled = String(!entry.isIntersecting);
  }).observe(sentinel);
}
```

```js
const sheet = document.getElementById("menu");
const menuButton = document.getElementById("menu-btn");

if (sheet && menuButton && typeof sheet.showModal === 'function' && sheet.querySelector('nav a[href]')) {
  menuButton.addEventListener('click', () => {
    sheet.showModal();
    root.classList.add('menu-open');
  });
  sheet.querySelectorAll('[data-close], a[href^="#"]').forEach((target) => {
    target.addEventListener('click', () => sheet.close());
  });
  const syncScrollLock = () => root.classList.toggle('menu-open', sheet.open);
  sheet.addEventListener('close', syncScrollLock);
  sheet.addEventListener('toggle', syncScrollLock);
  menuButton.hidden = false;
  root.classList.add('menu-ready');
}
```

```css
/* Replace 42rem with the width where this navigation needs to collapse. */
#menu-btn { display: none; }
@media (max-width: 42rem) {
  .menu-ready #menu-btn:not([hidden]) { display: inline-flex; min-block-size: 44px; min-inline-size: 44px; }
  .menu-ready .header__nav { display: none; }
}
html.menu-open { overflow: hidden; }
.sheet {
  width: 100%; max-width: 100%; height: 100dvh; max-height: 100dvh;
  margin: 0; padding: 0; border: 0; background: var(--bg); color: var(--ink);
}
.sheet[open] { display: flex; flex-direction: column; }
.sheet::backdrop { background: rgb(0 0 0 / .4); }
```

- Native `<dialog>` + `showModal()` provides `inert` background, focus containment and Escape. Focus return is native when the opener was focused.
- The sheet header keeps a close button; Esc must not be the only exit (`components.md`, **Dialogs and sheets**).
- Do not animate the sheet with `transition: all`; use transform/opacity under `prefers-reduced-motion: no-preference` (`motion.md`).

### 22.5 Reveal without a library

```html
<p data-reveal style="--i: 0">…</p>
```

```css
@media (prefers-reduced-motion: no-preference) {
  .js [data-reveal] {
    opacity: 0;
    transform: translateY(24px);
    transition: opacity var(--dur-reveal) var(--ease-out-expo),
                transform var(--dur-reveal) var(--ease-out-expo);
    transition-delay: calc(var(--i, 0) * var(--stagger-item));
  }
  .js [data-reveal][data-inview] { opacity: 1; transform: none; }
}
.motion-failsafe [data-reveal] { opacity: 1 !important; transform: none !important; }
```

```js
const reveals = Array.from(document.querySelectorAll("[data-reveal]"));

if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches && "IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.dataset.inview = "";
      observer.unobserve(entry.target);
    }
  }, { rootMargin: "0px 0px -12% 0px" });
  reveals.forEach((element) => observer.observe(element));
} else {
  reveals.forEach((element) => { element.dataset.inview = ""; });
}

window.__motionReady = true;
```

- Hiding exists only under `.js` + `no-preference`, so content is visible without JS and with reduced motion.
- The inline 2.5 s failsafe restores everything if the deferred script never runs.
- Leave the heading, primary media, controls and reading text visible. Reserve optional reveals for a change the visitor needs to follow. Skip them when static content reads better.

### 22.6 What not to copy

- Three identical feature cards, a decorative dashboard or a fake logo row just because a skeleton has sections.
- Autoplaying video, scroll hijacking or a custom cursor for “premium” feel (`SKILL.md`, **Motion and rendering**; `motion.md`).
- A theme switch on a brand that ships one theme; a mobile sheet with links that do not exist; `href="#"` (use `<button>` for actions).
- Hero copy that could describe any product. The swap test still applies (`copy.md`).

Run the checks from the Delivery Gate that apply. Include intermediate widths and the actual `scrollWidth` vs `innerWidth` at 320. For a collapsing menu test keyboard open, Escape, focus return and scroll lock release. If the page ships manual themes, test persistence after reload. Check the console.
