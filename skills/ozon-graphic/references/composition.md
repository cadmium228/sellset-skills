# Composition at catalogue scale

Work from the supplied photo. Start with the visible mass and the most diagnostic edge. Keep the whole product and set together on a main image. Use a detail crop only when the buyer can tell which part it shows.

## Place the product

Choose `data-layout` on the [starter](../assets/starter.html) from the buyer's question and the space the real subject leaves. Use the matching section of [layout examples](layouts.md) for custom markup or controls.

| Layout | Use it when | Adjust first |
|---|---|---|
| `stage` | A compact item needs a full-width area below its name | Check title line count and leave the decisive edge unobstructed. |
| `wide` | A horizontal silhouette or a wide group shot needs room | Start at 80–94% of frame width with related facts above. |
| `split` | A tall, narrow item leaves room for a side column | Start near one third copy and two thirds photo. Check optical centring around straps and handles. |
| `editorial` | Shape, finish or branding leads | Balance a short title and quiet caption above one large view. |
| `macro` | The buyer needs to inspect a real detail | Set the crop focus. Preserve enough context to identify the part. |
| `callouts` | The location of a control or feature matters | Anchor each pointer on the actual feature, clear of its lettering. |
| `hero-number` | A verified capacity, rating or count is decisive | Keep the qualifier, value and unit readable together. |
| `dimensions` | The buyer needs to judge fit | Match verified dimensions to visible endpoints on a suitable straight view. |
| `lifestyle` | A supplied scene shows use or scale | Preserve physical contact and perspective. Put words over quiet space. |
| `kit` | Exact included contents are the question | Map each name and count to a real component or use a group shot. |
| `comparison` | Two genuine views or permitted options explain a choice | Match angle, crop and measurement basis. Label what is sold. |

Start around 55–75% of frame height for an upright hero on an infographic. Inspect the actual thumbnail. Coverage targets are design guides unless a platform states otherwise. For a poster effect the product can overlap part of a headline when permitted and every word still reads at catalogue width. Keep the identifying detail and facts clear.

## Add information

Choose the simplest carrier that answers the buyer's question. Use a number with an attached unit for a measurement, a labelled pointer for a visible part, or a compact group for comparable specs. Give every element a reason to exist. Leave intentional negative space. Remove repeated claims, weak captions and redundant icons before reducing the type size.

At 1200 × 1600 start with 96 px text margins and a spacing step of 24–32 px. Align related facts and use one icon family. Use one text colour inside each plaque. Keep the label, backing, icon and entire leader line clear of [interface zones](platforms.md). On Ozon and Yandex reserve the upper right and the bottom band starting near y = 1290. Protect the identifying detail too. On WB or shared infographics keep the top 13% free of deciding text. The starter sets `--space-top` to 14% of canvas height (224 px at 1600) and reserves 17% for full-width headers. Adapt to the chosen slot. Percentage CSS padding follows width, so use `calc(var(--h) * .14)` for a height fraction.

Mark visible graphic bounds with `data-zone-check`. Use [components.md](components.md) for the contain calculation, cutouts, cover reset and optional finishes. Review at 240 px before adding more visual detail. A clean cover needs its own centred framing. A detail-only photo, unsuitable scene or grid of separate images requires a different source with a genuine complete product or group shot.
