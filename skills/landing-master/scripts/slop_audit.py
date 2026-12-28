#!/usr/bin/env python3
"""Rendered anti-slop audit for landing pages (Playwright + Chromium).

Usage:
    python scripts/slop_audit.py <url> [--shots <dir>] [--width 1440] [--height 900]
        [--mobile-width 390] [--cta-selector "main .book"]

Both widths get the same rendered checks. Mark the primary control with
data-primary-cta or pass a CSS selector. Otherwise the opening block must
contain one unambiguous action. Same-document anchor targets are checked
without following links. Bounds do not establish clickability. Use
data-hero-lead on the supporting text to include it in each viewport's
geometry check. Absent markup is NOT RUN, hidden markup needs REVIEW.
Contrast is sampled on flat backgrounds. Inspect overlays and media manually.
Exit codes: 0 no review findings (style signals allowed), 1 review or missing
contrast evidence, 2 setup/runtime error.
"""
from __future__ import annotations

import argparse
import colorsys
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

COMMON_FONTS = {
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
  // Chromium keeps modern computed colors (e.g. oklch) in their original
  // color space. Ask the browser to paint each distinct color into sRGB.
  const colors = new Map();
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 1;
  const ctx = canvas.getContext('2d', { colorSpace: 'srgb', willReadFrequently: true });
  const srgb = (value) => {
    if (!value || /^rgba?\(/.test(value)) return value;
    if (colors.has(value)) return colors.get(value);
    let result = null;
    if (ctx && CSS.supports('color', value)) {
      ctx.clearRect(0, 0, 1, 1);
      ctx.fillStyle = value;
      ctx.fillRect(0, 0, 1, 1);
      const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
      result = 'rgba(' + [r, g, b, a / 255].join(', ') + ')';
    }
    colors.set(value, result);
    return result;
  };
  const alphaOf = (c) => {
    const m = (srgb(c) || '').match(/^rgba?\(([^)]+)\)$/);
    if (!m) return NaN;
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
    val = srgb(val);
    if (!val || val === 'rgba(0, 0, 0, 0)') return;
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
      if (shadows.length < 80) {
        const shadow = s.boxShadow.replace(/(?:oklch|oklab|lch|lab|color)\([^()]+\)/g, v => srgb(v) || v);
        shadows.push({ el: desc(el), shadow: shadow.slice(0, 180) });
      }
    }
    for (const side of ['Left', 'Top']) {
      const w = parseFloat(s['border' + side + 'Width']) || 0;
      if (w >= 3) {
        const c = srgb(s['border' + side + 'Color']);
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

  // Sample elements that actually own visible text. Avoid counting an
  // ancestor's text color when only its children draw text.
  const contrast = [];
  const skipped = {};
  const skip = (reason) => { skipped[reason] = (skipped[reason] || 0) + 1; };
  const textEls = all.filter(el => el instanceof HTMLElement &&
    [...el.childNodes].some(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim()));
  const limit = 420;
  if (textEls.length > limit) skipped['sample limit'] = textEls.length - limit;
  for (const el of textEls.slice(0, limit)) {
    const s = getComputedStyle(el);
    const c = srgb(s.webkitTextFillColor || s.color);
    if (!c) { skip('unsupported color'); continue; }
    if (alphaOf(c) !== 1) { skip('transparent text'); continue; }
    let bg = null, blocked = null;
    for (let node = el; node; node = node.parentElement) {
      const ns = getComputedStyle(node);
      if (Number(ns.opacity) < 1 || ns.mixBlendMode !== 'normal' || ns.filter !== 'none') {
        blocked = 'opacity/filter/blend'; break;
      }
      if (bg) continue;  // Ancestor effects above the solid surface still matter.
      if (ns.backgroundImage !== 'none') { blocked = 'image/gradient'; break; }
      const color = srgb(ns.backgroundColor);
      const a = alphaOf(color);
      if (!Number.isFinite(a)) { blocked = 'unsupported color'; break; }
      if (a === 1) { bg = color; continue; }
      if (a > 0) { blocked = 'translucent background'; break; }
      if (ns.position === 'fixed' || ns.position === 'absolute') { blocked = 'overlay'; break; }
    }
    if (blocked || !bg) { skip(blocked || 'unknown background'); continue; }
    contrast.push({
      el: desc(el), text: txt(el).slice(0, 44), color: c, bg,
      size: parseFloat(s.fontSize) || 16, weight: parseInt(s.fontWeight, 10) || 400,
    });
  }

  const emojiRe = /[\u{1F000}-\u{1FAFF}\u2728\u26A1\u2705\u274C]/gu;
  const emojis = new Set((document.body.innerText.match(emojiRe) || []));
  const images = [...document.images];
  // Section composition and spacing are optional editorial signals.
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
    headings, cardRows, heroBadge, contrast, skipped,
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
(selector) => {
  const vw = innerWidth, vh = innerHeight;
  // Keep off-screen controls in the candidate set. A primary action below
  // the fold must not be silently replaced with a visible secondary action.
  const shown = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0 || getComputedStyle(el).visibility !== 'visible') return false;
    for (let p = el; p; p = p.parentElement) {
      if (Number(getComputedStyle(p).opacity) === 0) return false;
    }
    return true;
  };
  const problems = [];
  const bounds = (el, name) => {
    const r = el.getBoundingClientRect();
    if (r.left < 0 || r.top < 0 || r.right > vw || r.bottom > vh) {
      problems.push(name + ' extends beyond the viewport');
    }
    for (let p = el.parentElement; p && p !== document.documentElement; p = p.parentElement) {
      const s = getComputedStyle(p), b = p.getBoundingClientRect();
      if ((s.overflowX !== 'visible' && (r.left < b.left || r.right > b.right)) ||
          (s.overflowY !== 'visible' && (r.top < b.top || r.bottom > b.bottom))) {
        problems.push(name + ' may be clipped by an ancestor');
        break;
      }
    }
    const text = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('value') || el.tagName);
    const box = [r.left, r.top, r.right, r.bottom].map(n => +n.toFixed(1)).join(', ');
    return text.trim().replace(/\s+/g, ' ').slice(0, 60) + ' [' + box + ']';
  };
  const main = document.querySelector('main, [role="main"]') || document.body;
  const h1 = [...main.querySelectorAll('h1')].find(shown) || [...document.querySelectorAll('h1')].find(shown);
  if (!h1) problems.push('No rendered H1');
  const namedHero = '[data-hero], .hero, #hero';
  const block = 'section, article, header';
  const hero = h1 ? h1.closest(namedHero) || h1.closest(block) || (main.contains(h1) ? main : document.body)
                  : main.querySelector(namedHero) || main.querySelector(block) || main;
  const control = 'a[href], button, input[type="submit"], input[type="button"], input[type="image"], [role="button"], [role="link"]';
  let source = selector || '[data-primary-cta]';
  let candidates = [...document.querySelectorAll(source)];
  if (selector || candidates.length) {
    candidates = candidates.filter(shown);
  } else if (h1) {
    source = 'opening block';
    const after = (a, b) => Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
    const end = [...hero.querySelectorAll('h2, section, article, footer')]
      .find(el => shown(el) && (!h1 || after(h1, el)));
    candidates = [...hero.querySelectorAll(control)].filter(el =>
      shown(el) && !el.closest('nav, [role="navigation"], footer, dialog, [inert]') &&
      (!h1 || after(h1, el)) && (!end || after(el, end)) &&
      !/^\s*skip\b/i.test(el.innerText || '') && !/skip/i.test(String(el.className || '')));
  }
  const action = candidates.length === 1 ? candidates[0] : null;
  if (!action) {
    problems.push(source + ': ' + candidates.length + ' rendered candidates. Identify one primary control with --cta-selector or data-primary-cta.');
  } else if (!action.matches(control)) {
    problems.push(source + ' does not select a link or button');
  } else if (action.closest('[inert], [aria-disabled="true"]') || action.matches(':disabled')) {
    problems.push('Primary action is currently disabled. Check whether this is intentional.');
  } else if (action.matches('a[href]')) {
    const href = action.getAttribute('href').trim();
    if (href === '' || href === '#') {
      problems.push('Primary link has an empty destination');
    } else {
      try {
        const target = new URL(href, document.baseURI);
        const here = new URL(document.URL);
        const fragment = target.hash.slice(1).split(':~:')[0];
        target.hash = here.hash = '';
        if (fragment && target.href === here.href) {
          // Browsers can match the literal or percent-decoded fragment.
          let key = fragment;
          try { key = decodeURIComponent(fragment); } catch { /* literal only */ }
          const exists = (name) => document.getElementById(name) ||
            [...document.getElementsByName(name)].some(node => node.matches('a[name]'));
          if (!exists(fragment) && !exists(key) && key.toLowerCase() !== 'top') {
            problems.push('Primary link has no matching anchor in the current document: #' + key);
          }
        }
      } catch {
        problems.push('Primary link has an invalid destination');
      }
    }
  }
  const leads = [...hero.querySelectorAll('[data-hero-lead]')];
  const visibleLeads = leads.filter(shown);
  let leadStatus = 'NOT RUN (no data-hero-lead in opening block)';
  if (leads.length && visibleLeads.length !== 1) {
    leadStatus = visibleLeads.length ? 'multiple visible elements' : 'marked but hidden';
    problems.push('Hero lead: ' + leadStatus);
  }
  const heading = h1 ? bounds(h1, 'H1') : null;
  const description = visibleLeads.length === 1 ? bounds(visibleLeads[0], 'Hero lead') : leadStatus;
  const cta = action ? bounds(action, 'CTA') : null;
  return { vw, vh, source, problems, h1: heading, description, cta };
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
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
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


def inspect_view(browser, args, label: str, width: int, height: int) -> int:
    page = browser.new_page(viewport={"width": width, "height": height})
    try:
        response = page.goto(args.url, wait_until="networkidle", timeout=45000)
        if response is not None and not response.ok:
            raise RuntimeError(f"{label}: HTTP {response.status}")
        page.wait_for_timeout(900)
        fold = page.evaluate(FOLD_JS, args.cta_selector)
        if args.shots:
            out = Path(args.shots)
            out.mkdir(parents=True, exist_ok=True)
            suffix = "-mobile" if label == "mobile" and width == args.width else ""
            page.screenshot(path=str(out / f"slop-audit-{width}{suffix}.png"))

        # Trigger lazy media and reveals after observing the opening state.
        length = min(page.evaluate("document.documentElement.scrollHeight"), 9000)
        for y in range(800, length + 800, 800):
            page.evaluate("(y) => window.scrollTo({top:y, behavior:'instant'})", y)
            page.wait_for_timeout(90)
        page.evaluate("window.scrollTo({top:0, behavior:'instant'})")
        page.wait_for_timeout(500)
        data = page.evaluate(EXTRACT_JS)
        return report_view(label, data, fold)
    finally:
        page.close()


def main() -> int:
    ap = argparse.ArgumentParser(description="Rendered anti-slop audit (Playwright).")
    ap.add_argument("url")
    ap.add_argument("--shots", help="directory for screenshots at both widths")
    ap.add_argument("--cta-selector", help="CSS selector for the primary control, overrides [data-primary-cta]")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--mobile-width", type=int, default=390)
    args = ap.parse_args()
    if min(args.width, args.height, args.mobile_width) <= 0:
        ap.error("viewport dimensions must be positive")

    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("slop_audit.py needs Playwright: pip install playwright && playwright install chromium", file=sys.stderr)
        return 2

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            print(f"slop_audit: {args.url}")
            desktop = inspect_view(browser, args, "desktop", args.width, args.height)
            mobile = inspect_view(browser, args, "mobile", args.mobile_width, 844)
            browser.close()
            print("Computed styles and bounds only. Confirm action, occlusion, media contrast, type rendering and keyboard access manually.")
            return max(desktop, mobile)
    except Exception as exc:
        print(f"slop_audit.py runtime error: {exc}", file=sys.stderr)
        return 2


def report_view(label: str, data: dict, fold: dict) -> int:
    issues: list[tuple[str, list[str]]] = []
    style: list[tuple[str, list[str]]] = []
    notes: list[str] = []

    # Typography, palette and decorative patterns need brand context.
    fonts = data["fonts"]
    body = data["bodyStyle"]
    h1s = [v for v in fonts.values() if v["tag"] == "h1"]
    h2s = [v for v in fonts.values() if v["tag"] == "h2"]
    display = (h1s or h2s or [None])[0]
    body_family = (body.get("paragraphFamily") or body.get("family") or "").strip()
    used_families = [body.get("family"), body.get("paragraphFamily")] + [v["family"] for v in fonts.values()]
    used_families = [f for f in used_families if f]
    common = sorted({f for f in used_families if f.strip().lower() in COMMON_FONTS})
    if common:
        style.append(("Common typeface", [", ".join(common)]))
    if display and body_family and display["family"].strip().lower() == body_family.lower():
        style.append(("Headings and body share one family", [f"{body_family}, check scale and weight hierarchy"]))

    # 2. Palette / purple / Tailwind defaults
    color_entries = []
    for val, meta in data["colorMap"].items():
        rgb = parse_rgb(val)
        if rgb and rgb[3] > 0.15:
            color_entries.append((val, rgb, meta))
    tw_hits, purple_hits = [], []
    for val, rgb, meta in color_entries:
        hx = hex_of(rgb)
        for default_hex, swatch_name in TAILWIND_DEFAULTS.items():
            if hex_distance(hx, default_hex) <= 10:
                tw_hits.append(f"{hx} (~{swatch_name}) on {meta['samples'][0]} x{meta['count']}")
                break
        h, l, s = hls(rgb)
        if 248 <= h <= 300 and s >= 0.35 and 0.18 <= l <= 0.86:
            purple_hits.append(f"{hx} hsl({h:.0f} {s*100:.0f}% {l*100:.0f}%) on {meta['samples'][0]} x{meta['count']}")
    if tw_hits:
        style.append(("Colors near common Tailwind values", sorted(set(tw_hits))[:8]))
    if purple_hits:
        style.append(("Purple / violet hue in palette", sorted(set(purple_hits))[:8]))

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
        style.append(("Gradient text", [f"{e}: background-clip:text with a gradient" for e in text_clip[:6]]))
    if grad_chrome:
        style.append(("Gradient on buttons/cards/headings", grad_chrome[:6]))
    decor_grads = [g for g in grad_other if "(pattern)" not in g]
    if len(decor_grads) > 3:
        style.append(("Repeated gradients", [f"{len(decor_grads)} non-media gradient backgrounds: {', '.join(decor_grads[:8])}"]))
    elif decor_grads:
        notes.append(f"{len(decor_grads)} decorative gradient background(s) outside controls/media: {', '.join(decor_grads[:5])}")
    if grad_other:
        notes.append(f"{len(grad_other)} gradient/texture background(s) total (including repeating patterns)")
    if len(data["glass"]) > 1:
        style.append(("Glassmorphism on multiple elements", [f"{g['el']} ({g['filter'][:40]})" for g in data["glass"][:8]]))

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
        style.append(("Colored shadow / glow", glow_hits[:6]))
    stripe_hits = []
    for st in data["stripes"]:
        rgb = parse_rgb(st["color"])
        if not rgb:
            continue
        h, l, sat = hls(rgb)
        if sat >= 0.25 and 0.12 <= l <= 0.8:
            stripe_hits.append(f"{st['el']} border-{st['side'].lower()} {st['width']}px {st['color']}")
    if stripe_hits:
        style.append(("Colored left/top border stripe", stripe_hits[:6]))

    # 4. Headings, hero badge, card rows
    caps = [f"{h['tag']}: {h['text']}" for h in data["headings"] if h["transform"] == "uppercase"]
    if caps:
        style.append(("All-caps headings", caps[:6]))
    if data["heroBadge"]:
        b = data["heroBadge"]
        style.append(("Pill/badge above a centered H1", [f"{b['badge']} (“{b['text']}”) before “{b['h1']}”"]))
    if data["cardRows"]:
        style.append(("Identical icon-card row", [
            f"{r['parent']}: {r['count']} equal cards, e.g. “{r['sample']}”" for r in data["cardRows"][:5]
        ]))

    if fold["problems"]:
        issues.append(("First screen", fold["problems"]))

    # 5. Placeholder media / emoji / contrast
    if data["placeholders"]:
        issues.append(("Placeholder images", data["placeholders"][:6]))
    if data["emoji"]:
        style.append(("Emoji in UI text", [f"Found: {' '.join(data['emoji'][:10])}"]))
    contrast_hits = []
    measured = 0
    skipped = data["skipped"]
    for c in data["contrast"]:
        fg, bg = parse_rgb(c["color"]), parse_rgb(c["bg"])
        if not fg or not bg:
            skipped["unsupported color"] = skipped.get("unsupported color", 0) + 1
            continue
        measured += 1
        large = c["size"] >= 24 or (c["size"] >= 14 * 96 / 72 and c["weight"] >= 700)
        ratio = contrast(fg, bg)
        if ratio < (3.0 if large else 4.5):
            contrast_hits.append(f"{c['el']} “{c['text']}” {ratio:.2f}:1 ({c['color']} on {c['bg']}, {c['size']:.0f}px/{c['weight']})")
    if contrast_hits:
        issues.append(("Low-contrast text on flat backgrounds", sorted(set(contrast_hits))[:10]))
    if not measured:
        issues.append(("Contrast NOT RUN", ["No measurable text/background pairs. Inspect the rendered text manually."]))

    # Notes (non-blocking, still worth review)
    if data["reveals"] >= 8 and data["reveals"] >= data["sections"] * 1.5:
        notes.append(f"{data['reveals']} reveal-on-scroll elements across {data['sections']} sections — check that not every section fades up.")
    if data["imagesTotal"] == 0:
        notes.append("No <img> elements found. Check whether the opening explains the offer clearly.")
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
            notes.append(f"Uniform section padding: {count}/{len(sec_info)} sections use padding-top {common}px.")

    print(f"\n{label} {fold['vw']}×{fold['vh']}")
    print(f"  H1: {fold['h1'] or 'not found'}")
    print(f"  Lead: {fold['description']}")
    print(f"  CTA ({fold['source']}): {fold['cta'] or 'unresolved'}")
    print(f"  display={display['family'] if display else 'n/a'} ({display['size'] if display else 'n/a'}) | body={body_family or 'n/a'}")
    print(f"  Contrast: measured={measured}, skipped={sum(skipped.values())}, below threshold={len(contrast_hits)}")
    if skipped:
        print("    Skipped: " + ", ".join(f"{reason}={count}" for reason, count in skipped.items()))
    if not issues:
        print("CLEAR  no review findings in measured checks")
    for group, entries in (("REVIEW", issues), ("STYLE (advisory)", style)):
        if not entries:
            continue
        print(f"{group} {len(entries)} finding group(s):")
        for title, details in entries:
            print(f"  - {title}")
            for d in details:
                print(f"      {d}")
    if notes:
        print("NOTES (advisory):")
        for n in notes:
            print(f"  - {n}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
