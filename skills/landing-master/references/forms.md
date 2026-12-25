# Lead forms

A landing form has one job: take a name and a way to reply, with as little friction as honesty allows. Treat every state as part of the design.

## 1. Fields

| Field | Type | Rules |
|---|---|---|
| Name | `text`, `autocomplete="name"` | required, trim, 2–60 chars; no strict regex on names |
| Phone | `tel`, `inputmode="tel"`, `autocomplete="tel"` | required; light locale-appropriate mask or digits-only; validate on submit/blur, not per keystroke |
| Service | `<select>` | options from the real service list + "Not sure — I need advice"; preselected by card CTAs |
| Pet / object (optional) | `<select>` or text | only when it changes the call: Cat / Dog / Other |
| Comment (optional) | `<textarea>` | 2 rows, grows; never required |
| Consent | `<input type="checkbox">` | required; label text is the consent; no fake link to a missing policy page |

- Label above the field, `for`/`id` bound, 15 px / 500; placeholders are examples only ("Anna", "+7 999 123-45-67") — never label substitutes.
- Input font ≥ 16 px (prevents iOS zoom); height 44–48 px; textarea grows; `spellcheck="false"` not needed for names.
- Native `<select>` kept for keyboard/screen-reader behaviour; `appearance: none` + a custom inline SVG chevron in a wrapper at `inset-inline-end: 1rem`, text padding `padding-inline: 1rem 3rem` (chevron outer edge ≥ 16 px from the border). Not a default icon-kit glyph on every field.
- On a dark/brand panel inputs are transparent with a 1 px bottom border in `rgb(255 255 255 / .45)` (≥ 3:1 on `--brand-deep`), labels `rgb(255 255 255 / .78)` at 15 px. Error text uses a light danger tone that passes 4.5:1 on the panel (e.g. `#ffb4ab`).
- On light fields keep a visible border (`--field-border`, ≥ 3:1), radius 10 px, white surface.

## 2. Phone field

Keep it forgiving: accept digits, spaces, parentheses, dashes and a leading `+`; never block paste or delete the country code silently. For an international audience, skip auto-formatting and validate a 7–15 digit range; for a single-market landing, use a light local mask that formats the national number.

```ts
// Locale-neutral baseline: keep digits and a leading plus, validate E.164-ish length.
export function normalizePhone(value: string) {
  return value.replace(/[^\d+]/g, "").replace(/(?!^)\+/g, "").slice(0, 16);
}
export function isValidPhone(value: string) {
  const digits = value.replace(/\D/g, "");
  return digits.length >= 7 && digits.length <= 15;
}
```

- If you add a local mask (for example `+7 999 123-45-67` or `+1 (555) 123-4567`), format on `input` and update the error only on `blur` or submit. If formatting moves the caret, place it at the end — simpler and predictable.
- Show the expected format in the placeholder or helper text; never accept a formatted-looking value that fails validation silently.

## 3. Validation and errors

- Validate on **blur** for touched fields and on **submit** for everything. Never scold per keystroke.
- Error presentation: field border turns `--danger`, message under the field in 13 px with a small alert icon, `aria-invalid="true"` and `aria-describedby` pointing at the message id. Reserve `min-height: 1lh` for the message line so the layout does not jump.
- On submit: validate all; if invalid, focus the first invalid field (or an error summary at the top of the form for 3+ errors), announce the count in a polite live region (`role="status"`), and keep every entered value.
- Messages say what to do: "Enter your name so we know how to address you", "Enter a phone number like +7 999 123-45-67", "Tick the consent box so we can contact you." No "Error!" and no blame.
- Disable double-submit only while pending; the button label stays, a spinner appears next to it, `aria-busy="true"`.

## 4. Success states — honest

