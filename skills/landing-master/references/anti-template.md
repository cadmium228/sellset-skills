# Anti-template: the AI-slop codex

AI-generated websites are rarely broken; they are interchangeable. Four independent studies agree on why: asked for "modern and beautiful", a model returns the statistical average of its training data — default fonts, default palettes, default layout, default motion — instead of decisions made for this business. The tell is a constellation: three or four of these patterns together read as "nobody decided".

- Habr (RU): https://habr.com/ru/articles/1004960/ — flat same-font pages, default Tailwind blue/indigo, `shadow-md`, `transition: all`, no hover states, no depth; fix with recorded anti-generic guardrails, references and a screenshot loop.
- Developers Digest / Adrian Krebs: https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it and https://www.adriankrebs.ch/blog/design-slop/ — 16 measurable tells from a 1,590-page audit (22% heavy, 32% mild, 46% clean; 5–10% false-positive estimate): Inter, lavender, gradients, glows, centered hero, badge above H1, colored card stripes, icon-card rows, 1-2-3 steps, stat banners, emoji nav, all-caps labels, shadcn defaults, glass. The audit names patterns, not fixes: craft deliberately.
- dev.to / James Anderson: https://dev.to/james_anderson_h/the-purple-gradient-problem-why-ai-ui-all-looks-alike-and-how-to-fix-it-3j65 — "vibecode purple", Inter/Roboto, centered hero, identical rounded cards, glass + neon glow, gradient text on a big number, bounce everywhere, nested cards, one radius, untouched shadcn/Tailwind; cure = write the system down, commit to a direction, semantic colour, divergence prompts.
- Technium (RU): https://technium.ru/blog/tutorial/dizajn-sajta-nejrosetyu-bez-nejroslopa/ — every section fading up, generic headlines ("unlock the potential of your business"), template copy; cream + terracotta and SaaS cards are already yesterday's default; fix with five decisions before the prompt (references, two typefaces, 4–6 hex palette from the subject, density/card policy, one own detail) and a default audit.
- Hallmark (Nutlope): https://github.com/Nutlope/hallmark — a three-tier gate system (Floor never ships; Reflex defaults are waivable only with a recorded reason; Finish details are answered), a **fresh-context reviewer** with the last word, the default-plan check ("set aside the page you'd make anyway": split hero, three numbered steps, label/value rows, closing band with a form, dark footer under a huge wordmark, small grey labels, pale ground + one accent — two of those in one plan means the plan is the template), hero built and reviewed cold in isolation, three directions sketched before one is chosen, "a theme is a material, not a plan", "unique is specific, clean is exact not empty, full is the floor" (6–9 sections, each built around something worth looking at).
- Vibecheck: https://www.vibecheck.fail/ — 45+ visual and structural heuristics scored 0–100; tells include hero–stats–FAQ scaffolding, uniform padding, card-grid syndrome, default icon libraries, palette homogeneity, AI copy tells; "ship something that looks like you built it".
- Roast My Landing Page (200 teardowns): https://roastmylandingpage.com/blog/landing-page-roasts/ — half of founders split attention across equal CTAs; only ~1 in 5 put their real differentiator on the page; only ~40% show proof above the fold; ~65% use stock imagery that does not match the story; most pages name the pain but only ~1 in 15 amplify it; CTAs lack context (time, cost, setup); broad multi-persona pages convert worse.
- a1.gallery — https://a1.gallery/blog/best-ai-startup-website-designs-2026 (reported in the December 2026 research pass): the heroes of 178 AI-startup sites measured to a median 60 px heading, 17 px body and 10 px radius, with borders on 47 % of heroes and gradients and shadows on 31 % each. The median is now the average; leaving it is a design decision.
- daily.dev (17 Dec 2026) — https://daily.dev/blog/how-to-make-website-not-look-ai-generated — 1,100 generated pages: a stats row on 29 %, a pill badge on 23 %, dark mode with grey body text on 22 %, two fonts in one headline on 20 %, gradients on 19 %. Removing secondary labels ("let the layout do the explaining") cut the signs by 32 %. A shared `DESIGN.md` made all 25 pages in the test look identical: a contract copied between projects is a template with extra steps.
- SCALR — https://scalr.sg/blog/20-signs-a-website-was-made-by-ai — twenty signs, no data: about three is normal, six to eight read as generated; fix spacing first, on one scale (4, 8, 16, 24, 32, 48, 64). Evidence digest with dates: `best-practices.md` §4.

