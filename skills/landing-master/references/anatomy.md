# Anatomy · style Pulse (commercial landing)

This is the block-by-block guide for the Pulse style and the case study behind it (`putilkovoauto.ru`). The Contour style has its own structure, blocks and motion in `styles/contour.md`; Vitrine has `styles/vitrine.md`. The other eleven styles each carry a full Page structure in `styles/<name>.md`; the block jobs and copy formulas below apply to all of them.

Map each block to a visitor question and a decision. The strategy brief, landing types and checklist live in `landing-structure.md`. This Pulse example illustrates a local service with a broad offer. Keep only the parts justified by the material.

```text
Header → Hero (+ trust points) → About → Services & prices → Showcase
→ Promotions → Lead form + Reviews → Contacts → Footer
```

Drop a block the business cannot fill honestly; never keep an empty shell. One service? Replace the card grid with a single wide offer + price list. No promotions? Skip the band. No reviews? Show the process or the doctor's experience instead. No gallery? Let the service cards carry the photos.

## 1. Header

**Job:** wayfinding, contact and the primary action without stealing the first screen.

- Transparent over the dark hero, then a solid brand field (or regular glass) after scrolling starts. Drive the state from a sentinel + IntersectionObserver, not a scroll handler.
- Keep the wordmark recognizable. Add useful anchors in reading order, verified contact details where relevant and one clear primary action. A short page may need no menu.
- Collapse to a menu trigger only where the real labels stop fitting (test with the longest label, around 43–52 rem for 6 items). Use a native `<dialog>` sheet: logo, close button, the same links at 44 px height, phone + CTA at the bottom; Escape closes, focus returns, scroll lock releases on `close`/`toggle`.
- Every link is a real anchor to a real section id; add `scroll-padding-top` for the sticky header height.
- For fictional projects, identify demo data in visible text on the first screen and beside the action.

## 2. Hero

**Job:** in one screen — what, for whom, where, why trust, what to do.

- **Media layer:** full-bleed photo or muted looping video with a deliberate scrim (directional + bottom gradient in a dark brand tone), or a split where text sits on a solid field. See `art-direction.md` for archetypes.
- **Headline (H1).** Name a specific offer or outcome. Let the text wrap. The reference uses 42 px uppercase. Choose the actual case and scale for the project.
- **Sub-line.** Add the decisive terms, such as pricing, real availability or a verified warranty.
- **Action.** Use an actual channel. "Call the workshop" opens the verified phone number, "Choose a time" reaches an available calendar, and "Request a callback" leads to a working request flow.
- **Trust points.** Use concise supported facts near the decision. The reference stacks them with hairline dividers on the right. Preserve reading order as they move under the mobile CTA.
- **Height:** `min-height: clamp(38rem, 92svh, 54rem)`, content bottom-anchored on the reference; never bare `100vh`. Header height goes into `scroll-padding-top`.
- **Contrast:** text over media needs a measured scrim (lightest pixel under white text no lighter than `#767676`; for 80 % white no lighter than `#555`) or a stable surface. Check the lightest frame of the video and the poster.
- **Demo label:** one plain fine-print line near the CTA in demos ("Demo landing: clinic, prices and reviews are fictional"), no pill or background.
- **Video control:** a labelled text toggle "Pause" / "Play" with a custom two-bar/play mark on a solid or scrimmed surface in a corner, not a floating round play triangle. See `media-stock.md` §5.

One possible H1 pairs a service with its verified terms, e.g. “Car repairs with an itemized estimate before work starts”. Support it with a relevant local fact. See `landing-structure.md` §§4–5 for alternatives.

## 3. Trust points / proof strip

- Pair a clear label with the relevant detail, e.g. “Fixed price — agreed before work starts”. Keep only substantiated facts.
- Facts only: response time, opening hours, house-call radius, warranty, years on the market, number of specialists, own lab, payment methods. Every number must have a source in the brief.
- A type-led hero can place evidence immediately below it. Use hairlines when they help separate comparable information.

## 4. About

**Job:** why this business can be trusted with the job.

