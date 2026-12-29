#!/usr/bin/env python3
"""Render a source for one or more destinations, without replacing previous batches."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image
from build import MAX_FILE_MB, parse_size, validate_ratio
from common import Fail, die, fail_from, reconfigure_stdio
from compare import make_sheet, thumbnail

TARGETS = ("ozon", "ozon-select", "ozon-fresh", "wb", "yandex", "all")
SLOTS = ("main", "cover", "extra")


class SourceStyles(HTMLParser):
    """Read starter tokens from style elements, never commented markup or script examples."""

    def __init__(self):
        super().__init__()
        self.tokens = {}
        self.in_style = False
        self.template_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.template_depth += 1
        if tag == "style" and not self.template_depth:
            self.in_style = True

    def handle_endtag(self, tag):
        if tag == "template" and self.template_depth:
            self.template_depth -= 1
        elif tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            clean = re.sub(r"/\*.*?\*/", "", data, flags=re.S)
            for block in re.findall(r":root\s*\{([^{}]*)\}", clean):
                for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", block):
                    self.tokens[name] = value.strip()


def tokens(source: Path) -> dict[str, str]:
    if not source.is_file():
        raise Fail(f"missing source: {source}")
    reader = SourceStyles()
    reader.feed(source.read_text(encoding="utf-8-sig"))
    reader.close()
    return reader.tokens


def declared_size(css: dict[str, str]) -> tuple[int, int] | None:
    values = [css.get(prop, "") for prop in ("--w", "--h")]
    if all(re.fullmatch(r"[1-9]\d*px", x) for x in values):
        return int(values[0][:-2]), int(values[1][:-2])
    return None


def source_size(source: Path, *, css: dict[str, str] | None = None) -> str:
    size = declared_size(tokens(source) if css is None else css)
    return f"{size[0]}x{size[1]}" if size else "1200x1600"


@dataclass(frozen=True)
class Render:
    source: Path
    target: str
    slot: str
    size: str
    out_size: str = ""

    @property
    def market(self):
        return self.target.split("-")[0]

    @property
    def cover(self):
        return self.slot == "cover" or (self.slot == "main" and self.target != "ozon")

    def validate_source(self):
        if self.target not in TARGETS or self.slot not in SLOTS:
            raise Fail(f"unknown target or slot: {self.target} / {self.slot}")
        if not self.source.is_file() or self.source.suffix.lower() not in (".html", ".htm"):
            raise Fail(f"expected a local HTML source: {self.source}")

    def validate(self):
        self.validate_source()
        w, h = parse_size(self.size)
        ow, oh = parse_size(self.out_size or self.size)
        validate_ratio((w, h), (ow, oh))
        if self.target == "ozon-fresh" and self.cover and w != h:
            raise Fail("Fresh mains need a separate square source with a real packaging photo")
        if self.target in ("wb", "all") and (ow < 700 or oh < 900):
            raise Fail("below the documented WB minimum of 700×900; check category and sizing")
        if min(ow, oh) < 200:
            raise Fail("image below 200 px; check the required output size")
        if self.market in ("ozon", "all") and max(ow, oh) > 7680:
            raise Fail("image exceeds the Ozon size in references/platforms.md")


def render(job: Render, stage: Path, index: int, jpg: bool) -> dict:
    role = "cover" if job.cover else job.slot
    stem = f"{index:02}-{job.target}-{role}"
    png = stage / (stem + ".png")
    cmd = [sys.executable, "-B", str(Path(__file__).with_name("build.py")), str(job.source.resolve()),
           "--production", "--market", job.market, "--size", job.size, "-o", str(png)]
    if job.out_size:
        cmd.extend(["--out-size", job.out_size])
    if job.cover:
        cmd.append("--cover")
    if jpg:
        cmd.append("--jpg")
    print(f"[{index:02}] {job.target} / {role} — {job.source.name}", flush=True)
    run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        report = run.stdout + run.stderr
        # The batch staging area is temporary. Keep only the failure, never a partial release.
        failed = stage / "diagnostics"
        if failed.is_dir():
            diagnostics = stage.parent.parent / "diagnostics"
            diagnostics.mkdir(exist_ok=True)
            for attempt in failed.glob("failed-*"):
                saved = diagnostics / attempt.name
                if saved.exists() or saved.is_symlink():
                    saved = Path(tempfile.mkdtemp(prefix="failed-", dir=diagnostics)) / attempt.name
                attempt.rename(saved)
                report = report.replace(str(attempt), str(saved))
                (saved / (stem + ".audit.txt")).write_text(report, encoding="utf-8")
        print(report, file=sys.stderr)
        raise Fail(f"audit or rendering failed: {job.source.name}", "fix the source and run again; no batch published")
    log = run.stdout
    for line in log.splitlines():
        if "[warn]" in line or "[info]" in line or "contrast:" in line:
            print(line)
    deliver = []
    oversized = []
    for file in ([png, png.with_suffix(".jpg")] if jpg else [png]):
        with Image.open(file) as im:
            im.load()
            if im.size != parse_size(job.out_size or job.size):
                raise Fail(f"unexpected size: {file.name} {im.size}")
            dims = list(im.size)
        n = file.stat().st_size
        if n <= MAX_FILE_MB * 1_000_000:
            deliver.append({"file": file.name, "bytes": n})
        else:
            oversized.append(file.name)
            print(f"[warn] {file.name} is too large to upload ({n:,} bytes)")
    if not deliver:
        raise Fail(f"no image under {MAX_FILE_MB} MB for {stem}", "try --jpg or a smaller proportional output")
    return {"source": job.source.name, "target": job.target, "slot": job.slot, "cover": job.cover,
            "pixels": dims, "html": stem + ".html", "thumb": stem + ".thumb.png",
            "audit": stem + ".audit.txt", "_log": log, "within_byte_limit": deliver, "oversized": oversized}


def arrange(stage: Path, output: Path, jobs: list[Render], records: list[dict], organized: bool):
    """One actual raster per target and position. Preserve old paths in flat mode."""
    positions: dict[str, int] = {}
    for job, entry in zip(jobs, records):
        paths = {}

        def move(name: str, folder: str, new_name: str | None = None) -> str:
            dest = stage / folder / (new_name or name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            (stage / name).rename(dest)
            paths[name] = dest.relative_to(stage).as_posix()
            return paths[name]

        try:
            entry["source_path"] = Path(os.path.relpath(job.source.resolve(), output.resolve())).as_posix()
        except ValueError:  # Source and release are on different Windows drives.
            entry["source_path"] = job.source.resolve().as_posix()
        n = positions.get(job.target, 0) + 1
        positions[job.target] = n
        # PNG is first. An explicitly requested JPEG takes priority if it fits.
        valid = entry["within_byte_limit"]
        selected = valid[-1]
        source = stage / selected["file"]
        upload = stage / "upload" / job.target / f"{n:02}-{job.slot}{source.suffix}"
        upload.parent.mkdir(parents=True, exist_ok=True)
        entry["upload"] = upload.relative_to(stage).as_posix()
        if organized:
            selected["file"] = move(source.name, f"upload/{job.target}", upload.name)
            for alternate in valid[:-1]:
                alternate["file"] = move(alternate["file"], "previews/alternates")
            entry["oversized"] = [move(name, "diagnostics") for name in entry["oversized"]]
            for key, folder in (("html", "sources"), ("thumb", "previews")):
                entry[key] = move(entry[key], folder)
            entry["audit"] = "diagnostics/" + entry["audit"]
        else:
            shutil.copyfile(source, upload)
        log = entry.pop("_log")
        for old, new in paths.items():
            log = log.replace(str(stage / old), "./" + new)
        audit = stage / entry["audit"]
        audit.parent.mkdir(exist_ok=True)
        audit.write_text(log.replace(str(stage), "."), encoding="utf-8")
        if upload.suffix == ".jpg":
            # Review what will be uploaded, including possible JPEG artefacts.
            thumbnail(upload, 240).save(stage / entry["thumb"], "PNG", optimize=True)


def run_batch(jobs: list[Render], output: Path, jpg: bool = False, *, organized: bool = False) -> None:
    if not jobs:
        raise Fail("no slides to render")
    if output.exists() or output.is_symlink():
        raise Fail(f"destination already exists: {output}", "choose a new --out directory")
    for job in jobs:
        job.validate()
    output.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete batch. All attempts are staged on the output volume.
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".batch-") as work:
        stage = Path(work).resolve() / "ready"
        stage.mkdir()
        records = [render(job, stage, i, jpg) for i, job in enumerate(jobs, 1)]
        arrange(stage, output, jobs, records, organized)
        if len(records) > 1:
            paths = [stage / entry["thumb"] for entry in records]
            review = "previews/review.png" if organized else "review.png"
            make_sheet(paths, 240, 4).save(stage / review)
        (stage / "manifest.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if output.exists() or output.is_symlink():
            raise Fail(f"destination appeared during rendering: {output}")
        stage.rename(output)
    print(f"Built {len(records)} variant(s) in {output}. Review each upload/ image and thumbnail before handoff.")


def main():
    reconfigure_stdio()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--targets", nargs="+", required=True, choices=TARGETS)
    p.add_argument("--slot", choices=SLOTS, default="main")
    p.add_argument("--size", help="source canvas; default reads --w and --h, else 1200x1600")
    p.add_argument("--out-size", help="proportional output size, e.g. 900x1200")
    p.add_argument("--jpg", action="store_true")
    p.add_argument("--organized", action="store_true", help="split the release into upload, sources, previews and diagnostics")
    p.add_argument("-o", "--out", required=True, type=Path, help="new batch directory")
    a = p.parse_args()
    try:
        size = a.size or source_size(a.source)
        jobs = [Render(a.source, target, a.slot, size, a.out_size or "") for target in dict.fromkeys(a.targets)]
        run_batch(jobs, a.out, a.jpg, organized=a.organized)
    except Fail as exc:
        fail_from(exc)
    except (OSError, ValueError) as exc:
        die(str(exc))


if __name__ == "__main__":
    main()
