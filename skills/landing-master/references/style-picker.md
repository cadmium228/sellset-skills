# Choosing the style

Fourteen complete styles, each a system: palette, type pair, surfaces, block structure, motion and its own gate waivers. This file turns a brief into one of them in under a minute and runs the question when the user has not chosen. The specs live in `styles/<name>.md`; the first-screen studies under Resources in `../SKILL.md` and in the corresponding specs; the evidence in `best-practices.md` §1 and §3.

Precedence: the user's words → the project's brand system → the offer type (§3) → the register (§1). One style per page.

## 1. The fourteen styles

| Style | Register | In one line | Needs from the brief |
|---|---|---|---|
| **Pulse** | Offer-led | Dark media hero, one accent, price/time rows, promos, form beside reviews | Atmosphere photo or video; prices |
| **Vitrine** | Offer-led | Dark canvas, white sheets, giant wordmark with alpha product cutouts, outline buttons | One hero product with a transparent image |
| **Stage** | Offer-led | One saturated poster field, type at poster scale, date and place loudest | A real date, place and programme |
| **Frame** | Proof-led | Real interface in a crisp frame, cool paper, one accent, pinned product story | Real UI (screenshots, recording or live embed) |
| **Terminal** | Proof-led | Monospace display, exposed grid, code as the hero, honest status line | A real command, snippet or API |
| **Ledger** | Proof-led | Visible 12-column grid, heavy flush-left type, signal block, hairline tables, black chapter | Three or more real sourced numbers |
| **Orbit** | Proof-led | Real-time 3D model on a lit stage, scroll-driven camera, spec ledger | An optimised model and a poster render |
| **Contour** | Craft-led | White + lime + graphite, wireframe sphere, masked giant lines, inertia scroll, curtain footer | A few big statements and real work |
| **Folio** | Craft-led | Large photographs in a strict grid, tiny type, monochrome chrome, index with preview | Eight or more strong images |
| **Broadsheet** | Craft-led | Masthead, serif headline and deck, columns under rules, pull quotes, drop cap | Real writing and a real author |
| **Atelier** | Craft-led | High-contrast serif, micro-caps nav, full-bleed photography, hairline rules, air | An object with craft and worthy photography |
| **Raw** | Character-led | 3 px black borders, zero-blur offset shadows, clashing fills, stickers, one marquee | A voice and something physical to show |
| **Arcade** | Character-led | Bright flat colour, rounded shapes, brand illustration, path that draws, mascot | A friendly product and an illustration system |
| **Arbor** | Character-led | Neutral field, deep green chapter, arch-topped photos, grain, hand-drawn details | A material worth photographing close |

A **register** is what the page leads with: the offer (price, product, date), the proof (the thing at work, the numbers), the craft (the work, the writing, the taste) or the character (personality and atmosphere).

## 2. The user named a style or a look

Take the words, take the mechanics, never the reference's brand, texts, photos or code.

| The user says | Style |
|---|---|
| "like putilkovoauto", "auto service", "bold commercial", "prices and booking" | Pulse |
| "like mayasourcing", "lime", "premium studio", "smooth scroll animations", "curtain footer" | Contour |
| "like averis", "product showcase", "product over the logo", "monochrome product" | Vitrine |
| "Swiss", "International style", "grid", "typographic", "spec sheet", "corporate and serious", "consulting", "fintech" | Ledger |
| "SaaS", "product-led", "show the app", "like Stripe / Notion" (mechanics only), "Apple-style product page" | Frame |
| "developer", "terminal", "monospace", "CLI", "open source", "like the Tailwind docs" | Terminal |
| "brutalist", "neo-brutalism", "raw", "thick borders", "Gumroad-like", "punk", "zine" | Raw |
| "playful", "fun", "cartoon", "for kids", "illustrated", "retro", "Y2K", "pixel" | Arcade |
| "luxury", "premium", "fashion", "lookbook", "elegant", "jewellery", "boutique hotel" | Atelier |
| "event", "conference", "festival", "launch", "poster", "concert", "webinar" | Stage |
| "natural", "organic", "earthy", "handmade", "cosmetics", "coffee", "wellness" | Arbor |
| "portfolio", "photographer", "architect", "black and white", "image-led" | Folio |
| "3D", "WebGL", "rotate the product", "interactive model", "cinematic" | Orbit |
| "newsletter", "magazine", "newspaper", "course", "publication", "long-form" | Broadsheet |

Words that need one more beat: **"editorial"** — images of an object → Atelier, images of work → Folio, writing → Broadsheet, a studio's own page → Contour. **"premium"** — an object → Atelier, a service or studio → Contour. **"minimal"** — a product UI → Frame, facts → Ledger, photographs → Folio. **"Apple-like"** — a product with a model → Orbit, an app → Frame.

Gallery tags map the same way (§1 of `best-practices.md`): Apple Style → Orbit or Frame · Big Type → Stage or Ledger · Black & White → Folio · Brutalism / Visible Borders → Raw · Cards / Bento / Stripe Style → Frame · Dark Colors → Terminal, Frame (dark) or Orbit · Flat Design → Frame or Arcade · Illustration → Arcade or Arbor · Pastel Colors → Arbor or Arcade · Pattern → Raw or Arcade · Print / Typographic → Broadsheet or Ledger · Photographic → Folio or Atelier · Retro → Arcade (retro skin) · Luxury / Fashion → Atelier · 3D → Orbit · Gradient and glass → not styles: one authored scene by waiver (`anti-template.md` §1).

