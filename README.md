![Sellset Skills](assets/sellset/00-sellset-skills.png)

# Sellset Skills

Six agent skills for editing short videos, generating voiceovers, building web interfaces with interactive 3D and designing graphics for screen, print and marketplace listings. Install only the ones you need.

| If you need to… | Start with |
| --- | --- |
| Turn footage or a product demo into a short video | [Scissors](skills/scissors/SKILL.md) |
| Generate narration or dialogue with timed subtitles | [Fish Audio](skills/fish-audio/SKILL.md) |
| Design a web interface or add an interactive 3D viewer | [Apple Modern UI](skills/apple-modern-ui/SKILL.md) |
| Explain an offer and guide visitors to one action | [Landing Master](skills/landing-master/SKILL.md) |
| Create or edit a poster, illustration, logo or other static image | [GraphicX](skills/graphicx/SKILL.md) |
| Turn a product photograph into a marketplace cover or slide | [Ozon Graphic](skills/ozon-graphic/SKILL.md) |

## What each skill does

### [Scissors](skills/scissors/)

![Scissors](assets/sellset/01-scissors.png)

Plans and edits short videos for Reels, Shorts, TikTok and similar feeds. Cuts, captions and sound effects follow named markers on one timeline. Scissors keeps titles free of decorative category headings. When editing spoken video, it adds visible captions and saves an editable SRT by default. It can [transcribe Russian speech locally with GigaAM](skills/scissors/references/captions.md).

> Turn `demo.mp4` into a 20-second vertical tutorial. Show the result first, caption the steps and check the exported file against the timeline.

For rendering, see [Windows setup](skills/scissors/references/render.md). The workflow uses Python, FFmpeg, Node.js and a pinned Remotion runtime. The project helper defaults to `assets/runtime`. To use a separate installation, set `MOTIONLAB_HOME` and, for 3D work, `BLENDER_EXE`. You can also store these paths in an optional `local.json` beside `SKILL.md`.

### [Fish Audio](skills/fish-audio/)

![Fish Audio](assets/sellset/02-fish-audio.png)

Finds voices and generates narration, multi-speaker dialogue or separate clips for each line. When you leave casting to the agent, it ranks voices by usage in the target language and compares available previews for clarity, natural delivery and fit. It can export timing data as JSON, SRT or WebVTT. Use Scissors to transcribe an existing recording.

> Choose a warm Russian voice for `narration.txt`. Generate a WAV file and an SRT track for the video editor.

Use PowerShell 7.3+ with the bundled Windows x64 CLI (`bin/fish-audio.exe`) or a compatible `fish-audio` on your `PATH`. Set `FISH_AUDIO_API_KEY` locally or save the key in the Fish Audio wrapper app. Generation sends the script to Fish Audio and can use credits. The `subtitles` command converts saved timing data offline.

### [Apple Modern UI](skills/apple-modern-ui/)

![Apple Modern UI](assets/sellset/03-apple-modern-ui.png)

Designs and reviews responsive pages, storefronts and application screens. The package includes Onest, offline contrast and layout checks, and a [web 3D guide](skills/apple-modern-ui/references/3d.md) for WebGL, Three.js and React Three Fiber. The same skill handles model framing, lighting, accessible controls and fallback views.

> Add a rotatable view of `speaker.glb` beside the product details. Keep the purchase button usable on mobile and show the supplied poster if WebGL fails.

### [Landing Master](skills/landing-master/)

![Landing Master](assets/sellset/04-landing-master.png)

Builds or revises one-page product and service sites. It works from the audience, offer, available evidence and intended action to choose a visual direction, order sections, write copy and build forms. Use it alone for landing-page copy, offers or structure. Pair it with Apple Modern UI from the start for a new landing page, redesign, visual concept or full review.

> Build a one-page site for a photo studio using the supplied portfolio and price sheet. Lead visitors to a booking request and show what happens if the form fails.

### [GraphicX](skills/graphicx/)

![GraphicX](assets/sellset/05-graphicx.png)

Creates, edits and adapts static graphics for screen and print: illustrations, photo composites, posters, covers, banners, logos, packaging and infographics. It works from the brief and supplied material, keeps required content intact and prepares the requested files with suitable dimensions, typography and color. Use Ozon Graphic for marketplace product covers and galleries.

