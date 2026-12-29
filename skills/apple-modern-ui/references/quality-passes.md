> **apple-modern-ui** · §13–15. Use with the core and `production-ui.md`; test only shipped features and report unavailable checks honestly.

## 13. Accessibility

- **Contrast:** normal text ≥4.5:1; large text (24 CSS px or about 18.7 px bold) ≥3:1. Required non-text indicators/boundaries ≥3:1 in context. Decorative dividers are not required input boundaries. Check real backgrounds, compositing, hover and focus.
- **Focus:** keep the indicator immediate, visible and clear of sticky chrome. Text fields can use a high-contrast inset ring for pointer, keyboard and programmatic focus (see Inputs in `components.md`). Check that moving to the first invalid field leaves both focus and error visible, even without a Tab key event.
- **Keyboard:** native button/link behavior, logical tab order, appropriate composite-widget arrow keys, Escape and focus return. Modal focus containment only where modal behavior is intended.
- **Target size:** aim for 44×44 CSS px touch controls. WCAG 2.2 AA 2.5.8 uses 24×24 with exceptions; assess spacing/inline exceptions contextually.
- **Semantics:** correct document language, landmarks, descriptive title, meaningful headings, visible labels and accessible names. Prefer one clear primary H1 on a page. Avoid claiming an automatic SEO penalty from the heading count. Do not hardcode one locale's copy in a different locale.
- **Alternatives:** meaningful image alt; empty alt for decoration; decorative SVGs hidden. Announce async status/error without repeatedly interrupting reading.
- **System settings:** reduced motion, forced colors, increased contrast and reduced transparency where supported. Opaque glass fallback always. Do not simulate a pass for a preference the test environment cannot emulate.
- **Scaling:** 200% text enlargement; reflow at 320 CSS px and, where available, 400% desktop zoom at a 1280 px viewport. No loss of essential controls/text. Two-dimensional tables/maps may need a labeled local scroll region.
- **Text spacing:** test line height 1.5×, paragraph spacing 2× font size, letter spacing .12em and word spacing .16em without content loss.
- **Authentication and gestures:** allow paste/password managers; provide alternatives to dragging; avoid unnecessary repeated data entry. No color-only, hover-only or gesture-only essential interaction.
- **Verification:** separate automated checks, keyboard observations and actual assistive-technology tests. Unavailable VoiceOver/NVDA or device tests are NOT RUN. Do not claim WCAG conformance from a scan.

### 13.1 Keyboard pass (10 steps)

Choose relevant steps within the user's verification limits. Record what was observed. Code review alone cannot confirm keyboard behavior.

1. On a page with repeated navigation, focus the skip link with `Tab`. Check it is fully visible and `Enter` skips to `main`.
2. Start again at the header. Check that tab order is logical, every item shows focus and sticky chrome leaves it visible.
3. At a mobile width open the navigation by keyboard. A modal contains focus until closed. A disclosure keeps links in normal tab order and reflects its state with `aria-expanded`.
4. Dismiss the open menu with `Escape` and check focus return and scroll unlock. Cross the navigation breakpoint with a link focused. If it disappears, move focus to a visible equivalent. Keep unrelated focus in place.
5. In a segmented radio group, use arrows to change the selection and `Tab` to leave the group. The choice stays identifiable after focus moves away, including in forced colors.
6. Check validation and recovery with synthetic data only at an authorized test destination. The first invalid field or summary receives focus and values remain. Use code review for a live form without an authorized test path.
7. Open and close a dialog with the keyboard; check focus entry, containment, `Escape` and focus return.
8. Zoom text to 200% and repeat steps 1–3: no control or message is clipped or covered.
9. At 320 CSS px keep essential actions reachable without horizontal page scrolling. A genuinely two-dimensional table may scroll in its own labeled region.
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
- Reduced motion preserves content and state changes. Check that optional reveals, counters and scroll scenes show their final content without a hidden item, a stranded sticky panel or an empty scroll interval.
