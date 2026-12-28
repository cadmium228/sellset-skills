"""Local Russian ASR. Keep optional audio-chunk transcripts in private project storage."""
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


def cached_words(folder, key):
    """Read only intact local word estimates. They contain no project offsets."""
    try:
        document = (folder / f'{key}.json').read_bytes()
        data = json.loads(document)
        words = data['words']
        if data['key'] != key or data['checksum'] != checksum(key, words):
            return None
        if (isinstance(words, list) and all(
                isinstance(w, list) and len(w) == 3 and isinstance(w[0], str)
                and type(w[1]) is int and type(w[2]) is int and 0 <= w[1] <= w[2]
                for w in words)):
            return words
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return None


def checksum(key, words):
    return hashlib.sha256(json.dumps([key, words], separators=(',', ':')).encode()).hexdigest()


def save_words(folder, key, words):
    folder.mkdir(parents=True, exist_ok=True)
    document = dict(key=key, words=words, checksum=checksum(key, words))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp) / 'words.json'
        path.write_text(json.dumps(document, ensure_ascii=False), encoding='utf-8')
        dest = folder / f'{key}.json'
        if not dest.exists() and not dest.is_symlink():
            try:
                # Never replace a manually changed or concurrently created file.
                os.link(path, dest)
            except FileExistsError:
                pass


def transcribe(args):
    from speech_audio import chunks, trailing_word_end, RATE
    from speech_cues import render
    import numpy as np

    model = None
    words = []
    corrected = {}
    cache = args.cache_dir
    hits = misses = 0
    # Cache only model inputs/outputs. Redo offsets, clipping, silence and layout on every edit.
    prefix = f'gigaam-words-v1:{CODE_SHA}:{MODEL_SHA}:{args.device or "auto"}:{RATE}:'.encode()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'speech.wav'
        for samples, offset in chunks(args.source, args.track):
            duration = offset + len(samples) * 1000 // RATE
            if not samples.any():
                continue
            pcm = (np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes()
            chunk_words = None
            if cache:
                key = hashlib.sha256(prefix + pcm).hexdigest()
                chunk_words = cached_words(cache, key)
            if chunk_words is None:
                misses += 1
                if model is None:
                    prepare(args.offline)
                    import gigaam
                    import torch
                    device = args.device or ('cuda' if torch.cuda.is_available() else 'cpu')
                    print(f'Transcribing on {device}', flush=True)
                    model = gigaam.load_model(str(MODEL), device=device)
                with wave.open(str(wav), 'wb') as f:
                    f.setparams((1, 2, RATE, 0, 'NONE', 'PCM'))
                    f.writeframes(pcm)
                with torch.inference_mode():
                    result = model.transcribe(str(wav), word_timestamps=True)['e2e']
                if result.text.strip() and not result.words:
                    raise RuntimeError(f'No word timestamps at {offset} ms.')
                chunk_words = [[w.text, round(w.start * 1000), round(w.end * 1000)]
                               for w in (result.words or ())]
                if cache:
                    try:
                        save_words(cache, key, chunk_words)
                    except OSError as exc:
                        print(f'Chunk cache unavailable, continuing without it: {exc}', file=sys.stderr)
                        cache = None
            else:
                hits += 1
            for index, (text, local_start, local_end) in enumerate(chunk_words):
                start = offset + local_start
                raw_end = offset + local_end
                end = min(raw_end, duration)
                if index == len(chunk_words) - 1:
                    end = offset + trailing_word_end(samples, start - offset, end - offset)
                if end != raw_end:
                    corrected[len(words)] = raw_end
                words.append((text, start, end))
    if args.cache_dir:
        print(f'GigaAM chunks: {hits} reused, {misses} transcribed')
    text = render(words, duration, vtt=args.output.suffix.lower() == '.vtt')
    return text, words, duration, corrected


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
    p.add_argument('--cache-dir', type=Path,
                   help='Reuse identical PCM chunks in a private project directory, e.g. work/.scissors/asr')
    p.add_argument('--device', choices=('cpu', 'cuda'))
    args = p.parse_args()
    if args.output.suffix.lower() not in ('.srt', '.vtt'):
        p.error('Specify an .srt or .vtt output file')
    if args.words_json and args.words_json.suffix.lower() != '.json':
        p.error('Specify a .json file for --words-json')
    if not args.source.is_file() or not shutil.which('ffmpeg'):
        p.error('A local source file and ffmpeg on PATH are required')
    if args.track < 0:
        p.error('Audio track number must be nonnegative')
    if args.cache_dir:
        folder = args.cache_dir.resolve()
        if (folder.is_relative_to(CACHE.resolve()) or 'public' in (part.casefold() for part in folder.parts)
                or (folder.exists() and not folder.is_dir())):
            p.error('Keep ASR chunks in a private directory outside public and the GigaAM model cache')
        if any(pth and folder.is_relative_to(pth.resolve()) for pth in (args.output, args.words_json)):
            p.error('A transcript output cannot be the cache directory or its parent')
        args.cache_dir = folder
    if args.words_json and (args.output.resolve() in args.words_json.resolve().parents
                            or args.words_json.resolve() in args.output.resolve().parents):
        p.error('A transcript file cannot also be an output directory')
    for path in (args.output, args.words_json):
        if path is None:
            continue
        if path.exists() or path.is_symlink():
            p.error(f'File already exists: {path}')
        if path.resolve().is_relative_to(CACHE.resolve()):
            p.error('Keep transcripts out of the GigaAM cache')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.words_json:
        args.words_json.parent.mkdir(parents=True, exist_ok=True)
    text, words, duration, corrected = transcribe(args)
    if args.words_json:
        data = word_track(args.source, args.words_json, args.track, words, duration)
        for index, raw_end in corrected.items():
            data['words'][index]['asr_end_ms'] = raw_end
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
