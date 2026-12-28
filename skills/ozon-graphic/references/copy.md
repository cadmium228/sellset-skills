# Copy on the card

## Decide what is publishable

Before layout, match each proposed statement to the exact product, variant and unit. Keep this check internal unless a conflict matters. A permitted word can still be a false claim; `build.py` cannot check truth.

| Source | Use it for | Do not infer |
|---|---|---|
| User's explicit product data or a supplied spec for this SKU | Stated material, dimensions, kit, compatibility, model, conditions | Another variant, unstated accessories or a broader promise |
| Manufacturer's specification or manual for this exact model, revision and market | Documented functions, limits, supported standards and measurements under the stated conditions | Seller-specific bundle, optional accessories or compatibility outside the documented range |
| Legible label on this package | Exact wording and values, including the reference quantity | A serving size from a per-100-g label, total kit volume from one bottle, unprinted certifications |
| Unambiguous visible feature | “zip pocket”, “carry handle”, “red casing” | Capacity, durability, waterproofing, exact shade code, hidden parts, performance or included quantity |
| Filename, category convention, another listing, ambiguous print | A clue to investigate | A claim on the image |

For a name-only or sparse brief, look up the manufacturer's specifications during [photo sourcing](color.md#source-a-product-photo). If a good photo is already available, use the same research rules for any missing specifications. Record each selected claim with its source and conditions in the project. A reference design, search snippet or competing listing alone cannot verify it.

If sources disagree, omit the disputed field and report it. If it identifies the SKU, affects safety, or is the entire point of the slide, ask one specific question first. A seller's request for a slogan isn't evidence of medical, safety or comparative claims. Do not publish guesses and put the caveat only in chat.

Preserve the measurement basis, denominator and conditions. A pictured quantity alone does not establish the offer. If the shot contradicts the supplied kit, ask for an accurate view. Never duplicate, hide or erase items to resolve the mismatch.

## Decide which fact earns space

Among supported claims, prioritise the one that changes a purchase decision, distinguishes this variant or resolves a likely misunderstanding. Ask what a buyer still needs after seeing the photo. If two claims do the same job, keep the clearer one. If the image already answers the question, words may add nothing. Keep competitor comparisons off the card.

| Buyer decision | Evidence available | Useful copy for a slot allowing text |
|---|---|---|
| Will my laptop fit? | The exact backpack specification lists a compartment for laptops up to 15.6 inches | «Для ноутбука до 15,6″». Keep «до» legible together with the number. |
| Is the clamp included? | The lamp's packing list includes one clamp and a real photo shows it | «Струбцина в комплекте» next to the supplied view. |
| Will the fabric keep water out? | A close view shows a zipper. No water-resistance rating is supplied. | Omit that promise. If access matters, show the zipper and use «Карман на молнии». |

For repeated facts, record the value and evidence once in [the project](series.md#keep-facts-consistent-across-revisions). Mark exact values in HTML and link paraphrases to the same fact. An audience assumption can guide which information leads. It cannot establish a claim.

## Write for the image slot

- **Clean main:** no overlaid text, including a separate logo. Leave authentic printing on the photographed item intact.
- **Standard main with text:** identify the product in 1–6 words. Lead with the main difference, then choose [supporting facts](composition.md#rich-infographic) that answer distinct questions about performance, fit, operation or contents. Keep one idea per label. A repeated value, logo or decorative icon adds no information.
- **Additional slide:** one buyer question, usually 1–5 related points. An angle or detail may need no words. Prefer actual dimensions with units for the first specs slide. Keep the text compact (roughly a quarter of the frame is a design guide, not an official rule).
- **Benefit:** explain a supported mechanism in a few words. A visible zip supports “zip pocket”, not “you’ll never lose anything”. If there is no demonstrable benefit, show the feature. Avoid “lasts a long time”, “for everyone”, “great value pack” and empty category labels.

## Moderation and typography

See `platforms.md` for the full manual review list. Keep descriptive terms in context. Russian «спортивный топ» and «аналоговые часы» are product descriptions. Promotional «топ продаж» is flagged. The builder flags common prices, promotions, superlatives, links, contacts, calls to action, delivery and returns (`banned-text`); it isn't a compliance verdict. «Гарантия» (warranty), «успей» (hurry), «только сегодня» (today only) and similar wording can return warnings. Remove promotional language. For a genuine quoted title only, scope `data-audit="text-ok"` to that exact span and explain it in the report. It does not allow added text on a clean cover.

- Choose headline case according to the brief and type system. Preserve brand/model case, abbreviations and symbols. For Russian, use «angle quotes», a decimal comma and a non-breaking space between number and unit: `0,5&nbsp;мм`, `12&nbsp;шт`. Preserve ranges, exclusions, denominators and «до» (up to) where relevant.
- Put an optional accent on a whole headline word, never a single letter. Keep plaque text one colour. Shorten before shrinking. Avoid hyphenating words and breaking numbers away from units.
