# Recognizing generic design

Use the patterns below to find decisions worth revisiting. Compare the page with the brief, the real material and the user’s task. A common pattern can be exactly right for comparing plans or completing an order. The sources describe different samples and opinions. Treat counts as context, not a scoring formula.

- Habr (RU): https://habr.com/ru/articles/1004960/ — flat same-font pages, default Tailwind blue/indigo, `shadow-md`, `transition: all`, no hover states, no depth; fix with recorded anti-generic guardrails, references and a screenshot loop.
- Developers Digest / Adrian Krebs: https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it and https://www.adriankrebs.ch/blog/design-slop/ — 16 measurable tells from a 1,590-page audit (22% heavy, 32% mild, 46% clean; 5–10% false-positive estimate): Inter, lavender, gradients, glows, centered hero, badge above H1, colored card stripes, icon-card rows, 1-2-3 steps, stat banners, emoji nav, all-caps labels, shadcn defaults, glass. The audit names patterns, not fixes: craft deliberately.
- dev.to / James Anderson: https://dev.to/james_anderson_h/the-purple-gradient-problem-why-ai-ui-all-looks-alike-and-how-to-fix-it-3j65 — "vibecode purple", Inter/Roboto, centered hero, identical rounded cards, glass + neon glow, gradient text on a big number, bounce everywhere, nested cards, one radius, untouched shadcn/Tailwind; cure = write the system down, commit to a direction, semantic colour, divergence prompts.
- Technium (RU): https://technium.ru/blog/tutorial/dizajn-sajta-nejrosetyu-bez-nejroslopa/ — every section fading up, generic headlines ("unlock the potential of your business"), template copy; cream + terracotta and SaaS cards are already yesterday's default; fix with five decisions before the prompt (references, two typefaces, 4–6 hex palette from the subject, density/card policy, one own detail) and a default audit.
- Hallmark (Nutlope) — https://github.com/Nutlope/hallmark — separates basic quality from common habits and fine details. Its suggested section counts and default-plan thresholds are optional prompts for reflection.
- Vibecheck: https://www.vibecheck.fail/ — 45+ visual and structural heuristics scored 0–100; tells include hero–stats–FAQ scaffolding, uniform padding, card-grid syndrome, default icon libraries, palette homogeneity, AI copy tells; "ship something that looks like you built it".
- Roast My Landing Page (200 teardowns): https://roastmylandingpage.com/blog/landing-page-roasts/ — half of founders split attention across equal CTAs; only ~1 in 5 put their real differentiator on the page; only ~40% show proof above the fold; ~65% use stock imagery that does not match the story; most pages name the pain but only ~1 in 15 amplify it; CTAs lack context (time, cost, setup); broad multi-persona pages convert worse.
- a1.gallery — https://a1.gallery/blog/best-ai-startup-website-designs-2026 (reported in the December 2026 research pass): the heroes of 178 AI-startup sites measured to a median 60 px heading, 17 px body and 10 px radius, with borders on 47 % of heroes and gradients and shadows on 31 % each. The median is now the average; leaving it is a design decision.
- daily.dev (17 Dec 2026) — https://daily.dev/blog/how-to-make-website-not-look-ai-generated — 1,100 generated pages: a stats row on 29 %, a pill badge on 23 %, dark mode with grey body text on 22 %, two fonts in one headline on 20 %, gradients on 19 %. Removing secondary labels ("let the layout do the explaining") cut the signs by 32 %. A shared `DESIGN.md` made all 25 pages in the test look identical: a contract copied between projects is a template with extra steps.
- SCALR — https://scalr.sg/blog/20-signs-a-website-was-made-by-ai — twenty signs, no data: about three is normal, six to eight read as generated; fix spacing first, on one scale (4, 8, 16, 24, 32, 48, 64). Evidence digest with dates: `best-practices.md` §4.

Use [the main instructions](../SKILL.md) for scope and priority. The tables below offer replacements for unintentional defaults. Retain a brand treatment or a familiar control when it improves recognition, understanding or accessibility. See [design-contract.md](design-contract.md), [design-cases.md](design-cases.md) and [landing-structure.md](landing-structure.md).

## 1. Colour and surfaces

