"""Compare up to eight candidates with equal peak headroom. Keep each original export intact."""
import json
import math

import numpy as np
import soundfile as sf

from cue_timing import SR


def audition(bank, args, out, used, prepare, results):
    if not results:
        raise ValueError('Нет совпадений для предпрослушивания')
    pause = np.zeros((round(.45 * SR), 2), dtype=np.float32)
    index = []
    with sf.SoundFile(out / 'preview.wav', mode='w', samplerate=SR, channels=2, subtype='PCM_24') as reel:
        reel.write(pause[:SR // 8])
        for item in results:
            key = item['id']
            filename, y, anchor, mode = prepare(bank, out, {'id': key}, out, used)
            size = min(len(y), round(SR * args.clip))
            # A long riser should end in the preview. Do not clip a short attack.
            start = max(0, min(len(y)-size, anchor - size//3))
            clip = y[start:start+size].copy()
            if start:
                n = min(SR // 100, anchor - start)
                if n:
                    clip[:n] *= np.linspace(0, 1, n)[:, None]
            if start + size < len(y):
                n = min(SR // 50, size // 4)
                clip[-n:] *= np.linspace(1, 0, n)[:, None]
            peak = float(np.max(np.abs(clip)))
            if not peak:
                raise ValueError('В выбранном фрагменте тишина. Увеличьте --clip.')
            gain = min(10 ** (12 / 20), 10 ** (-6 / 20) / peak)
            clip *= gain
            seconds = reel.tell() / SR
            reel.write(clip if clip.shape[1] == 2 else np.repeat(clip, 2, axis=1))
            index.append(dict(id=key, file=filename, start=round(seconds, 4), end=round(reel.tell()/SR, 4),
                              source_offset=round(start/SR, 5), gain_db=round(20 * math.log10(gain), 2),
                              origin=item['origin'], sync=mode, missing=item['missing']))
            print(f"{len(index)}. {seconds:.2f} s   {key}   {item['title']}")
            reel.write(pause)
    (out / 'preview.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