- Use a specific heading and a short lead. Pair real photography with the details it supports. The reference uses text blocks with icons. Allow a single detail to lead when it carries the whole argument.
- Content: how work is organized (no queues, one place for everything, parts in stock), what the person gets (plain-language explanation, fixed estimate), and one honest differentiator. Avoid "we are a team of professionals".
- One photo of real people/place (or a consistent stock shot in a demo) beats four decorative icons. Caption or alt says what it is.
- Keep the block on a single continuous field; no cards-in-cards.

## 5. Services & prices

**Job:** let the visitor find their task and its price in seconds.

- **Ledger rows.** Keep titles, price units, duration and actions aligned for quick comparison. A small 4:3 photo can help identify the service. Choose rich photo cards when the images show a difference the visitor needs to assess.
- **Rich-card anatomy (when used):** 16:10 photo or illustration on a tinted field → title (18–22 px, 500–600) → 2–3 line description in plain words → hairline divider → two spec rows: `Time: from 40 min` and `Price: from $35` (muted label, dark value, tabular numerals) → a text-action CTA (accent-text label with an underline that draws in and a small arrow), not a cloned filled button.
- Preserve the selected service on the way to the form or booking system where supported. Name the actual operation, e.g. "Choose vaccination time" for a calendar. A detail link needs a working destination.
- Small icon chip in the corner (accent tint, custom inline SVG) is optional and only where the icon adds recognition; skip if it means nothing or repeats on every card.
- Use "from" only with a verified minimum. For variable costs explain how the amount is determined. Give durations only when supported.
- Name the decision, e.g. "Services and prices". Include a route for someone unsure which service they need when a genuine advice channel exists.

## 6. Showcase / gallery

**Job:** show the result with the visitor's own eyes (works, patients, objects, interiors).

- Horizontal `scroll-snap` rail of 4:5 or 1:1 photos with rounded corners, caption under each (name + one line). Prev/next 44×44 buttons anchored over the rail edges on desktop; hidden when there is nothing to scroll.
- The rail is keyboard-scrollable and touch-scrollable; buttons scroll by one card and disable at the ends (`disabled` + `aria-disabled`). No auto-play carousel.
- Heading: a short human line ("Results that speak for themselves" — the reference) or a specific one. **No bracket eyebrow** "[ OUR PATIENTS ]"; the heading carries the section.
- Honesty: in a demo, captions are demo data — add a plain fine-print note ("Photos are stock; names and stories are invented for this demo"), no pill. In real projects, use only photos you have rights to and that show real results; a before/after needs matching angle and light.
- Photo crops: identify the subject's face/eyes and keep them inside the 4:5 crop; per-image focus point (`prepare_media.py --focus`). Avoid stock clichés (handshake, arms crossed, white coat on blue).

## 7. Promotions

**Job:** give a reason to act now, honestly.

- Explain the benefit with real conditions and an action that names the next step. A lone offer can sit by the relevant price. The reference groups promotions on a `#f9f9f9` field.
- Actions preselect the matching service/promo in the form, or open the real promo page; promo cards without a real condition do not ship.
- Include eligibility, dates and exclusions near the offer, with a real link to full terms if available. Mark fictional conditions in demos.
- No countdown timers, no "only 2 spots left", no invented deadlines.

## 8. Lead form + reviews

**Job:** convert and reassure in the same viewport. Reference layout: accent panel left, reviews card right.

- **Action panel.** Use a verified contact link or calendar when it completes the next step directly. For a callback, ask for the phone number and any details needed for routing. A dark panel can use a 28 px radius, 32–40 px padding, visible labels and high-contrast error text. Adapt spacing for narrow screens.
- On light backgrounds use a normal field: label above, 15 px / 500, 44–48 px height, visible border ≥ 3:1, chevron with 16 px inset for selects.
- Keep fields in a clear reading order. Validate on blur and submit, focus the first invalid field, preserve values on failure and announce progress. Confirm only the actual accepted operation. For an explicit demo, disable the entire fieldset until the local handler is attached and explain the limitation.
- **Reviews.** Use real, permitted quotes with dates and sources. Display rating and count only when verified. When no reviews exist, use supported process details or remove the panel. Clearly mark invented reviews in fictional projects. Choose a licensed portrait with permission or omit avatars.
- See `forms.md` for integration, consent and fallback details, and `landing-structure.md` §5 for proof.

