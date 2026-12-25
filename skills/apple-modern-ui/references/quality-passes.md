> **apple-modern-ui** · §13–15. Use with the core and `production-ui.md`; test only shipped features and report unavailable checks honestly.

## 13. Accessibility

- **Contrast:** normal text ≥4.5:1; large text (24 CSS px or about 18.7 px bold) ≥3:1. Required non-text indicators/boundaries ≥3:1 in context. Decorative dividers are not required input boundaries. Check real backgrounds, compositing, hover and focus.
- **Focus:** keyboard focus is immediate, visible and not obscured. A 2 px outline with offset is a useful default, not automatic proof of every focus criterion. Pointer focus in a text field should not add the generic outer outline; keep a visible field/border state and caret. `scroll-padding` and sensible focus scroll help with sticky chrome.
- **Keyboard:** native button/link behavior, logical tab order, appropriate composite-widget arrow keys, Escape and focus return. Modal focus containment only where modal behavior is intended.
- **Target size:** aim for 44×44 CSS px touch controls. WCAG 2.2 AA 2.5.8 uses 24×24 with exceptions; assess spacing/inline exceptions contextually.
- **Semantics:** correct document language, landmarks, descriptive title, meaningful headings, visible labels and accessible names. Do not hardcode one locale's copy in a different locale.
- **Alternatives:** meaningful image alt; empty alt for decoration; decorative SVGs hidden. Announce async status/error without repeatedly interrupting reading.
- **System settings:** reduced motion, forced colors, increased contrast and reduced transparency where supported. Opaque glass fallback always. Do not simulate a pass for a preference the test environment cannot emulate.
- **Scaling:** 200% text enlargement; reflow at 320 CSS px and, where available, 400% desktop zoom at a 1280 px viewport. No loss of essential controls/text. Two-dimensional tables/maps may need a labeled local scroll region.
- **Text spacing:** test line height 1.5×, paragraph spacing 2× font size, letter spacing .12em and word spacing .16em without content loss.
- **Authentication and gestures:** allow paste/password managers; provide alternatives to dragging; avoid unnecessary repeated data entry. No color-only, hover-only or gesture-only essential interaction.
- **Verification:** separate automated checks, keyboard observations and actual assistive-technology tests. Unavailable VoiceOver/NVDA or device tests are NOT RUN. Do not claim WCAG conformance from a scan.

### 13.1 Keyboard pass (10 steps)

Run this after any change that touches navigation, menus, forms or overlays. Record what was observed; a code review is not a keyboard test.

1. Load the page and press `Tab` once: the skip link appears and is fully visible; `Enter` moves focus to `main`.
2. Continue tabbing through the header: order follows the visual order, every item shows a focus ring, nothing is hidden under sticky chrome.
3. At a mobile width open the menu with the keyboard (`Enter`/`Space`): focus moves into the sheet and cannot leave it while open.
4. Press `Escape`: the sheet closes, focus returns to the trigger, and the page scrolls again (no stuck scroll lock).
5. In a segmented control or radio group, use arrow keys: selection and focus move together; `Tab` leaves the group once.
6. In a form, submit with `Enter`; on failure focus reaches the error summary or the first invalid field, and entered values remain.
7. Open and close a dialog with the keyboard; check focus entry, containment, `Escape` and focus return.
8. Zoom text to 200% and repeat steps 1–3: no control or message is clipped or covered.
9. Set the viewport to 320 CSS px: no horizontal scroll, and every essential action is still reachable.
10. Test with a real screen reader (VoiceOver/NVDA) and mark it separately; if unavailable, report NOT RUN, not PASS.

- Focus appearance must be immediate: do not animate `outline` or delay it until after a transition.
- A dialog or menu that closes on `Escape` must also release any scroll lock and restore `overflow` in the same lifecycle.

## 14. Performance

- **Field targets:** LCP ≤2.5 s, INP ≤200 ms, CLS ≤0.1 at p75. Report source, window and scope. New sites may have insufficient field data. Lighthouse lab results do not measure field INP.
- **Fonts:** actual glyph coverage, licensed sources, only needed subsets/weights, useful fallback metrics and deliberate loading. One variable font can still require several subset files; do not insist on a fictitious single-file network result.
- **Images:** appropriate format, dimensions/aspect ratio, responsive sizes. The actual LCP image is not lazy. Follow the installed framework's priority/preload API and avoid competing preloads. Do not lazy-load immediately visible supporting content automatically.
- **JavaScript:** static/server content first where applicable; existing animation engine only when needed. Measure transferred JS and interaction cost before adding a budget or a dependency. A ~150 KB gzip target can guide a simple landing, not certify every application.
- **Interaction:** keep handlers short, yield heavy work with supported APIs, and consider virtualization based on measured cost plus accessibility/find-in-page needs, not a fixed row count. Optimistic state needs honest failure recovery.
- **CSS:** limit blur area; do not animate large backdrop filters. Use containment/content visibility only after testing anchors, focus, layout sizing and search behavior.
- **Third parties:** only approved integrations and appropriate consent; deferred loading is not legal compliance. Reserve widget space. Prefer click-to-load maps/video when suitable.
- **Testing:** production build, recorded tool/version/network/CPU settings; real low-end/mobile devices when available. Emulation is not a real-device test. External URL/content submissions need permission.

## 15. Mobile layer

- Check 320/390 CSS px, tablet, desktop and the relevant breakpoint. Include long localized content, portrait/landscape where relevant, enlarged text and mobile keyboard.
- No essential hover-only content. Restrict hover decoration to hover-capable pointers, while preserving keyboard focus styling.
- Inputs usually ≥16 px on mobile, correct input mode/autocomplete. Test that sticky UI and the software keyboard do not trap fields or submission actions.
- Use content-driven minimum heights. `svh` helps stable hero framing; `dvh` can suit overlays. Do not force a full-screen hero when content needs more room.
- Respect safe-area insets on fixed controls. A sticky CTA requires a clear user benefit and must not cover content, notices or focus.
- Galleries retain visible controls and a keyboard/touch path. Do not make every carousel capture page scrolling or impose a gesture-only experience.
- Reduce expensive effects when needed; reduced motion must preserve all content and useful state changes.