## 3. The user gave a niche but no style

First choice, then alternatives that also fit. Every row rests on the offer-type research in `best-practices.md` §3.

| Offer type | First choice | Also fits | Because |
|---|---|---|---|
| Local service (clinic, salon, repair, restaurant) | Pulse | Arbor (wellness), Ledger (law, accounting) | Price, speed and trust in the first screen |
| Single product / DTC | Vitrine | Atelier (premium goods), Arbor (natural goods), Orbit (with a model) | The product is the proof |
| B2B SaaS | Frame | Ledger (data or API-led), Terminal (developer-facing) | Showing the software doing its job |
| Developer tool / open source | Terminal | Frame (a visual app) | Code as the hero; stars, benchmarks, named engineers |
| AI product | Frame | Terminal (for engineers), Ledger (enterprise) | Real input → output; an ungated demo |
| Mobile app | Frame (app variant) | Arcade (consumer), Orbit (with a model) | Real screens, store badges, rating with source |
| Agency, studio, portfolio | Contour | Folio (image-led), Raw (indie attitude) | Work-first, a single "Book a call" |
| Event, conference, launch | Stage | Raw (club and youth), Pulse (webinar lead capture) | Date, place, lineup, tickets |
| Course, education | Broadsheet | Arcade (kids), Frame (an app-like course) | Outcome, instructor, curriculum by module |
| Newsletter, publication | Broadsheet | — | Promise and one field, sample issue, credentials |
| Luxury, fashion, jewellery | Atelier | Orbit (3D try-on), Vitrine (one product) | Craft and scarcity; no discount language |
| Health and wellness | Arbor | Pulse (a clinic that books) | Calm real-person photography, calibrated claims |
| Fintech, banking | Ledger | Frame, Terminal (a banking API) | Licence cues up top, transparent fees |
| Real estate | Pulse (seller lead capture) | Atelier (premium property) | The offer verbatim, a short form |
| Travel, hospitality | Atelier | Vitrine (rooms as product sheets), Pulse (booking form) | Immersive imagery, total price, cancellation |
| Non-profit, donation | Pulse (form logic) with Arbor's field-story photography | Broadsheet (the impact argument) | Impact per amount, one-time/monthly, ratings |
| Enterprise lead generation | Frame | Ledger | Form above the fold, logos with outcomes, security badges |
| Gaming, entertainment | Stage | Orbit, Raw | Key art, trailer, one persistent CTA |
| Marketplace, Web3 | No researched rules — research the niche first; Frame or Ledger by default | — | The pass found no dedicated sources |

Awareness stage refines the choice: unaware or problem-aware traffic from social does better with a character-led or offer-led page (Pulse, Stage, Arcade, Raw); product-aware visitors comparing options want proof (Frame, Ledger, Vitrine).

## 4. The user named neither: ask

Ask before any design work — never pick silently for a new landing or a redesign. `AskUserQuestion` takes two to four options and adds "Other" by itself.

- **The brief says roughly what is being sold** → one question, "Which style should I use?", with the first four styles of that offer type's row in §3, most specific first, the first one marked "(Recommended when …)". Each option carries its one-line description.
- **The brief says nothing usable** → two questions. First, "Which direction fits the brand?" with the four registers, each naming its styles: *Offer-led* (Pulse, Vitrine, Stage) — price, product or date does the selling · *Proof-led* (Frame, Terminal, Ledger, Orbit) — the product at work or the numbers · *Craft-led* (Contour, Folio, Broadsheet, Atelier) — the work, the writing, the taste · *Character-led* (Raw, Arcade, Arbor) — personality and atmosphere. Second, "Which style?" with the styles of that register.
- Make the choice concrete: compare the relevant opening screens side by side using the eleven fictional first-screen briefs in `../SKILL.md` → Resources and the matching style specs. For Pulse, Contour and Vitrine, use the worked layouts in the same section.
- No question tool in the host: ask the same options in one short message in the user's language.
- "Your call" → pick by §3 and say why in one line. A local fix or an existing project → keep its style and do not ask.

## 5. After choosing

- **Can the brief fill the style?** Frame without real UI, Orbit without a model, Folio with six pictures, Ledger with no numbers are broken promises. Switch, or list what must be produced before the page is honest — never fake it.
- **Cyrillic content?** Check the display face's coverage before naming it (`design-cases.md` §5, `<skill-dir>/scripts/font_coverage.py`).
- **A brand book exists?** The style is the structure; the brand's colours and type become the skin through each spec's swap rules, re-measured with `<skill-dir>/scripts/contrast.py`.
- **Mixing:** one style per page. On an explicit request, keep one system whole and borrow at most one signature move from another (Contour's curtain footer under a Ledger page, for instance) and record it in `DESIGN.md` §2.
- Read the chosen spec in full before `DESIGN.md`; its "Gates and waivers" section tells you which finding to expect and which single tick the default-plan check spends.