| Tell | Replacement |
|---|---|
| Tailwind defaults as the brand: `indigo-500/600`, `blue-600`, `violet-500/600`, `purple-500` (`#6366f1`, `#4f46e5`, `#3b82f6`, `#2563eb`, `#8b5cf6`, `#7c3aed`, `#a855f7`) | Derive 4–6 hex roles from the subject (brand assets, product, material, place, photos). If blue is right, choose a specific blue and verify it — never the framework default |
| Purple → blue / purple → cyan gradient on buttons, hero, cards | Flat matte fields; if a gradient is truly the subject (light, atmosphere), make it one authored scene, not a system |
| Gradient text, especially on a large number or a key word | Solid ink; emphasis comes from scale, weight, colour change or underline |
| Large coloured glows and coloured box-shadows | Remove; separate with tone, hairlines, spacing or one deliberate floating shadow |
| Glassmorphism across cards, nav and modals, or floating circular buttons on dark blur over media | Use flat solid surfaces. Integrate controls into the header or media layout. Keep buttons and tooltips free of backdrop blur |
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
| A default kit font applied without checking the brand | Keep approved typography. Choose by script and role. Test the actual text and the production file. Onest is an available fallback. |
| The recycled "tasteful" combo: Space Grotesk / Instrument Serif / Geist as default display | Choose by purpose, then [check the actual font file](quality.md#local-font-coverage) against the text. See [design-cases.md](design-cases.md) §5 for examples. |
| Same family at near-identical weights and sizes | Establish hierarchy using scale, weight, spacing and line length within the family, or add a display voice that fits the product and language. |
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
| An empty frame, decorative photo or paragraph that adds no information | Answer the next question with a specific fact, useful comparison, image or control. Merge redundant sections. |
| Email sign-up band at the end of every page whatever the offer | The closing action is the page's one conversion action: book, buy, send a brief. An email field only when the offer is a newsletter or lead magnet |
| Repeated entrances that delay reading | Start with visible content. Add movement when it explains a change, highlights a detail or confirms an action. |
| Default icon-library glyphs (same 24 px outline icons) on every feature | Custom inline SVG or one chosen set restyled to the style's stroke and weight; only where an icon carries meaning |
| A "Submit" click that shows "Thank you" while sending nothing (or swallows errors) | Honest states: demo says plainly that nothing was sent; a real form shows pending, success only on the response, failure with retry and kept values |
| Fake dashboard, fake logo wall, placeholder logo/text | Real product UI or real screenshot; real logo SVG; real client marks only with permission |
| Hover effects on static content; dead links; disabled buttons that explain nothing | Interactive states on controls only; every control works or is labelled "Coming soon"; no `href="#"` |
| Prompt keywords typed or looping in the hero ("Live audio ● Fourier transform ● Fully local"); two display faces fused in one headline; one family in three near-identical weights | One display voice for the whole headline with one real sentence under it; weight contrast a reader can see; no keyword ticker |
| A default-scrollbar finish, a random logo for a tiny tool, a builder's badge in the footer | Use the approved logo or the verified name in plain text. Draw a new mark only for a branding brief. Style controls with project tokens, keep the scrollbar operable and omit the builder badge |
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
- **Real reviews** preserve the source, wording and permitted attribution. Respect the reviewer’s chosen display name and privacy. Use portraits only with permission.
- **Numbers:** every "10+ years", "2,000 clients", "98%", "4.9/5" needs a source in the brief. No decorative count-up stats.
- Record stock and font provenance in `assets/credits.md` and preserve licence files. Include visible attribution where required.
- **Footer** = contacts, real anchors/legal links, copyright, plain demo note, "Back to top".

## 6. Alternatives grounded in the offer

1. Start with the visitor’s next decision. For an urgent repair, show availability and the actual contact path. For a newsletter, show a representative passage before asking for trust.
2. Put proof in the composition. Demonstrate one real input and output, align comparable costs in a table or show the same part before and after repair. For a text-led page a quote, calculation or original excerpt can be the defining detail.
3. Keep one visual relationship across layouts. A price stays with its unit and inclusions. An option stays with the preview it changes. Let unsupported decoration fall away first.
4. Use the swap test. If another company could reuse the page by changing the name, choose a more specific fact or interaction. Preserve familiar controls where familiarity helps.
5. Treat density as a function of the decision. A one-field signup can finish quickly. A complex offer can earn space for process, limits, terms and proof.

## 7. Interpreting findings

- **Release blockers.** An inaccessible essential control, broken primary action, unintended data submission, fabricated evidence, missing mandatory information or unresolved public placeholder must be fixed before release.
- **REVIEW.** Inspect the actual location and user impact. A detected placeholder may be quoted code. An apparent missing action may be a selector mismatch. Report unresolved behavior accurately.
- **STYLE.** Common colors, fonts, repeated shapes, letter case and clichés are prompts for judgment. Keep intentional brand choices and improve weak copy with verified facts. No quota applies.
- **Finish.** Consider line wrapping, spacing and optical alignment at the sizes that matter for the change.

## 8. Optional checks

Select the relevant check under the host verification policy. Commands below show paths relative to the skill directory. Run from the project root with absolute script paths, the actual source directory and an authorised preview URL.

| Purpose | Command |
|---|---|
| Markup and copy, including English and Russian patterns | `python scripts/template_gate.py src` |
| Additional CSS, links and code patterns with Bash and ripgrep | `bash scripts/gate.sh src` |
| Rendered geometry, style and contrast on two widths | `python scripts/slop_audit.py http://127.0.0.1:3000 --cta-selector "main .hero .book"` |

The selector is optional. Use a stable control or `data-primary-cta` on the intended action when automatic inference is ambiguous. Use `data-hero-lead` inside the opening block to include the supporting text. Read [the audit limits](quality.md#optional-tools) for guidance on hidden elements and fragment targets. A geometric fit cannot prove clickability. Inspect skipped contrast pairs and text over media separately. Exit 0 means no REVIEW findings in the inspected scope, 1 means inspection needed and 2 indicates a usage or runtime error. STYLE alone does not change the exit status.

If first-impression feedback is available, ask what the visitor understood, believed and wanted to do. Keep external feedback distinct from a self-review. Follow [quality.md](quality.md) for evidence limits.
