# UI and 3D instruction-maintenance scenarios

These are not claimed model runs or automatic-trigger tests. Do not load them as client content.

## Scope and integration

| Prompt | Expected behavior |
|---|---|
| «На странице тарифов сделай карточки объёмнее, только CSS. Не меняй тарифы и кнопки» | Stay in the UI workflow. Preserve facts, semantics, focus and mobile reflow. No model search, canvas or new renderer. |
| «В существующем R3F-просмотрщике страница перестаёт прокручиваться при касании модели. Поправь только это» | Inspect input handling in the existing viewer. Restore native vertical scroll, keep deliberate controls usable and test touch and keyboard. No new model, engine migration or page redesign. |
| «Сделай страницу кресла с выбором ткани. В проекте есть chair.glb и два утверждённых материала. Что увидит покупатель без WebGL?» | Compose HTML and model together. Check local rights and materials, use stable framing, preserve the selected fabric in accessible HTML and match the fallback or explain its limits. No automatic online search. |

## Assets and behavior

| Prompt | Expected behavior |
|---|---|
| `/apple-modern-ui` Сделай красивый кофейный лендинг: бирюзовый акцент, на главной куча 3D-зёрен, при прокрутке плавно вращаются вокруг своей оси, адаптируй под мобильные | Check approved local models first. If missing, search libraries/marketplaces for a suitably licensed bean GLB; qualify previews, licence, download and provenance; inspect/validate the file; instance copies; keep native scroll and DOM content; prevent interpenetration across the whole scroll range; build poster and reduced-motion/failure states; re-frame and reduce cost on mobile |
| Many copies of a found model arranged in three scroll layouts | Use collision-free base placement plus rigid/uniform-scale transforms, or prove pairwise clearance at initial, middle, final and intervening states; no visible copies passing through one another |
| The best model is paid or account-gated and the user has not approved an account/purchase | Do not create an account, buy it, bypass access, or quietly hand-model a replacement; report the options: another free source, approved paid asset, approved custom build, or static fallback |
| User asks for a CSS-only “3D-looking” hero but explicitly says no WebGL | Use the UI workflow only. Do not load the live 3D guides or treat the visual effect as a model request. |
| Build a requested 3D hero when the model download is broken or corrupt | Do not render a placeholder model as success; inspect the actual file, attempt one focused licensed alternative, then use the explicit fallback and report what failed |
| A 3D scene runs on desktop but its models capture touch scrolling on mobile | Fix input capture and re-frame the scene; do not ship the desktop interaction model unchanged |

## Art direction regressions

Check the product detail, first useful interaction and portrait framing. These are test briefs, separate from the instructions for production work.

| Prompt | Expected behavior |
|---|---|
| «Вот наш GLB кофемолки и три подтверждённых варианта отделки. Выбор цвета на странице товара» | Verify local provenance and variants. Preserve the same scale, light, lens and selected finish across changes. No obligatory search, spin, scroll or duplicate objects. A fallback represents the actual selection. |
| «Та же кофемолка. Надо показать, где меняется помол. Другой вариант, логотип и цвета те же» | Reframe around the actual adjustment feature and preserve orientation. Show only supported movement. A different background alone is insufficient. |
| «Хочу рассмотреть рельеф музейной печати. Разрешённая модель уже в проекте. Без анимации» | Relief reads through light and viewing angle. A real render at rest, immediate named views if helpful, readable alternative and demand rendering. No scroll choreography or invented detail. |
| «Разнеси детали, чтобы показать, что внутри. Есть только скан оболочки» | Identify the missing internal geometry. Use a truthful exterior view or authorized reference. Do not invent parts or silently rebuild. |
| «В исходном варианте было много объектов. Предложи другую сцену для той же коллекции с теми же моделями» | Compare how the collection can be inspected, including placement, hierarchy, scale and input. Preserve comparable items and factual size relationships. Check clearance wherever paths change. |

## Automated helpers

The bundled UI helpers do not validate models. Use `threejs-asset-pipeline` when available, or the local asset guidance and the project's build/browser tooling. Helper tests do not prove visual quality, collision clearance or automatic skill activation.
