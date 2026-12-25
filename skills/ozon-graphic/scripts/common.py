"""Shared plumbing for the ozon-graphic scripts.

Only the standard library is imported here. Pillow, Playwright and onnxruntime are imported by the
scripts that need them, so a missing optional dependency never breaks the small tools.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SKILL_NAME = "ozon-graphic"
# A desktop-Chrome UA makes Google Fonts answer with woff2 files split by unicode-range.
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
# Wikimedia asks API clients to identify themselves.
WIKI_UA = f"{SKILL_NAME}/1.0 (local ZCode skill; background image search)"

MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"RIFF", "image/webp"),      # checked properly in mime_for (....WEBP)
    (b"GIF8", "image/gif"),
    (b"wOF2", "font/woff2"),
    (b"wOFF", "font/woff"),
    (b"\x00\x01\x00\x00", "font/ttf"),
    (b"true", "font/ttf"),
    (b"OTTO", "font/otf"),
]
EXT_MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
    ".gif": "image/gif", ".svg": "image/svg+xml", ".avif": "image/avif", ".bmp": "image/bmp",
    ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf",
}


class Fail(Exception):
    """A problem the user can act on. `hint` is printed after the message as the fix."""

    def __init__(self, msg: str, hint: str | None = None):
        super().__init__(msg)
        self.hint = hint


def fail_from(exc: "Fail", default_hint: str | None = None) -> None:
    """Exit with a readable message for a caught Fail, keeping the hint it was raised with."""
    die(str(exc), hint=exc.hint or default_hint)


def skill_dir() -> str:
    """Root of the installed skill (the directory that holds SKILL.md)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cache_dir(*parts: str) -> str:
    """User-level cache (fonts, icons, emoji, models). Override with OZON_GRAPHIC_CACHE."""
    base = os.environ.get("OZON_GRAPHIC_CACHE") or os.path.join(
        os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/.cache"), SKILL_NAME, "cache")
    path = os.path.join(base, *parts)
    os.makedirs(path, exist_ok=True)
    return path


def die(msg: str, hint: str | None = None, code: int = 1) -> None:
    """Print an actionable error and exit. Always use this instead of a bare raise for user-facing problems."""
    print(f"ERROR: {msg}", file=sys.stderr)
    if hint:
        print(f"fix:   {hint}", file=sys.stderr)
    sys.exit(code)


def reconfigure_stdio() -> None:
    """Force UTF-8 output so emoji and Russian paths survive a cp866 console."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def human(n: int | float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def http_get(url: str, *, timeout: float = 40, headers: dict | None = None,
             retries: int = 2, what: str = "resource") -> tuple[bytes, dict]:
    """GET with retries. Network errors and 5xx get `retries`; HTTP 429 waits longer (Wikimedia and
    Openverse throttle in bursts) and honours Retry-After. Raises Fail with a readable message."""
    req_headers = {"User-Agent": UA, "Accept": "*/*"}
    if headers:
        req_headers.update(headers)
    last: Exception | None = None
    throttled, attempt, started = 0, 0, time.time()
    while True:
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read(), dict(resp.headers)
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 404:
                raise Fail(f"HTTP 404 for {what}: {url}") from None
            if e.code == 429:
                throttled += 1
                wait = e.headers.get("Retry-After") if e.headers else None
                pause = float(wait) if wait and wait.isdigit() else min(30, 4 * throttled)
                if throttled <= 4 and time.time() - started + pause < 90:
                    time.sleep(pause)
                    continue
                raise Fail(f"HTTP 429 (rate limit) for {what}: {url}", hint="the service allows few anonymous requests; wait a minute, or use --source commons / --source openverse for the other provider") from None
            if e.code not in (500, 502, 503, 504) or attempt >= retries:
                raise Fail(f"HTTP {e.code} for {what}: {url}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            if attempt >= retries:
                break
        attempt += 1
        time.sleep(1.5 * attempt)
    raise Fail(f"could not fetch {what}: {url} ({last})", hint="check the network, or cache the file locally and reference it by path")


def http_json(url: str, **kw):
    data, _ = http_get(url, **kw)
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Fail(f"invalid JSON from {url}: {e}") from None


def safe_replace(src: str, dst: str, attempts: int = 6) -> None:
    """os.replace that survives a virus scanner holding the fresh file (WinError 5/32), then falls back to a copy."""
    for attempt in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            time.sleep(0.25 * (attempt + 1))
        except OSError:
            break
    import shutil
    shutil.copyfile(src, dst)
    try:
        os.remove(src)
    except OSError:
        pass


def http_download(url: str, dest: str, *, headers: dict | None = None, retries: int = 2,
                  force: bool = False, quiet: bool = False) -> str:
    """Download to `dest` atomically; skips when the file already exists and is non-empty."""
    if not force and os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    data, _ = http_get(url, headers=headers, retries=retries, timeout=180, what="file")
    tmp = dest + ".part"
    with open(tmp, "wb") as fh:
        fh.write(data)
    safe_replace(tmp, dest)
    if not quiet:
        print(f"downloaded {os.path.basename(dest)} ({human(len(data))})")
    return dest


def http_download_stream(url: str, dest: str, *, headers: dict | None = None, quiet: bool = False) -> str:
    """Streaming download for big files (models, full-size photos) with a progress line."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    req_headers = {"User-Agent": UA}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    tmp = dest + ".part"
    try:
        with urllib.request.urlopen(req, timeout=180) as resp, open(tmp, "wb") as fh:
            total = int(resp.headers.get("Content-Length") or 0)
            done, last_pct = 0, -10
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
                done += len(chunk)
                if total and not quiet:
                    pct = done * 100 // total
                    if pct >= last_pct + 20:
                        print(f"  {os.path.basename(dest)}: {pct}% ({human(done)})", flush=True)
                        last_pct = pct
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise Fail(f"download failed: {url} ({e})") from None
    safe_replace(tmp, dest)
    return dest


def read_json(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path: str, data) -> None:
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    safe_replace(tmp, path)


def mime_for(name: str, data: bytes = b"") -> str:
    """MIME type from magic bytes first, file extension second."""
    for magic, mime in MAGIC:
        if data.startswith(magic):
            if mime == "image/webp" and data[8:12] != b"WEBP":
                continue
            return mime
    if data.lstrip()[:5] in (b"<svg ", b"<?xml", b"<!--:") or b"<svg" in data[:1024]:
        return "image/svg+xml"
    return EXT_MIME.get(os.path.splitext(name)[1].lower(), "application/octet-stream")


def strip_query(url: str) -> str:
    return url.split("?", 1)[0].split("#", 1)[0]
