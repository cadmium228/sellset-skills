# Sources and terms of use

## Built-in library

The skill ships with metadata only. The `assets/catalog.json.gz` catalog covers `wyz`, `bart`, and `plink`, and the `assets/field.json.gz` index covers `fs`. The skill includes no audio files. Each selected sound downloads on first use and is cached as described below.

| Bank | Contents | Rights and format |
|---|---|---|
| `wyz` | 320 effects from the [Wyzowl SFX Kit](https://github.com/wyzowl/sfx-kit/tree/92780e7ab0cdfb557497a988089c47f46e8c7412) | [CC0 1.0](https://github.com/wyzowl/sfx-kit/blob/92780e7ab0cdfb557497a988089c47f46e8c7412/LICENSE). Published WAV files created by synthesis. Hashes checked against `sounds.json`. |
| `bart` | 103 files and 6 core effects from the [Barty-Bart collection](https://github.com/Barty-Bart/motion-graphics/tree/3d83d987d658601d8a1269eb691622bdcd427335/skills/sound-effects) | The [manifest](https://github.com/Barty-Bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/skills/sound-effects/sfx/manifest.json) lists the selected OGG files as CC0 1.0. Links point to the creators on Freesound and Kenney. Some files are compressed previews. Converting them to WAV does not restore lost quality. External Mixkit files from `runtime` are not included. |
| `plink` | 274 game effects, each with 4 variations, from [PlinkFX v0.3.0](https://github.com/maximilianfeix/plinkfx/releases/tag/v0.3.0) | Ready-made WAV files from `plinkfx-wav-ogg.zip`. `LICENSE-SOUNDS.txt` applies CC0 1.0 to the audio synthesized by the creators. No engine code is needed. License texts are in `assets/licenses/`. |
| `fs` | 20 recordings by default. With `--online`, you can search and download from 6,716 entries, including those 20. | [FSD50K](https://doi.org/10.5281/zenodo.4060432) via the [sfx-skill v0.1.3 subset](https://github.com/owoevan-dev/sfx-skill/releases/tag/v0.1.3). The file creators specified CC0 1.0. Check rights and provenance against `source`. |

[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) allows modification and commercial use without mandatory attribution. Keep source information in the project. An audio file’s license does not guarantee consent from the people recorded or rights to any work captured incidentally.

FSD50K — Eduardo Fonseca, Xavier Favory, Jordi Pons, Frederic Font, and Xavier Serra, Music Technology Group, Universitat Pompeu Fabra. E. Fonseca et al., “FSD50K: An Open Dataset of Human-Labeled Sound Events”, IEEE/ACM Transactions on Audio, Speech, and Language Processing 30 (2022), 829–852. [Original dataset](https://doi.org/10.5281/zenodo.4060432), [metadata under CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Sound Studio selected entries from the CC0 index, shortened and renamed fields, and added search terms and archive offsets. Rights to the metadata differ from rights to the individual sounds. Preserve this attribution when distributing the index.

## On-demand downloads and caching

`sound.py` retrieves only the selected files needed for `get`, `preview`, or `render`.

- `wyz` and `bart` files download over HTTPS from `raw.githubusercontent.com` at the commits pinned in the table.
- `plink` uses a single HTTP Range request to retrieve the selected file from the pinned release’s `plinkfx-wav-ogg.zip`. The catalog stores archive member offsets, so you do not need the full archive.
- `fs` uses `gh api` to download a byte range from a public release (see below).

Each file is checked against the SHA-256 hash in the catalog. A mismatch is an error. Files are cached in `%LOCALAPPDATA%\scissors\cache\sounds` on Windows and in `$XDG_CACHE_HOME/scissors/sounds` or `~/.cache/scissors/sounds` elsewhere. Override the path with `SCISSORS_CACHE`. You can delete the cache at any time without breaking the skill. It will download what it needs again. In `search` results, `local: true` means that all files for a sound are already cached.

## Extended Freesound search

A search with `--online` reads `assets/field.json.gz` locally. The index supports searches and determines which IDs are accepted. `local: false` means the sound is not yet cached and will download during `get`, `preview`, or `render`. All `wyz`, `bart`, and `plink` sounds and the 20 default `fs` recordings are available without `--online`. For other `fs` entries, you must also specify `--online` when retrieving the files.

```bash
S="$HOME/.agents/skills/scissors"
python -I -X utf8 "$S/scripts/sound.py" search 'camera shutter' --bank fs --online --details --limit 3
```

Retrieving an `fs` file requires the GitHub CLI with access to github.com. For `wyz`, `bart`, and `plink`, ordinary HTTPS is enough without `gh`. If using a GitHub skill, run its standard connection check first. Do not ask for keys in chat. Without the GitHub CLI, use a local recording or a public download from the original page if available and permitted.

```bash
python -I -X utf8 "$S/scripts/sound.py" get fs:249750 --online --out out/camera-01
```

`field.py` uses `gh api` to retrieve the byte range for one selected file from a public release and verifies the path and SHA-256 hash. Only selected material is saved in the project. For reproducible renders after `get`, use `file` to reference the exported WAV and copy the attribution from `sources.json`, including a credit to FSD50K. Do not upload user media for searches. If the release is unavailable, check `gh auth status --hostname github.com` and use a fallback source.

## Myinstants and other external sources

1. For a specific link or title, open [Myinstants](https://www.myinstants.com/) using an available browser skill. Use `Search` and verify the full title, duration, creator, and version. For example, [VINE BOOM SOUND](https://www.myinstants.com/en/instant/vine-boom-sound-70972/) is a sound effect page. A link does not establish usage rights. Do not extract audio from someone else’s video when the original is available.
2. Check the [site terms](https://www.myinstants.com/en/terms_of_use.html), the specific sound page, the original source, and permission for the intended use. The uploader may not be the rights holder. A `Download MP3` button does not mean CC0. Never describe an unknown license as open. If only freely licensed material is allowed, leave out any recording with unclear rights. Offer one verifiable alternative, such as `wyz:boom-hit-strong`, and clearly label it as a substitute.
3. When use is permitted, click `Download MP3` in the browser on the correct sound page. If a tool can download from the visible link, use it. Save the file in a new, separate directory outside the program’s source tree. Do not guess the MP3 URL. A direct HTTP request may return 403. If downloading is unavailable, use an MP3 the user has already provided or share the sound page link with an explanation. Do not bypass site restrictions. Keep the file out of the shared sound bank.
4. For material from the user, Myinstants, Freesound, or another library, use a local WAV, MP3, OGG, FLAC, AIFF, M4A, or Opus file. After decoding, check its duration and the position of the accent. Clips may be up to 5 minutes long. Extract an excerpt first if the source is longer. Plan entries must reflect the actual details and applicable permissions. If no creator is listed, say so explicitly. For CC BY, include the creator, title, link, license version, and any changes made in the final credits or publication description.

Here is a local file event after a permitted download. Replace the example values with verified information. Do not put private correspondence, secrets, or URLs containing access parameters in `proof`.

```json
{
  "frame": 72,
  "file": "../sources/clip-01/accent.mp3",
  "title": "Clip title",
  "source": "Page for the specific recording",
  "author": "Recording creator",
  "license": "Actual basis for permitted use",
  "proof": "Link to terms or permission reference",
  "sync": "peak",
  "gain_db": -12
}
```

The script saves the information you supply. It does not determine the legal terms automatically. If the source cannot be distributed as a standalone file, keep it in a private working directory, use it in the edit, and deliver only the permitted result.

## Maintenance

No build is needed for normal use. Pass the GitHub zipball archives for the Wyzowl and Barty-Bart revisions in the table to `scripts/build_bank.py`, followed by the PlinkFX `plinkfx-wav-ogg.zip` archive, its `library/catalog.gen.json` from the same tag, and the path to a new `assets/catalog.json.gz`. The script places license texts in `assets/licenses/` alongside the catalog. The catalog stores only paths, durations, SHA-256 hashes, URLs, and byte-range offsets. It contains no audio. `scripts/field.py --build <fsd50k-cc0-index.json>` writes only `assets/field.json.gz` and requires an unused destination path. Store downloaded archives separately, pass them as data, work from a different directory, and run Python with `-I`. You do not need any scripts from the archives.
