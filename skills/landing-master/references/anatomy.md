# Anatomy · style Pulse (commercial landing)

This is the block-by-block guide for the Pulse style and the case study behind it (`putilkovoauto.ru`). The Contour style has its own structure, blocks and motion in `styles/contour.md`; Vitrine has `styles/vitrine.md`. The other eleven styles each carry a full Page structure in `styles/<name>.md`; the block jobs and copy formulas below apply to all of them.

A landing is a sequence of decisions, not a list of sections. Each block answers one visitor question and hands them to the next. The strategy brief, landing types, default block order and conversion checklist live in `landing-structure.md`; this file is the detailed recipe for the Pulse style. Default order for a local service:

```text
Header → Hero (+ trust points) → About → Services & prices → Showcase
→ Promotions → Lead form + Reviews → Contacts → Footer
```

Drop a block the business cannot fill honestly; never keep an empty shell. One service? Replace the card grid with a single wide offer + price list. No promotions? Skip the band. No reviews? Show the process or the doctor's experience instead. No gallery? Let the service cards carry the photos.

## 1. Header

**Job:** wayfinding, contact and the primary action without stealing the first screen.

- Transparent over the dark hero, then a solid brand field (or regular glass) after scrolling starts. Drive the state from a sentinel + IntersectionObserver, not a scroll handler.
- Left: wordmark (icon + name; **no descriptor tagline** like "veterinary clinic"). Center: 4–6 anchor links in reading order. Right: phone (tabular), short address, primary CTA button.
- Collapse to a menu trigger only where the real labels stop fitting (test with the longest label, around 43–52 rem for 6 items). Use a native `<dialog>` sheet: logo, close button, the same links at 44 px height, phone + CTA at the bottom; Escape closes, focus returns, scroll lock releases on `close`/`toggle`.
- Every link is a real anchor to a real section id; add `scroll-padding-top` for the sticky header height.
- **Demo marking:** plain fine print only — one quiet line in the hero under the CTA/tagline and one in the footer. No "DEMO" pill, badge, chip or ribbon beside the wordmark; no descriptor replacing it.

## 2. Hero

**Job:** in one screen — what, for whom, where, why trust, what to do.

- **Media layer:** full-bleed photo or muted looping video with a deliberate scrim (directional + bottom gradient in a dark brand tone), or a split where text sits on a solid field. See `art-direction.md` for archetypes.
- **Headline (H1):** a result, not a slogan. Two or three desktop lines. Sentence case; uppercase only as a brand choice (the reference uses 42 px uppercase). One phrase in the accent or on-media accent tint is allowed if it is the core promise.
- **Sub-line:** 1–2 sentences with the concrete mechanics: price known in advance, same-day visit, warranty, 10+ years. Numbers as digits.
- **Action:** one primary CTA (verb + object: "Book an appointment") scrolling/focusing the form. A second quiet link (phone, price section) only if it helps; don't compete.
- **Trust points:** 3 short facts beside or below the CTA — label (what) + one explanatory line (how). The reference stacks them vertically on the right with hairline dividers, right-aligned. On mobile they become a compact 2-col or stacked list under the CTA; never hidden.
- **Height:** `min-height: clamp(38rem, 92svh, 54rem)`, content bottom-anchored on the reference; never bare `100vh`. Header height goes into `scroll-padding-top`.
- **Contrast:** text over media needs a measured scrim (lightest pixel under white text no lighter than `#767676`; for 80 % white no lighter than `#555`) or a stable surface. Check the lightest frame of the video and the poster.
- **Demo label:** one plain fine-print line near the CTA in demos ("Demo landing: clinic, prices and reviews are fictional"), no pill or background.
- **Video control:** a labelled text toggle "Pause" / "Play" with a custom two-bar/play mark on a solid or scrimmed surface in a corner, not a floating round play triangle. See `media-stock.md` §5.

Copy formula for the H1: `[what we do] — [removed main fear]` → "We fix your car today — no overpaying, no waiting" / "Your pet's health — no queues, no extra worry." Sub: `[price known upfront] + [time] + [guarantee/experience] + [proof]`. More formulas and the 5-second test: `landing-structure.md` §4–5.

## 3. Trust points / proof strip

- 3 items maximum in the hero; each is a **label + explanation**, not an icon alone: "Fixed price — agreed before work starts", "Warranty up to 2 years — on every job".
- Facts only: response time, opening hours, house-call radius, warranty, years on the market, number of specialists, own lab, payment methods. Every number must have a source in the brief.
- Optional separate proof strip under the hero if the hero is type-led; same 3-fact rhythm with hairline separators.

