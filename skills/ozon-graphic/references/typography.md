# Typography for product cards

## Start with the buyer's reading order

A clean cover needs no added type, font downloads or icons. Keep authentic lettering in the photo. For an infographic, decide which words must survive at 240 px before choosing a font. On a main image that is usually the product name and one decisive fact. On a detail slide it can be a single answer. Let the photo communicate what can be seen at a glance.

The brief, approved design and brand guide take priority. Preserve the spelling and case of brands, models, abbreviations and units. Choose case for the language and tone of the headline. Lowercase can feel informal, sentence case suits longer information and capitals work best for a short display word. Avoid blanket CSS transformations.

## Choose a type system

Start with a single family whose display and reading weights work together. Use a second family when the contrast has a purpose. For a series, keep the same hierarchy and number styling across slides. Adapt size and wrapping to the available space.

| Desired character | Type properties to look for | Candidates to check |
|---|---|---|
| Restrained or premium | Generous counters, distinct weights, fine details that survive reduction | Raleway, Jost, Playfair Display |
| Editorial | Expressive serif for display, simple sans for detail | Lora, Bitter, PT Sans, Inter |
| Natural and approachable | Open humanist forms, moderate weight, soft terminals | Golos Text, Manrope, Nunito |
| Technical | Clear numerals and units, unmistakable similar letters, tabular figures when aligned | Onest, Geologica, IBM Plex Sans, JetBrains Mono |
| Bold commercial or poster | Compact heavy forms for longer words, wide forms for very short text | Oswald, Roboto Condensed, Unbounded |
| Playful | Rounded shapes, legible counters and punctuation | Rubik, Nunito, Comfortaa |

These are search candidates. The starter uses a local system stack for offline composition. Its metrics can change on a different computer. Match the approved brand first. Otherwise choose a face for the actual headline, numbers and tone. Check wide Cyrillic letters and the smallest qualifier. Set both `--font-head` and `--font-text`, embed licensed files for a repeatable result and recheck line breaks.

## Size for the final image

Starting ranges for a 1200 px wide source follow. Scale with the canvas width and the face's actual glyph height. For any width, the approximate thumbnail font size is `source font size × 240 / source width`. At 1200 px, a 28 px caption shrinks to 5.6 px. Reserve that size for secondary detail intended for the opened image. A passing minimum-size check cannot establish legibility.

| Role | Source size | Typical weight |
|---|---|---|
| Display title | 110–180 px | 700–900 |
| Decisive fact or lead | 52–76 px | 600–800 |
| Hero number | 140–240 px | 800–900 |
| Unit or required qualifier | 48–66 px | 600–800 |
| Supporting label | 36–48 px | 500–700 |
| Secondary caption | 28–36 px | 500–600 |

- Start near 1.0 line height for display and 1.15–1.3 for supporting copy. Check Cyrillic accents, descenders and line gaps after fonts load. A tight headline can use `letter-spacing: -.02em`. Keep small text more open.
- Keep the value and its unit together with a nonbreaking space or `white-space: nowrap` on that short group. Retain Russian decimal commas, ranges, limiting words and denominators. For aligned values use `font-variant-numeric: tabular-nums` if the font supports it.
- Shorten optional words or reflow the block before shrinking important text. Preserve required wording. Never use horizontal scaling to squeeze letters into place.
- Give each plaque one text colour. Use weight and spacing to distinguish labels. Aim for contrast of at least 4.5∶1 for small type and 3∶1 for large type. Inspect the lightest and darkest areas behind glyphs on photos, gradients and glass.
- View the exported 240 px image at its actual width. If a number is easy to read but its unit or qualifying word disappears, enlarge the pair or move the whole claim to a detail slide.

## Verify and embed the chosen face

Check the language, weights and licence before laying out the card. Offline, use the local font method below or retain the system stack and disclose its variability when delivering HTML. If online font access is available and appropriate, run only the needed commands with the chosen family and weights.

```sh
python "<skill-dir>/scripts/fonts.py" check "Onest"
python "<skill-dir>/scripts/fonts.py" link "Onest:500,600,800"
```

Use `fonts.py search` to narrow the catalogue. A variable family can use a range such as `500..800` when its weight axis covers it. Paste the printed `<link data-embed>` into the source head. The builder embeds the subsets used by the text. Rebuild after changing the copy. A plain remote stylesheet will fail the offline check.

For a supplied licensed font, place the file beside the source and declare its real family and weight in the local stylesheet. Use a weight range only for a variable file.

```css
@font-face {
  font-family: 'Brand';
  src: url('brand-bold.woff2') format('woff2');
  font-weight: 700;
  font-style: normal;
}
```

Verify the exact glyphs in the final PNG, including Cyrillic, punctuation, numerals and symbols. A family can load successfully while individual characters fall back. If a required face is missing, flag the substitution and preserve the source for the approved font. Keep required licence notices with distributed fonts.