Precedence: `../SKILL.md` → style spec → this file. Style specs win where they define a deliberate signature (Vitrine's outline buttons, Contour's capsule family, Pulse's documented accent phrase, Raw's and Stage's uppercase display, a style's recorded dark skin). If the user explicitly asks for a listed pattern, do it and note what it costs. The positive system lives in `design-contract.md` and `design-cases.md`; conversion copy rules in `landing-structure.md` and `copy.md`.

## 1. Colour and surfaces

| Tell | Replacement |
|---|---|
| Tailwind defaults as the brand: `indigo-500/600`, `blue-600`, `violet-500/600`, `purple-500` (`#6366f1`, `#4f46e5`, `#3b82f6`, `#2563eb`, `#8b5cf6`, `#7c3aed`, `#a855f7`) | Derive 4–6 hex roles from the subject (brand assets, product, material, place, photos). If blue is right, choose a specific blue and verify it — never the framework default |
| Purple → blue / purple → cyan gradient on buttons, hero, cards | Flat matte fields; if a gradient is truly the subject (light, atmosphere), make it one authored scene, not a system |
| Gradient text, especially on a large number or a key word | Solid ink; emphasis comes from scale, weight, colour change or underline |
| Large coloured glows and coloured box-shadows | Remove; separate with tone, hairlines, spacing or one deliberate floating shadow |
| Glassmorphism / `backdrop-filter` on cards, nav, modals at once | Flat solid surfaces. Glass is allowed on at most one floating control over moving media, with an opaque fallback |
| Permanent dark mode + medium-grey body + low contrast as the "modern" default | Commit to a light paper field or a dark stage for a reason; measure body ≥ 4.5:1, large ≥ 3:1 |
| Cream `#f4f1ea`-ish + terracotta accent as a "safe warm" default (an LLM default too) | Only if the brand/photos truly carry it. Otherwise pick a palette from the subject; the old warm swap in this skill was retired for the same reason |
| Black + acid-green/neon as a "tech" default | Same rule: only with a subject reason; choose a specific dark and accent |
| `shadow-md` plastic cards, shadows on everything, same soft elevation | Matte cards; shadow only for floating layers (dialog, popover, sticky bar); one static card shadow at most |
| One corner radius on everything (buttons, cards, inputs, badges) | A deliberate radius ladder per style: e.g. 2–8 px sharp controls + 20–28 px cards, or pills for controls + 28 px cards; document it in `DESIGN.md` |
| Palette homogeneity: every band is the same field and ink with the accent sprinkled evenly | Give the page a field plan (`art-direction.md`): one dark or tinted chapter, one accent moment; do not alternate two tints every section |
| Nested cards inside cards, card stacks as decoration | Remove the inner container; a photo inside a card is media, not a card |
| Placeholder or non-image visuals (gray box, `placehold.co`, fake dashboard) | Real photo, own render, real UI screenshot or a custom diagram; if missing, mark the gap and resolve it before release |

## 2. Typography

