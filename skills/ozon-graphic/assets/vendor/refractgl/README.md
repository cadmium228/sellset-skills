# RefractGL (vendored)

Shader-based liquid glass for ordinary DOM elements: refraction along a bevel profile, per-channel dispersion, blur that fades from rim to centre, specular highlights, Fresnel reflection and a rim light. One WebGL2 context and one draw call for every glass pane on the page.

- Source: https://github.com/cadmium228/RefractGL
- Version: 1.4.0, commit f324894 (2026-12-14)
- Licence: MIT — see `LICENSE`
- File: `refractgl.js` (global `window.RefractGL`, no dependencies, works from `file://`)

On a card: copy `refractgl.js` next to `card.src.html` and add `<script data-embed src="refractgl.js"></script>`; build.py inlines it into the standalone HTML. Recipes: `references/components.md`, section "Liquid glass (RefractGL)".
