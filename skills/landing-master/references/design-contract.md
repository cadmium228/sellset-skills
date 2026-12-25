# Design contract (`DESIGN.md`) — decisions before code

The four slop studies agree on the root cause: AI does not lack skill, it lacks a decision. Without one, every "modern" page converges on the same average. This file turns taste into a small, checkable contract that even a weak model can follow.

**Rule:** for a new landing or a substantial redesign, write `DESIGN.md` in the project root **before** writing components or CSS, and re-read it before every section. For local fixes, leave it alone unless the fix changes a listed decision. If the project cannot take a new file, keep the same headings in the working notes and mirror the palette/type decisions into CSS tokens. This is a working contract read by the agent and the audit scripts, not a report. Write it for this subject and never copy it from another project: in one December 2026 test a shared design file made all 25 generated pages identical — a reused contract is a template with extra steps (`best-practices.md` §4).

If a field cannot be answered from the brief, brand or assets, stop and ask one short question — never fill it with the first default that comes to mind.

## 1. The template

```markdown
# DESIGN.md — <project / brand>

## 1. Direction (one sentence, no adjectives like "modern" or "clean")
<e.g. "Botanical apothecary journal: chalk paper, forest ink, one saffron accent, oversized serif labels.">
- Style and skin: <name from `style-picker.md` · skin> — the gate findings and the single default-plan tick its spec declares: <…>

## 2. References — mechanics, not vibes
- <URL / case name>: take 1) ..., 2) ..., 3) ... (type scale, palette role, layout, motion, asset)
- <URL / case name>: take 1) ..., 2) ..., 3) ...
Deliberately NOT taking: <what you reject from each / the reference brand, copy, assets>
- Three directions sketched (one line each, as far apart as possible): A) ... B) ... C) ...
- Chosen: <A/B/C> because <the one idea that can run the whole page>.

## 3. Type system
- Display: <face, weights, where it is used: H1/H2/giant/price/wordmark>
- Body & UI: Onest (weights ...)
- Why this pair fits the subject: <reason>
- Script coverage checked: Latin / Cyrillic / other (`<skill-dir>/scripts/font_coverage.py --require latin,cyrillic "Face"`)
- Banned here: Inter, Roboto, Space Grotesk, Instrument Serif, Geist, Poppins, Montserrat as defaults; serif-italic accent word; all-caps headings (unless wordmark = concept)

## 4. Palette (4–6 hex values, roles, source, accent rule)
| Token | Hex | Role | Where used |
|---|---|---|---|
| --bg | #... | field | page canvas |
| --surface | #... | raised/flat panel | ... |
| --ink | #... | text | ... |
| --muted | #... | secondary text on --bg | ... |
| --accent | #... | action / highlight | only on: ... |
| --deep | #... | chapter / footer field | ... |
- Palette source: <brand asset, photo, material, place>
- Accent discipline: <e.g. accent only for primary CTA, small marks and one chapter; never body text>
- Contrast measured: <list pairs + ratios, e.g. ink/bg 14.2, accent/bg 5.4, white/accent 5.1>

## 5. Layout primitive & composition map
- Signature primitive: <P1 editorial split / P3 product-in-frame / P4 ledger / P5 colour block / P6 mosaic ...>
- It repeats in: <sections 1, 3, 5>
- Section order & composition (no two adjacent sections the same):
  1. Hero — <composition>
  2. Offer — <composition>
  3. Proof — <composition>
  ...
- Density: <airy editorial / compact product / dense data>
- Cards: only for <clickable SKUs / plans / articles>. Max <one> card group per page. Everything else: rows, table, editorial split, media block.
- Hero fits: at 1440×900 and 390×844 the H1, one sentence and the primary action are visible before scroll; the hero is reviewed cold before any other section is built.
- Section mass: every section is built around something worth looking at (visual ≥ 360 px, 3–4 items, 3+ row list/table, working control, or section-size statement). 6–9 sections including hero and footer; at most two neighbours share a skeleton.

## 6. Signature asset / detail (the one thing people remember)
<e.g. real product cutouts at 3 scales; a hand-built route map; an oversized wordmark cropped by the hero; a Blender render; a typographic label system.>
How it is made: <own render / licensed photo / inline SVG / canvas / type treatment>.

## 7. Motion budget
- Signature scene: <one moment: cutout rise, line-mask scrub, curtain footer, product-in-frame ...>
- Interactions: <hover/press/underline draw ...>
- Off by default: fade-up on every section, bouncing hovers, glow pulses, scroll-jacking
- Reduced motion: <what stops; what stays>

## 8. Copy voice & facts
- Voice: <3 adjectives grounded in the audience, e.g. "dry, precise, quietly confident">
- 3 real facts/proof used: <price/time/place/certificate/review source>
- Headline type: <result + fear removed / concrete offer / audience + outcome / product + promise>
- Not using: "unlock / elevate / transform your business / seamless / next-gen / individual approach"

## 9. Default plan check & default audit (mandatory — write this before coding)
Default plan check — tick the canonical defaults this brief would reach for:
[ ] split hero, head left / picture right  [ ] three numbered steps  [ ] label–value spec rows
[ ] closing band with a form  [ ] dark footer under a huge wordmark  [ ] small grey labels
[ ] pale ground + one accent
If two or more are ticked, stop: that is the template, not a plan. Rebuild the plan from the offer and the chosen direction (the row list above is a thinking aid, keep the ticks in your notes). A canonical default that is also the chosen style's declared signature still counts as a tick: every style spec says which single tick its plan spends and what to avoid so the plan never reaches two.

List what you would normally produce for this brief, then the replacement:
| Default I would reach for | What this page does instead |
|---|---|
| 1. ... | ... |
| 2. ... | ... |
| 3. ... | ... |
| 4. ... | ... |
| 5. ... | ... |

## 10. Done means
- [ ] hero fits 1440×900 and 390×844; cold-read in isolation before other sections
- [ ] pre-emit critique (below) scored and weakest axis fixed
- [ ] slop_audit.py passes (or every finding is explained in §2)
- [ ] template_gate.py passes
- [ ] visual QA: 1440 + 390 screenshots compared with this contract, 2 fix rounds
- [ ] thumbnail test: the signature idea is visible at 320 px wide
- [ ] fresh-context review: a stranger says what is sold, to whom and what to click, and names one memorable thing
```

