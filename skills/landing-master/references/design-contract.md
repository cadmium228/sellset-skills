# Design contract (`DESIGN.md`) — decisions before code

For a new landing or substantial redesign, create or update `DESIGN.md` in the project root before writing components or CSS. If the requested output excludes extra files, keep these decisions in working notes. For a local repair, respect the existing direction and skip new planning.

A short contract may group the offer, first screen, design system, page map and behaviour into a few lines. Use the expanded form below when it helps another person implement, review or maintain the page. Omit inapplicable fields. Preserve decisions from the current project and avoid carrying a previous project's identity into an open brief.

Distinguish confirmed facts, working assumptions and missing material. Remove unsupported claims. Ask only if an answer would materially change the design or the action. Record which unresolved items prevent release.

## 1. The template

```markdown
# DESIGN.md — <project / brand>

## 1. Direction
- Audience, source and problem: <who arrived, what was promised, what they need to decide>
- Offer and evidence: <promise, conditions, strongest verifiable fact or asset and source>
- Primary action: <label, destination, what a successful action actually confirms>
- Style: <direction and the specific feature of this subject that justifies it>

## 2. References and alternatives
- Reference, if relevant: <case and a useful mechanic such as a crop, baseline or interaction>
- Open brief: <chosen view, what it makes clear and the decisive trade-off on a phone>
- Existing constraints: <brand choices or requested mechanics to preserve, rights and limits>

## 3. Type system
- Display: <face, weights, where it is used: H1/H2/giant/price/wordmark>
- Body & UI: <face chosen for actual text and controls, loaded weights, fallback stack>
- Hierarchy: <how size, width, weight and spacing distinguish the main decision>
- Script coverage: <actual files for each role, language, figures, punctuation and currency, any gaps>

## 4. Palette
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
- Contrast: <measured pairs with ratios, states and backgrounds still to check>

## 5. Layout primitive & composition map
- First screen: <real subject, H1, explanation, primary action and what stays together on a phone>
- Composition: <which visual relationship carries the idea and where it helps again>
- Page map, in reading order:

| Visitor question | Fact or asset and source | Presentation | Next step |
|---|---|---|---|
| <objection> | <evidence> | <comparison table, crop, interaction, etc.> | <action or follow-up question> |

- Reflow: <what changes on a narrow screen or under text enlargement>
- Stop when the visitor has enough evidence to act. Keep repeated alignment for comparisons.

## 6. Signature asset / detail (the one thing people remember)
<e.g. real product cutouts at 3 scales; a hand-built route map; an oversized wordmark cropped by the hero; a Blender render; a typographic label system.>
How it is made: <own render / licensed photo / inline SVG / canvas / type treatment>.

## 7. Behaviour and motion
- Main action: <where it leads, data sent, confirmation, errors, retry and retained input>
- Motion, if useful: <what change it explains, how to stop it, reduced-motion version>
- Fallbacks: <missing media, slow loads, no JS, unavailable service>

## 8. Copy voice & facts
- Voice: <terms visitors use and what to avoid>
- Claims: <source, relevant date or conditions, any limits on publication>
- Headline: <offer or outcome in the visitor's language>
- Not using: "unlock / elevate / transform your business / seamless / next-gen / individual approach"

## 9. Distinctiveness
- What still identifies this offer if the business name is hidden?
- What could a competitor reuse unchanged? Replace weak evidence, copy or imagery.
- Keep conventional controls and layouts where they help the visitor act or compare.

## 10. Done means
- <the visitor can recognise the offer, inspect the evidence and take the primary action>
- <the important narrow-screen, keyboard, error and fallback states for this page>
- <open dependencies and any material limits on verification>
```

## 2. Worked example for a fictional ceramics studio

