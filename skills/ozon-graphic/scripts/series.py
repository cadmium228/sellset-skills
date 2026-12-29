#!/usr/bin/env python3
"""Share gallery styles, trace SKU facts and build from local HTML sources."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
from common import Fail, die, fail_from, reconfigure_stdio, skill_dir
from build import parse_size
from export import Render, TARGETS, SLOTS, SourceStyles, declared_size, run_batch, source_size, tokens
from product_facts import slide_facts, unique_fields, validate_product

# Share the art direction. Framing, text scale and canvas dimensions belong to each shot.
SHARED = ("--bg-1", "--bg-2", "--cover-bg", "--ink", "--ink-soft", "--paper", "--accent",
          "--accent-ink", "--pad", "--gap", "--radius", "--font-head", "--font-text", "--shadow")
FINISHES = {"data-gradient": "card", "data-fill": "chip", "data-shadow": "hero"}


class StarterFinishes(SourceStyles):
    """Capture only the starter's explicit, reusable presentation switches."""

    def __init__(self):
        super().__init__()
        self.enabled = set()

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if self.template_depth:
            return
        fields = dict(attrs)
        classes = (fields.get("class") or "").split()
        for name, owner in FINISHES.items():
            if owner in classes and name in fields:
                self.enabled.add(name)


def write_new(file: Path, data: str):
    file.parent.mkdir(parents=True, exist_ok=True)
    try:
        with file.open("x", encoding="utf-8") as out:
            out.write(data)
    except FileExistsError as exc:
        raise Fail(f"already exists: {file}", "choose a new file or edit the existing one") from exc
    print(file)