## 2. Worked example (fictional, non-cliché)

```markdown
# DESIGN.md — Clay & Kiln (ceramics atelier, Lisbon)

## 1. Direction
"Kiln notebook": chalky paper, charcoal ink, iron-oxide red and glaze-blue from the pieces, oversized Literata serif labels and documentary photos of hands, shelves and the kiln.

## 2. References — mechanics, not vibes
- Huts (huts.com): take 1) warm paper field with deep-green chapter, 2) serif display + quiet sans, 3) illustrated/drawn artefacts on cards. Not taking the brand, homes or exact palette.
- Human Interest (humaninterest.co.nz): take 1) typography as the hero rather than a decorative badge, 2) monochrome portrait crop, 3) huge whitespace around small-caps lists. Not taking the 226 px full-name trick verbatim.
- Deliberately NOT taking: any three-icon feature row, placeholder logo, purple/terracotta palette.

## 3. Type system
- Display: Literata 500 (H1, H2, prices, wordmark); Body & UI: Onest 400/500/650.
- Why: a bookish serif for a craft atelier; Onest keeps forms and labels crisp.
- Script coverage: Latin + Cyrillic checked in shipped fonts.

## 4. Palette
| Token | Hex | Role | Where |
|---|---|---|---|
| --bg | #f3f1ea | field | walls of the page |
| --surface | #fbfaf6 | cards/media mats | only product tiles |
| --ink | #1d2320 | text | headings, body |
| --muted | #5b635d | secondary | captions, notes |
| --accent | #9a3f22 | iron-oxide red | primary CTA, price marks, one rule |
| --glaze | #1f5a6b | glaze blue | one chapter + links |
| --deep | #122a26 | kiln green | closing chapter + footer |
Palette source: glaze test tiles and the iron-rich clay in the studio photos.
Accent discipline: red only for the main CTA, prices and small markers; glaze blue for the process chapter and inline links.
Contrast measured: ink/bg 14.8, muted/bg 5.9, white/accent 6.0, white/deep 14.4.

## 5. Layout primitive & composition map
- Signature primitive: P6 image mosaic + P1 editorial split; repeated in hero, classes, process.
- 1 Hero: white sheet top, giant serif "CLAY & KILN" wall, 3 glaze tiles in a row, one real kiln photo bottom-left, outline CTA bottom-right.
- 2 Classes: ledger table (rows) — day, class, duration, price, action. No cards.
- 3 Process: colour chapter in kiln green with 4 artefact photos and short notes.
- 4 Gallery: mosaic 2:3 + 3:4 + 16:9 with captions on one baseline.
- 5 Visit/FAQ: sticky serif heading left, plain details list right; closing visit block is a kiln-green split with address, hours and the booking anchor (not a closing form band).
- Hero fits: 1440×900 and 390×844 show the wordmark, one line and "See classes".
- Section mass: tiles + kiln photo in hero; ledger; kiln chapter with 4 photos; mosaic; visit split.
- Cards: only the 3 class rows are buttons; no decorative cards.
- Density: airy, wide margins, one dense ledger.

## 6. Signature asset
Own photos are not available in this brief → use 5 licensed Pexels photos of hands, kiln and glaze with one colour temperature; build a simple SVG stamp mark "C&K" and a repeating kiln-shelf hairline motif (not a gradient). Later replace with the client's shoot.

## 7. Motion budget
- Signature: hero tiles rise 24 px staggered once; reduced motion → static.
- Interactions: underline draw on links, button fill invert.
- Off: no section-wide fade-up, no bounce, no parallax.

## 8. Copy voice & facts
- Voice: dry, hands-on, unhurried.
- Facts: 4-week courses, 6 wheels, Saturdays 10:00–13:00, 12+ age, price from €120.
- H1 type: concrete offer + place: "Wheel-thrown ceramics on Saturdays in Lisbon."
- Not using: "unlock creativity", "transform your space", "passionate team".

## 9. Default audit
Default plan check: none ticked — the hero is a wordmark wall + glaze tiles (not a split), classes are a ledger (not numbered steps), and the closing chapter is a kiln-green visit block, not a form band.

| Default I would reach for | What this page does instead |
|---|---|
| Centered hero, Inter, terracotta accent | Left editorial split, Literata + Onest, iron-oxide + glaze palette |
| Three icon feature cards | Ledger table for classes + photo chapter for process |
| Purple gradient blobs | Flat paper field + one kiln-green chapter |
| Generic CTA "Book now" with arrow | "Book a wheel seat — €120" + plain text microcopy |
| Every section fades up | One hero stagger + underline/invert hover only |

## 10. Done means
- [ ] hero fits 1440×900 and 390×844; cold-read in isolation
- [ ] pre-emit critique: P4 H4 E4 S4 R4 V3 (weakest V: differs from the last template page in mosaic + ledger + kiln chapter)
- [ ] slop_audit.py / template_gate.py clean
- [ ] 1440 + 390 screenshots reviewed twice
- [ ] thumbnail test: kiln chapter + serif wall recognisable
- [ ] fresh-context review: "ceramics classes on Saturdays, ledger with prices, book a wheel seat"
```