## 4. About

**Job:** why this business can be trusted with the job.

- Layout: a large heading with an accent phrase (only if this is one of the 1–3 key headings; otherwise plain) + a short lead; then 2×2 text blocks (icon in a round outline chip, 16–18 px paragraph) or a photo column beside the text. Reference uses four text blocks with icons; the Warm Nose example pairs a photo collage with four points. **No eyebrow** "[ ABOUT THE CLINIC ]" above the heading.
- Content: how work is organized (no queues, one place for everything, parts in stock), what the person gets (plain-language explanation, fixed estimate), and one honest differentiator. Avoid "we are a team of professionals".
- One photo of real people/place (or a consistent stock shot in a demo) beats four decorative icons. Caption or alt says what it is.
- Keep the block on a single continuous field; no cards-in-cards.

## 5. Services & prices

**Job:** let the visitor find their task and its price in seconds.

- **Default: ledger rows, not a card grid.** 5–6 hairline-separated rows on the light field: index or small 4:3 photo · title + 2-line description · `Time` / `Price` columns (tabular) · text action. Rows align on one baseline and read faster than equal boxes. **Rich-card variant (Warm Nose example):** 3 + 2 grid of photo cards with spec rows and a text-action CTA — allowed only when photos carry the decision and it stays the single card group on the page. Never a row of three identical icon-top cards; an incomplete last row is fine.
- **Rich-card anatomy (when used):** 16:10 photo or illustration on a tinted field → title (18–22 px, 500–600) → 2–3 line description in plain words → hairline divider → two spec rows: `Time: from 40 min` and `Price: from $35` (muted label, dark value, tabular numerals) → a text-action CTA (accent-text label with an underline that draws in and a small arrow), not a cloned filled button.
- The action is **real**: "Book a vaccination" scrolls to the form, preselects the service from the shared typed content module, and focuses the form heading/field. "Learn more" is only allowed if a real detail page or dialog exists.
- Small icon chip in the corner (accent tint, custom inline SVG) is optional and only where the icon adds recognition; skip if it means nothing or repeats on every card.
- Price formula: "from $N" when the final price depends on the case; never invent a fixed price. Duration honest to the minute/hour.
- Heading: a claim with, at most, one accent phrase; **no eyebrow** "[ SERVICES & PRICES ]", no descriptor. An optional text link "All services and prices" only if it goes somewhere real. Add a quiet line under the grid: "Can't find the service you need? Send a request — we'll call back and tell you which specialist to see" linking to the form.
- Demo values: Therapy visit from 900 ₽ / 30 min; Vaccination from 1,200 ₽ / 20 min; Dentistry from 2,500 ₽ / 60 min; Surgery from 3,500 ₽ / 2+ hours; Diagnostics from 1,500 ₽ / 40 min.

## 6. Showcase / gallery

**Job:** show the result with the visitor's own eyes (works, patients, objects, interiors).

- Horizontal `scroll-snap` rail of 4:5 or 1:1 photos with rounded corners, caption under each (name + one line). Prev/next 44×44 buttons anchored over the rail edges on desktop; hidden when there is nothing to scroll.
- The rail is keyboard-scrollable and touch-scrollable; buttons scroll by one card and disable at the ends (`disabled` + `aria-disabled`). No auto-play carousel.
- Heading: a short human line ("Results that speak for themselves" — the reference) or a specific one. **No bracket eyebrow** "[ OUR PATIENTS ]"; the heading carries the section.
- Honesty: in a demo, captions are demo data — add a plain fine-print note ("Photos are stock; names and stories are invented for this demo"), no pill. In real projects, use only photos you have rights to and that show real results; a before/after needs matching angle and light.
- Photo crops: identify the subject's face/eyes and keep them inside the 4:5 crop; per-image focus point (`prepare_media.py --focus`). Avoid stock clichés (handshake, arms crossed, white coat on blue).

## 7. Promotions

**Job:** give a reason to act now, honestly.

- 2–3 cards on a tinted band (reference: 3 cards on `#f9f9f9` with the heading "Save on maintenance today"). Each card: small illustration or meaningful icon chip, title with the benefit in numbers ("Oil change — $0", "15% off on your birthday"), 2–3 lines of conditions, action whose verb names the step ("Book an oil change", "Get the discount").
- Actions preselect the matching service/promo in the form, or open the real promo page; promo cards without a real condition do not ship.
- Footnote under the grid: "Ask the front desk for full promotion terms" + plain demo note when applicable.
- No countdown timers, no "only 2 spots left", no invented deadlines.

