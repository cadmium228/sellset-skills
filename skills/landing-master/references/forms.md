# Lead forms

Start with the action, the channel that can complete it and the confirmation the page can observe. Use the project’s existing form layer. A working contact link can be the entire action.

## 1. Fields

| Visitor intent | Minimum information and control | What counts as success |
|---|---|---|
| Subscribe | Labelled `type="email" autocomplete="email"`, plus any applicable notice or consent | The provider confirms the subscription. For double opt-in, prompt the reader to check their inbox until confirmed. |
| Request a callback | `type="tel" inputmode="tel" autocomplete="tel"`. Add name or service only when needed for routing. | The service accepts the request. A promised return call or appointment is a separate event. |
| Book externally | Direct link to the verified calendar, preselecting a service if supported | A click is a handoff. Only a booking confirmation establishes a reserved slot. |
| Request a quote | One usable reply channel and the inputs needed to scope the estimate | The service acknowledges receipt. Show a price only when a real quote is available. |

Use `autocomplete="name"` for a name when needed. Respect single-character names and different scripts. A service select may offer "I need advice" when someone can actually advise. Ask about a pet, object or project detail only when it changes the response.

Use approved notices and the project's applicable privacy requirements. When consent is required, use a separate, labelled, initially unchecked control for its specific purpose. Optional marketing stays independent of a service request. Flag missing required disclosures or uncertainty for the project owner. Never link to an absent policy.

- Label above the field, `for`/`id` bound, 15 px / 500; placeholders are examples only ("Anna", "+7 999 123-45-67") — never label substitutes.
- Input font ≥ 16 px (prevents iOS zoom); height 44–48 px; textarea grows; `spellcheck="false"` not needed for names.
- Native `<select>` kept for keyboard/screen-reader behaviour; `appearance: none` + a custom inline SVG chevron in a wrapper at `inset-inline-end: 1rem`, text padding `padding-inline: 1rem 3rem` (chevron outer edge ≥ 16 px from the border). Not a default icon-kit glyph on every field.
- On a dark/brand panel inputs are transparent with a 1 px bottom border in `rgb(255 255 255 / .45)` (≥ 3:1 on `--brand-deep`), labels `rgb(255 255 255 / .78)` at 15 px. Error text uses a light danger tone that passes 4.5:1 on the panel (e.g. `#ffb4ab`).
- On light fields keep a visible border (`--field-border`, ≥ 3:1), radius 10 px, white surface.

## 2. Phone field

Accept common separators and a leading `+`. Preserve the raw value while editing, including pasted country codes. Validate according to the supported markets and the service contract. The example below is a coarse input check for a service accepting 7–15 digits, without extensions. It cannot establish that a number exists.

```ts
export function normalizePhone(value: string) {
  return value.trim().replace(/[\s().-]/g, "");
}
export function isValidPhone(value: string) {
  return /^\+?\d{7,15}$/.test(normalizePhone(value));
}
```

- If the project uses a local mask, preserve the caret during edits and allow paste. Update feedback on blur or submit.
- Show the expected format in the placeholder or helper text; never accept a formatted-looking value that fails validation silently.

## 3. Validation and errors

- Validate on **blur** for touched fields and on **submit** for everything. Never scold per keystroke.
- Error presentation: field border turns `--danger`, message under the field in 13 px with a small alert icon, `aria-invalid="true"` and `aria-describedby` pointing at the message id. Reserve `min-height: 1lh` for the message line so the layout does not jump.
- On submit: validate all; if invalid, focus the first invalid field (or an error summary at the top of the form for 3+ errors), announce the count in a polite live region (`role="status"`), and keep every entered value.
- Give a correction that fits the field, e.g. "Include the country code" when the service needs one. Clear the message when corrected.
- Block duplicate submissions while pending, retain the button label and show progress. If the form uses `aria-busy`, keep the live status outside that busy region. On timeout use the uncertain-outcome path below.

## 4. Confirmed outcomes and demos

- **Real integration.** POST to the existing server action or endpoint and validate there. Match confirmations and errors to the submitted values. Preserve later edits if the fields stay editable. Never clear the form or announce a booking based on a generic HTTP success alone.
- **Unconfirmed outcome.** A timeout or disconnect can happen after acceptance. Offer a real status check or support channel. Retry an uncertain write only when the service documents safe replay. Reuse the same operation key and payload when required. Keep edited values for a separate submission after resolving the first.
- **No handler for a real site.** Prefer a verified phone, email or calendar link. State any missing integration that prevents the requested flow. Use an actual form POST fallback when supported, otherwise show a reachable alternative before hydration and on script failure.
- **Explicit demo.** Keep fields and submit disabled in the initial HTML. Attach the handler before enabling them. Explain the limitation in visible text, including when JS fails. Use no network, persistence or query strings. The sample deliberately omits field `name` attributes and uses native validation. Localize it for the page.

