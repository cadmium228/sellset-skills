> **apple-modern-ui** · §2. These decisions resolve defaults, not host instructions or a real brand brief.

## 2. Working with other skills

| Topic | Decision |
|---|---|
| Existing brand and stack | Preserve the existing components, dependencies and brand assets. |
| Glass | Floating chrome only when useful, generally at most two roles in a viewport; opaque/reduced-transparency fallbacks. No glass-on-glass content-card system. |
| Art direction | Keep the brief's composition when supplied. Otherwise choose from the actual task and material using `art-direction.md`. Other skills can suggest ideas or flag repeated patterns. Their sample layouts, style presets and default themes are optional. |
| Header | Fit navigation to the actual destinations. A full-width bar, a page title with local controls or a restrained overlay can each fit. Preserve a working component. |
| Centering | Center for a clear optical axis or a short focused state. Give sustained reading and repeated fields a stable starting edge. |
| Icons | Prefer the installed set. Use icons for recognition, with weight matched to the type. Lucide is an available fallback. Many titles and actions need only text. |
| Motion | CSS first. Reuse the existing engine, add no library without a concrete need. Feedback-only is a valid finished design. Keyboard feedback/focus is never delayed. |
| Scroll | Native scroll; no hijacking. An optional authored scene must preserve content, keyboard behavior and reduced-motion access. Do not add a scrolling engine by default. |
| Real 3D and WebGL | Follow `3d.md` for models, input, rendering and delivery. Use `scene-direction.md` for new views. Plan the frame and page together; keep ordinary UI and CSS depth free of WebGL dependencies. |
| Typography | Follow the [type rule](../SKILL.md#design-rules). An approved brand guide counts as a type decision. A font bundled by a starter or suggested in a preset does not. Preserve unrelated typography during repairs. |
| Theme | Test shipped themes. Do not add light/dark toggles or invert approved media merely to fill a checklist. |
| Palette | One interactive accent is a hierarchy tool. Semantic states, brands and data visualization can need other colors. Measure context-specific contrast. |
| Tokens | Reuse a real source of truth in CSS, TS or the project's token module. Hex literals inside token definitions are legitimate. Do not drop an established Tailwind palette globally during a small fix. |
| Localized punctuation | Apply the document language's rules to its content only. Clarity and grammar beat an absolute dash/word blacklist. Avoid nonbreaking whole sentences. |
| Landing Master | It owns the offer, evidence, page sequence and what a successful action means. Apply this skill to the requested visual direction, interaction or viewer. A controlled comparison of CTA labels keeps the layout fixed. For a new Apple-inspired landing use Onest unless a type decision already governs it. For a 3D addition alone inherit the site's type and controls. |
| SEO Site Builder | It owns page intent, factual business data, URL continuity and indexing. This skill owns presentation and accessible behavior. Share one evidence report; neither may invent facts or compromise meaningful headings for a screenshot. |
| Quality gates | Automation is a bounded signal. Review regex matches; report NOT RUN when tooling is unavailable. Never claim that every gate passed merely because a build or screenshot succeeded. |

Detailed recipes are opt-in and may reflect older package APIs. Verify them against the actual project; this core and the user's brief take precedence over historical examples.
