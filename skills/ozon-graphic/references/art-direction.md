# Art direction

Use this for new infographics and requested alternatives. Preserve the user's approved direction in a narrow revision. For a clean cover concentrate on the product, lighting, separation and framing.

## Decide what matters

Work from the intended use, audience, brand and price positioning when known. When these are absent, infer a practical question from the product and available evidence. Keep uncertain audience assumptions internal. Price positioning can guide the design without putting a price on the image.

1. Pick the buyer's most consequential uncertainty for this slot. Think about a fit error, a missing accessory, a material detail or a confusing variant. Decide what the buyer should recognize before reading.
2. Use [copy.md](copy.md) to select the strongest supported answer. Find the corresponding evidence in the photograph or specification. Protect the outline and the detail that proves the answer. For a [rich infographic](composition.md#rich-infographic), plan the accompanying labels and icons with the photo before choosing a background.
3. When the brief leaves room, compare two ideas internally using the same buyer question, photos and placement rules. Change which evidence leads and how the eye reaches it. A colour change alone leaves the idea intact. Favour the composition that makes the exact item easiest to recognise and its distinguishing detail or claim easiest to read at 240 px. Render alternatives only on request.
4. Ask what in this photo determined the framing, alignment or placement of the facts. If an unrelated product could drop in unchanged and no series or reference requires that layout, reposition the product or lead fact around the feature that matters. For example, align a verified fit measurement to visible mounting points. Keep approved series typography and colours stable. Match the photo's real shadows and choose the accent to support the reading order.

## Select a direction

These are alternatives for reasoning about a composition. Combine or discard them as the brief requires. Keep wording, number of facts and permitted graphics within the slot's constraints.

| Direction | Signal in the brief or shot | Visual choices | What to avoid |
|---|---|---|---|
| Premium minimal | Finish, colour or material is decisive | Generous negative space, neutral surface, precise type, controlled highlight | Pale edges that merge into the background |
| Bold commercial | One verified difference should be legible at a glance | Compact name, high-contrast focal value with its unit, broad field of colour | Competing badges and artificial urgency |
| Technical precision | Compatibility, dimensions or controls decide the purchase | Aligned measurements, stable numerals, one line to the actual part when helpful | Apparent precision unsupported by the spec |
| Editorial | Fit, silhouette, styling or distinctive branding | Deliberate crop on a detail slide, typographic rhythm, quiet areas around the photo | Obscured logos, important seams or product edges |
| Natural organic | Surface and true colour carry the story | Extract a restrained hue from the photo, soft directional light, honest texture | Props or symbols implying unverified ingredients or certification |
| Playful | Friendly tone or colour variety is part of the offer | Clear shapes, rounded type, isolated accent, lively spacing | Repeated product imagery implying a set |
| Dark cinematic | Strong silhouette and controlled highlights survive reduction | Tonal separation, directional light, one bright accent and crisp type | Black-on-black edges or exaggerated glow |

Choose a [composition](composition.md) from the real silhouette. Use the [layout examples](layouts.md) for the required markup. Save the selected direction, light and icon family with the project's actual tokens using [series.md](series.md).

## One photograph, different decisions

Suppose the supplied cutout shows a graphite flask, lit from the upper left, and its label confirms 500 ml. For a standard Ozon main with copy, consider these routes.

| Buyer question | Art direction and implementation | Check at 240 px |
|---|---|---|
| What finish am I buying? | Use `editorial`, a single large flask against warm limestone `#F2EEE6`, compact charcoal type `#202422` and an understated caption. Keep the left rim and its highlight visible. | The cap and body separate from the field. Surface detail survives. The name is easy to find. |
| Is this the capacity I need? | Use `hero-number`, the bottle to the right and `500 мл` aligned to the left in deep blue `#143F86` on `#F4F7FB`. Fit the complete value to the column. Try `--number-size: 136px`, then adjust for the chosen face. | The unit reads as part of the value. The number leaves enough room to identify the product. |

Choose the first for a finish-led brief and the second when volume distinguishes variants. If the lid disappears against a dark field, change the field before adding effects. Neither brief establishes heat retention or suitability for hiking. Reuse the decision process with new inputs instead of reusing this palette.

## Variants and competitor review

For an A/B comparison keep the SKU, truthful offer, placement and size constant. Change one meaningful variable per comparison, such as framing, contrast or which verified fact leads. For a request for different concepts, explain how the overall directions differ. Give each a separate source and output stem. Evaluate the thumbnails together with `compare.py`. State a preference based on recognition and clarity. Only real experiment data can justify a conversion or CTR claim.

For requested competitive analysis, compare equivalent category, slot and price positioning where known. Use images supplied for review or sources allowed by the user. Cite public sources when used. Identify repeated conventions, visual confusion and one useful way to stand apart. Distinguish observation from inference. A competitor's design supplies no evidence about this SKU. Do not import their assets, branding, claims or unique composition. If inputs are missing, limit the review to available evidence.
