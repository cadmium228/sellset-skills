# Copy on the card

## Decide what is publishable

Before layout, match each proposed statement to the exact product, variant and unit. Keep this check internal unless a conflict matters. A permitted word can still be a false claim; `build.py` cannot check truth.

| Source | Use it for | Do not infer |
|---|---|---|
| User's explicit product data or a supplied spec for this SKU | Stated material, dimensions, kit, compatibility, model, conditions | Another variant, unstated accessories or a broader promise |
| Legible label on this package | Exact wording and values, including the reference quantity | A serving size from a per-100-g label, total kit volume from one bottle, unprinted certifications |
| Unambiguous visible feature | «карман на молнии», «ручка для переноски», «красный корпус» | Capacity, durability, waterproofing, exact shade code, hidden parts, performance or included quantity |
| Filename, category convention, example copy, ambiguous print | A clue to investigate | A claim on the image |

If sources disagree, omit the disputed field and report it. If it identifies the SKU, affects safety, or is the entire point of the slide, ask one specific question first. A seller's request for a slogan isn't evidence of medical, safety or comparative claims. Do not publish guesses and put the caveat only in chat.

Examples:

- `bag_30L.jpg` shows a zipped pocket but no capacity marking → «рюкзак» / «карман на молнии». Do not print «30 л» or «не промокает».
- A nutrition panel says «90 ккал на 100 г» → keep the denominator. «90 ккал в одном плоде» would require its weight. A Fresh main image gets no added copy at all.
- A photo shows three pens. The seller states two per pack → the scene is not proof of the kit; use a truthful view of the offer or ask for one. Do not duplicate, erase or imply an extra item.

## Write for the image slot

- **Clean main:** no overlaid text, including a separate logo. Leave authentic printing on the photographed item intact.
- **Standard main with text:** identify the product in 1–6 words. Add zero to three short verified facts in order of importance. Use a single strong detail rather than restating it as headline, badge and benefit. The lead is optional and counts if it adds a claim.
- **Additional slide:** one buyer question, usually 1–5 related points. An angle or detail may need no words. Prefer actual dimensions with units for the first specs slide. Keep the text compact (roughly a quarter of the frame is a design guide, not an official rule).
- **Benefit:** explain a supported mechanism in a few words. A visible zip supports «карман на молнии», not «вещи не потеряются». If there is no demonstrable benefit, show the feature. Avoid «хватит надолго», «для всех», «выгодный запас» and empty category labels.

| Weak | Better, when supported |
|---|---|
| Уникальный товар | кабель в оплётке |
| Лучшие карандаши | механические карандаши HB |
| Набор гелевых ручек чёрных 0,5 мм для письма | гелевые ручки / 0,5 мм / чёрные чернила |

## Moderation and typography

See `platforms.md` for the full manual review list. The builder flags common prices, promotions, superlatives, links, contacts, calls to action, delivery and returns (`banned-text`); it isn't a compliance verdict. «Гарантия», «успей», «только сегодня» and similar wording can return warnings. Remove promotional language. For a genuine quoted title only, scope `data-audit="text-ok"` to that exact span and explain it in the report. It does not allow added text on a clean cover.

- Write the headline in lowercase by default. Preserve brand/model case, abbreviations and symbols. Use «ёлочки», a decimal comma in Russian and a non-breaking space between number and unit: `0,5&nbsp;мм`, `12&nbsp;шт`. Preserve ranges, exclusions, denominators and «до» where relevant.
- Put an optional accent on a whole headline word, never a single letter. Keep plaque text one colour. Shorten before shrinking. Avoid hyphenating words and breaking numbers away from units.