## 9. Contacts and footer

**Job:** close with the same promise and make contact trivial.

- Close with a useful reminder of the deciding terms when the page warrants it.
- Contacts can include a verified phone, hours and directions. Match the final CTA to the active channel and the actual result.
- Preserve a readable address even when a map fails. Use external maps only where permitted, following applicable consent requirements. Reserve the embed area to avoid layout shift.
- Use real legal links. Record credits in `assets/credits.md`, keep font licence files and respect visible attribution terms.
- In a fictional example mark the contact details as demo text. Avoid active links to invented destinations.

## 10. Case study: putilkovoauto.ru

What the reference does (observed at 1440 and 390):

| Block | Observed design decision | Why it works | Transferable? |
|---|---|---|---|
| Header | Fixed; transparent over hero; turns solid blue `#0564c6` on scroll; wordmark, 6 anchors, phone + address, blue CTA | Navigation never leaves the viewport; the blue bar keeps contrast on light sections | Yes |
| Hero | Full-bleed dark photo, black overlay; white 42 px uppercase H1 bottom-left; 18 px sub; solid blue 4 px-radius CTA; three right-aligned trust facts stacked with hairlines | Offer + risk removal + one action; the right column answers "why trust you" beside the button | Yes |
| About | Eyebrow "[ ABOUT THE SERVICE ]" (reference device — **do not copy**), 2-column paragraphs, 4 blocks with outline circle icons | Specific facts in plain language; no stock "mission" | Facts yes, eyebrow no |
| Services | 3 + 2 grid of white 20 px-radius cards; 3D part renders on a blue ellipse; title, description, divider, "Time / Price" rows, pale-blue 4 px "LEARN MORE" button | Price and duration are scannable; the grid mirrors the visitor's task list | Yes; photo instead of 3D render is fine |
| Works | Full-width photo carousel, rounded 20 px, white square arrows, 6 slides | Real photos are the strongest proof | Yes |
| Promotions | Light band `#f9f9f9`, heading with blue phrase, 3 white cards with object renders, tinted buttons, conditions footnote | A reason to act without fake urgency | Yes |
| Form | Solid blue panel radius 20, white 32 px heading, transparent underline fields, consent checkbox, pale submit; service and car model selects | Form looks like a brand surface, not a plugin | Yes |
| Reviews | White card beside the form: rating 4.9, stars, count, quotes, link to Yandex Maps | Social proof at the exact decision point | Yes (real source only) |
| Footer | Huge statement with blue phrases, big phone, hours, address, blue CTA with paper-plane icon, legal links | Ends on the same promise and repeats contact | Yes |

**Palette and type of the reference:** Golos Text 400/500/600; accent `#0564c6` (hover `#1e74cd`), pale accent fill `#f2f7fc`, text `#333`, muted `#707070`, light `#969696`/`#bebebe`, divider `#f3f3f3`, band `#f9f9f9`; radii 20 px cards, 4 px buttons, 3000 px dots; heading scale 42 / 32 / 16; micro-labels 10–11 px uppercase. Selected measured pairs (`#0564c6` on white 5.76, on `#f9f9f9` 5.47, `#707070` on `#f9f9f9` 4.70, white on `#1e74cd` 4.74). Check all actual text and control pairs in context. Samples of light grey are decorative only unless their final contrast passes.

**Do not copy:** the brand name, logo, texts, photos, Tilda scripts, Yandex review widget or the exact "Putilkovo" content. Do copy the mechanics: dark media opening → light scannable proof → price/time cards → photo showcase → honest promos → branded form beside proof → big contact close.

## 11. Minimal content checklist

Use only applicable items. The full brief lives in `landing-structure.md` §2.

- [ ] Audience, traffic promise if known, primary action, confirmation and recovery.
- [ ] Verified local details and a reachable contact route for a real business.
- [ ] Service scope, available prices or calculation method, known duration and relevant terms.
- [ ] Evidence with sources beside the decision it supports.
- [ ] Promotions, reviews or gallery only when genuine material is available. Label any requested fictional example clearly.
- [ ] Necessary notices, consent decisions and working links as applicable.
- [ ] Rights, source records and required attribution for every asset.
