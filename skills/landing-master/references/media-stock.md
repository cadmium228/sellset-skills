# Stock media for landings

Photos and video make or break a local-service landing. Source them legally, keep one visual story, optimize hard, and write down where everything came from.

## 1. Sources and licences

| Source | Typical use | Starting points only. Verify the actual file, tier, use and attribution terms before shipping. |
|---|---|---|
| **Pexels** — pexels.com | Large free photo and video library; strong on people-at-work, clinics, cafes, interiors | Pexels License: free for commercial and personal use, modification allowed, attribution not required, no selling unmodified copies, no implying endorsement by people/brands shown |
| **Unsplash** — unsplash.com | Editorial-quality photos, strong interiors/portraits | Unsplash License: free to use, attribution appreciated; no compiling to a similar service, no selling unmodified |
| **Pixabay** — pixabay.com | Photos, video, vectors | Pixabay Content License: free commercial use, some restrictions on redistribution |
| **Mixkit** — mixkit.co | Stock video loops | Check whether the particular clip permits commercial use and modification. Retain any restrictions on redistribution. |
| **Coverr** — coverr.co | Short video loops | Confirm the applicable terms and attribution for this download. |

Rules:

- Record the local file, source page, author, licence and acquisition date in the project's `assets/credits.md`. Preserve licence files. Include visible attribution if the terms require it. For a self-contained single HTML file keep the record and required licence text inside that document. Use only media that can be embedded with those terms.
- Do not use a photo of a real person in a way that implies they endorse the business, are a doctor of this clinic, or are a patient. In a demo the whole business is fictional and labelled; in a real project use the client's own shoot or a clearly illustrative photo with a caption. For demo review avatars use a licensed portrait photo with a plain demo note or no avatar at all — never initials circles, silhouettes or emoji.
- Do not download, re-host or hotlink the reference site's images, logos or texts.
- Download originals into a build folder (not into the repo's final assets); commit only the processed web-friendly variants.
- Avoid stock clichés: handshake, arms-crossed team, laptop with chart, generic open-plan office, white coat on blue background, thumbs-up. Search for the specific action/place/result.

## 2. Finding a consistent set

1. List the buyer questions that actually need images. Plan views for the opening, service, detail or result only where they support a decision. Reuse a good image or crop when it carries the next point.
2. Search in English: `veterinarian`, `veterinary clinic`, `vet examining dog`, `cat at vet`, `dog dental vet`, `barista espresso`, `coffee roastery`, `dentist patient`, `repair workshop`. Search video separately: `veterinarian`, `cafe`, `workshop`.
3. **Prefer a consistent shoot.** Compare light, setting, people and action in the available series. Keep illustrative stock clearly distinct from actual team and client work.
4. Collect candidates, make a contact sheet, and choose by: does the subject survive a 16:10 and 4:5 crop? Is there quiet space for text (hero)? Does it show a specific action rather than a posed handshake?
5. Note the author name while you are on the page — you will need it for credits.

### Obtaining files

Use approved project files first. Follow the host’s search and retrieval rules for public sources. Check the original licence and use the provider’s authorized download option. A preview, an accessible URL or a successful request alone does not confer usage rights. If an asset is unavailable, choose another suitable source or explain the missing material.

Keep the original separate from processed variants. Verify the file format, dimensions or duration and crop before embedding. Never transmit private project files to an external service as part of sourcing.

## 3. Processing with `<skill-dir>/scripts/prepare_media.py`

Run `prepare_media.py` from the project root with the installed skill path. Supply the output directory separately from the base name. Keep originals and approved versions separate. New variants use `<name>-<width>.webp`. A successful run may replace earlier derivatives with the same names.

```bash
# Card photo: 16:10, two widths, focus point moves the crop toward the face (0..1)
python "<skill-dir>/scripts/prepare_media.py" image src/6235017.jpg assets/img svc-terapevt \
  --widths 1200,800 --ratio 16:10 --focus 0.45,0.5 --quality 76
# → svc-terapevt-1200.webp (1200x750), svc-terapevt-800.webp (800x500)

# Gallery portrait: 4:5, one width
python "<skill-dir>/scripts/prepare_media.py" image src/6235112.jpg assets/img gal-1 \
  --widths 800 --ratio 4:5 --focus 0.5,0.4

# Hero video from a 16:9 source. Cut 3–9 s, play forward and reverse, 1280×720, silent.
python "<skill-dir>/scripts/prepare_media.py" video src/hero-src.mp4 assets/video hero \
  --width 1280 --crf 29 --trim 3:9 --pingpong --poster-at 2.5 --poster-quality 72
# → hero.mp4 + hero-poster.webp
```

What to know:

- **Responsive images.** Choose `--ratio` by placement. A 16:10 card and a 4:5 portrait require different crops. By default both output dimensions must fit the crop after orientation. If a width is skipped, omit that URL from `srcset`. The reported HTML dimensions use the largest file produced. `--allow-upscale` is explicit and adds no source detail.
- **Focus:** `--focus X,Y` picks the crop window (0 = left/top, 1 = right/bottom). For a portrait source cropped to 16:10 you only keep ~35 % of the height — check the result visually; the script cannot see faces.
- **Video.** Use a positive even `--width`. The encoder keeps the source display ratio to even-pixel precision and outputs square pixels. With ffprobe, read the actual size from the result. `--trim 3:9 --pingpong` plays the selected interval forward and backward. Keep the clip short because the reverse filter buffers frames.
- **Poster.** The default frame is at 1 s, falling back to the first frame for a short clip. An explicit `--poster-at` refers to the output timeline. A missing requested frame fails the run before publishing the new clip. Use `--no-poster` for MP4 only. An older poster with that name stays untouched.
- **Budgets:** card photo 15–60 KB, gallery 20–70 KB, about photo ≤ 80 KB, hero poster ≤ 60 KB, hero video ≤ 1.5 MB (10–15 s). If over, lower `--width` or raise CRF 2–3 points.
- Inspect the crops when permitted. A contact sheet, if useful, is a separate step. The utility reports derivatives, dimensions and sizes.

## 4. Embedding images

```html
<img src="assets/img/svc-terapevt-800.webp"
     srcset="assets/img/svc-terapevt-800.webp 800w, assets/img/svc-terapevt-1200.webp 1200w"
     sizes="(min-width: 64rem) 30vw, (min-width: 40rem) 45vw, 100vw"
     width="1200" height="750" loading="lazy" decoding="async"
     alt="Veterinarian examines a Spitz with a stethoscope on the table">
```

- `width`/`height` always: they reserve the aspect ratio and prevent CLS.
- `loading="lazy"` for everything below the first screen; the hero poster, about photo and first row of cards may stay eager. Only the actual LCP asset gets `fetchpriority="high"` (the poster or hero image) — do not preload every image.
- `alt` describes the purpose in context ("Veterinarian examines a Spitz…"), not keywords. Decorative images `alt=""`.
- Captions (`<figcaption>`) for gallery items and any demo-data note.

## 5. Video hero

This example uses a silent, decorative 16:9 source at 1280×720. Set the dimensions to match the measured output. Keep the offer and action available without the video.

```html
<div class="hero__media">
  <video class="hero__video" id="hero-video" muted loop playsinline preload="none"
         poster="assets/video/hero-poster.webp"
         data-src="assets/video/hero.mp4"
         width="1280" height="720" aria-hidden="true" tabindex="-1"></video>
  <div class="hero__scrim" aria-hidden="true"></div>
  <button class="media-toggle" id="hero-toggle" type="button" hidden>
    <!-- custom two-bar / play SVG, 16 px -->
    <span>Pause</span>
  </button>
</div>
```

Rules and wiring:

- **No `autoplay` attribute in HTML.** JS attaches `data-src` and calls `play()` only when `matchMedia('(prefers-reduced-motion: no-preference)').matches` and `navigator.connection?.saveData !== true`. Otherwise the poster stays — that is also the no-JS state.
- While the video loads, the poster is visible; give the hero container a solid deep-brand background so the first paint is never white text on white.
- **Pause control** — any auto-playing motion over 5 s needs a visible pause mechanism (WCAG 2.2.2). Use a **labelled text toggle** ("Pause" / "Play") with a custom two-bar/play mark on a compact opaque surface at the video edge. Avoid floating round icon buttons. 44 px target, label and `aria-label` change with state, starts hidden and becomes available when playback can be attempted. A blocked autoplay keeps an explicit Play control. Preserve a manual pause when the tab or hero is hidden and shown again. Use the shared playback checks in [recipes.md](recipes.md) §5. Pause when the hero scrolls out of view (IntersectionObserver) to save battery, resume only if the user has not paused manually. Framework implementation: `recipes.md` §5.
- `muted` + `playsinline` are required for mobile autoplay; `loop`; no audio track (`-an`).
- **Contrast:** the scrim is part of the media layer. Check the poster and the brightest frame (sample the screenshot in the browser or render a frame with ffmpeg) against `visual-language.md` → Dark media overlay. Fix with a stronger gradient or reposition copy, never with text-shadow alone.
- Mobile: keep the video (it is small) or hide it under `@media (max-width: …)` and show the poster (`<img>` or `poster` only). Ensure the crop keeps the subject: `object-fit: cover; object-position: 60% 40%`.
- Do not put essential information only in the video; captions/transcript are needed only if it carries spoken content (ours does not: silent B-roll).

## 6. Alpha cutouts and product renders (style Vitrine)

The Vitrine hero needs the product as a **transparent PNG/WebP** standing in front of the wordmark. Three ways to get one, best first:

1. **Authorized product render.** When the brief includes modeling and verified geometry is available, render the product on transparency. In Blender use `scene.render.film_transparent = True` and `image_settings.color_mode = 'RGBA'`. Convert via `python "<skill-dir>/scripts/prepare_media.py" image render.png out/ name --widths 1100,700 --ratio 13:14 --alpha`. Keep camera and light fixed across approved colorways. Use a rim or key light to separate a dark object from dark lettering.
   - Blender headless one-liner: `blender --background --factory-startup --python-exit-code 1 --python render_product.py -- <outdir>` (EEVEE renders two 1300×1400 frames in a few seconds; `--alpha` WebP at 1100 px lands around 40–60 KB).
   - Keep a copy of the render script in the project (`scripts/` or next to the assets) — the product colours are then a one-line change.
2. **Licensed cutout PNG** from a stock/PNG source with a clear commercial licence — check the licence per file and record it in `credits.md`.
3. **Key a studio photo on a plain background** (flood-fill / chroma key from the border, feather the matte, inspect edges at 100 %). Works only on uniform backgrounds, struggles with soft shadows and white products on white; treat as a last resort and inspect the rim.

Rules: `alt` for informative cutouts (product + colourway) or `alt=""` + `aria-hidden` when the same product is already described by the heading; always set `width`/`height`; serve 700/1100 px variants; add the demo label when the render is a fictional product. Never cut out a photo of a real branded product for a fictional shop.

### 3D models (style Orbit)

Orbit needs a real model: export glTF/GLB from Blender with Draco or meshopt compression, target ≤ ~1.5 MB, plus a poster render from the opening camera (≤ ~110 KB, reserved `width`/`height`). Keep the export script in the project. Never use a downloaded model without a licence that covers web display; record it in `credits.md`.

## 7. `assets/credits.md` template

```markdown
# Media credits

| File | What it shows | Source | Author | Licence | Downloaded |
|---|---|---|---|---|---|
| assets/video/hero.mp4 + hero-poster.webp | Veterinarians examine a Spitz | https://www.pexels.com/video/doctor-checking-the-dog-6235740/ | Tima Miroshnichenko | Pexels License | 2026-12-19 |
| assets/img/svc-terapevt-*.webp | Veterinarian with a stethoscope | https://www.pexels.com/photo/6235017/ | Tima Miroshnichenko | Pexels License | 2026-12-19 |
```

Record the licence checks actually performed. Identify illustrative stock where it could be mistaken for a client, patient, endorser or finished project. Keep any required public attribution and ship the applicable licence text.