| Tell | Replacement |
|---|---|
| Inter or Roboto everywhere, especially the hero | Onest is the house body face; never the only voice with default weights. Pick a display face with a subject reason (see `design-cases.md` §5) |
| The recycled "tasteful" combo: Space Grotesk / Instrument Serif / Geist as default display | Choose from the curated non-default list or brand type, with a stated reason and script coverage checked (`design-cases.md` §5 says which faces have Cyrillic; `<skill-dir>/scripts/font_coverage.py` verifies a face) |
| Same family at default weights for headings and body, with no typographic idea | Two families: display (H1/H2/giant/price/wordmark) + Onest body/UI. One-family exception only when the brand owns only Onest and scale/weight/wordmark are pushed to extremes (record it) |
| Serif italic accent on one hero word inside an otherwise sans page | Commit to the serif system or drop the italic trick; no single-word italic accent |
| One coloured, highlighted or italic word dropped into an otherwise plain headline as decoration | Stress comes from a line break, scale or a second line at a second size. Pulse's documented accent phrase on ≤3 key headings is a style rule, not a randomly picked word |
| ALL-CAPS headings, tracked-out section labels, tiny uppercase eyebrows, filler meta ("concept · 2026", "01 · Roast") | Sentence case headings; the heading carries the section; functional micro-labels only (form labels, table heads, spec rows). Wordmark may be uppercase |
| Four+ type sizes that are all 14–32 px — no scale contrast | Decide 2–3 display sizes with real jump (e.g. 56–96 px H1 vs 17 px body) and a quiet UI size |
| Letter-spacing on everything / negative tracking on body text | Tracking only at display sizes; body 0; follow `visual-language.md` |

## 3. Layout and components

| Tell | Replacement |
|---|---|
| Centered hero in a generic sans: eyebrow, big centred H1, sub, one CTA in empty space | A composition from `design-cases.md` §4: editorial split, poster type over real media, product-in-frame, ledger, object study. If centered, it must have an axis and a reason |
| Pill badge directly above the H1 ("The platform for…", "AI-powered…") | Remove it; fold the fact into H1/sub or a real usable label |
| Row of 3 (or 6) identical rounded cards: icon on top + heading + two lines | One repeating primitive that belongs to the subject: ledger rows, hairline table, editorial split, image mosaic, colour chapter. Cards only for clickable/independent units, never for three abstract benefits |
| Bento grid without a content reason | Use it only when items genuinely differ in size/importance; otherwise a table, list or asymmetric split |
| Coloured top/left border stripes on cards or callouts | Remove the stripe; use a label, an icon, a hairline or a type change. Monochrome hairlines are fine |
| Numbered "1, 2, 3" step circles / `01 · 02 · 03` sections as a default | Step numbers only if order truly matters; show real deliverables/timelines instead of three identical circles |
| Stat banner row ("10+ years · 500 clients · 99%") as filler | Cut it or put each number where it supports a claim, with a source |
| Four-column link-farm footer with fake social icons | Footer = contacts, real anchors/legal links, copyright, demo note |
| Emoji as icons, bullets, flags, avatars or nav items | Custom inline SVG or one chosen vector set; emoji never appear in UI chrome |
| shadcn/ui or Bootstrap/Tailwind UI defaults dropped in untouched | If a primitive is used, override colour, radius, border, shadow, type and focus ring to the contract tokens — or build the small piece yourself |
| Every section same container + centered heading + subtitle + grid; uniform spacing | Vary composition and density per the composition map; section rhythm from `visual-language.md` §3; no two adjacent sections look like twins. If five sections share one padding value and one skeleton, the page is a template |
| Hero → stat banner → 3 features → FAQ → CTA on every brief ("hero-stat-FAQ scaffolding") | Let the offer decide the blocks (`landing-structure.md` §3). A product page needs price and buy; a studio needs works and process; a clinic needs services and booking. Drop what the business cannot fill honestly |
| A section that is only a heading and a paragraph, or a page that is only photographs / empty decorative frames | Each section has mass: a visual ≥ 360 px tall, 3–4 items across the width, a 3+ row list/table, a working control, or a statement at section size. A head and a paragraph is a head block, never a section |
| Email sign-up band at the end of every page whatever the offer | The closing action is the page's one conversion action: book, buy, send a brief. An email field only when the offer is a newsletter or lead magnet |
| Every section fades/slides up on scroll; bounce or elastic easing on every hover | One signature scene + purposeful micro-interactions; reveals on some blocks only; colour/underline/invert/flip transitions 120–220 ms ease-out; reduced motion honored |
| Default icon-library glyphs (same 24 px outline icons) on every feature | Custom inline SVG or one chosen set restyled to the style's stroke and weight; only where an icon carries meaning |
| A "Submit" click that shows "Thank you" while sending nothing (or swallows errors) | Honest states: demo says plainly that nothing was sent; a real form shows pending, success only on the response, failure with retry and kept values |
| Fake dashboard, fake logo wall, placeholder logo/text | Real product UI or real screenshot; real logo SVG; real client marks only with permission |
| Hover effects on static content; dead links; disabled buttons that explain nothing | Interactive states on controls only; every control works or is labelled "Coming soon"; no `href="#"` |
| Prompt keywords typed or looping in the hero ("Live audio ● Fourier transform ● Fully local"); two display faces fused in one headline; one family in three near-identical weights | One display voice for the whole headline with one real sentence under it; weight contrast a reader can see; no keyword ticker |
| A default-scrollbar finish, a random logo for a tiny tool, a builder's badge in the footer | A wordmark drawn for the brand, controls styled to the tokens (a scrollbar stays visible and operable), no builder badge |
| A `DESIGN.md` copied from another project | A contract written for this subject — a shared design file made every page in one December 2026 test identical |

