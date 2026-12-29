# Delivery evidence for web UI

Apply the **Delivery Gate** in `../SKILL.md` first. Select relevant evidence within the allowed verification scope. Use this matrix for a new page, redesign or full review. Skip unrelated rows and combine shared UI and 3D findings. The helper paths below are relative to the skill root. Replace angle-bracket parameters before running a command.

| Area | Relevant evidence |
|---|---|
| Direction | Visitor’s first decision, evidence they can see, change from any supplied baseline and what stays together on a phone |
| Responsive/type | 320/390, 768 and 1440 CSS px; relevant navigation breakpoint; long content and zoom; screenshot paths if available |
| Visual | Readable hierarchy, real media, contrast pairs on actual surfaces; shipped themes only |
| Interaction | Specific clicks/navigation, pending/success/error/retry, no dead controls |
| Keyboard/accessibility | Tab order, focus visibility, Escape/return, labels and error announcements; separate automated from assistive-technology tests |
| Motion | Reduced-motion behavior, no hidden content, no blocked input |
| Performance | Production build, actual LCP asset and dimensions, font loading; measured lab settings/results, field data only if actually available |
| Code | Project lint/type-check/build commands and results, console observations |
| Honesty | Remaining content gaps, backend/integration status, tests not performed |

For live 3D, include the applicable checks from **3D delivery evidence** in `references/3d.md` in the same report. A visual pass needs observed frames, not just a successful load. Report real-device checks separately from emulation.

## Useful test matrix

For changes shared across templates, consider the affected template and a representative sibling; widen coverage for shared primitives. Include the shortest and longest realistic content, mobile keyboard where forms exist, slow/offline requests and error recovery where networking exists. Do not add a theme solely to test it. Do not equate desktop emulation with a real iPhone or a keyboard pass with a screen-reader pass.

LCP ≤2.5 s, INP ≤200 ms and CLS ≤0.1 are good field thresholds at the 75th percentile. Lab Lighthouse is not field INP or proof of CWV compliance. External measurement/validator services require appropriate permission for the URL/content.

## Automated helpers

Use `bash "<skill-dir>/scripts/gate.sh" "<source-dir>"` for scoped pattern review (bash + ripgrep). Exit 0: no pattern matches; 1: review findings; 2: setup/search error. Regex matches may be legitimate; inspect context. A clean run does not verify rendering, semantics or all accessibility issues.

Use hex or numeric CSS `rgb()`/`rgba()` for flat sRGB layers. Quote each color in a shell.

```bash
python "<skill-dir>/scripts/contrast.py" '#6e6e73' '#f5f5f7' --min 4.5
python "<skill-dir>/scripts/contrast.py" 'rgb(255 255 255 / 88%)' '#0006' --backdrop '#1d1d1f'
```

For a translucent background provide the opaque color behind it with `--backdrop`. The helper composites both layers before comparing the unrounded ratio. Exit 0 meets the threshold, 1 falls short and 2 means invalid input. Group opacity, photos, gradients, blur and overlapping surfaces need actual pixel evidence. Run maintenance checks in `scripts/contrast.test.py`, `scripts/gate.test.py` and `tests/` only for applicable helper changes.
