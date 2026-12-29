# 21. Production UI: beyond the screenshot

Read only the sections relevant to the changed behavior. Prefer the project's tested accessible primitives over custom replacements.

## 21.1 Interaction contract

For each interactive component, identify trigger → pending → result → recovery. Specify which states actually apply; a plain link need not implement every form state.

- Buttons inside forms declare `type`. A toggle communicates its state; a disclosure uses `aria-expanded` and points to its controlled region. Avoid redundant or conflicting ARIA on native elements.
- Give timely progress and a safe recovery path. Block duplicate submits while pending. Use optimistic updates only for reversible changes and roll them back on confirmed failure. Wait for durable acceptance before announcing saved, paid or submitted.
- **Unknown outcome.** A timed-out order may already exist. Tell the user confirmation is pending. Check the status endpoint or offer order history. A missing entry may reflect a delay. Repeat only with a documented safe replay mechanism, preserving the original operation key and payload where required. Otherwise offer an existing support route if available.
- **Overlapping reads.** Give each request its own sequence number. Check it in success, failure and cleanup before updating anything. In an A → B → A search a late first A must never clear the latest spinner. Cancel obsolete reads when possible. Canceling a write cannot prove it was undone.
- Clipboard actions can fail due to permissions/security context. Announce success only after success; offer manual selection/copy on failure.
- Associate confirmation with the values actually submitted. When editing remains possible during the request, preserve later changes and make any unsaved state clear. Keep entered values on failure. Keep sensitive fields out of browser storage.
- Loading placeholders preserve geometry and have an accessible status without an infinite chorus of live-region announcements. A loading state is not an excuse for an unbounded request.

## 21.2 Forms and accessible errors

- Use visible persistent labels, correct `type`/`autocomplete`/`inputmode`, useful instructions and native form submission semantics.
- Client validation improves feedback; server validation remains authoritative. Match constraints and normalize deliberately, without silently changing names, phone numbers or locale-sensitive values.
- Associate instructions/errors using `aria-describedby`, mark invalid fields using `aria-invalid`, and provide a focused error summary for multi-field failures when appropriate. Link summary items to their fields.
- Announce important async results once. Avoid moving focus on every keystroke. On submission failure, focus the summary or first invalid field according to the form's established pattern.
- When allowed, use synthetic data to exercise pending, invalid input, timeout after acceptance, offline, server error, duplicate click and safe recovery. Do not send a real lead or payment as a UI test without approval.

## 21.3 Dialogs, drawers and navigation

- Prefer native `dialog` or an established accessible primitive. Label the dialog, set useful initial focus, keep background inert while modal, contain focus and return it to the opener when closed. If the opener vanished, use the next logical location.
- Synchronize scroll locking and cleanup with the dialog’s actual `open` state. After `showModal()`, handle `close` and, where available, `toggle` with an idempotent handler (see `static-starter.md`). A canceled `cancel` event may leave the dialog open. For stacked dialogs release the lock only when the last modal closes.
- Close with Escape when safe; closing/canceling must not silently discard important work. A nondismissible flow needs an accessible deliberate exit/recovery design.
- Position popovers against the viewport and trigger; test collision, scroll, zoom and long text. A popover is not automatically modal.
- Do not use `role="menu"` for ordinary site-navigation links. Use a disclosure button and real links unless an application-menu keyboard model is actually needed.
- Fixed headers, cookie notices, sticky actions and mobile keyboards must not cover focused controls or critical messages. Overlay content scrolls when the viewport is short.
- Tooltips never hold the only label or essential instruction. Provide touch/keyboard access and dismissal for hover/focus content.

## 21.4 Localization and content stress

Test actual content plus 30–50% longer sample labels; expansion is a stress test, not a translation rule. Include long names, zero/large values, long URLs, missing images and multi-line errors. Never ship the stress-test content.

Use logical CSS (`margin-inline`, `padding-block`, `inset-inline-start`) when layouts need locale flexibility. Test RTL when supported; mirror directional arrows appropriately but not brand marks or media indiscriminately. Format dates/numbers with the actual locale, currency and timezone. Translation and legal text require approved wording, not invented certainty.

Keep headings and CTA meaning intact at small widths. Prefer wrapping and content-driven heights. Use `min-inline-size: 0` on shrinkable flex/grid children and `minmax(0, 1fr)` where appropriate. Trace overflow to the media, long string or minimum track width. Global `overflow-x: hidden` can change the scroll container for sticky content. Fix the source first. Keep clipping local to intentional media effects.

## 21.5 Resilience and resource discipline

- Render marketing/reading content on the server or statically. An interactive app may need JS, but loading and failure must be understandable. Do not describe an untested JS-off experience as working.
- Use real responsive media with reserved dimensions. Prioritize the observed LCP asset only. Never preload every hero candidate, every font weight or both desktop/mobile images without a proven strategy.
- Self-host licensed fonts when required by privacy/offline constraints. Test fallback metrics and actual glyph coverage, not a claimed family-wide language list.
- Defer noncritical work; avoid introducing a large client boundary around an otherwise static page. Lazy loading is not a substitute for keeping essential content available.
- No new analytics by default. Consent handling and third-party data flows follow the project's requirements; merely delaying a script is not consent.
- Keep readable opaque defaults before glass/enhancement rules. Test forced colors and reduced motion; mark unsupported preference emulation as NOT RUN, not passed.

## 21.6 Evidence capture

When browser verification is permitted and relevant, use the available host tools. Keep test servers on loopback; stop only processes started for this task. Do not install a global browser/testing stack just to fill a checklist.

Record route, build, viewport, shipped theme, interaction and output/screenshot path. A screenshot proves only that captured state. An automated accessibility result is separate from keyboard and screen-reader observations. Do not copy a reference's claimed measurements into a new project's report.

## Sources to consult for normative details

- WCAG 2.2: https://www.w3.org/TR/WCAG22/
- WAI-ARIA Authoring Practices: https://www.w3.org/WAI/ARIA/apg/
- Core Web Vitals: https://web.dev/articles/vitals

These are reference links, not a claim that every page was rechecked during skill maintenance.