- **Real backend:** submit via `fetch` or a server action/route; validate again on the server (never trust the client), rate-limit and add a honeypot or captcha only if spam is real; on success replace the form with a confirmation panel (`role="status"`): "Request sent. We'll call back within 15 minutes during business hours." Clear the form only now. On network/server error show a message with a "Try again" button, keep values, never claim success. Link to a real privacy policy if one exists; do not add a fake link.
- **No backend (static demo):** do not call `fetch`, do not fake a request. After valid submit show a demo panel: "Check passed. This is a demo: nothing was sent or stored." with a button "Fill in again". A plain fine-print note near the form already says the form is a demo (no pill/chip). `preventDefault()` is the only network behaviour.
- Never store entered personal data in `localStorage`; nothing sensitive in the URL.
- **Framework wiring (react-hook-form + zod or the project's form layer):** typed schema; `mode: "onBlur"`; errors mapped to `aria-invalid`/`aria-describedby`; `isSubmitting` drives the pending state; the success panel gets focus; the typed `content` module feeds the select options and the "Selected: …" live status. See `stack.md` and `recipes.md` §7.

## 5. Service preselection from cards

Each service card action is a real control. In a framework project the service list, card CTAs, select options and success copy come from one typed content module; the card and the form either live in one client island, or the card sets a typed value/URL param and focuses the form.

```tsx
// content/landing.ts — single source of truth
export const services = [
  { slug: "vaccination", title: "Vaccination", cta: "Book a vaccination" },
  // …
] as const;
```

```tsx
// client handler (concept)
function bookService(slug: string) {
  selectService(slug);                         // form state / select value
  lenis?.scrollTo("#booking", { offset: -headerHeight });
  formHeadingRef.current?.focus({ preventScroll: true });
  setStatus(`Selected: ${titleOf(slug)}`);      // role="status" live region
}
```

- Values must match exactly (typed slugs in content; display titles from the same module). One source of truth prevents "Vaccination" in the card and "Vaccines" in the select.
- Announce the change for screen-reader users via a polite live region or the visually hidden text in the heading area.
- Promo actions preselect too (map promo → service or "Other" + note). Telegram/messenger links are plain `<a href="https://t.me/…">` with `rel="noopener"` only if the account exists.
- For plain JavaScript, set the service `<select>` value to the matching slug, scroll the booking section into view, focus its heading and announce the selected service. In a framework, keep preselection in shared state backed by the typed content module rather than duplicating DOM wiring.

## 6. Layout

- Form panel: 2 columns on desktop (name / phone, service / object), checkbox and submit full width; single column under 40 rem. Gap 16–20 px; padding 28–40 px.
- The heading inside the panel: 28–36 px, 600, white, 2–3 lines; a short sub-line under it if it adds a fact (response time, hours).
- Checkbox: 20×20 visual with 44 px hit row; label 14–15 px, wraps to 2–3 lines.
- Submit: full width on mobile, `min-height: 52px`, primary or high-contrast light fill on dark panels. Hover and focus visible on the dark surface (focus ring in white or light accent if the panel is dark).

## 7. Keyboard and screen reader

- Tab order follows the visual order: name → phone → service → object → checkbox → submit.
- Enter in a text field submits the form; errors are reachable and announced.
- Success/failure panel receives focus (`tabindex="-1"`) or is announced via `role="status"`; focus never falls to `<body>`.
- Labels, `aria-describedby`, `aria-invalid`, `aria-busy`, `disabled` are native and correct; no `role="form"` needed.

## 8. Test matrix

1. Empty submit → errors on name, phone, consent; first invalid focused; nothing lost.
2. Bad phone `12345` → cannot submit; message shown after blur/submit.
3. Valid fill + unchecked consent → only consent error, focus on checkbox.
4. Valid fill → demo panel (or pending → server success with real backend); button busy state; no double submit.
5. Card "Book a vaccination" on Vaccination → form scrolled into view, select shows Vaccination, focus on heading; then Enter-path through the form works.
6. Reload after success → form is clean; nothing personal stored.
7. Keyboard-only and 320 px width: every field and the submit reachable, errors visible.