## 3. The default audit method

Before any markup, answer in the contract's §9 table: *"What would a generic AI produce for this exact brief?"* Write five answers. Then write the specific replacement for each. If a replacement is still the kind of thing any site could do ("nice hero image", "clean cards"), replace it again until it names a composition, a face, a hex, an asset or a fact.

Then do the two Hallmark checks that break the average fastest:

1. **Set aside the page you would make anyway.** Write its section plan down. If it uses two of the canonical defaults in §9 (split hero, three numbered steps, label–value rows, closing form band, dark footer under a huge wordmark, small grey labels, pale ground + one accent), the plan is the template — start again from the offer and the chosen idea.
2. **Sketch three directions** as far apart as possible (e.g. a nocturnal editorial catalogue, a daylight spec-sheet ledger, a poster wall cropped by the viewport), pick the one a design lead would fight for, and let its one idea run every section.

Useful prompts to break the average:

- "What does this business own that no competitor owns — a material, a place, a process, a number, a face, a sound?"
- "What would a print designer make with this material?" (poster, catalogue, spec sheet, map, label)
- "If the page had to be recognised from a 200 px thumbnail with the logo covered, what would be recognisable?"
- "Which three things would I normally generate here, and how do I replace each with a specific choice?"

**Pre-emit critique (after the plan, before code):** score the planned page 1–5 on six axes; anything under 3 goes back for a revision.
Philosophy (has an argument, not just a mood) · Hierarchy (survives the squint test) · Execution (would pass the gates first time) · Specificity (could belong to no other product) · Restraint (cut one thing you liked) · Variety (differs from the last page you built on at least three structural axes). Write the lowest axis and the fix in one line.

## 4. How the contract is enforced

- **Before code:** the contract exists; §1–§6 are concrete (hex, font names, primitive, media). No section starts before its row in §5. Build the hero first, in isolation, and review it cold (5-second test, 1440×900 and 390×844 fold, screenshot) before building the rest.
- **During code:** tokens come first (`tokens.css`), every section reads like its §5 row, and no component is imported with its default theme.
- **After code:** run `<skill-dir>/scripts/slop_audit.py <url>` and `<skill-dir>/scripts/template_gate.py <src>`, take screenshots at 1440 and 390, compare with §1–§7 and the reference mechanics, fix, repeat at least twice. Update `DESIGN.md` if a decision changes so the next edit does not undo it.
- **Fresh-context review:** after the build, open the rendered page with no memory of the brief (a new session, another person, or a clean read of the screenshots alone). Ask: what is sold, to whom, why believe it, what to click, what is remembered? The reviewer's verdict wins over the builder's intent; fix the screen, not the explanation.
- **Exception protocol:** a banned pattern is allowed only when the brand itself requires it, and then it is written in §2 as an explicit exception with a reason. "It looks nice" is not a reason. A pattern from `anti-template.md` kept on purpose is a Reflex waiver: name the pattern, the guard evidence and this page's reason in §2 or a code comment.

## 5. Contract lint

- [ ] §1 names a specific mood/material/place — not "modern", "minimal", "premium", "clean".
- [ ] §2 has two references with three concrete mechanics each, explicit non-takes, three sketched directions and the chosen one with a reason.
- [ ] §3 names a display face and Onest body; no banned default; script coverage stated.
- [ ] §4 has 4–6 hex roles, a source and measured contrast pairs; accent has a usage rule.
- [ ] §5 names one primitive, a repeat count, a per-section composition map with no adjacent repeats, hero-fit and section-mass notes; card policy stated.
- [ ] §6 names a signature asset and how it is made.
- [ ] §7 has one scene, interaction list and off-by-default list.
- [ ] §8 has three real facts and a banned-phrase list.
- [ ] §9 default plan uses at most one canonical default; five defaults are listed with concrete replacements.
- [ ] §10 names the hero fit, pre-emit critique and fresh-context review as done conditions.