## 4. Copy tells

| Cliché / AI tell | Fix |
|---|---|
| "Unlock the potential of your business", "Transform your business", "Take it to the next level", "We make your business better", "We deliver excellence" | A concrete promise + mechanism + fact: price, time, place, material, process step. Headline should not survive a competitor's logo swap |
| "Seamless", "cutting-edge", "next-gen", "revolutionary", "game-changer", "empower", "elevate", "supercharge", "robust", "holistic" | Replace with what the product actually does, in the customer's words |
| "Individual approach", "team of professionals", "wide range of services", "high quality", "affordable prices", "fast and high-quality", "modern equipment", "we care about you" | Processes, numbers, names, places, equipment, who does what |
| "In today's world…", "Nowadays…", "Every year…" | Delete the opening; start with the offer |
| "Not just X, but Y", "This isn't X — it's Y", "Not only…, but also…", forced triples, staccato fragments ("Fast. Reliable. Easy.") | Say it once with evidence |
| "From idea to result", "Full cycle", "Turnkey" without a list | Name the scope: "measurement, design, installation and debris removal" |
| "Best prices", "#1 in the city", "market leader", "unique", "innovative" | Remove the superlative; show price, comparison, guarantee or a sourced fact |
| "Leave a request and we will definitely get back to you soon" | "We'll call back within 15 minutes during business hours" (if true) or the honest demo line |
| We-focused hero: "We are a…", "We offer…", "Our company…" | Second person + outcome: what the visitor gets and what happens next. The brand already has the logo |
| A vague short headline that sounds "safe" ("Design that works", "Style, redefined") | Specific beats short: name the product, material, place, price or outcome in the H1 and put the mechanism in the sub-line. Clarity first, then cut |
| Multi-idea sentences, every sentence the same length, flat rhythm | One idea per sentence; follow a concrete claim with its proof ("So what? → Prove it"); vary sentence length |
| Unaddressed objection in the hero ("too expensive", "too complicated", "what if it doesn't fit") | Name it and answer it: an "even if…" clause, a return rule, a duration, a fixed price, or an FAQ entry directly below |
| Pitching the product to a visitor who does not know they have the problem | Match the hero to the traffic's awareness stage (unaware → problem → solution → product → most aware); the ad/search promise tells you which one |
| Exclamation marks, "Hurry up!", "Today only!", fake countdowns | Real conditions and deadlines only; calm tone |
| Lorem ipsum, "Review text", "John Doe", "+7 999 123-45-67" on a real project | Real data or a listed unknown; demo placeholders only in a demo |
| Em-dash chains, bold-every-phrase, emoji in copy (em dashes on every line are ranked with the colored card stripe as a sign of generated text) | Plain punctuation — an em dash where it is the right mark, not as rhythm; one idea per sentence; no emoji |

Copy rules and before/after tables: `copy.md`. Every headline passes the swap test.

## 5. Demo, proof, avatars, footer

