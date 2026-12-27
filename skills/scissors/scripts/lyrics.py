"""Find synced or plain lyrics on LRCLIB for a music file or explicit query.

usage: python -I -X utf8 lyrics.py SONG [--title T] [--artist A] [--album AL] [--duration S]
       [--query Q] [--fps 60] [--start 0] [--end S] [--out src/lyrics.json]
       [--lrc src/lyrics.lrc] [--pick 1] [--timeout 20]

Metadata comes from ffprobe tags (with a careful filename fallback) or explicit flags.
Times in the output are seconds relative to --start, with matching frame numbers at --fps.
No network result is fabricated: if LRCLIB has no match, the script exits nonzero.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

API_HOST = 'lrclib.net'
LINE_RE = re.compile(r'\[(\d{1,3}):(\d{1,2})(?:[.:](\d{1,3}))?\]')
WORD_TAG_RE = re.compile(r'<[^>]+>')


def normalize(text: str) -> str:
    text = str(text).lower().replace('ё', 'е')
    text = re.sub(r'[^\w\s]', ' ', text, flags=re.UNICODE)
    return re.sub(r'\s+', ' ', text).strip()


def similarity(left: str, right: str) -> float:
    a, b = normalize(left), normalize(right)
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def parse_lrc(text: str) -> list[dict]:
    """Parse [mm:ss.xx] lines; enhanced word tags and metadata tags are removed."""
    lines = []
    for raw in str(text or '').splitlines():
        stamps = list(LINE_RE.finditer(raw))
        if not stamps:
            continue
        body = LINE_RE.sub('', raw)
        body = WORD_TAG_RE.sub('', body).strip()
        if not body:
            continue
        for match in stamps:
            minutes, seconds, fraction = match.groups()
            frac = float('0.' + fraction) if fraction else 0.0
            moment = int(minutes) * 60 + int(seconds) + frac
            lines.append({'time': round(moment, 3), 'text': body})
    lines.sort(key=lambda row: row['time'])
    return lines


def probe_metadata(path: Path) -> tuple[dict, float | None, str]:
    result = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration:format_tags', '-of', 'json', str(path)],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    if result.returncode:
        raise ValueError(f'ffprobe could not read {path.name}: {result.stderr.strip()[:200]}')
    payload = json.loads(result.stdout or '{}')
    fmt = payload.get('format') or {}
    tags = {str(key).lower(): str(value).strip() for key, value in (fmt.get('tags') or {}).items()}
    title = tags.get('title') or None
    artist = tags.get('artist') or None
    album = tags.get('album') or None
    try:
        duration = float(fmt['duration']) if fmt.get('duration') is not None else None
    except (TypeError, ValueError):
        duration = None
    source = 'ffprobe tags'
    if not (title and artist):
        stem = path.stem
        if ' - ' in stem:
            guess_artist, guess_title = (part.strip() for part in stem.split(' - ', 1))
            if guess_artist and guess_title and not (artist or title):
                artist, title = guess_artist, guess_title
                source += ' + filename'
    return {'title': title, 'artist': artist, 'album': album}, duration, source


def fetch_json(url: str, timeout: float):
    parsed = urlparse(url)
    if parsed.scheme != 'https' or parsed.hostname != API_HOST:
        raise ValueError('Only HTTPS requests to lrclib.net are allowed')
    request = Request(url, headers={
        'User-Agent': 'scissors-skill/1.1 (local short-video tool)',
        'Accept': 'application/json',
    })
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(5_000_001)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f'LRCLIB returned HTTP {exc.code}') from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f'Cannot reach LRCLIB: {exc}') from exc
    if len(raw) > 5_000_000:
        raise RuntimeError('LRCLIB response exceeds 5 MB')
    try:
        return json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError('LRCLIB returned invalid JSON') from exc


def search_lrclib(title, artist, album, query, timeout):
    attempts = []
    if query:
        attempts.append({'q': query})
    else:
        params = {}
        if title:
            params['track_name'] = title
        if artist:
            params['artist_name'] = artist
        if params:
            attempts.append(params)
        if title and artist:
            attempts.append({'q': f'{artist} {title}'})
        if title:
            attempts.append({'q': title})
    if not attempts:
        raise ValueError('Provide a title and artist, a --query value, or a file with metadata tags')
    for params in attempts:
        data = fetch_json(f'https://{API_HOST}/api/search?' + urlencode(params), timeout)
        if not isinstance(data, list):
            raise RuntimeError('Unexpected response from LRCLIB')
        rows = [row for row in data if isinstance(row, dict)][:60]
        if rows:
            return rows
    return []


def clean_title(name: str, artist: str = '') -> str:
    if artist:
        cleaned = re.sub(r'^\s*' + re.escape(artist) + r'\s*[-–—]\s*', '', name, flags=re.I).strip()
        if cleaned:
            return cleaned
    return name


def rank_results(results, title=None, artist=None, duration=None, query=None, pick=1):
    if not results:
        return None
    if pick < 1:
        raise ValueError('--pick starts at 1')
    scored = []
    for row in results:
        raw_name = str(row.get('trackName') or row.get('name') or '')
        artist_name = str(row.get('artistName') or '')
        name = clean_title(raw_name, artist_name)
        if title:
            title_score = similarity(title, name)
        elif query:
            title_score = max(similarity(query, name), similarity(query, f'{name} {artist_name}'))
        else:
            title_score = 0.0
        if artist:
            artist_score = similarity(artist, artist_name)
        elif query:
            artist_score = similarity(query, f'{name} {artist_name}') * 0.7
        else:
            artist_score = 0.0
        diff = None
        row_duration = row.get('duration')
        if duration is not None and isinstance(row_duration, (int, float)) and not isinstance(row_duration, bool):
            diff = abs(float(row_duration) - float(duration))
        bonus = 0.0
        if diff is not None:
            if diff <= 1.5:
                bonus = 0.25
            elif diff <= 4:
                bonus = 0.15
            elif diff <= 10:
                bonus = 0.05
            elif diff > 30:
                bonus = -0.15
        score = title_score * 0.55 + artist_score * 0.35 + bonus
        if row.get('syncedLyrics'):
            score += 0.08
        if row.get('instrumental'):
            score -= 0.1
        if title and artist:
            if title_score >= 0.85 and artist_score >= 0.7 and (diff is None or diff <= 3):
                confidence = 'high'
            elif title_score >= 0.6 and (artist_score >= 0.5 or (diff is not None and diff <= 3)):
                confidence = 'medium'
            else:
                confidence = 'low'
        elif query:
            if title_score >= 0.8 and (diff is None or diff <= 3):
                confidence = 'high'
            elif title_score >= 0.55:
                confidence = 'medium'
            else:
                confidence = 'low'
        else:
            confidence = 'medium' if title_score >= 0.8 else 'low'
        scored.append((score, row, confidence, diff))
    scored.sort(key=lambda item: item[0], reverse=True)
    index = pick - 1
    if index >= len(scored):
        raise ValueError(f'Found {len(scored)} matches. --pick {pick} is out of range')
    score, row, confidence, diff = scored[index]
    match = {key: row.get(key) for key in
             ('id', 'name', 'trackName', 'artistName', 'albumName', 'duration', 'instrumental', 'hasWordSync')}
    match.update(confidence=confidence, score=round(score, 3), duration_diff=round(diff, 3) if diff is not None else None)
    match['_raw'] = row
    return match


def window_lines(lines, start, end, fps):
    result = []
    for row in lines:
        if row['time'] < start:
            continue
        if end is not None and row['time'] >= end:
            continue
        relative = row['time'] - start
        result.append({'time': round(relative, 3), 'frame': int(round(relative * fps)), 'text': row['text']})
    return result


def plain_lines(plain):
    return [{'time': None, 'frame': None, 'text': line.strip()}
            for line in str(plain or '').splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('song', type=Path, nargs='?')
    parser.add_argument('--title')
    parser.add_argument('--artist')
    parser.add_argument('--album')
    parser.add_argument('--duration', type=float)
    parser.add_argument('--query', help='Free-form search query in place of the title and artist')
    parser.add_argument('--fps', type=float, default=60)
    parser.add_argument('--start', type=float, default=0.0, help='Start of the video excerpt in the song, in seconds')
    parser.add_argument('--end', type=float, help='End of the video excerpt in the song, in seconds')
    parser.add_argument('--out', type=Path, default=Path('lyrics.json'))
    parser.add_argument('--lrc', type=Path, help='Optional path for raw synced LRC')
    parser.add_argument('--pick', type=int, default=1, help='Which ranked result to use, starting at 1')
    parser.add_argument('--timeout', type=float, default=20.0)
    args = parser.parse_args()

    if args.fps <= 0 or args.start < 0 or (args.end is not None and args.end <= args.start):
        parser.error('Expected fps > 0 and 0 <= start < end')
    tags = {'title': args.title, 'artist': args.artist, 'album': args.album}
    duration = args.duration
    source = 'arguments'
    if args.song:
        song = args.song.resolve(strict=True) if args.song.exists() else None
        if song is None:
            parser.error(f'File not found: {args.song}')
        probed, probed_duration, probed_source = probe_metadata(song)
        for key, value in probed.items():
            if not tags.get(key) and value:
                tags[key] = value
        if duration is None:
            duration = probed_duration
        source = probed_source
    try:
        results = search_lrclib(tags['title'], tags['artist'], tags['album'], args.query, args.timeout)
        match = rank_results(results, tags['title'], tags['artist'], duration, args.query, args.pick)
        if match is None:
            raise RuntimeError('Lyrics not found on LRCLIB. Refine --title/--artist or --query. Do not invent lyrics.')
        raw = match.pop('_raw')
    except (RuntimeError, ValueError) as exc:
        print('Scissors lyrics:', exc, file=sys.stderr)
        return 1

    synced_raw = raw.get('syncedLyrics') or ''
    plain_raw = raw.get('plainLyrics') or ''
    instrumental = bool(raw.get('instrumental'))
    synced = bool(synced_raw)
    lines = window_lines(parse_lrc(synced_raw), args.start, args.end, args.fps) if synced else plain_lines(plain_raw)
    if instrumental:
        lines = []
    output = {
        'source': 'https://lrclib.net',
        'query': {
            'file': str(args.song) if args.song else None,
            'title': tags['title'], 'artist': tags['artist'], 'album': tags['album'],
            'duration': duration, 'metadata_source': source, 'free_query': args.query,
            'fps': args.fps, 'window_start': args.start, 'window_end': args.end,
        },
        'match': match,
        'instrumental': instrumental,
        'synced': synced,
        'lines': lines,
        'plainLyrics': plain_raw,
        'syncedLyrics': synced_raw,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if args.lrc and synced_raw:
        args.lrc.parent.mkdir(parents=True, exist_ok=True)
        args.lrc.write_text(synced_raw.rstrip() + '\n', encoding='utf-8')
    match_name = f"{raw.get('artistName', '?')} — {raw.get('trackName', raw.get('name', '?'))}"
    kind = 'instrumental' if instrumental else ('synced' if synced else 'plain (no timestamps)')
    print(f'LRCLIB: {match_name} | {kind} | {len(lines)} lines | confidence {match["confidence"]}')
    if args.lrc and not synced_raw:
        print('Warning: syncedLyrics is missing. No .lrc file was written', file=sys.stderr)
    print(args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
