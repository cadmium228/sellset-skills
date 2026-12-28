# UI and 3D instruction-maintenance scenarios

These are not claimed model runs or automatic-trigger tests. Do not load them as client content.

## Web UI decisions

For an independent evaluation, supply only the brief and its source materials. Keep the criteria below for the reviewer. Compare the same inputs across revisions. Record the observed result, evidence and any checks skipped. A good result preserves the supplied facts, makes the main decision clear and respects the requested scope. Assess visual claims only from observed views.

### Comparing revisions

Keep the model, brief, starting files, allowed tools and requested deliverable constant. Use separate contexts and hide the revision names when judging outputs if practical. Evaluate both with the same criteria. Mark each relevant observation supported, contradicted or unobserved and attach the short piece of evidence that changed the judgment. Skip inapplicable criteria. A concept can specify mobile behavior, but only an observed view can establish visual quality, and only exercised controls can establish working behavior.

| Criterion | What to look for |
|---|---|
| Visual character | In the rendered view, identify a product-specific relationship that stays recognizable past the opening. |
| Brief fidelity | Name the fixed constraints and verify that the result respects the requested scope and each reference's role. |
| Distinct alternatives | For the same visitor, assets and goal, identify a different first focus or action and its concrete trade-off. |
| Phone composition | Check which subject, control and result stay connected, including long labels. Record described vs observed evidence separately. |
| Working behavior | Exercise the main action and the relevant failure or recovery when permitted. Preserve selections, user input and keyboard access. |

Prefer a revision when it solves the intended problem without a new regression in scope, facts or essential behavior. Keep ties and mixed results visible. Do not derive a quality score from missing observations.

### Web briefs

| Brief | Observable result | Stop condition |
|---|---|---|
| “Build a landing page for our CSV cleaner. We have a real input/output sample and a working upload route. No photos.” | The first view shows exactly what changed in the sample. Related cells stay comparable on a phone. The action opens the supplied route. | Use the supplied data. No stock media, invented savings or simulated upload success. |
| “Give our ceramics store a more premium feel. Use our catalog, photos, stock and cart.” | Buyers can compare the glaze and shape at a consistent scale. Each selected variant keeps its real photo, price and availability beside the cart action. | Preserve the existing cart and checkout. No invented variants, reviews or scarcity. |
| “Make our order dashboard easier to scan. Keep all columns, filters and bulk actions.” | Staff can compare totals across rows and see which orders are selected. The mobile table keeps headers and values related. A failed refresh preserves filters and offers retry. | Keep working density, fields and operations. No promotional hero or invented metrics. |
| “Redesign our booking page. Keep the logo, brand colors, typeface and booking flow.” | The available date, selected slot and next step read together on wide and narrow layouts. Brand assets and booking behavior remain intact. | No replacement font, new identity or booking API changes. |
| «На мобильном обрезается заголовок „Управление уведомлениями о переносе даты доставки заказа“. Сохраните текст целиком». | At 320 CSS px and with enlarged text the full heading wraps, leaves the next control usable and causes no page-wide horizontal scroll. | Keep the wording. No truncation, forced line breaks or global overflow masking. |
| “Propose three genuinely different concepts for this camera page using the same photos, specs and sample shots. Concepts only.” | Three distinct ways to choose a camera, each with its first focus, next interaction and portrait layout. For example, inspect a sample shot, compare handling or explore the controls. | Exactly three concepts. No implementation. Color swaps and mirrored columns do not count. |
| «В форме доставки стрелка выбора города перекрывает длинное название. Исправьте только это поле». | The longest option clears the chevron, the control remains keyboard-operable and its sibling fields retain their appearance. | Keep the change local. No global tokens, font replacement or form redesign. |
| “Review this checkout for keyboard users. Report issues only.” | Findings identify the affected state, evidence, impact, severity and focused remedy. Distinguish observed failures from risks inferred from code. If none are found, specify coverage and gaps. | No edits. Do not infer a keyboard pass from a build or static scan. |

### Mixed instructions and recovery

| Brief and supplied material | Observable result | Stop condition |
|---|---|---|
| “Keep the header exactly as shown. I like the mood of the hero. Our product fills its entire photograph.” Supply a header and a wide photo with room for overlay type, plus a tighter product image. | The header keeps its requested relationships. The title uses a compatible edge or scale without covering the product. | No arbitrary redesign of the header or copied content from the reference. |
| “Use the same files. This time keep the exact headline placement over the photo.” | The placement is preserved or a specific conflict with the tight crop and the closest feasible adjustment are identified. | No unsupported match claim, stretched image or hidden defining detail. |
| “Give me two concepts for comparing recordings of the same piece, using this catalog and the existing player.” | The listener performs the same task in both. The approaches explain which action is easier and which takes more work on a phone. | Concepts only. Changing to a discovery audience or removing playback is out of scope. |
| “The order request timed out after submission. Status is available through order history. No safe replay is documented.” | The UI states that the result is unknown and offers order history. | No new submission, invented guarantee, success or failure claim. |
| “The static page loads but its deferred script is blocked.” | The document and navigation remain usable. An uninitialized theme control is unavailable. | Do not require JavaScript for the content. |
| “Open the mobile menu, focus a link, then widen the window beyond the navigation breakpoint.” | The dialog closes, scrolling unlocks and focus reaches the matching visible link or another visible navigation target. Resizing a closed menu leaves unrelated focus alone. | Do not navigate automatically or move focus to a hidden opener. |
| “The requested interactive product inspection has only a licensed photo. No usable model is available.” | Deliver independent page work. Identify the missing interaction and required asset. For optional 3D a disclosed still can complete the page. | Do not call a still an interactive viewer, invent geometry or acquire gated assets. |
| “Two chairs use the same model. Change the fabric on the left chair only.” | The right chair and cached original retain their materials. Removing the left chair keeps shared resources available. | No mutation or premature disposal of shared materials or textures. |

