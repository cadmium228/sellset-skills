# FFmpeg: подготовка, сборка и экспорт

Скрипты `scripts/probe.py`, `scripts/frames.py`, `scripts/export.py` лежат в `scissors/scripts/`; запускай их с `python -I -X utf8 "$S/scripts/<имя>.py"`.

- `probe.py IN...` — размер, приблизительный fps, поворот, признаки HDR, длительность, звук. Встроенная обложка с флагом `attached_pic` не считается видеорядом. При `duration unknown` не подставляй ноль. Скрипт обходит весь список и возвращает код 1, если хотя бы один файл не удалось разобрать. `ERROR` — не «немое видео».
- `export.py IN OUT --preset instagram|tiktok|shorts|youtube|master|preview` — перекодирование; ограничения в §3.
- `frames.py IN OUTDIR (--times 0.5,3,7.2 | --every 1 | --cuts) [--sheet]` — дополнительные кадры для отбора. Не повторяй лист `review.py` без причины.

## 1. Probe and normalise first

Phone footage traps:
- **Rotation**: iPhone stores landscape pixels + a rotation flag. ffmpeg auto-rotates on decode (`-noautorotate` disables). OpenCV `VideoCapture` may **not** — check `frame.shape` and rotate yourself.
- **FPS и VFR**: сохрани частоту существующего монтажа или основной съёмки, в том числе `30000/1001`. Разница `r_frame_rate` и `avg_frame_rate` в `probe.py` — сигнал, не диагноз. При сомнении проверь интервалы показа (`ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=best_effort_timestamp_time -of csv=p=0 IN.mov` на нужном диапазоне). У VFR режь по временным меткам, не по `номер / средний fps`. Для покадровой сборки выбери общую CFR по задаче, один раз согласуй с ней рабочие копии и финальный конформ, например `-vf fps=30000/1001`. Сверь длительность, синхрон и равномерность движения. [FFmpeg](https://ffmpeg.org/ffmpeg.html#Video-Options) может добавлять или отбрасывать кадры при смене частоты; это не новые фазы движения.
- **HDR**: `color_transfer=arib-std-b67` (HLG) or `smpte2084` (PQ). Untouched, it looks washed out/grey in SDR. Tone-map:

```bash
# HDR (HLG or PQ) -> SDR Rec.709, CPU zscale path
-vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
```
`hable` = filmic; `mobius` keeps more saturation. If zscale is missing, use `libplacebo` (`-vf libplacebo=tonemapping=bt.2390:colorspace=bt709:color_primaries=bt709:color_trc=bt709`).

- **Apple Log / camera log**: apply the manufacturer's Log → Rec.709 LUT first (`lut3d=AppleLog_to_Rec709.cube`), then grade.
- **10-bit sources**: keep 10-bit through intermediates (`-pix_fmt yuv422p10le` ProRes or `yuv420p10le` x265) when grading heavily; convert to 8-bit `yuv420p` only at final export for social.

## 2. Architecture of a build script

```
sources/ (never modified)
edit/
  build.py          # regenerates everything from sources + data files
  edl.json          # optional source selections, see agents.md
  segments/         # reusable high-quality intermediates when needed
  overlays/         # PNG / PNG-sequence / ProRes 4444 / WebM alpha
  preview.mp4, final.mp4
```

Короткий фрагмент можно собрать из оригиналов одним фильтрграфом и закодировать один раз. Для повторяемых итераций храни отбор отдельно (исходные `in/out` по `agents.md`), кешируй только неизменившиеся сегменты. Черновые прокси в финал не подставляй. При промежуточных проходах:

1. Объедини обрезку, скорость, кадрирование, цвет и согласование частоты за один проход на клип. Для мастера без потерь используй, например, FFV1 с подходящей глубиной и субдискретизацией. ProRes 422 HQ и x264 CRF 10 — качественные, но не математически без потерь.
2. **Concat** segments with the concat demuxer and `-c copy` when no transitions are needed (all segments must share codec, resolution, fps, pix_fmt, timebase).
3. **Overlays and text** in one final pass over the concatenated video, then encode once to the delivery spec.
4. Audio is built separately (music + SFX + dialogue → one WAV), then muxed in the final pass.

### Accurate trim

```bash
# Example: 30 fps SDR project, video only. Use your sequence rate; no scaling if not needed.
ffmpeg -n -ss 12.40 -i IN.mov -t 2.333 -vf "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" \
  -c:v libx264 -crf 10 -preset medium -pix_fmt yuv420p -an seg_003.mp4
```
Never use `-c copy` for trims that must be frame-accurate (it snaps to keyframes).

### Fill 9:16 from 16:9

- **Crop** (cover): `scale=-2:1920,crop=1080:1920:(iw-1080)*X:0` with X 0..1 to choose the subject position (track it if the subject moves).
- **Blurred background** (contain): `split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2`

### Concat

```bash
# list.txt:  file 'segments/seg_001.mp4'  (one per line)
# Use a local list you created, with safe relative paths only.
ffmpeg -n -f concat -i list.txt -c copy joined.mp4
```

### Transitions with xfade

```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
 "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5,format=yuv420p[v]; \
  [0:a][1:a]acrossfade=d=0.5[a]" -map "[v]" -map "[a]" out.mp4
```
`offset` = first clip duration − transition duration. Types: fade, fadeblack, fadewhite, wipeleft, slideup, smoothleft, circleopen, radial, zoomin, hblur, pixelize, dissolve… Chain offsets cumulatively for many clips (each xfade shortens the total by its duration).

### Overlays

```bash
# static PNG (full-frame, transparent) for the whole video — no -loop needed
[0:v][1:v]overlay=0:0:format=auto
# time-limited
overlay=0:0:enable='between(t,2.0,5.5)'
# animated overlay clip starting at T in the output
[1:v]setpts=PTS-STARTPTS+T/TB[ov];[0:v][ov]overlay=0:0:eof_action=pass
```
Alpha overlays: PNG sequence (`-framerate 30 -i ov/%04d.png`), ProRes 4444 (`-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`), or VP9 WebM (`-c:v libvpx-vp9 -pix_fmt yuva420p`).
Don't `-loop 1` a 4K RGBA PNG for long videos; it eats RAM. A single-image input is repeated by overlay automatically.

Piping raw frames from Python (PIL/OpenCV compositing) into ffmpeg:
```python
p = subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
                      "-c:v","libx264","-crf","12","-pix_fmt","yuv420p","out.mp4"], stdin=subprocess.PIPE)
p.stdin.write(frame.tobytes())   # numpy uint8 HxWx3, per frame
```
Read source frames the same way (`-f rawvideo -pix_fmt rgb24 -`), which avoids OpenCV rotation and codec issues.

### Speed

- Constant: `setpts=PTS/2` (2x) + `atempo=2.0` (atempo range 0.5-100; chain for more).
- Smooth slow-mo from 30 fps: `minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1`, then `setpts=2*PTS`. Check for warping on edges/hands.
- Variable speed ramps: render frame-by-frame from a time-map (see `beat-sync`), never stack many `setpts` expressions.

### Subtitles (last)

```bash
-vf "subtitles=captions.ass:fontsdir=fonts"     # ASS gives full styling control
```

## 3. Профили экспорта

`export.py` — финальное кодирование одного обычного SDR-видео, не монтаж и не архив произвольных потоков. Выбери **новое имя**: внутри используется `-y`. Для конкретного проекта проверь `scripts/export.py` → `PRESETS`. Встроенные профили:

| `--preset` | Размер по умолчанию | Видео | Аудио |
|---|---|---|---|
| `instagram` / `tiktok` | 1080×1920 | H.264 High, CRF 17, предел 25 / 20 Мбит/с | AAC 48 кГц, 320 / 256 кбит/с |
| `shorts` / `youtube` | 1080×1920 / 3840×2160 | H.264 High, CRF 16 | AAC 48 кГц, 320 кбит/с |
| `master` | Исходный | ProRes 422 HQ, 10 бит, контейнер MOV | PCM 24 бита, 48 кГц |
| `preview` | 720×1280 | H.264, CRF 28, veryfast | AAC 128 кбит/с |

- `--size` делает **scale + pad**, не автоматически новую композицию. Не увеличивай Full HD до 4K ради обещания другого кодека. Например: `python -I -X utf8 "$S/scripts/export.py" out/master.mov out/web.mp4 --preset youtube --size 1920x1080`. Не используй `preview` как мастер.
- Без `--fps` скрипт не добавляет фильтр `fps`. Для готового CFR не задавай его повторно. Для намеренной конвертации используй числовой `--fps 60` либо фильтр FFmpeg с точной дробью. [YouTube рекомендует сохранять частоту записи](https://support.google.com/youtube/answer/1722171?hl=ru), а не единственные 30/60 fps.
- Скрипт маркирует результат BT.709, **не выполняет** преобразование HDR → SDR. Для HDR или многодорожечной сдачи настрой цвет и `-map` отдельно. Для обычного соцсетевого SDR — `yuv420p` и `+faststart`. `--loudnorm` выполняет два прохода для профилей с целью −14 LUFS, не для `preview`; включай только когда уместно. Проверь пики после кодирования.

## 4. Проверка

Общий порядок — `delivery.md` §2–3. Для диагностики смен сцен: `ffmpeg -i out.mp4 -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep pts_time`. Детектор реагирует и на вспышки, пропускает похожие планы. Подтверждай спорные стыки по соседним кадрам и звуку.