```markdown
# DESIGN.md — Clay & Kiln (ceramics atelier, Lisbon)

## 1. Direction
Beginners in Lisbon arriving from a Saturday class listing want to see the schedule and choose a session. A "kiln notebook" pairs the studio's glaze samples with the class timetable. "See classes" moves to the timetable. This draft has no live booking system.

## 2. References and alternatives
- Huts (huts.com) suggests a warm paper field and a deep chapter colour.
- Human Interest (humaninterest.co.nz) suggests letting type set the scale.
- A full-width photograph would show the room but bury the Saturday time. Pair a narrow shelf of glaze samples with the timetable instead. Keep the class time and link together on a phone. The illustrated samples communicate the subject of this fictional draft.

## 3. Type system
- Display: Literata 500 (H1, H2, prices, wordmark); Body & UI: Onest 400/500/650.
- Why: the serif echoes the kiln notebook. This draft has no approved UI font, so it uses the bundled Onest for class labels and times, with a system sans fallback.
- Check the delivered files for Latin letters, Portuguese names and the euro symbol.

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
Measure ink and muted text on paper, white on red and white on the deep field when the final colours are in place.

## 5. Layout primitive & composition map
- A shelf-like baseline ties together the display of finished pieces and the timetable.
- Hero. Lead with "Wheel-thrown ceramics on Saturdays in Lisbon." Place glaze tiles alongside the heading. On a phone keep the date and "See classes" together above the tiles. Disclose the fictional offer in plain text.
- Classes. Show day, duration, age requirement and price together using the fictional timetable in §8. Use a linked class name if there is a separate details view.
- Process. Use the blue chapter for a short sequence of hands, wheel, kiln and finished glaze to explain what a beginner will make.
- Visit. Group directions and hours when supplied. Keep booking unavailable and clearly explained until there is a real channel.

## 6. Signature asset
Use original tile illustrations for the draft. If a licensed process photograph is useful, label it illustrative and record its source. A production portfolio must show work the studio can substantiate.

## 7. Behaviour and motion
- The "See classes" anchor works without scripts. Keep its target clear of the header.
- Booking stays disabled in this demo. The production version needs an agreed destination, confirmation and recovery on failure.
- Optional tile reveal on load. Show the tiles immediately under reduced motion and on script failure. If photos fail, retain captions and the complete timetable.

## 8. Copy voice & facts
- Voice: dry, hands-on, unhurried.
- Fictional brief for this example only. Four-week courses, six wheels, Saturdays 10:00–13:00, age 12+, from €120 per course. Obtain the actual timetable and prices before publishing.
- H1 type: concrete offer + place: "Wheel-thrown ceramics on Saturdays in Lisbon."
- Not using: "unlock creativity", "transform your space", "passionate team".

## 9. Distinctiveness
The glazed samples visualise the class outcome. A generic row of craft icons would lose that information. Keep the familiar timetable because day and price are the criteria that need comparing.

## 10. Done means
- The offer, Saturday schedule and class link remain legible on a phone.
- The link reaches the timetable by keyboard and without JavaScript.
- A visitor can tell this is a fictional offer with no live booking. Real prices, photos and booking are outstanding for public release.
```

## 3. Review the decisions

For open briefs, keep exploratory [comparisons](art-direction.md#compare-open-directions) in working notes. The contract should give the implementer the selected direction and why it works. If the user supplied a design, record its defining relationships and any necessary adaptations. Skip a new concept search for a local change or a controlled experiment.

Use familiar patterns as prompts for review. A split hero and a price table can work together if the split shows the actual product and the table helps compare plan limits. A custom animation is worth removing if it obscures those limits. Try reading the first screen with the brand name covered. Identify the fact, asset or working control that still makes it specific.

Useful questions for a difficult choice:

- What detail can only this business supply?
- What should lead at a glance, including on a phone?
- Could a smaller, simpler interaction show the same result?
- Does an alternative change how the visitor reaches the decision?
- Which uncertainty could most affect the outcome, and what can resolve it?

## 4. Use during delivery

Start with the first useful view. At normal size, aim for the H1, concise explanation and action to fit at 390×844 and 1440×900. Allow wrapping and growth at increased text sizes. Keep the source of truth for tokens and repeated content in the project. Update the contract when material decisions change.

Choose checks according to scope and permissions in `quality.md`. When visual inspection is available, compare the observed view with the contract and the intended mechanics. A cold reading or independent review may reveal a missing fact. Identify the kind of review actually performed. Revisit a check only after a relevant change.

## 5. Contract review

- A visitor can identify the offer, evidence and next action.
- The type, colour, composition and fallback choices are implementable with the available files.
- Each major claim has a source or is explicitly excluded from the release.
- The action's success and failure states reflect what the integration can actually do.
- The report separates observed results, remaining gaps and release blockers.