- **Never fake a successful action.** A form that shows "Thank you" without sending, a cart that "checks out" without a backend, a booking that claims a slot — all forbidden. Demo controls state plainly what happened and what is not connected.
- **No "DEMO" pill / badge / ribbon / watermark / "Demo data" chip.** A demo is marked with plain fine print: one line in the hero/sub-line and one in the footer legal text, plus plain notes at form/reviews/gallery.
- **Never invent reviews in a real project.** No real reviews → replace with process facts, cases or certificates. In a demo, invented reviews carry plain text "Reviews are fictional for this demo" and either a licensed portrait photo or **no avatar at all** — never initials circles (OK, JD, MB), silhouettes or emoji.
- **Real reviews** use full name, date, source link and the reviewer's photo with permission. No "John D.", "Satisfied customer", "Trusted by thousands".
- **Numbers:** every "10+ years", "2,000 clients", "98%", "4.9/5" needs a source in the brief. No decorative count-up stats.
- **No stock/font credits in the visible footer.** Credits live in `assets/credits.md` and `OFL.txt`.
- **Footer** = contacts, real anchors/legal links, copyright, plain demo note, "Back to top".

## 6. The positive replacement (what to do instead)

1. **Make the decisions first.** `DESIGN.md` per `design-contract.md`: one direction, two references with mechanics, display + body type, 4–6 hex palette from the subject, one layout primitive and composition map, one signature asset, motion budget, default audit. No code before §1–§6 exist.
2. **Set aside the page you would make anyway.** Before planning, write the default plan down (split hero head left/picture right, three numbered steps, label–value rows, closing band with a form, dark footer under a huge wordmark, small grey labels, pale ground + one accent). If the plan uses two of those, start again from the offer and the idea. Sketch **three directions** as far apart as possible, then build one a design lead would fight for.
3. **Rule of One.** One reader, one big idea, one promise, one offer, one primary action. Every section either moves that argument forward or goes.
4. **Commit to one visual idea.** A page needs one thing recognisable at 200 px thumbnail: cropped wordmark, product cutout, route map, object study, editorial colour chapter, framed real UI.
5. **Give every section mass and a different skeleton.** 6–9 sections including hero and footer; each built around something worth looking at (visual, table, working control, statement) — a head and a paragraph is unfinished. No two neighbours share a composition; uniform padding everywhere is a tell.
6. **Use a real type voice.** Display face + Onest; scale contrast; sentence case; wordmark may be loud.
7. **Let the subject supply the palette.** Field, surface, ink, muted, one accent (+ deep chapter); measure pairs; give the page a field plan instead of one flat tint.
8. **Replace card rows with a primitive.** Ledger, hairline table, editorial split, mosaic, colour chapter — repeated 3+ times as the page's signature.
9. **Show the real thing.** Photograph, render, screenshot, diagram, map, material sample; no placeholders, no generic stock handshake.
10. **Use depth sparingly and physically.** Matte surfaces, hairlines, one floating layer; no glows, no gradient chrome; glass at most once.
11. **Motion as punctuation.** One signature scene + control feedback; no universal fade-up, no bounce everywhere.
12. **Write like a person who knows the business.** One concrete fact per claim; second person; clarity first, then cut; answer the strongest objection; no "unlock potential".
13. **Look, compare, fix — twice.** `slop_audit.py` + screenshots at 1440 and 390; compare against the contract and reference mechanics; fix root decisions, not just pixels.

## 7. Gates

Every gate has a tier, so you know whether you may disagree with it (after Hallmark):

- **Floor — never ships.** Contrast, keyboard focus, reduced motion, honest states, real facts, working links, no broken phone layout, no banned AI chrome (demo pill, bracket eyebrow, initials avatar, footer credits, purple gradient, fake proof). No waiver; fix it.
- **Reflex — model default, overridable only on the record.** A pattern from this file may stay only if the brand requires it; write the reason in `DESIGN.md` §2 (or a short code comment next to the token) naming this page's fact. "It looks nice" is not a reason. Three waivers for the same pattern on one page means the design is drifting back to the average.
- **Finish — craft detail, answered not blocking.** Optical spacing, awkward line breaks at 375 px, uneven caption baselines: fix or record why not.
- **Fresh-context reviewer.** After the build, review the rendered page as a stranger who has not read the code or the brief: what is sold, to whom, what to click, what is remembered? It gets the last word; the builder does not get to explain away a confusing screen.

