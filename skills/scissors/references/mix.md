# Mixing sound into an existing video

Check tracks, channel order, duration, and timestamps first. If there are several audio tracks, identify the main mix. Keep speech in different languages on separate tracks.

```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,sample_rate,r_frame_rate,avg_frame_rate,start_time,duration:format=duration -of json original.mp4
```

The examples below assume an MP4 with one main video, no extra tracks, and a shared start time of zero. Adapt stream mapping, container, and delays to the source as needed. `sfx.wav` must span the full timeline. Preserve the required streams and metadata in files with multiple audio tracks, subtitles, or chapters. Keep the full video even if the audio ends early. `-n` prevents overwriting a previous export.

### Video with speech or existing music

```bash
ffmpeg -n -i original.mp4 -i public/sound-01/sfx.wav -filter_complex '[0:a:0]aresample=48000[base];[1:a:0]volume=-3dB[fx];[base][fx]amix=inputs=2:duration=longest:normalize=0[mix]' -map 0:v:0 -map '[mix]' -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart out/review.mp4
```

`-3dB` is an example of additional attenuation across the entire effects bus. Adjust it to the material. If voice and music are already separate, mix them independently. Keep consonants clear by lowering or removing any effect competing with a word. Duck music under speech as needed. Make sure the original audio plays only once. Map channels explicitly for 5.1 and other layouts.

### Silent video

```bash
ffmpeg -n -i original.mp4 -i public/sound-01/sfx.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -movflags +faststart out/review.mp4
```

### Check clarity before normalization

- Review **all** audio in the busiest section, including the original track, speech, music, SFX, extra layers from the build script, repeats, and tails. Checking a WAV in isolation misses effects added on top. Avoid layering a second set of accents after checking `cues.json`. If a new attack is needed, add it to the sound plan and recheck the final mix.
- Keep one main action audible at a time. If two clicks blur together, remove the secondary one, shorten its tail with a fade, or use one shared contact sound. Keep the sound aligned with the visible event. Add a supporting layer only if the two combine into one convincing sound. When an effect competes with the voice, remove it or turn it down. Raising the whole mix will leave the conflict in place.
- Compare the final mix with a version that omits the questionable effects at similar loudness. Listen in stereo and mono, at low volume and normal speed. Is the action clear? Is there a false second hit? Are the pauses intact? If in doubt, simplify and compare again. If you cannot listen, keep the original version simple and disclose that limitation.

### Verification

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,duration,sample_rate,channels:format=duration -of json out/review.mp4
ffmpeg -hide_banner -nostats -i out/review.mp4 -map 0:a:0 -af ebur128=peak=true -f null -
ffmpeg -hide_banner -nostats -i out/review.mp4 -map 0:a:0 -af 'aformat=channel_layouts=mono,ebur128=peak=true' -f null -
```

Read the final `Summary` for the finished file after encoding. Aim for about −16 LUFS for a full online mix with speech, or around −14 LUFS for a denser video, with true peaks no higher than −1 dBTP. Platform and client requirements take priority. Avoid boosting sparse accents in silence to these targets. If the mix clips, lower the offending cues and rebuild from the sources. Verify the duration, original voice, sync near both ends, one sharp contact, and one sustained sound. Distinguish measurements from listening checks in your report.
