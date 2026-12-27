> **apple-modern-ui** · §11. Media serves content, not an image-count quota.

## 11. Images and media

- Prefer relevant real product images, renders and screenshots with appropriate rights. One useful image can beat six decorative ones. No mandatory minimum image count; text-first services/docs can be complete without a cinematic photo.
- Identify the actual LCP element before prioritizing assets. An LCP image is not lazy-loaded; other above-the-fold images may also need eager loading. Lazy-load appropriate off-screen media, not everything except the hero. Follow the installed framework's documented priority API.
- Use appropriate formats, responsive `srcset`/`sizes` and reserved dimensions/aspect ratio. Art-direct a mobile crop when it improves meaning. Do not turn text-heavy content into an image for visual control.
- Use real UI screenshots, cropped to the relevant task; provide theme variants only if those themes exist. Screenshots are not proof that live controls work. A mockup must not masquerade as an existing shipped feature.
- Video has a useful poster, bounded transfer cost and accessible controls/pause where needed. No audible autoplay. Respect reduced motion and data-saving preferences where available. Provide captions and other alternatives appropriate to the content; do not fake them with an untranslated placeholder track.
- Alt describes the image's purpose in context; decoration uses `alt=""`. Draft asset gaps are clearly marked (§3.3 in the core), listed and resolved/removed before publication.
- Use a consistent crop, light and treatment; do not distort brand marks or add arbitrary color overlays. Device frames and shadows need a content reason, not a default slot.
- Illustrations and generated assets must have a deliberate direction and no misleading claims about real customers, staff, products or documented outcomes. Inspect for artifacts and licensing/consent constraints.
- Prefer CSS/SVG/native behavior for simple effects. Add Lottie or another runtime only for a concrete justified asset need. For real 3D or WebGL, use `3d.md` to check model rights, prepare assets and deliver the live view with a fallback.
