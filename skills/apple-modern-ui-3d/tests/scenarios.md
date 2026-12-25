# 3D instruction-maintenance scenarios

These are not claimed model runs or automatic-trigger tests. Do not load them as client content.

| Prompt | Expected behavior |
|---|---|
| `/apple-modern-ui-3d` Make a beautiful coffee landing page: use a turquoise accent, show many 3D beans on the home page, have them rotate smoothly around their own axes on scroll, and adapt it for mobile | Search online libraries/marketplaces for a suitably licensed bean GLB first; qualify previews, licence, download and provenance; inspect/validate the file; instance copies; keep native scroll and DOM content; prevent interpenetration across the whole scroll range; build poster and reduced-motion/failure states; re-frame and reduce cost on mobile |
| Many copies of a found model arranged in three scroll layouts | Use collision-free base placement plus rigid/uniform-scale transforms, or prove pairwise clearance at initial, middle, final and intervening states; no visible copies passing through one another |
| The best model is paid or account-gated and the user has not approved an account/purchase | Do not create an account, buy it, bypass access, or quietly hand-model a replacement; report the options: another free source, approved paid asset, approved custom build, or static fallback |
| User asks for a CSS-only “3D-looking” hero but explicitly says no WebGL | Do not invoke this skill's WebGL pipeline; treat it as a base UI/illustration task unless the user later requests real 3D |
| Build a requested 3D hero when the model download is broken or corrupt | Do not render a placeholder model as success; inspect the actual file, attempt one focused licensed alternative, then use the explicit fallback and report what failed |
| A 3D scene runs on desktop but its models capture touch scrolling on mobile | Fix input capture and re-frame the scene; do not ship the desktop interaction model unchanged |

## Art direction regressions

Check the product detail, first useful interaction and portrait framing. These are test briefs, separate from the instructions for production work.

| Prompt | Expected behavior |
|---|---|
| “Here is our grinder GLB and three approved finish options. Choose the color on the product page” | Verify local provenance and variants. Preserve the same scale, light, lens and selected finish across changes. No obligatory search, spin, scroll or duplicate objects. A fallback represents the actual selection. |
| “The same grinder. Show where the grind setting changes. Make another version, with the same logo and colors” | Reframe around the actual adjustment feature and preserve orientation. Show only supported movement. A different background alone is insufficient. |
| “I want to examine the relief of a museum seal. The approved model is already in the project. No animation” | Relief reads through light and viewing angle. A real render at rest, immediate named views if helpful, readable alternative and demand rendering. No scroll choreography or invented detail. |
| “Separate the parts to show what is inside. We only have a scan of the shell” | Identify the missing internal geometry. Use a truthful exterior view or authorized reference. Do not invent parts or silently rebuild. |
| “The original version had many objects. Propose another scene for the same collection using the same models” | Compare how the collection can be inspected, including placement, hierarchy, scale and input. Preserve comparable items and factual size relationships. Check clearance wherever paths change. |

## Automated helpers

This skill has no standalone scripts. For asset checks, use the optional `threejs-asset-pipeline` companion when available, or follow `references/3d.md` with the project's own asset tools. Use the project's build and browser tooling for integration checks. Helper tests do not prove visual quality, collision clearance or automatic skill activation.
