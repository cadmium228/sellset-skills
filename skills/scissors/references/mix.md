# Mixing sound into an existing video

First check the tracks, channel order, duration, and timestamps. If there are several audio tracks, confirm which one carries the main mix. Do not mix dialogue in different languages together.

```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,sample_rate,r_frame_rate,avg_frame_rate,start_time,duration:format=duration -of json original.mp4
```

The examples below assume an MP4 with one main video stream, no extra tracks, and all streams starting at zero. Otherwise, adapt the stream mapping, container, and delays to the source. `sfx.wav` must span the entire timeline. If the file has multiple audio tracks, subtitles, or chapters, preserve the streams and metadata you need. Do not cut the video short if the audio ends early. `-n` prevents overwriting a previous export.

### Video with dialogue or existing music

```bash
ffmpeg -n -i original.mp4 -i public/sound-01/sfx.wav -filter_complex '[0:a:0]aresample=48000[base];[1:a:0]volume=-3dB[fx];[base][fx]amix=inputs=2:duration=longest:normalize=0[mix]' -map 0:v:0 -map '[mix]' -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart out/review.mp4
```

`-3dB` is an example of additional attenuation across the entire effects bus. Adjust it to suit the material. If you already have separate voice and music tracks, mix them separately. Keep consonants clear: lower or remove any effect that masks a word. Duck the music under speech as needed. Make sure the original audio does not play twice. For 5.1 and other channel layouts, explicitly match the channels.

### Silent video

```bash
ffmpeg -n -i original.mp4 -i public/sound-01/sfx.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart out/review.mp4
```

### Verification

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,duration,sample_rate,channels:format=duration -of json out/review.mp4
ffmpeg -hide_banner -nostats -i out/review.mp4 -map 0:a:0 -af ebur128=peak=true -f null -
ffmpeg -hide_banner -nostats -i out/review.mp4 -map 0:a:0 -af 'aformat=channel_layouts=mono,ebur128=peak=true' -f null -
```

Read the final `Summary` for the finished file after any re-encoding. For a full web mix with speech, aim for about −16 LUFS, or about −14 LUFS for a denser mix, with true peaks no higher than −1 dBTP. Platform and client requirements take precedence. Do not boost isolated accents against silence to reach these targets. If the mix overloads, turn down the offending cues and rebuild from the sources. Check the duration, the original voice track, sync near the start and end, one sharp impact, and one sustained sound. Report which checks you performed by measurement and which by ear.