```html
<form id="demo-subscribe" method="post">
  <p>Demo only. Nothing is sent or saved. JavaScript enables the local check.</p>
  <fieldset disabled>
    <legend>Try the subscription form</legend>
    <label for="demo-email">Email</label>
    <input type="email" id="demo-email" autocomplete="off" required>
    <button type="submit">Check email format</button>
  </fieldset>
  <p role="status"></p>
</form>
<script>
  const demo = document.querySelector("#demo-subscribe");
  const status = demo.querySelector('[role="status"]');
  demo.addEventListener("input", () => { status.textContent = ""; });
  demo.addEventListener("submit", event => {
    event.preventDefault();
    status.textContent =
      "Format accepted. No subscription was created.";
  });
  demo.querySelector("fieldset").disabled = false;
</script>
```

Keep personal or sensitive data out of URLs, logs, analytics and browser storage. If using React, server-render the disabled state and enable only once the submit handler is bound. Avoid attaching a shared real form handler or analytics to a demo.

## 5. Service preselection from cards

Each card action must reach its stated destination. Source titles, slugs, options and confirmation copy from the same data. Use one island or shared in-memory state for selection. When JS is unavailable, keep a real link to the booking section and an accessible manual choice.

```tsx
// content/landing.ts — single source of truth
export const services = [
  { slug: "vaccination", title: "Vaccination", cta: "Book a vaccination" },
  { slug: "checkup", title: "Check-up", cta: "Book a check-up" },
] as const;
```

```tsx
// client handler (concept)
function bookService(slug: string) {
  const selected = services.find(service => service.slug === slug);
  if (!selected) return;
  selectService(selected.slug);
  const heading = formHeadingRef.current; // tabIndex={-1}, scroll-margin for sticky header
  heading?.scrollIntoView({ block: "start", behavior: "instant" });
  heading?.focus({ preventScroll: true });
  setStatus(`Selected: ${selected.title}`); // role="status"
}
```

- Values must match exactly (typed slugs in content; display titles from the same module). One source of truth prevents "Vaccination" in the card and "Vaccines" in the select.
- Announce the change for screen-reader users via a polite live region or the visually hidden text in the heading area.
- Promo actions preselect too (map promo → service or "Other" + note). Telegram/messenger links are plain `<a href="https://t.me/…">` with `rel="noopener"` only if the account exists.
- For plain JavaScript, set the service `<select>` value to the matching slug, scroll the booking section into view, focus its heading and announce the selected service. In a framework, keep preselection in shared state backed by the typed content module rather than duplicating DOM wiring.

## 6. Layout

- Use one column for short forms. Pair related fields on wider screens when the reading order is clear. Typical gap 16–20 px, padding 28–40 px.
- Keep the heading and any confirmed response window near the action. Allow lines to wrap.
- If a checkbox applies, pair a visible indicator with a generous clickable label, aiming for 44 px of hit height.
- Submit: full width on mobile, `min-height: 52px`, primary or high-contrast light fill on dark panels. Hover and focus visible on the dark surface (focus ring in white or light accent if the panel is dark).

## 7. Keyboard and screen reader

- Keep visual, reading and tab order aligned. Start with the input required for the next step.
- Enter in a text field submits the form; errors are reachable and announced.
- Success/failure panel receives focus (`tabindex="-1"`) or is announced via `role="status"`; focus never falls to `<body>`.
- Labels, `aria-describedby`, `aria-invalid`, `aria-busy`, `disabled` are native and correct; no `role="form"` needed.

## 8. Checks to select by risk

Pick relevant cases within the user's verification limits. Report observed outcomes separately from review.

- An empty or invalid required field explains how to correct it and receives focus. An unchecked optional marketing choice lets a service request proceed.
- A service selection reaches the matching option and is announced. The keyboard path continues from the form.
- Pending prevents duplicates. Rejection and network failure keep input and offer recovery. A confirmed success names the actual outcome.
- A demo is inert before JS binds, does not transmit or persist values, and never reports a real booking or subscription.
- A real contact route remains available without JS where possible. Narrow layouts and zoom keep the action reachable.
