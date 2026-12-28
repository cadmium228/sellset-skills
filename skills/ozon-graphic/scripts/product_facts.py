"""Optional SKU and evidence checks for a gallery. Never execute a source to read its copy."""
from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

from common import Fail


def unique_fields(pairs):
    # json.loads normally drops all but the last occurrence, including conflicting fact IDs.
    result = {}
    for key, value in pairs:
        if key in result:
            raise Fail(f"duplicate field {key!r} in design.json")
        result[key] = value
    return result


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_product(design):
    for key in ("sku", "product", "audience"):
        if key in design and not nonempty(design[key]):
            raise Fail(f"{key} must be a non-empty string")
    facts = design.get("facts", {})
    if not isinstance(facts, dict):
        raise Fail("facts must be an object keyed by fact ID")
    for key, fact in facts.items():
        if not nonempty(key) or key.strip() != key or not isinstance(fact, dict):
            raise Fail(f"invalid fact entry {key!r}")
        for flag in ("verified", "conflict"):
            if flag in fact and not isinstance(fact[flag], bool):
                raise Fail(f"fact {key}: {flag} must be true or false")


class FactText(HTMLParser):
    """Read literal marked text, ignoring the info wrappers removed for a cover."""

    def __init__(self, cover, label):
        super().__init__(convert_charrefs=True)
        self.cover, self.label = cover, label
        self.values = {}
        self.skus = set()
        self.tag, self.depth, self.key = "", 0, None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if self.depth:
            if tag == self.tag:
                self.depth += 1
            if self.key and "data-fact" in data:
                raise Fail(f"{self.label}: do not nest data-fact elements")
            if self.key and "data-sku" in data:
                self.skus.add(data["data-sku"])
            if tag == "br":
                self.handle_data(" ")
            return
        hidden = self.cover and data.get("data-layer") == "info"
        if not hidden and "data-sku" in data:
            self.skus.add(data["data-sku"])
        if not hidden and "data-fact" not in data:
            return
        if tag in ("area", "base", "br", "col", "embed", "hr", "img", "input", "link",
                   "meta", "param", "source", "track", "wbr"):
            if hidden:
                return
            raise Fail(f"{self.label}: put data-fact on a text element")
        self.tag, self.depth = tag, 1
        self.key = None if hidden else data["data-fact"]
        if not hidden and not nonempty(self.key):
            raise Fail(f"{self.label}: missing data-fact ID")
        self.parts = []

    def handle_data(self, data):
        if self.depth and self.key:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if self.depth and tag == self.tag:
            self.depth -= 1
            if not self.depth and self.key:
                text = " ".join("".join(self.parts).split())
                self.values.setdefault(self.key, []).append(text)

    def read(self, source: Path):
        html = source.read_text(encoding="utf-8-sig")
        if not re.search(r"data-(?:fact|sku)\b", html, re.I):
            return
        self.feed(html)
        self.close()
        if self.depth:
            raise Fail(f"{self.label}: unclosed marked <{self.tag}>")


def slide_facts(design, slide, job, label, *, impact=False):
    """Both explicit references and markup count. An impact report must work mid-edit."""
    if "question" in slide and not nonempty(slide["question"]):
        raise Fail(f"{label}: question must be a non-empty string")
    ids = slide.get("fact_ids", [])
    if not isinstance(ids, list) or not all(nonempty(k) for k in ids) or len(set(ids)) != len(ids):
        raise Fail(f"{label}: fact_ids must be an array of distinct non-empty IDs")
    sku = design.get("sku")
    marked = FactText(job.cover, label)
    marked.read(job.source)
    used = set(ids).union(marked.values)
    if impact:
        return used
    if (used or "sku" in slide or marked.skus) and not sku:
        raise Fail(f"{label}: add the project sku before linking facts or variants")
    if slide.get("sku", sku) != sku or marked.skus.difference({sku}):
        raise Fail(f"{label}: a slide or source SKU differs from project {sku!r}")
    for key in sorted(used):
        fact = design.get("facts", {}).get(key)
        if fact is None:
            raise Fail(f"{label}: unknown fact {key!r}")
        if fact.get("sku", sku) != sku or fact.get("conflict"):
            raise Fail(f"{label}: fact {key!r} conflicts with SKU {sku!r} or its evidence")
        if (fact.get("verified") is not True or not nonempty(fact.get("value"))
                or not nonempty(fact.get("source"))):
            raise Fail(f"{label}: fact {key!r} needs a verified value and source for SKU {sku!r}")
        expected = " ".join(fact["value"].split())
        for literal in marked.values.get(key, ()):
            if literal != expected:
                raise Fail(f"{label}: data-fact={key!r} reads {literal!r}, expected {expected!r}",
                           f"run series.py impact <design.json> {key} and review every affected slide")
    return used
