#!/usr/bin/env python3
"""Rendered anti-slop audit for landing pages (Playwright + Chromium).

Usage:
    python scripts/slop_audit.py <url> [--shots <dir>] [--width 1440] [--height 900] [--mobile-width 390]

Exit codes: 0 clean (notes allowed), 1 review findings, 2 setup/runtime error.

Checks computed styles in Chromium: display vs body type, banned default fonts,
Tailwind indigo/violet/blue defaults, purple/violet hues, gradient text / gradient chrome,
glass count, colored glow, colored card stripes, all-caps headings, centered hero + badge,
identical icon-card rows, placeholder media, emoji, low-contrast text, hero fold fit
(prominent action + H1 inside the first screen at 1440×900 and 390×844), plus notes on
section mass (head + paragraph), uniform section padding, universal reveals and a single
shared radius. This is a pattern review, not an accessibility certificate; inspect
reversed/photo-overlay context manually.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BANNED_FONTS = {
    "inter", "roboto", "space grotesk", "instrument serif", "geist",
    "poppins", "montserrat", "open sans", "lato",
}
TAILWIND_DEFAULTS = {
    "#6366f1": "#6366f1 indigo-500", "#4f46e5": "#4f46e5 indigo-600", "#4338ca": "#4338ca indigo-700",
    "#818cf8": "#818cf8 indigo-400", "#8b5cf6": "#8b5cf6 violet-500", "#7c3aed": "#7c3aed violet-600",
    "#6d28d9": "#6d28d9 violet-700", "#a855f7": "#a855f7 purple-500", "#9333ea": "#9333ea purple-600",
    "#c084fc": "#c084fc purple-400", "#3b82f6": "#3b82f6 blue-500", "#2563eb": "#2563eb blue-600",
    "#1d4ed8": "#1d4ed8 blue-700",
}
ALLOWED_GRADIENT_HINTS = re.compile(r"scrim|overlay|media|vignette|dot|stripe|texture|noise|grain|mask", re.I)
INTERACTIVE_GRADIENT_HINTS = re.compile(r"btn|button|card|badge|pill|chip|tag|cta|h1|h2|h3|heading|title|tab", re.I)

EXTRACT_JS = r"""
() => {
  const vis = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity || '1') > 0.05;
  };
  const desc = (el) => {
    let d = el.tagName.toLowerCase();
    if (el.id) d += '#' + el.id;
    const cls = (typeof el.className === 'string' && el.className.trim()) ? el.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
    if (cls) d += '.' + cls;
    return d;
  };
  const firstFam = (el) => {
    const f = getComputedStyle(el).fontFamily || '';
    return f.split(',')[0].trim().replace(/^["']|["']$/g, '');
  };
  const txt = (el) => (el.innerText || '').trim().replace(/\s+/g, ' ');
  const alphaOf = (c) => {
    if (!c) return 0;
    if (c === 'transparent') return 0;
    const m = c.match(/^rgba?\(([^)]+)\)$/);
    if (!m) return 0;
    const parts = m[1].split(/[,\s/]+/).filter(Boolean);
    return parts.length >= 4 ? parseFloat(parts[3]) : 1;
  };
  const all = [...document.querySelectorAll('body *')].filter(vis);
  const sample = all.slice(0, 2200);

  const fonts = {};
  for (const h of [...document.querySelectorAll('h1,h2,h3')].filter(vis)) {
    fonts[desc(h)] = {
      tag: h.tagName.toLowerCase(), family: firstFam(h), size: getComputedStyle(h).fontSize,
      weight: getComputedStyle(h).fontWeight, transform: getComputedStyle(h).textTransform,
      align: getComputedStyle(h).textAlign, text: txt(h).slice(0, 80),
    };
  }
  const bodyEl = document.body;
  const paragraph = [...document.querySelectorAll('p,li')].filter(vis).find((el) => txt(el).length > 25);
  const bodyStyle = {
    family: firstFam(bodyEl),
    paragraphFamily: paragraph ? firstFam(paragraph) : null,
    paragraphColor: paragraph ? getComputedStyle(paragraph).color : null,
    paragraphSize: paragraph ? getComputedStyle(paragraph).fontSize : null,
    backgroundColor: getComputedStyle(bodyEl).backgroundColor,
  };
  const buttonEl = [...document.querySelectorAll('button,a[class*=btn],a[class*=button]')].filter(vis)[0];
  const buttonStyle = buttonEl ? { family: firstFam(buttonEl), text: txt(buttonEl).slice(0, 40), radius: getComputedStyle(buttonEl).borderRadius } : null;

  const colorMap = {};
  const addColor = (val, prop, el) => {
    if (!val || val === 'rgba(0, 0, 0, 0)' || val === 'transparent') return;
    if (!colorMap[val]) colorMap[val] = { count: 0, prop, samples: [] };
    colorMap[val].count += 1;
    if (colorMap[val].samples.length < 3) colorMap[val].samples.push(desc(el));
  };
  const gradients = [], glass = [], shadows = [], stripes = [];
  for (const el of sample) {
    const s = getComputedStyle(el);
    addColor(s.color, 'color', el);
    addColor(s.backgroundColor, 'background', el);
    if (s.backgroundImage && s.backgroundImage.includes('gradient(')) {
      gradients.push({
        el: desc(el), cls: String(el.className || ''), img: s.backgroundImage.slice(0, 220),
        clip: (s.backgroundClip || '') + '|' + (s.webkitBackgroundClip || ''),
      });
    }
    if (s.backdropFilter && s.backdropFilter !== 'none') glass.push({ el: desc(el), filter: s.backdropFilter });
    if (s.boxShadow && s.boxShadow !== 'none') {
      if (shadows.length < 80) shadows.push({ el: desc(el), shadow: s.boxShadow.slice(0, 180) });
    }
    for (const side of ['Left', 'Top']) {
      const w = parseFloat(s['border' + side + 'Width']) || 0;
      if (w >= 3) {
        const c = s['border' + side + 'Color'];
        if (alphaOf(c) > 0.1) stripes.push({ el: desc(el), side, width: w, color: c });
      }
    }
    addColor(s.borderTopColor, 'border', el);
    addColor(s.borderBottomColor, 'border', el);
  }

  const headings = [...document.querySelectorAll('h1,h2,h3')].filter(vis).map((h) => ({
    tag: h.tagName.toLowerCase(), text: txt(h).slice(0, 70), transform: getComputedStyle(h).textTransform,
  }));

  // Identical non-clickable card rows: equal siblings, card-like (bg + radius >= 8), icon/photo + heading + text, no dl/controls.
  const cardRows = [];
  const containers = [...document.querySelectorAll('div,ul,ol,section')].filter(vis);
  for (const c of containers) {
    const kids = [...c.children].filter((k) => k.nodeType === 1 && vis(k));
    if (kids.length < 3 || kids.length > 6) continue;
    const sig = (k) => k.tagName + '|' + (typeof k.className === 'string' ? k.className : '');
    if (new Set(kids.map(sig)).size !== 1) continue;
    const ok = kids.every((k) => {
      const s = getComputedStyle(k);
      return alphaOf(s.backgroundColor) > 0.2 && parseFloat(s.borderTopLeftRadius) >= 8;
    });
    if (!ok) continue;
    const shaped = kids.every((k) => {
      const hasMedia = !!k.querySelector('svg,img');
      const hasHead = !!k.querySelector('h2,h3,h4,strong');
      const t = txt(k);
      const noControls = !k.querySelector('button,a[href],input,select,textarea,dl');
      return hasMedia && hasHead && t.length >= 12 && t.length <= 320 && noControls;
    });
    if (!shaped) continue;
    const hs = kids.map((k) => k.getBoundingClientRect().height);
    if (Math.max(...hs) / Math.max(1, Math.min(...hs)) > 1.3) continue;
    cardRows.push({ parent: desc(c), count: kids.length, sample: txt(kids[0]).slice(0, 70) });
  }

  // Centered H1 with a small pill/badge/eyebrow right before it.
  const visibleH1 = [...document.querySelectorAll('h1')].filter(vis)[0] || null;
  let heroBadge = null;
  if (visibleH1) {
    const hs = getComputedStyle(visibleH1);
    const centered = hs.textAlign === 'center' || hs.textAlign === '-webkit-center';
    if (centered) {
      let prev = visibleH1.previousElementSibling;
      for (let i = 0; prev && i < 3; i++, prev = prev.previousElementSibling) {
        if (!vis(prev)) continue;
        const ps = getComputedStyle(prev);
        const t = txt(prev);
        const pillish = parseFloat(ps.borderTopLeftRadius) >= 100 || /badge|pill|eyebrow|tag|chip|label|kicker/i.test(String(prev.className || ''));
        if (pillish && t.length >= 2 && t.length <= 48 && parseFloat(ps.fontSize) <= 16) {
          heroBadge = { badge: desc(prev), text: t, h1: txt(visibleH1).slice(0, 60) };
          break;
        }
      }
    }
  }

  // Text-over-flat-background contrast samples (elements over images/gradients are skipped).
  const contrast = [];
  const textEls = [...document.querySelectorAll('p,li,a,button,label,span,small,strong,dt,dd,figcaption,summary,h1,h2,h3,h4')].filter((el) => {
    if (!vis(el)) return false;
    const t = (el.innerText || '').trim();
    return t.length >= 2 && t.length <= 320 && el.children.length <= 2;
  }).slice(0, 420);
  for (const el of textEls) {
    const s = getComputedStyle(el);
    const c = s.color;
    if (alphaOf(c) < 0.9) continue;
    if (el.closest('dialog') && !el.closest('dialog[open]')) continue;
    if (el.closest('[aria-hidden="true"]')) continue;
    if ((s.webkitTextFillColor || '') === 'rgba(0, 0, 0, 0)' || c === 'rgba(0, 0, 0, 0)') continue;
    let bg = null, blocked = false, node = el;
    while (node && node !== document.documentElement) {
      const ns = getComputedStyle(node);
      if (ns.backgroundImage && ns.backgroundImage !== 'none') { blocked = true; break; }
      const a = alphaOf(ns.backgroundColor);
      if (a >= 0.95) { bg = ns.backgroundColor; break; }
      if (a > 0.05) { blocked = true; break; }
      // Fixed/absolute transparent layer (e.g. header over media): background is not the ancestor's solid color.
      if (a < 0.95 && (ns.position === 'fixed' || ns.position === 'absolute')) { blocked = true; break; }
      node = node.parentElement;
    }
    if (blocked || !bg) continue;
    contrast.push({
      el: desc(el), text: txt(el).slice(0, 44), color: c, bg,
      size: parseFloat(s.fontSize) || 16, weight: parseInt(s.fontWeight, 10) || 400,
    });
  }

  const emojiRe = /[\u{1F000}-\u{1FAFF}\u2728\u26A1\u2705\u274C]/gu;
  const emojis = new Set((document.body.innerText.match(emojiRe) || []));
  const images = [...document.images];
  // Section mass and padding: a head + a paragraph is unfinished; one repeated padding is a template tell.
  const secEls = [...document.querySelectorAll('main section, main > div > section')].filter(vis);
  const sectionInfo = secEls.map((s) => {
    const st = getComputedStyle(s);
    const txtLen = (s.innerText || '').trim().length;
    const hd = s.querySelector('h1,h2,h3');
    const headSize = hd ? parseFloat(getComputedStyle(hd).fontSize) || 0 : 0;
    const headText = hd ? txt(hd).slice(0, 60) : '';
    const bigVisual = [...s.querySelectorAll('img,svg,canvas,video,picture')].some((m) => {
      const r = m.getBoundingClientRect();
      return r.height >= 320 && r.width >= 200;
    });
    const hasControl = !!s.querySelector('button,a[href],input,select,textarea,summary');
    const listItems = s.querySelectorAll('li,tr').length;
    const hasList = !!s.querySelector('ul,ol,dl,table') && listItems >= 3;
    const statement = headSize >= 44 && txtLen <= 600;
    const hasMass = bigVisual || hasControl || hasList || statement || txtLen > 700;
    return {
      head: headText, textLen: txtLen, hasMass,
      thin: !hasMass && txtLen < 600,
      padTop: Math.round(parseFloat(st.paddingTop) || 0),
      padBottom: Math.round(parseFloat(st.paddingBottom) || 0),
    };
  });
  return {
    fonts, bodyStyle, buttonStyle, colorMap, gradients, glass, shadows, stripes,
    headings, cardRows, heroBadge, contrast,
    emoji: [...emojis],
    placeholders: images.filter((i) => /placehold\.co|via\.placeholder|picsum\.photos|dummyimage|placekitten|loremflickr/i.test(i.currentSrc || i.src || '')).map((i) => i.currentSrc || i.src),
    reveals: document.querySelectorAll('[data-reveal],[data-aos],[class*=reveal],[class*=fade-up]').length,
    sections: document.querySelectorAll('section').length,
    sectionInfo,
    imagesTotal: images.length,
  };
}
"""

FOLD_JS = r"""
() => {
  const vw = innerWidth, vh = innerHeight;
  const cands = [...document.querySelectorAll('a[href],button')].filter((el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    if (r.width < 70 || r.height < 36) return false;
    if (r.bottom <= 0 || r.top >= vh || r.right <= 0 || r.left >= vw) return false;
    if (s.visibility === 'hidden' || s.display === 'none' || parseFloat(s.opacity || '1') < 0.05) return false;
    if (el.closest('dialog:not([open])')) return false;
    if (/^\s*skip\b/i.test(el.innerText || '') || /skip/i.test(String(el.className || ''))) return false;
    return true;
  });
  cands.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
  const h1 = [...document.querySelectorAll('h1')].find((e) => e.getBoundingClientRect().width > 0);
  const hr = h1 ? h1.getBoundingClientRect() : null;
  const c = cands[0];
  const cr = c ? c.getBoundingClientRect() : null;
  return {
    vw, vh,
    cta: c ? { text: (c.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 50), top: Math.round(cr.top), bottom: Math.round(cr.bottom) } : null,
    h1Bottom: hr ? Math.round(hr.bottom) : null,
  };
}
"""


def parse_rgb(value: str):
    m = re.match(r"^rgba?\(([^)]+)\)$", value.strip())
    if not m:
        return None
    parts = re.split(r"[,\s/]+", m.group(1).strip())
    try:
        r, g, b = (float(parts[i]) for i in range(3))
        a = float(parts[3]) if len(parts) >= 4 else 1.0
    except (ValueError, IndexError):
        return None
    return r, g, b, a


def hex_of(rgb) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c))) for c in rgb[:3])


def hls(rgb):
    r, g, b = (c / 255.0 for c in rgb[:3])
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, l, s


def luminance(rgb):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(fg, bg):
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def hex_distance(h1: str, h2: str) -> float:
    a = tuple(int(h1[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(h2[i:i + 2], 16) for i in (1, 3, 5))
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def main() -> int:
    ap = argparse.ArgumentParser(description="Rendered anti-slop audit (Playwright).")
    ap.add_argument("url")
    ap.add_argument("--shots", help="directory for 1440 and 390 screenshots")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--mobile-width", type=int, default=390)
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("slop_audit.py needs Playwright: pip install playwright && playwright install chromium", file=sys.stderr)
        return 2

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": args.width, "height": args.height})
            page.goto(args.url, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(900)
            # Scroll through once so lazy media and reveals settle, then return to top.
            height = page.evaluate("document.documentElement.scrollHeight")
            y = 0
            while y < min(height, 9000):
                y += 800
                page.evaluate("(y) => window.scrollTo(0, y)", y)
                page.wait_for_timeout(90)
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(500)
            data = page.evaluate(EXTRACT_JS)
            fold = {"desktop": page.evaluate(FOLD_JS)}
            if args.shots:
                out = Path(args.shots)
                out.mkdir(parents=True, exist_ok=True)
                page.set_viewport_size({"width": args.width, "height": args.height})
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(300)
                page.screenshot(path=str(out / "slop-audit-1440.png"))
                page.set_viewport_size({"width": args.mobile_width, "height": 844})
                page.goto(args.url, wait_until="networkidle", timeout=45000)
                page.wait_for_timeout(600)
                fold["mobile"] = page.evaluate(FOLD_JS)
                page.screenshot(path=str(out / "slop-audit-390.png"))
            else:
                page.set_viewport_size({"width": args.mobile_width, "height": 844})
                page.goto(args.url, wait_until="networkidle", timeout=45000)
                page.wait_for_timeout(600)
                fold["mobile"] = page.evaluate(FOLD_JS)
            browser.close()
    except Exception as exc:
        print(f"slop_audit.py runtime error: {exc}", file=sys.stderr)
        return 2

    issues: list[tuple[str, list[str]]] = []
    notes: list[str] = []

    # 1. Typography pairing / defaults
    fonts = data["fonts"]
    body = data["bodyStyle"]
    h1s = [v for v in fonts.values() if v["tag"] == "h1"]
    h2s = [v for v in fonts.values() if v["tag"] == "h2"]
    display = (h1s or h2s or [None])[0]
    body_family = (body.get("paragraphFamily") or body.get("family") or "").strip()
    used_families = [body.get("family"), body.get("paragraphFamily")] + [v["family"] for v in fonts.values()]
    used_families = [f for f in used_families if f]
    banned_used = sorted({f for f in used_families if f.strip().lower() in BANNED_FONTS})
    if banned_used:
        issues.append(("Default LLM typeface used", [f"Found: {', '.join(banned_used)} — choose a deliberate display face and keep Onest body/UI."]))
    if display and body_family and display["family"].strip().lower() == body_family.lower():
        issues.append(("Headings and body share one family", [
            f"Display {display['family']} == body {body_family}. Pair a display face with Onest body, or record the one-family exception in DESIGN.md."
        ]))

    # 2. Palette / purple / Tailwind defaults
    color_entries = []
    for val, meta in data["colorMap"].items():
        rgb = parse_rgb(val)
        if rgb and rgb[3] > 0.15:
            color_entries.append((val, rgb, meta))
    tw_hits, purple_hits = [], []
    for val, rgb, meta in color_entries:
        hx = hex_of(rgb)
        for default_hex, label in TAILWIND_DEFAULTS.items():
            if hex_distance(hx, default_hex) <= 10:
                tw_hits.append(f"{hx} (~{label}) on {meta['samples'][0]} x{meta['count']}")
                break
        h, l, s = hls(rgb)
        if 248 <= h <= 300 and s >= 0.35 and 0.18 <= l <= 0.86:
            purple_hits.append(f"{hx} hsl({h:.0f} {s*100:.0f}% {l*100:.0f}%) on {meta['samples'][0]} x{meta['count']}")
    if tw_hits:
        issues.append(("Default Tailwind indigo/violet/blue palette", sorted(set(tw_hits))[:8]))
    if purple_hits:
        issues.append(("Purple / violet hue in palette", sorted(set(purple_hits))[:8]))

    # 3. Gradients, glass, shadow glow, card stripes
    text_clip, grad_chrome, grad_other = [], [], []
    for g in data["gradients"]:
        blob = (g["cls"] + " " + g["el"])
        if "text" in g["clip"]:
            text_clip.append(g["el"])
        elif "repeating-" in g["img"]:
            grad_other.append(g["el"] + " (pattern)")
        elif not ALLOWED_GRADIENT_HINTS.search(blob) and INTERACTIVE_GRADIENT_HINTS.search(blob):
            grad_chrome.append(f"{g['el']} ({g['img'][:80]}…)")
        elif not ALLOWED_GRADIENT_HINTS.search(blob) and not g["img"].startswith("repeating-"):
            grad_other.append(g["el"])
    if text_clip:
        issues.append(("Gradient text", [f"{e}: background-clip:text with a gradient" for e in text_clip[:6]]))
    if grad_chrome:
        issues.append(("Gradient on buttons/cards/headings", grad_chrome[:6]))
    decor_grads = [g for g in grad_other if "(pattern)" not in g]
    if len(decor_grads) > 3:
        issues.append(("Gradient chrome everywhere", [f"{len(decor_grads)} non-media gradient backgrounds: {', '.join(decor_grads[:8])}"]))
    elif decor_grads:
        notes.append(f"{len(decor_grads)} decorative gradient background(s) outside controls/media: {', '.join(decor_grads[:5])}")
    if grad_other:
        notes.append(f"{len(grad_other)} gradient/texture background(s) total (including repeating patterns)")
    if len(data["glass"]) > 1:
        issues.append(("Glassmorphism on multiple elements", [f"{g['el']} ({g['filter'][:40]})" for g in data["glass"][:8]]))

    glow_hits = []
    for sh in data["shadows"]:
        for m in re.finditer(r"rgba?\([^)]+\)", sh["shadow"]):
            rgb = parse_rgb(m.group(0))
            if not rgb or rgb[3] < 0.08:
                continue
            h, l, s = hls(rgb)
            if s >= 0.3 and 0.2 <= l <= 0.8:
                glow_hits.append(f"{sh['el']}: {sh['shadow'][:90]}")
                break
    if glow_hits:
        issues.append(("Colored shadow / glow", glow_hits[:6]))
    stripe_hits = []
    for st in data["stripes"]:
        rgb = parse_rgb(st["color"])
        if not rgb:
            continue
        h, l, sat = hls(rgb)
        if sat >= 0.25 and 0.12 <= l <= 0.8:
            stripe_hits.append(f"{st['el']} border-{st['side'].lower()} {st['width']}px {st['color']}")
    if stripe_hits:
        issues.append(("Colored left/top border stripe", stripe_hits[:6]))

    # 4. Headings, hero badge, card rows
    caps = [f"{h['tag']}: {h['text']}" for h in data["headings"] if h["transform"] == "uppercase"]
    if caps:
        issues.append(("All-caps headings", caps[:6]))
    if data["heroBadge"]:
        b = data["heroBadge"]
        issues.append(("Pill/badge above a centered H1", [f"{b['badge']} (“{b['text']}”) before “{b['h1']}”"]))
    if data["cardRows"]:
        issues.append(("Identical icon-card row", [
            f"{r['parent']}: {r['count']} equal cards, e.g. “{r['sample']}”" for r in data["cardRows"][:5]
        ]))

    # 4b. Hero fold: a prominent action must be visible in the first screen at desktop and mobile.
    fold_hits = []
    for label, key in (("desktop", "desktop"), ("mobile", "mobile")):
        f = fold.get(key) or {}
        if not f.get("cta"):
            fold_hits.append(f"{label} {f.get('vw', '?')}×{f.get('vh', '?')}: no button/link ≥ 70×36 px visible in the first screen")
        elif f.get("h1Bottom") is not None and f["h1Bottom"] > f.get("vh", 900):
            fold_hits.append(f"{label} {f.get('vw', '?')}×{f.get('vh', '?')}: H1 ends at {f['h1Bottom']} px, below the fold ({f['vh']} px)")
    if fold_hits:
        issues.append(("Hero does not fit its first screen", fold_hits))

    # 5. Placeholder media / emoji / contrast
    if data["placeholders"]:
        issues.append(("Placeholder images", data["placeholders"][:6]))
    if data["emoji"]:
        issues.append(("Emoji in UI text", [f"Found: {' '.join(data['emoji'][:10])}"]))
    contrast_hits = []
    for c in data["contrast"]:
        fg, bg = parse_rgb(c["color"]), parse_rgb(c["bg"])
        if not fg or not bg:
            continue
        large = c["size"] >= 24 or (c["size"] >= 18.66 and c["weight"] >= 700)
        ratio = contrast(fg, bg)
        if ratio < (3.0 if large else 4.5):
            contrast_hits.append(f"{c['el']} “{c['text']}” {ratio:.2f}:1 ({c['color']} on {c['bg']}, {c['size']:.0f}px/{c['weight']})")
    if contrast_hits:
        issues.append(("Low-contrast text on flat backgrounds", sorted(set(contrast_hits))[:10]))

    # Notes (non-blocking, still worth review)
    if data["reveals"] >= 8 and data["reveals"] >= data["sections"] * 1.5:
        notes.append(f"{data['reveals']} reveal-on-scroll elements across {data['sections']} sections — check that not every section fades up.")
    radii = {}
    for sel in ("button", "input", "select", "textarea", "article"):
        pass
    if data["sections"] > 12:
        notes.append(f"{data['sections']} sections — check the composition map; long pages need pace changes, not repeated blocks.")
    if data["imagesTotal"] == 0:
        notes.append("No <img> elements found — confirm the page is type/illustration-led on purpose (and has a signature asset).")
    sec_info = data.get("sectionInfo") or []
    thin = [s for s in sec_info if s.get("thin")]
    if thin:
        notes.append(
            f"{len(thin)} section(s) look like a heading and a little text with no visual, list, control or statement: "
            + "; ".join(f"“{s.get('head') or 'untitled'}”" for s in thin[:5])
        )
    if len(sec_info) >= 5:
        tops = {}
        for s in sec_info:
            key = s.get("padTop", 0)
            tops[key] = tops.get(key, 0) + 1
        common, count = max(tops.items(), key=lambda kv: kv[1])
        if count / len(sec_info) >= 0.8:
            notes.append(f"Uniform section padding: {count}/{len(sec_info)} sections use padding-top {common}px — vary the rhythm by mass.")
    if len(sec_info) and len(sec_info) < 5:
        notes.append(f"{len(sec_info)} <section> elements under <main> — check the 6–9 section floor.")

    print(f"slop_audit: {args.url}")
    print(f"  display={display['family'] if display else 'n/a'} ({display['size'] if display else 'n/a'}) | body={body_family or 'n/a'}")
    if issues:
        print(f"REVIEW {len(issues)} finding group(s):")
        for title, details in issues:
            print(f"  - {title}")
            for d in details:
                print(f"      {d}")
    else:
        print("CLEAR  no anti-slop issues found")
    if notes:
        print("NOTES (review, non-blocking):")
        for n in notes:
            print(f"  - {n}")
    print("slop_audit.py: computed-style scan only; confirm contrast over media, keyboard/a11y and visual craft by eye.")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
