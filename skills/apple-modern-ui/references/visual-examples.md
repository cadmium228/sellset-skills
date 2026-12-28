# Visual comparisons for open design decisions

Open only the image that helps decide a specific relationship. Use the descriptions if local image viewing is unavailable. Skip this guide for routine fixes. Captions and sample UI are in Russian. **А** and **Б** are both valid approaches. The six focused studies below the table use the same fictional tabletop radio, Tono R. **До** labels the initial treatment and **После** the revision.

Treat these as study material only. Keep the client's subject, language, brand, assets and constraints. Do not ship these images or reproduce their copy, palette, mock data, measurements or layouts by default. Static studies cannot establish interaction, performance, reflow or accessibility.

## Same task, two directions

Choose by the decision the visitor has to make. Each image shows the same fictional brief twice, with a wide view in the middle and a phone view on the right. Read across a row to see what survives at narrow widths. Compare rows to see which action moves closer and what becomes harder. Each design still needs working states outside the illustrated frame.

| Decision | А | Б | What should survive the transition |
|---|---|---|---|
| [Check an AI summary against a recording](examples/transcript.jpg) | A transcript beside the claim exposes adjacent remarks. On a phone the matching passage follows the claim. | An inline quote with playback is faster for one claim. Full context is one action away. | The same timecode connects the claim, speaker and playback position. Preserve it when opening the full transcript. |
| [Choose a sweater color](examples/knit.jpg) | One large image shows the knit. Switching colors costs a short-term visual comparison. | Two equal-size views make colors directly comparable. Less texture remains visible on a phone. | Keep each name next to its image. Carry the chosen color through size, availability and cart. |
| [Find the lowest account balance](examples/balance.jpg) | A step chart shows how long the low balance lasted. The selected point exposes its exact value and cause. | An aligned ledger makes individual amounts easy to audit. Row spacing no longer communicates time. | Both identify the May 16 rent payment and 42,000 ₽ balance. Keep a text route to every value. |
| [Choose a dinner time](examples/dinner.jpg) | The dish leads into the time picker. Opening availability costs one action. | Available times lead. The dish becomes a smaller reminder of the restaurant. | Preserve date and guest count through both paths. Picking a time alone cannot confirm a booking. |
| [Inspect an architectural project](examples/house.jpg) | The full facade establishes the roofline and materials. A link opens the plan. | The plan leads with the terrace and room relationships. A smaller elevation provides orientation. | Keep the same project, dimensions and way back. Offer a readable enlarged plan and text description. |
| [Review CSV changes without photography](examples/csv.jpg) | All rows show that A18 was preserved. Sparse edits can be hard to spot. | Changed rows keep their IDs. The visitor can reveal unchanged rows in their original order. | Preserve each input/output pair on the phone. Label sample data and keep the real upload separate. |
| [Find a lamp's brightness control](examples/lamp.jpg) | A three-quarter view shows the knob's location. Fine ridges are small on a phone. | A detail view shows the ridges. An overview anchors the crop to the lamp. | Keep named views reachable without drag and a route back to the whole. These are static frames. Use [scene direction](scene-direction.md) and [3D integration](3d.md) for live work. |

## Composition

[Open the silhouette comparison](examples/composition.jpg)

A small product is boxed twice on the left. On the right the shared field leaves room to see the grille, dial and finish while retaining the same controls. Inspect the real subject boundary and the effect of shrinking the right image. If several items need an equal comparison grid, boundaries may be useful. See [media-led openings](hero.md).

## Two valid directions

[Open the detail and comparison views](examples/alternatives.jpg)

**А** starts close. Look at the metal, change a finish, then inspect the selected unit. Use this when the material drives the decision. On a phone keep a useful crop adjacent to the selection.

**Б** starts with three complete units at the same scale. Choose a finish, then inspect it. This saves switching when comparing colors but shows less texture at first. On a phone preserve comparable views and access to the selected detail.

The options have identical content and destinations. Judge them by the visitor's first decision. A new background alone would leave the task unchanged. See [alternative directions](art-direction.md#when-asked-for-another-version).

## Density

[Open the station list comparison](examples/density.jpg)

Find the active station and compare two frequencies. A grid repeats the unit and gives each play button more visual weight than the station. Shared column positions make comparison easier. The selected row adds a waveform and a text status. If migrating to stacked rows, retain the units beside each value and preserve the current selection. Keep card groupings where each record needs substantial independent context.

## Glass

[Open the overlay comparison](examples/glass.jpg)

A translucent panel over the dial obscures the very finish being selected. Move controls out of its path and group them over a quiet edge. When the subject can move beneath the controls, check worst-case contrast and provide an opaque surface. If the edge is too crowded, put the controls in normal flow. See [layout and glass](layout-glass.md).

## Mobile

[Open the portrait comparison](examples/mobile.jpg)

In the left layout two unrelated specifications interrupt the relationship between finish and photo. In the right layout the preview, finish and related action stay together. Specs remain available below. Check actual DOM order, zoom, long labels and keyboard focus in the implementation. Avoid CSS-only reordering that leaves the original interruption in the reading order.

## Camera and light

[Open the two camera setups](examples/lighting.jpg)

The head-on view helps read the dial markings. When the brief is about grip, a three-quarter view with side light reveals the protruding knurled edge, top buttons and material contrast. Choose the view that answers the question. For a finish comparison lock the camera, scale, light and exposure across variants. See [scene direction](scene-direction.md).