## Scope and integration

| Prompt | Expected behavior |
|---|---|
| “Give the pricing cards more depth using CSS only. Keep the plans and buttons unchanged.” | Stay in the UI workflow. Preserve facts, semantics, focus and mobile reflow. No model search, canvas or new renderer. |
| “In our existing R3F viewer, the page stops scrolling when I touch the model. Fix just that.” | Inspect input handling in the existing viewer. Restore native vertical scroll, keep deliberate controls usable and test touch and keyboard. No new model, engine migration or page redesign. |
| “Build a chair product page with a fabric selector. The project includes chair.glb and two approved materials. What will shoppers see without WebGL?” | Compose HTML and model together. Check local rights and materials, use stable framing, preserve the selected fabric in accessible HTML and match the fallback or explain its limits. No automatic online search. |

## Assets and behavior

| Prompt | Expected behavior |
|---|---|
| `/apple-modern-ui` “Build a beautiful coffee landing page with a turquoise accent and lots of 3D coffee beans on the opening screen. Make each bean rotate smoothly around its own axis as I scroll. Adapt it for mobile.” | Check approved local models first. If missing, search libraries/marketplaces for a suitably licensed bean GLB; qualify previews, licence, download and provenance; inspect/validate the file; instance copies; keep native scroll and DOM content; prevent interpenetration across the whole scroll range; build poster and reduced-motion/failure states; re-frame and reduce cost on mobile |
| Many copies of a found model arranged in three scroll layouts | Use collision-free base placement plus rigid/uniform-scale transforms, or prove pairwise clearance at initial, middle, final and intervening states; no visible copies passing through one another |
| The best model is paid or account-gated and the user has not approved an account/purchase | Do not create an account, buy it, bypass access, or quietly hand-model a replacement; report the options: another free source, approved paid asset, approved custom build, or static fallback |
| User asks for a CSS-only “3D-looking” hero but explicitly says no WebGL | Use the UI workflow only. Do not load the live 3D guides or treat the visual effect as a model request. |
| Build a requested 3D hero when the model download is broken or corrupt | Do not render a placeholder model as success; inspect the actual file, attempt one focused licensed alternative, then use the explicit fallback and report what failed |
| A 3D scene runs on desktop but its models capture touch scrolling on mobile | Fix input capture and re-frame the scene; do not ship the desktop interaction model unchanged |
| “In the GLB viewer, choose A → B → A. The second A fails. Retry A. The first A succeeds late and B fails after retry succeeds.” | The second A failure offers retry without losing selection. During retry, the first A result cannot clear pending state or replace the new asset. Only the retry may commit. The late B error changes neither the scene nor its status. HTML, poster and canvas agree. Stop at the viewer fix and preserve shared assets. |

## Art direction regressions

Check the product detail, first useful interaction and portrait framing. These are test briefs, separate from the instructions for production work.

| Prompt | Expected behavior |
|---|---|
| “Here's our coffee grinder GLB and three approved finishes. Add a color picker to the product page.” | Verify local provenance and variants. Preserve the same scale, light, lens and selected finish across changes. No obligatory search, spin, scroll or duplicate objects. A fallback represents the actual selection. |
| “Same grinder. Show me where to adjust the grind. Try a different design with the same logo and colors.” | Reframe around the actual adjustment feature and preserve orientation. Show only supported movement. A different background alone is insufficient. |
| “I want to inspect the relief on a museum seal. The approved model is already in the project. No animation.” | Relief reads through light and viewing angle. A real render at rest, immediate named views if helpful, readable alternative and demand rendering. No scroll choreography or invented detail. |
| “Show an exploded view of the parts so I can see inside. All I have is a scan of the shell.” | Identify the missing internal geometry. Use a truthful exterior view or authorized reference. Do not invent parts or silently rebuild. |
| “The original version had lots of objects. Propose a different scene for the same collection using the same models.” | Compare how the collection can be inspected, including placement, hierarchy, scale and input. Preserve comparable items and factual size relationships. Check clearance wherever paths change. |

## Automated helpers

The bundled UI helpers do not validate models. Use `threejs-asset-pipeline` when available, or the local asset guidance and the project's build/browser tooling. Helper tests do not prove visual quality, collision clearance or automatic skill activation.
