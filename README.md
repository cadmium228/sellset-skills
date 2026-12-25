# Sellset Skills

Five agent skills for editing short videos, building web interfaces and creating marketplace product images. Each package contains its own instructions, reference material, assets, tools and tests. Install only the ones you need.

| If you need to… | Start with |
| --- | --- |
| Turn footage or a product demo into a short video | [Scissors](skills/scissors/SKILL.md) |
| Design a web interface or refine an existing one | [Apple Modern UI](skills/apple-modern-ui/SKILL.md) |
| Put an interactive 3D product on the web | [Apple Modern UI 3D](skills/apple-modern-ui-3d/SKILL.md) |
| Explain an offer and guide visitors to one action | [Landing Master](skills/landing-master/SKILL.md) |
| Turn a product photograph into a marketplace cover or slide | [Ozon Graphic](skills/ozon-graphic/SKILL.md) |

## What each skill does

### [Scissors](skills/scissors/)

Plans and edits short videos for Reels, Shorts, TikTok and similar feeds. It connects the opening shot, evidence and payoff to named frames on a single timeline. Captions, cuts and sound effects can then follow the same markers when the edit changes. Use it for a script or critique on its own, or for an editable Remotion project and a checked export.

> Turn `demo.mp4` into a 20-second vertical tutorial. Show the result first, caption the steps and check the exported file against the timeline.

For rendering, see [Windows setup](skills/scissors/references/render.md). The workflow uses Python, FFmpeg, Node.js and a pinned Remotion runtime. Blender is optional for 2D edits.

### [Apple Modern UI](skills/apple-modern-ui/)

Designs or reviews responsive pages, storefronts and application screens. It sets the visual hierarchy, typography, spacing, controls and motion, then checks how the layout behaves with a keyboard, on narrow screens and with reduced motion. The package includes Onest, interface references and offline checks for contrast and recurring layout issues.

> Refine the checkout in `src/checkout/`. Keep the payment flow intact, make validation errors easy to find and check the mobile layout.

### [Apple Modern UI 3D](skills/apple-modern-ui-3d/)

Handles the 3D scene: model preparation, framing, light, materials, camera movement and input. It covers WebGL, Three.js and React Three Fiber, including what to show before loading or when rendering is unavailable. Use it alongside **Apple Modern UI** when the scene shares space with page copy or controls. The base skill handles the interface; the 3D skill handles the object and camera.

> Add a rotatable view of `speaker.glb` beside the product details. Keep the purchase button usable on mobile and show the supplied poster if WebGL fails.

The [asset inspector](skills/apple-modern-ui-3d/scripts/inspect_asset.py) reads local glTF 2.0 metadata without fetching linked files. Use the [manual scenarios](skills/apple-modern-ui-3d/tests/scenarios.md) to review interaction and fallback behavior.

### [Landing Master](skills/landing-master/)

Builds or revises one-page product and service sites. It works from the audience, offer, available evidence and intended action to choose a visual direction, order sections, write copy and build forms. Use it when the problem is what a page should say and how visitors should respond. Choose Apple Modern UI instead when the flow is already settled and the interface needs work.

> Build a one-page site for a photo studio using the supplied portfolio and price sheet. Lead visitors to a booking request and show what happens if the form fails.

### [Ozon Graphic](skills/ozon-graphic/)

Uses a real product photograph and verified specifications to create covers and gallery slides for Ozon, Wildberries and Yandex Market. It checks marketplace overlay zones, product visibility and claims, then produces editable HTML, a standalone HTML file, a PNG and a 240-pixel thumbnail. The [examples](skills/ozon-graphic/assets/examples/README.md) show how the composition changes with the product shape.

> Use `backpack.png` to make a clean Wildberries cover and an Ozon slide showing the zip pocket. Do not add a capacity claim without a specification.

The builder uses Python, Pillow, NumPy, Playwright and Chromium. See [requirements](skills/ozon-graphic/SKILL.md#requirements) for optional cutout tools. Russian labels, search terms and test cases are intentional where they exercise language-specific behavior.

## Install

Clone the repository with an account that has access:

```bash
gh repo clone cadmium228/sellset-skills
cd sellset-skills
```

Copy an entire directory from `skills/` into a skill root supported by your agent. For ZCode, use `~/.agents/skills/` for personal use or `.agents/skills/` in the target project for project-only use. Check for an existing copy first: a skill with the same name under `~/.zcode/skills/` can take precedence.

For example, install both Apple packages from Bash or Git Bash without overwriting an existing directory:

```bash
(
  set -e
  dest="$HOME/.agents/skills"
  mkdir -p "$dest"
  for skill in apple-modern-ui apple-modern-ui-3d; do
    if [ -e "$dest/$skill" ] || [ -L "$dest/$skill" ]; then
      printf 'Already present: %s\n' "$dest/$skill"
    else
      cp -R "skills/$skill" "$dest/$skill"
    fi
  done
)
```

Start a new session and check that the skill appears in the skills menu. Read its **Requirements** section before using its tools. Copying a skill does not install software, download models or configure a render environment.

## Package layout

Every package has the same structure. Each `SKILL.md` uses **Purpose → Requirements → Workflow → Verification → Resources**.

```text
skills/<name>/
├── SKILL.md       Entry point and task routing
├── assets/        Fonts, templates, examples or catalogs
├── references/    Detailed guides for specific tasks
├── scripts/       Tools used by the workflow
└── tests/         Regression tests and review scenarios
```

From the repository root, run one package's automated tests with Python 3.10 or later:

```bash
python -I -B -X utf8 -m unittest discover -s skills/scissors/tests
```

Replace `scissors` with any other package name. Tests may need the tools listed in that package, including Bash, ripgrep, Node.js or Chromium. Passing automated checks does not replace watching a final edit, testing a page in a browser or inspecting a product thumbnail.

## Assets and attribution

Keep the license and credit files bundled with fonts, libraries and examples. Check usage rights for each project asset separately. A catalog entry or example image does not grant permission to reuse it in a campaign.