def init(a):
    file = a.design or a.sources[0].with_name("design.json")
    if file.suffix.lower() != ".json":
        raise Fail("--design must be a JSON path")
    finishes = StarterFinishes()
    finishes.feed(a.sources[0].read_text(encoding="utf-8-sig"))
    finishes.close()
    style = finishes.tokens
    slides = []
    for i, src in enumerate(a.sources):
        if src.suffix.lower() not in (".html", ".htm"):
            raise Fail(f"expected a source HTML: {src}")
        rel = os.path.relpath(src.resolve(), file.parent.resolve())
        size = source_size(src, css=style if not i else None)
        slides.append({"source": Path(rel).as_posix(), "target": a.target,
                       "slot": "extra" if i else a.first, "size": size})
    data = {"version": 1, "direction": a.direction, "light": a.light, "icons": a.icons,
            "finishes": sorted(finishes.enabled),
            "tokens": {name: style[name] for name in SHARED if name in style}, "slides": slides}
    for key in ("sku", "product", "audience"):
        value = getattr(a, key, None)
        if value is not None:
            data[key] = value.strip()
    if "sku" in data:
        data["facts"] = {}
        for slide in slides:
            slide["fact_ids"] = []
    validate_design(data)
    if not data["tokens"]:
        print("[warn] no shared starter tokens found; record the project's CSS choices manually")
    write_new(file, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def validate_design(design):
    if not isinstance(design, dict) or type(design.get("version")) is not int or design["version"] != 1:
        raise Fail("expected a version 1 design.json")
    finishes = design.get("finishes", [])
    if not isinstance(finishes, list) or any(not isinstance(k, str) or k not in FINISHES for k in finishes):
        raise Fail("finishes must be a list drawn from " + ", ".join(FINISHES))
    style = design.get("tokens")
    if not isinstance(style, dict):
        raise Fail("expected a tokens object")
    for key, val in style.items():
        if (key not in SHARED or not isinstance(val, str) or not val.strip() or
                re.search(r"[;<>{}]|url\s*\(|/\*", val, re.I)):
            raise Fail(f"expected a plain supported CSS value for {key}",
                       "keep images and complex effects in the slide CSS and share plain style tokens")
    validate_product(design)


def read_design(path: Path):
    design = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
    validate_design(design)
    return design


def new_source(design, path: Path):
    if not path.name.lower().endswith(".src.html"):
        raise Fail("use a new *.src.html path")
    html = (Path(skill_dir()) / "assets" / "starter.html").read_text(encoding="utf-8")
    for name, value in design["tokens"].items():
        html = re.sub(r"(" + re.escape(name) + r"\s*:\s*)[^;{}]+;", lambda m: m[1] + value + ";", html, count=1)
    if "sku" in design:
        html = html.replace("<html ", f'<html data-sku="{escape(design["sku"])}" ', 1)
    for attr, owner in FINISHES.items():
        if attr in design.get("finishes", []):
            marker = f'class="{owner}"'
            html = html.replace(marker, f"{marker} {attr}", 1)
    for stack in dict.fromkeys(design["tokens"].get(k) for k in ("--font-head", "--font-text")):
        if stack and stack.replace(" ", "").lower() != "system-ui,sans-serif":
            print(f"Check the required faces for {stack}. Include licensed local files for custom fonts.")
    write_new(path, html)
    print("Set the photo, alt, layout and verified copy. Add this source to slides if it belongs to the gallery.")


def plan(file: Path, design, strict: bool, *, impact: list[str] | None = None):
    slides = design.get("slides")
    if not isinstance(slides, list) or not slides:
        raise Fail("expected a non-empty slides array")
    jobs = []
    issues = 0
    positions: dict[str, int] = {}
    selected = set(impact or [])
    referenced = set()
    affected = 0
    styles = {}
    markup = {}
    required = ("source", "target", "slot") if impact is not None else ("source", "target", "slot", "size")
    for i, slide in enumerate(slides, 1):
        if not isinstance(slide, dict) or not all(isinstance(slide.get(k), str) and slide[k].strip()
                                                  for k in required):
            raise Fail(f"slide {i} needs {', '.join(required)}")
        source = file.parent / slide["source"]
        job = Render(source, slide["target"], slide["slot"], slide.get("size", ""), slide.get("out_size", ""))
        if impact is not None:
            job.validate_source()  # Copy changes can be traced while the canvas is being recomposed.
        else:
            if not isinstance(job.out_size, str):
                raise Fail(f"slide {i}: out_size must be a size string")
            job.validate()
        label = f"slide {i:02} {job.target}/{job.slot} {slide['source']}"
        used = slide_facts(design, slide, job, label, impact=impact is not None, cache=markup)
        if impact is not None:
            referenced.update(used)
            matched = used.intersection(selected) if selected else used
            if matched:
                affected += 1
                question = f" — {slide['question']}" if "question" in slide else ""
                print(f"{label}: {', '.join(sorted(matched))}{question}")
            continue
        # export.arrange numbers each target independently. A later clean shot can
        # be intentional, so flag its position without changing the order or CSS strictness.
        position = positions.get(job.target, 0) + 1
        positions[job.target] = position
        if position > 1 and job.slot in ("main", "cover"):
            print(f"[warn] gallery-order: {label} has position {position:02} in upload/{job.target}/. "
                  "Place the intended main first for this target. Keep A/B options in separate releases. "
                  "A secondary clean view may stay here.")
        if source not in styles:
            styles[source] = tokens(source)
        css = styles[source]
        declared = declared_size(css)
        if declared and declared != parse_size(job.size):
            print(f"[warn] canvas-size: {label} declares {declared[0]}x{declared[1]} in CSS, plan uses {job.size}. "
                  "Check the intended canvas and any overrides before rendering.")
        if not job.cover:
            drift = [name for name, val in design["tokens"].items() if css.get(name) != val]
            if drift:
                issues += 1
                print(f"[warn] {source.name} differs from design: {', '.join(drift)}")
        jobs.append(job)
    if impact is not None:
        unknown = selected.difference(referenced, design.get("facts", {}))
        if unknown:
            raise Fail(f"unknown fact IDs: {', '.join(sorted(unknown))}")
        print(f"{affected} affected slide(s). Run check after updating the sources.")
        return []
    if strict and issues:
        raise Fail(f"{issues} slide(s) differ from the shared tokens")
    print(f"{len(jobs)} sources checked, {issues} with style differences. Check actual layouts visually.")
    return jobs


def main():
    reconfigure_stdio()
    p = argparse.ArgumentParser(description=__doc__)
    ops = p.add_subparsers(dest="action", required=True)
    create = ops.add_parser("init", help="capture tokens from the first source; never overwrites design.json")
    create.add_argument("sources", type=Path, nargs="+")
    create.add_argument("--design", type=Path, help="default: design.json by the first source")
    create.add_argument("--target", choices=TARGETS, default="all")
    create.add_argument("--first", choices=SLOTS, default="main")
    for name in ("direction", "light", "icons"):
        create.add_argument("--" + name, default="")
    create.add_argument("--sku", help="exact product variant for all project facts")
    create.add_argument("--product", help="product name")
    create.add_argument("--audience", help="intended buyers for this gallery")
    new = ops.add_parser("new", help="apply shared tokens to an empty starter")
    new.add_argument("design", type=Path)
    new.add_argument("source", type=Path)
    impact = ops.add_parser("impact", help="list slides linked to facts, even during a copy change")
    impact.add_argument("design", type=Path)
    impact.add_argument("ids", nargs="*", help="one or more fact IDs, default: all")
    for name in ("check", "build"):
        op = ops.add_parser(name)
        op.add_argument("design", type=Path)
        op.add_argument("--strict", action="store_true", help="require identical shared CSS tokens")
        if name == "build":
            op.add_argument("-o", "--out", required=True, type=Path, help="new batch directory")
            op.add_argument("--jpg", action="store_true")
            op.add_argument("--organized", action="store_true", help="group batch artifacts by purpose")
    a = p.parse_args()
    try:
        if a.action == "init":
            init(a)
            return
        design = read_design(a.design)
        if a.action == "new":
            new_source(design, a.source)
            return
        if a.action == "impact":
            plan(a.design, design, False, impact=a.ids)
            return
        jobs = plan(a.design, design, a.strict)
        if a.action == "build":
            run_batch(jobs, a.out, a.jpg, organized=a.organized)
    except Fail as exc:
        fail_from(exc)
    except (OSError, ValueError) as exc:
        die(str(exc))


if __name__ == "__main__":
    main()