**Automated gates:**
- **Static code:** `<skill-dir>/scripts/template_gate.py <src>` flags demo chrome, bracket eyebrows, initials, footer credits, clichés, default font names, default indigo/violet/blue palette tokens, gradient utilities, glass utilities, colored border stripes, placeholder services, emoji and generic copy.
- **Rendered page:** `<skill-dir>/scripts/slop_audit.py <url>` checks computed typography (display vs body, banned defaults), palette (Tailwind defaults, purple/violet hue), gradient text/decor, glass count, colored glow, colored stripe borders, all-caps headings, centered hero + badge, identical icon-card rows, placeholder images, contrast, emoji, plus notes on hero-fit, section mass, uniform padding, universal reveals and a single shared radius; saves screenshots at 1440 and 390.
- **Script coverage:** `<skill-dir>/scripts/font_coverage.py --require latin,cyrillic "Face"` — a display face without the page's script falls back to the system font mid-word (exit 1).
- **Manual 5-second test:** open the page as a stranger on a 1440×900 screen and a 390×844 phone without scrolling. Can you say what it sells, for whom, why believe it and what to click? Does the H1 + one sentence + the primary action fit the first screen? If not, the hero is not done.
- **Thumbnail test:** look at the 320 px-wide screenshot (or squint/desaturate). Does one shape/idea lead, or is it a grey stack of equal boxes?
- **Default-plan test:** count the canonical defaults in your section plan. Two or more = restart the plan.

## 8. Anti-template gate (run before delivery)

- [ ] `DESIGN.md` exists with §1–§10 filled; default audit has 5 real replacements; default-plan test shows at most one listed default; three directions were considered.
- [ ] No default Tailwind indigo/violet/blue; no purple/violet gradient; no gradient text; no neon/colored glow; no glass on cards.
- [ ] Display + body type roles are distinct (or a documented one-family exception); no Inter/Roboto/Space Grotesk/Instrument Serif/Geist default; no all-caps headings; no serif-italic accent word; no decorative one-word colour trick.
- [ ] Hero is a deliberate composition (not centered default + badge); no badge/pill above H1; H1 + one sentence + primary action fit the first screen at 1440×900 and 390×844.
- [ ] No identical 3-icon-card row; cards only for clickable/independent units; no colored left/top card stripes; no numbered-step filler; no stat banner filler; no four-column link farm; no hero-stat-FAQ skeleton by reflex.
- [ ] 6–9 sections; every section has mass and something worth looking at; at most two neighbours share a skeleton; padding is not one repeated value across the page.
- [ ] Palette comes from the subject, roles measured; accent used at the key moments only; the page has a field plan (one dark/tinted chapter), not one flat tone.
- [ ] One layout primitive repeats; adjacent sections differ in composition; density is intentional.
- [ ] One signature asset is present and visible at thumbnail size; real media/screenshot/render/diagram — no placeholders, fake dashboards or photo-only pages.
- [ ] Motion: one signature scene, purposeful hovers, no fade-up on every section, no bounce everywhere; reduced motion works.
- [ ] Copy passes swap test and Rule of One; specific not safe; second person; no banned phrases; facts with sources; no fake reviews/urgency; longest objection answered; no fake success states.
- [ ] No pill/badge "DEMO" or "Demo data"; plain fine print only; no initials avatars; no stock/font credits in the footer; no email signup at the end unless the offer is a newsletter.
- [ ] `template_gate.py`, `slop_audit.py`, `gate.sh` clean or explained in `DESIGN.md` §2; screenshots reviewed twice at 1440 and 390; 5-second, thumbnail and fresh-context tests passed.
