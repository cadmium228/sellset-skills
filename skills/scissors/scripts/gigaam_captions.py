"""Local Russian ASR for scissors. The cache contains only software and weights."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import wave
import zipfile


REV = '323ca6982c2238f9a7dd728e769dce09e1bcb908'
CODE = f'https://codeload.github.com/salute-developers/GigaAM/zip/{REV}'
CODE_SHA = 'ebf5be9583bca7f1da466497be1c389f1d0a1b21e20c14ef0fe0ebab06acdea5'
WEIGHTS = 'https://cdn.chatwm.opensmodel.sberdevices.ru/GigaAM/v4_ctc.ckpt'
MODEL_SHA = 'ba841f31bfbaaadb0bf6501549e6875d5881b77285ba68e1479b381e74d32ba3'
CACHE = Path.home() / '.cache' / 'gigaam'
MODEL = CACHE / 'v4_ctc.ckpt'
LIB = CACHE / f'scissors-{REV[:12]}-{sys.implementation.cache_tag}'


def verify(path, expected):
    with path.open('rb') as f:
        actual = hashlib.file_digest(f, 'sha256').hexdigest()
    if actual != expected:
        raise ValueError(f'SHA-256 mismatch for {path}. Check the file and remove the corrupt copy from the cache.')


def fetch(url, path, expected):
    print(f'Downloading {url}', flush=True)
    with urllib.request.urlopen(url, timeout=90) as response, path.open('xb') as output:
        shutil.copyfileobj(response, output, 1024 * 1024)
    verify(path, expected)


def prepare(offline):
    if sys.version_info < (3, 11):
        raise RuntimeError('Scissors requires Python 3.11+ for GigaAM.')
    for module in ('torch', 'torchaudio', 'numpy', 'sentencepiece', 'tqdm', 'soundfile'):
        if importlib.util.find_spec(module) is None:
            raise RuntimeError(f'Missing {module}. Use a Python environment with the dependencies listed in captions.md.')
    if offline and (not LIB.is_dir() or not MODEL.is_file()):
        raise RuntimeError(f'Incomplete cache at {CACHE}. Run once without --offline.')
    CACHE.mkdir(parents=True, exist_ok=True)
    if not LIB.is_dir():
        # Stage in the same directory so interrupted installs never look complete.
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            src = Path(tmp) / 'gigaam.zip'
            lib = Path(tmp) / 'lib'
            fetch(CODE, src, CODE_SHA)
            subprocess.run([sys.executable, '-I', '-m', 'pip', 'install', '--disable-pip-version-check',
                            '--no-input', '--target', str(lib), 'hydra-core==1.3.2',
                            'omegaconf==2.3.0'], check=True)
            with zipfile.ZipFile(src) as archive:
                for name in archive.namelist():
                    relative = name.partition('/')[2]
                    if (relative.startswith('gigaam/') or relative == 'LICENSE') and not name.endswith('/'):
                        dest = lib / relative
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(archive.read(name))
            try:
                lib.rename(LIB)
            except OSError:
                if not LIB.is_dir():
                    raise
    if MODEL.exists():
        verify(MODEL, MODEL_SHA)
        print(f'Using cached GigaAM v4 CTC: {MODEL}', flush=True)
    else:
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            part = Path(tmp) / MODEL.name
            fetch(WEIGHTS, part, MODEL_SHA)
            if not MODEL.exists():
                part.replace(MODEL)
            else:
                verify(MODEL, MODEL_SHA)
    sys.path.insert(0, str(LIB))


def transcribe(args):
    from speech_audio import chunks, RATE
    from speech_cues import render
    import numpy as np

    model = None
    words = []
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'speech.wav'
        for samples, offset in chunks(args.source, args.track):
            duration = offset + len(samples) * 1000 // RATE
            if not samples.any():
                continue
            if model is None:
                prepare(args.offline)
                import gigaam
                import torch
                device = args.device or ('cuda' if torch.cuda.is_available() else 'cpu')
                print(f'Transcribing on {device}', flush=True)
                model = gigaam.load_model(str(MODEL), device=device)
            with wave.open(str(wav), 'wb') as f:
                f.setparams((1, 2, RATE, 0, 'NONE', 'PCM'))
                f.writeframes((np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes())
            with torch.inference_mode():
                result = model.transcribe(str(wav), word_timestamps=True)['e2e']
            if result.text.strip() and not result.words:
                raise RuntimeError(f'No word timestamps at {offset} ms.')
            for word in result.words or ():
                start = offset + round(word.start * 1000)
                end = offset + round(word.end * 1000)
                words.append((word.text, start, min(end, duration)))
    text = render(words, duration, vtt=args.output.suffix.lower() == '.vtt')
    return text, words, duration


def word_track(source, target, track, words, duration):
    from speech_timing import validate_words

    # The path travels with the private transcript, never with cached model files.
    try:
        name = Path(os.path.relpath(source.resolve(), target.resolve().parent))
    except ValueError:  # Different Windows drives.
        name = source.resolve()
    data = {
        'source': name.as_posix(), 'track': track, 'duration_ms': duration,
        'words': [{'text': text, 'start_ms': a, 'end_ms': b} for text, a, b in words],
    }
    validate_words(data)
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='Local video or audio file')
    p.add_argument('output', type=Path, help='New .srt or .vtt file')
    p.add_argument('--words-json', type=Path, metavar='PATH',
                   help='Also save ASR word timings before caption grouping to a new JSON file')
    p.add_argument('--track', type=int, default=0, help='Zero-based audio track number')
    p.add_argument('--offline', action='store_true', help='Use only the existing cache')
    p.add_argument('--device', choices=('cpu', 'cuda'))
    args = p.parse_args()
    if args.output.suffix.lower() not in ('.srt', '.vtt'):
        p.error('Specify an .srt or .vtt output file')
    if args.words_json and args.words_json.suffix.lower() != '.json':
        p.error('Specify a .json file for --words-json')
    for path in (args.output, args.words_json):
        if path is None:
            continue
        if path.exists() or path.is_symlink():
            p.error(f'File already exists: {path}')
        if path.resolve().is_relative_to(CACHE.resolve()):
            p.error('Keep transcripts out of the GigaAM cache')
        path.parent.mkdir(parents=True, exist_ok=True)
    if not args.source.is_file() or not shutil.which('ffmpeg'):
        p.error('A local source file and ffmpeg on PATH are required')
    text, words, duration = transcribe(args)
    if args.words_json:
        data = word_track(args.source, args.words_json, args.track, words, duration)
    with args.output.open('x', encoding='utf-8', newline='\n') as output:
        output.write(text)
    print(args.output)
    if args.words_json:
        with args.words_json.open('x', encoding='utf-8', newline='\n') as output:
            json.dump(data, output, ensure_ascii=False, indent=2)
            output.write('\n')
        print(args.words_json)


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        main()
    except (OSError, ValueError, RuntimeError, ImportError, subprocess.CalledProcessError) as error:
        sys.exit(f'GigaAM: {error}')
