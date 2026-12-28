# Media-led openings

Use this reference after deciding that an image or film carries the opening. If the visitor benefits more from seeing the task, use `art-direction.md` and let the task lead. For a live model, use `scene-direction.md` to frame the subject alongside the actual copy and controls, then `3d.md` for delivery.

For examples of removing competing frames or repositioning controls, see [Composition](visual-examples.md#composition) and [Glass](visual-examples.md#glass).

## Compose around the actual frame

Inspect the source at full size and as a thumbnail. Identify the part that must stay visible, the direction the subject faces, the brightest area and the space left for text. A crop that removes the one distinguishing feature defeats the purpose of the image. Check with the actual words, controls and navigation in place.

- **A photograph with room to one side.** Let the copy occupy that space. Align its nearest edge with a seam, horizon or other stable feature. Give it a separate row as soon as the copy or the subject would collide.
- **An object whose outline matters.** Preserve the whole silhouette, including its contact with the surface. A quiet caption or a short centered name can reinforce its axis. A large title may compete with it. For a family of objects, align their bases and preserve relative scale if known.
- **A close view that shows the craft.** Let texture occupy the frame and keep the name outside it. Provide enough nearby context to identify the whole. This works only if the source has real detail at the intended size.
- **A sequence that explains a change.** Hold the important landmark in place. A matched pair of stills or a user-controlled comparison can explain more than a looping video. Provide a representative poster, keyboard access, an equivalent description and pause controls as applicable.

One photo can support different treatments. If the visitor needs to see a chair's profile, preserve its outline and show the seat height nearby when verified. If the question is how the upholstery joins the frame, the joint can fill the width with a smaller complete view for orientation. The image, text scale and spacing all follow the question.

## Responsive media

Use `picture` for deliberately different crops. Choose the switch from the actual overlap or loss of detail. The paths and dimensions below illustrate one pair of sources. Replace them with available files and intrinsic dimensions. Describe informative imagery in the page language. Use empty alt text only for redundant or decorative media.

```html
<picture class="opening-media">
  <source media="(max-width: 42rem)" srcset="/chair-portrait.webp" width="900" height="1100">
  <img src="/chair-wide.webp" width="1800" height="1000"
       alt="Chair in profile with a curved back and wooden armrests">
</picture>
```

```css
.opening-media, .opening-media img { display: block; inline-size: 100%; }
.opening-media img { block-size: auto; }
```

Keep the natural ratio when it works. For intentional cropping use an aspect ratio on the media container, `object-fit: cover` and an `object-position` selected per crop. Use `contain` when the entire object must remain visible. Add responsive candidates and an accurate `sizes` value for large sources. Only prioritize the actual LCP image. See `media.md` for delivery and `color.md` for contrast.

When placing type on moving media, inspect the most difficult frames. If the contrast or composition cannot hold, reposition the copy on a stable surface. A transparent header, scrim, glass, full-height stage, launch animation and footnote are independent choices. Test the resting layout without any motion, during loading and with enlarged text.

## Optional command for a CLI product

Use only when a real, verified command is the visitor's next action. It can sit in documentation or beside an example. Keep it selectable even without JavaScript. A regular surface usually suffices. The harmless command below illustrates the binding. Replace it with the product's own verified command before delivery.

```html
<div class="command">
  <code translate="no">node --version</code>
  <button type="button" hidden>Copy command</button>
  <span role="status"></span>
</div>
```

```css
.command { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-3); }
.command code { min-inline-size: 0; white-space: pre-wrap; overflow-wrap: anywhere; }
.command button { min-block-size: 44px; }
.command [role="status"]:not(:empty) { flex-basis: 100%; }
```

```js
for (const group of document.querySelectorAll('.command')) {
  const button = group.querySelector('button');
  const code = group.querySelector('code');
  const status = group.querySelector('[role="status"]');
  if (!button || !code || !status || !navigator.clipboard?.writeText) continue;
  button.hidden = false;
  button.addEventListener('click', async () => {
    status.textContent = '';
    try {
      await navigator.clipboard.writeText(code.textContent);
      status.textContent = 'Command copied';
    } catch {
      status.textContent = 'Could not copy. Select the command manually';
    }
  });
}
```

Check the copied string, narrow wrapping and failure feedback. Reuse the existing control style. The command example implies no particular page layout.