## 8. Lead form + reviews

**Job:** convert and reassure in the same viewport. Reference layout: accent panel left, reviews card right.

- **Form panel:** solid brand/dark field, radius 28 px, padding 32–40 px, white heading ("Leave a request — we'll call you back and advise") and 2–3 fields per row: name, phone, service `<select>`, optional pet object, consent checkbox, full-width submit. Inputs are transparent with bottom hairline borders on the dark panel and 16 px labels; error text in a light-danger tone that passes contrast on the dark field.
- On light backgrounds use a normal field: label above, 15 px / 500, 44–48 px height, visible border ≥ 3:1, chevron with 16 px inset for selects.
- Columns: 2 on desktop (name/phone, pet/service), single column ≤ 640 px. Submit stays enabled; validation runs on blur and on submit, focuses the first invalid field, keeps values, announces the error count.
- **Reviews card:** white surface, radius 28, heading + rating (tabular) + count + 2–3 short quote rows (name, date, source/link, text). **Never invent reviews in a real project; if there are none, replace the card with "How a visit works" — 3 real steps.** In a demo, invented reviews carry a plain-text note "Reviews are fictional for this demo" (no chip/pill), the rating/count are not dressed as a sourced figure unless labelled demo, and each reviewer has a licensed portrait photo (consistent crop, alt) or no avatar at all. **No initials circles (OK, JD, MB), no silhouettes, no anonymous "John D."** Keep quotes short; no fake star widgets from third parties.
- Details and state logic: `references/forms.md`; proof rules: `landing-structure.md` §5 and `anti-template.md` §§4–5.

## 9. Contacts and footer

**Job:** close with the same promise and make contact trivial.

- Big closing statement with an accent phrase ("Choose a service that values your time, money and car" — reference; Warm Nose example: "Choose a clinic that values your pet").
- Contacts block: large phone (tabular), hours, address with a map link, short travel note ("15 minutes from downtown" only if true), primary CTA "Book an appointment" (opens the form / scrolls to it) and a secondary messenger link only if the account exists.
- Map: an embedded iframe only after consent/click-to-load or lazy-loaded with a reserved aspect ratio and a text address fallback; in offline demos a styled address card with a link is enough. Never a fake map image.
- Bottom row: copyright, privacy/offer links only if the pages exist, plain demo note in demos, "Back to top" link. **No stock/font credits line** ("Stock photos and video — Pexels · Onest font — SIL OFL") — credits live in `assets/credits.md` and `OFL.txt`.
- In demos use a non-working phone placeholder (`+7 000 000-00-00`) and a fictional address labelled demo; no "DEMO" pill in the footer or header.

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

**Palette and type of the reference:** Golos Text 400/500/600; accent `#0564c6` (hover `#1e74cd`), pale accent fill `#f2f7fc`, text `#333`, muted `#707070`, light `#969696`/`#bebebe`, divider `#f3f3f3`, band `#f9f9f9`; radii 20 px cards, 4 px buttons, 3000 px dots; heading scale 42 / 32 / 16; micro-labels 10–11 px uppercase. All text pairs measured pass AA (`#0564c6` on white 5.76, on `#f9f9f9` 5.47, `#707070` on `#f9f9f9` 4.70, white on `#1e74cd` 4.74).

**Do not copy:** the brand name, logo, texts, photos, Tilda scripts, Yandex review widget or the exact "Putilkovo" content. Do copy the mechanics: dark media opening → light scannable proof → price/time cards → photo showcase → honest promos → branded form beside proof → big contact close.

## 11. Minimal content checklist

Before building, a landing needs real answers to (full brief: `landing-structure.md` §2):

- [ ] One audience segment, traffic source + the promise the visitor arrived with (message match), primary conversion action.
- [ ] Name, city, address, hours, phone (or demo placeholders); no descriptor tagline needed.
- [ ] 5 services: name, "from $N", duration, 1–2 sentence description, what is included.
- [ ] 3 trust facts with a source; top 5 objections mapped to blocks/FAQ.
- [ ] 2–3 promotions with conditions (or none).
- [ ] 2–4 real reviews with name + date + source (or none → process block instead); demo reviews labelled and never with initials avatars.
- [ ] 5–6 gallery items with captions and photo rights.
- [ ] Consent wording and privacy link (or plain consent text in demo).
- [ ] Media credits list for `assets/credits.md` (not for the visible footer).