> Turn `event.jpg` and the supplied text into an exhibition poster. Keep the title editable and deliver a 1080 × 1350 PNG plus a square version for social media.

Optional local helpers need Python 3.10+: the [raster tools](skills/graphicx/references/raster.md) use Pillow with ImageCms for image inspection, screen copies and comparison sheets; the [vector tools](skills/graphicx/references/vector.md) use PySide6 with QtSvg to outline SVG text or export PNG. The skill can also work in the project's existing image editor.

### [Ozon Graphic](skills/ozon-graphic/)

![Ozon Graphic](assets/sellset/06-ozon-graphic.png)

Uses a real product photograph and verified specifications to create covers and gallery slides for Ozon, Wildberries and Yandex Market. It checks marketplace overlay zones, product visibility and claims, then produces editable HTML, a standalone HTML file, a PNG and a 240-pixel thumbnail. The [composition guide](skills/ozon-graphic/references/composition.md) explains how to frame different product shapes.

> Use `backpack.png` to make a clean Wildberries cover and an Ozon slide showing the zip pocket. Do not add a capacity claim without a specification.

The builder uses Python, Pillow, NumPy, Playwright and Chromium. See [environment setup](skills/ozon-graphic/SKILL.md#environment) for optional cutout tools. Russian labels, search terms and test cases are intentional where they exercise language-specific behavior.

## Install

### Codex on a new computer

With Node.js installed, list the skills, then install the ones you want. This example copies Scissors and Fish Audio to your user account.

```bash
npx skills add cadmium228/sellset-skills --list
npx skills add cadmium228/sellset-skills -g -a codex --skill scissors fish-audio --copy
```

To install all six, use `--skill '*'` in place of `--skill scissors fish-audio`. To install GraphicX on its own, use `--skill graphicx`. Check for existing copies in both `~/.agents/skills/` and `~/.codex/skills/` first. Back up local edits before reinstalling.

### Manual installation

Clone the repository with GitHub CLI.

```bash
gh repo clone cadmium228/sellset-skills
cd sellset-skills
```

Copy an entire directory from `skills/` into a skill root supported by your agent. For ZCode, use `~/.agents/skills/` for personal use or `.agents/skills/` in the target project for project-only use. Check for an existing copy first: a skill with the same name under `~/.zcode/skills/` can take precedence.

This Bash or Git Bash example installs Scissors and Fish Audio together and skips existing copies.

```bash
(
  set -e
  dest="$HOME/.agents/skills"
  mkdir -p "$dest"
  for skill in scissors fish-audio; do
    if [ -e "$dest/$skill" ] || [ -L "$dest/$skill" ]; then
      printf 'Already present: %s\n' "$dest/$skill"
    else
      cp -R "skills/$skill" "$dest/$skill"
    fi
  done
)
```

Start a new session and check that the skills appear in the skills menu. Read each `SKILL.md` before using its tools. Copying a skill does not install dependencies, download models or configure a render environment.

## Package layout

Each package has a `SKILL.md` entry point. Other directories vary by skill.

```text
skills/<name>/
├── SKILL.md       Entry point and task routing
├── agents/        Agent interface metadata
├── assets/        Fonts, templates, examples or catalogs
├── bin/           Bundled command-line tools
├── references/    Detailed guides for specific tasks
├── scripts/       Tools used by the workflow
└── tests/         Regression tests and review scenarios
```

## Checks

From the repository root, run the Scissors tests or the Apple Modern UI layout checks with Python 3.10 or later.

```bash
python -I -B -X utf8 -m unittest discover -s skills/scissors/tests
python -I -B -X utf8 skills/apple-modern-ui/tests/fixtures.test.py
```

Scissors tests use packages including NumPy and SoundFile. The layout checks need Bash and ripgrep, and some checks use Node.js. Review the final video, page or product thumbnail separately.

## Assets and attribution

Keep the license and credit files bundled with fonts, libraries and examples. Check usage rights for each project asset separately. A catalog entry or example image does not grant permission to reuse it in a campaign.
