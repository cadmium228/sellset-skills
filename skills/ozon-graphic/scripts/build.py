#!/usr/bin/env python3
"""Build a marketplace card: bundle the source HTML into a standalone file, render it to PNG, audit the layout.

    python build.py card.src.html                      -> card.png, card.html, card.thumb.png
    python build.py card.src.html -o out/card.png
    python build.py card.src.html --size 1200x1600 --scale 2 --jpg
    python build.py card.src.html --production         -> require a marked product, enforce ratio, isolate failures
    python build.py card.src.html --cover              -> card.cover.png: every [data-layer="info"] block hidden

The source may reference assets that only exist online; the bundler inlines them as data: URIs, so the
final HTML needs no network and renders the same every time:

    <link data-embed href="https://fonts.googleapis.com/css2?family=Inter:wght@400;900&display=swap">
    <link data-embed href="tilt-shift-text.css">  any other stylesheet (local or https) is inlined as <style>
    <script data-embed src="tilt-shift-text.js"></script>  a script source is inlined into the HTML
    <i data-icon="lucide:check"></i>              inline SVG from https://api.iconify.design/<set>/<name>.svg
    <i data-emoji="🔥" data-style="apple"></i>     PNG from https://emojicdn.elk.sh (styles: apple, google)
    <img data-product src="product.png">          mark the actual product; source-relative file or https URL
    <img data-product data-required src="lid.png">  require this individual part in every rendered variant
    <aside data-zone-check>…</aside>              audit the full badge rectangle, including any padding
    background: url(bg.jpg)                       in <style> or style="" — same rule

The audit reads the rendered page: clipped or off-canvas text, text under marketplace interface zones,
low contrast on solid backgrounds, tiny type, upscaled images, fonts that fell back, moderation wording
(prices, promo, superlatives, contacts, calls to action).

The starter's html[data-zcode-design] opts into production automatically. Failed audits exit 1
and preserve previous exports. Only legacy sources can also write a first diagnostic PNG in place.
"""
from __future__ import annotations

import argparse
import base64
import html as htmlmod
import io
import os
import re
import sys
import tempfile
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (UA, Fail, cache_dir, die, fail_from, http_get, human, mime_for,  # noqa: E402
                    reconfigure_stdio, safe_replace, sha1, strip_query)
from publish import check_outputs, publish  # noqa: E402
from zones import ZONES, WB_TOP  # noqa: E402

try:
    from PIL import Image, ImageOps
except ImportError:  # pragma: no cover
    Image = None  # type: ignore[assignment]

SIZES = {"wb": "1200x1600", "ozon": "1200x1600", "yandex": "1200x1600", "square": "1200x1200", "story": "1080x1920"}
EMOJI_STYLES = ("apple", "google")
ICONIFY = "https://api.iconify.design"
EMOJICDN = "https://emojicdn.elk.sh"
MAX_FILE_MB = 10  # WB, Ozon and Yandex Market all cap an image at 10 MB
# Code points every card needs; these subsets are always kept so a later copy tweak cannot break a font.
ALWAYS = set(range(0x20, 0x7F)) | {ord(c) for c in "№₽€—–…«»„“”±×÷→←↑↓•Ёё"} | set(range(0x410, 0x450))
# Skip comments and quoted content. Only actual url() functions reference assets.
URL_RE = re.compile(r"""(?:/\*.*?\*/|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")"""
                    r"""|(?<![\w-])url\(\s*(?:'([^']*)'|"([^"]*)"|([^'")\s]+))\s*\)""", re.S | re.I)

DISCOVER_JS = r"""() => {
  const attr = (el) => el.hasAttribute('src') ? 'src' : el.hasAttribute('href') ? 'href' : el.hasAttribute('xlink:href') ? 'xlink:href' : '';
  return {
    icons: [...document.querySelectorAll('[data-icon]')].map((el) => ({
      icon: el.getAttribute('data-icon').trim(), set: (el.getAttribute('data-set') || '').trim() })),
    emoji: [...document.querySelectorAll('[data-emoji]')].map((el) => ({
      char: el.getAttribute('data-emoji').trim(), style: (el.getAttribute('data-style') || 'apple').trim() })),
    images: [...document.querySelectorAll('img, image')].map((el, index) => ({ index, attr: attr(el), url: attr(el) ? (el.getAttribute(attr(el)) || '').trim() : '' })).filter((i) => i.url),
    links: [...document.querySelectorAll('link[data-embed]')].map((el) => el.getAttribute('href') || ''),
    scripts: [...document.querySelectorAll('script[data-embed]')].map((el) => el.getAttribute('src') || ''),
    styles: [...document.querySelectorAll('style')].map((el) => el.textContent || ''),
    inline: [...document.querySelectorAll('[style]')].map((el) => el.getAttribute('style') || ''),
    text: (document.body ? document.body.textContent : '')
  };
}"""

PATCH_JS = r"""(ops) => {
  const iconEls = [...document.querySelectorAll('[data-icon]')];
  const emojiEls = [...document.querySelectorAll('[data-emoji]')];
  // DISCOVER_JS records the DOM index before skipping images without a URL.
  const imgEls = [...document.querySelectorAll('img, image')];
  const linkEls = [...document.querySelectorAll('link[data-embed]')];
  const scriptEls = [...document.querySelectorAll('script[data-embed]')];
  const styleEls = [...document.querySelectorAll('style')];
  const inlineEls = [...document.querySelectorAll('[style]')];
  const copyAttrs = (from, to) => {
    for (const a of from.attributes) {
      if (a.name.startsWith('data-') && !['data-layer', 'data-zone-check', 'data-audit'].includes(a.name)) continue;
      if (a.name === 'class') to.setAttribute('class', ((to.getAttribute('class') || '') + ' ' + a.value).trim());
      else to.setAttribute(a.name, a.value);
    }
  };
  for (const op of ops) {
    if (op.kind === 'icon') {
      const el = iconEls[op.index]; if (!el) continue;
      const tpl = document.createElement('template'); tpl.innerHTML = op.svg.trim();
      const svg = tpl.content.firstElementChild; if (!svg) continue;
      copyAttrs(el, svg);
      if (!svg.getAttribute('width')) { svg.setAttribute('width', '1em'); svg.setAttribute('height', '1em'); }
      if (!svg.getAttribute('aria-label') && !svg.getAttribute('role')) svg.setAttribute('aria-hidden', 'true');
      el.replaceWith(svg);
    } else if (op.kind === 'emoji') {
      const el = emojiEls[op.index]; if (!el) continue;
      const img = document.createElement('img');
      copyAttrs(el, img);
      img.setAttribute('src', op.src); img.setAttribute('alt', op.alt || '');
      img.setAttribute('class', ((img.getAttribute('class') || '') + ' emoji').trim());
      if (!img.getAttribute('width') && !img.style.width) img.style.cssText = 'width:1em;height:1em;vertical-align:-0.125em;' + img.style.cssText;
      el.replaceWith(img);
    } else if (op.kind === 'image') {
      const el = imgEls[op.index]; if (el) el.setAttribute(op.attr, op.src);
    } else if (op.kind === 'link') {
      const el = linkEls[op.index]; if (!el) continue;
      const st = document.createElement('style'); st.setAttribute('data-fonts', op.href); st.textContent = op.css;
      if (el.hasAttribute('media')) st.setAttribute('media', el.getAttribute('media'));
      el.replaceWith(st);
    } else if (op.kind === 'script') {
      const el = scriptEls[op.index]; if (!el) continue;
      el.removeAttribute('src'); el.removeAttribute('data-embed'); el.textContent = op.code;
    } else if (op.kind === 'style') {
      if (styleEls[op.index]) styleEls[op.index].textContent = op.text;
    } else if (op.kind === 'inline') {
      if (inlineEls[op.index]) inlineEls[op.index].setAttribute('style', op.text);
    }
  }
  return ops.length;
}"""

READY_JS = r"""async () => {
  await document.fonts.ready;
  await Promise.all([...document.images].map((im) => (im.decode ? im.decode().catch(() => {}) : Promise.resolve())));
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  if (window.TiltShiftText) {   // text effect layers re-render on fonts.ready through rAF: wait for that pass
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }
  if (window.RefractGL) {   // liquid glass: wait until the shader has drawn the panes
    const t0 = performance.now();
    while ((RefractGL.mode === 'idle' || RefractGL.mode === 'pending') && performance.now() - t0 < 5000)
      await new Promise((r) => setTimeout(r, 20));
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }
  return true;
}"""

AUDIT_JS = r"""(cfg) => {
  const W = window.innerWidth, H = window.innerHeight;
  const issues = [];
  const push = (level, type, detail) => issues.push(Object.assign({ level, type }, detail));
  const round = (r) => [Math.round(r.left), Math.round(r.top), Math.round(r.right - r.left), Math.round(r.bottom - r.top)];
  const skipTags = /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TITLE|OPTION|TEXTAREA)$/;
  const hidden = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || ['hidden','collapse'].includes(cs.visibility) || cs.contentVisibility === 'hidden' ||
          parseFloat(cs.opacity) === 0 || cs.filter.includes('opacity(0)')) return true;
    }
    return false;
  };
  const label = (el) => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const blockOwner = (el) => {
    let o = el;
    while (o && o !== document.body && o !== document.documentElement) {
      const d = getComputedStyle(o).display;
      if (!(d.startsWith('inline') || d === 'contents')) return o;
      o = o.parentElement;
    }
    return document.body;
  };
  const crosses = (b, z) => b.right > z.x0 * W + 2 && b.left < z.x1 * W - 2 && b.bottom > z.y0 * H + 2 && b.top < z.y1 * H - 2;

  // --- canvas: the card element must match the viewport, or something is cut or padded
  const canvas = document.querySelector('[data-canvas], #card, .card');
  if (canvas) {
    const r = canvas.getBoundingClientRect();
    if (Math.abs(r.width - W) > 1 || Math.abs(r.height - H) > 1 || Math.abs(r.left) > 1 || Math.abs(r.top) > 1)
      push('fail', 'canvas-size', { text: `${label(canvas)} is ${Math.round(r.width)}×${Math.round(r.height)} at (${Math.round(r.left)},${Math.round(r.top)}), viewport is ${W}×${H}` });
  }
  if (document.documentElement.scrollWidth > W + 1 || document.documentElement.scrollHeight > H + 1)
    push('warn', 'page-overflow', { text: `content overflows the canvas: ${document.documentElement.scrollWidth}×${document.documentElement.scrollHeight} in ${W}×${H}` });

  // --- fonts
  const faces = [...document.fonts];
  const clean = (s) => s.replace(/['"]/g, '').trim();
  const faceFamilies = new Set(faces.map((f) => clean(f.family).toLowerCase()));
  for (const f of faces) if (f.status === 'error') push('fail', 'font-error', { text: `${f.family} ${f.weight}${f.style === 'italic' ? ' italic' : ''} failed to load` });

  // --- text lines. Each client rect of a text node is one line fragment. Its ink box comes from canvas
  // measureText (actual ink ascent and descent): the inline box of a display face can be 1.3em tall with
  // the caps 0.4em below its top, so plain boxes report overlaps and zone hits where there is no ink.
  const cx = document.createElement('canvas').getContext('2d');
  const frags = [];
  const copy = new Map();  // one entry per block, independent of line wraps and clipped report labels
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const p = n.parentElement;
    if (!p || skipTags.test(p.tagName) || hidden(p)) continue;
    if (!cfg.cover && p.closest('[data-decor], [data-audit="skip"], .tst__layer')) continue;
    const value = n.nodeValue;
    if (!value.trim()) continue;
    const range = document.createRange(); range.selectNodeContents(n);
    const rects = [...range.getClientRects()].filter((r) => r.width > 0.5 && r.height > 0.5);
    if (!rects.length) continue;
    const owner = blockOwner(p);
    if (!p.closest('[data-audit="text-ok"]')) {
      if (!copy.has(owner)) copy.set(owner, { text: '', first: rects[0] });
      const block = copy.get(owner);
      // Adjacent styled spans can be parts of a single word. Preserve real gaps and line breaks.
      if (block.last && (rects[0].left > block.last.right + 1 || rects[0].top >= block.last.bottom)) block.text += ' ';
      block.text += value;
      block.last = rects[rects.length - 1];
    }
    const cs = getComputedStyle(p);
    const fontSize = parseFloat(cs.fontSize);
    let asc = fontSize * 0.75, desc = fontSize * 0.25, fontAsc = null;
    try {
      cx.font = `${cs.fontStyle} ${cs.fontWeight} ${fontSize}px ${cs.fontFamily}`;
      const shown = cs.textTransform === 'uppercase' ? value.toUpperCase() : cs.textTransform === 'lowercase' ? value.toLowerCase() : value;
      const m = cx.measureText(shown);
      if (m.actualBoundingBoxAscent >= 0 && m.actualBoundingBoxDescent >= 0) { asc = m.actualBoundingBoxAscent; desc = m.actualBoundingBoxDescent; fontAsc = m.fontBoundingBoxAscent; }
    } catch (e) { /* canvas refused the font shorthand: the fallbacks above stay */ }
    for (const r of rects) {
      const baseline = r.top + (fontAsc != null ? fontAsc : r.height * 0.75);
      frags.push({ owner, text: value.trim(), fontSize, color: cs.color, family: cs.fontFamily, el: p, baseline,
                   b: { left: r.left, right: r.right, top: baseline - asc, bottom: baseline + desc } });
    }
  }
  // fragments of one block that share a baseline form one line
  const groups = new Map();
  for (const f of frags) { if (!groups.has(f.owner)) groups.set(f.owner, []); groups.get(f.owner).push(f); }
  const lines = [];
  for (const [, list] of groups) {
    list.sort((a, b) => a.baseline - b.baseline || a.b.left - b.b.left);
    for (const f of list) {
      const line = lines.find((L) => L.owner === f.owner && Math.abs(L.baseline - f.baseline) < 0.35 * Math.max(L.fontSize, f.fontSize));
      if (line) {
        line.b.left = Math.min(line.b.left, f.b.left); line.b.right = Math.max(line.b.right, f.b.right);
        line.b.top = Math.min(line.b.top, f.b.top); line.b.bottom = Math.max(line.b.bottom, f.b.bottom);
        if (!line.text.includes(f.text)) line.text = (line.text + ' ' + f.text).trim();
        line.fontSize = Math.max(line.fontSize, f.fontSize);
      } else {
        lines.push({ owner: f.owner, text: f.text, b: Object.assign({}, f.b), fontSize: f.fontSize, el: f.el, baseline: f.baseline });
      }
    }
  }
  for (const L of lines) L.text = L.text.replace(/\s+/g, ' ').slice(0, 48);
  if (cfg.cover && lines.length) {
    push('fail', 'cover-text', { text: `${lines.length} visible line(s); mark the whole block data-layer="info": ${lines[0].text}`, rect: round(lines[0].b) });
  }

  const notEmbedded = new Set();
  let inWbTop = 0;
  for (const L of lines) {
    const { b } = L;
    if (b.left < -0.5 || b.top < -0.5 || b.right > W + 0.5 || b.bottom > H + 0.5) push('fail', 'off-canvas', { text: L.text, rect: round(b) });
    else if (b.left < cfg.margin || b.top < cfg.margin || b.right > W - cfg.margin || b.bottom > H - cfg.margin_bottom) push('warn', 'safe-zone', { text: L.text, rect: round(b) });
    for (let a = L.owner; a && a !== document.documentElement; a = a.parentElement) {
      const cs = getComputedStyle(a);
      if (cs.overflowX === 'visible' && cs.overflowY === 'visible') continue;
      const r = a.getBoundingClientRect();
      if (r.width >= W - 1 && r.height >= H - 1) continue;
      if (b.left < r.left - 1 || b.right > r.right + 1 || b.top < r.top - 1 || b.bottom > r.bottom + 1) { push('fail', 'clipped', { text: L.text, rect: round(b), by: label(a) }); break; }
    }
    const ob = L.owner.getBoundingClientRect();
    if (L.owner !== document.body && (ob.width || ob.height) && (b.left < ob.left - 2 || b.right > ob.right + 2))
      push('warn', 'text-overflow-box', { text: L.text, rect: round(b), by: label(L.owner) });
    if (!L.el.closest('[data-audit="overlay-ok"]')) {
      for (const z of cfg.zones) if (crosses(b, z)) push('warn', 'overlay-zone', { text: L.text, rect: round(b), zone: z.name });
      if (cfg.wb_top && crosses(b, cfg.wb_top)) inWbTop++;
    }
  }
  for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
    if (lines[i].owner === lines[j].owner) continue;  // lines of one block: leading is a design choice
    if (lines[i].el.closest('[data-audit="overlap-ok"]') || lines[j].el.closest('[data-audit="overlap-ok"]')) continue;  // layered on purpose
    const a = lines[i].b, d = lines[j].b;  // ink boxes
    const ox = Math.min(a.right, d.right) - Math.max(a.left, d.left);
    const oy = Math.min(a.bottom, d.bottom) - Math.max(a.top, d.top);
    if (ox > 2 && oy > 2) push('warn', 'overlap', { text: `"${lines[i].text}" × "${lines[j].text}"`, rect: [Math.round(Math.max(a.left, d.left)), Math.round(Math.max(a.top, d.top)), Math.round(ox), Math.round(oy)] });
  }
  // Check each real backing, not an invisible wrapper spanning multiple badges.
  for (const el of document.querySelectorAll('[data-zone-check]')) {
    if (hidden(el)) continue;
    const box = el.getBoundingClientRect();
    if (!box.width || !box.height) continue;
    const detail = { text: label(el) + ' (full box)', rect: round(box) };
    if (cfg.cover) push('fail', 'cover-overlay', detail);
    if (box.left < -0.5 || box.top < -0.5 || box.right > W + 0.5 || box.bottom > H + 0.5)
      push('warn', 'off-canvas-box', detail);
    for (const z of cfg.zones) if (crosses(box, z)) push('warn', 'overlay-zone', { ...detail, zone: z.name });
    if (cfg.wb_top && crosses(box, cfg.wb_top)) inWbTop++;
  }
  if (inWbTop) push('info', 'wb-top-strip', { text: `${inWbTop} line(s) or marked box(es) in the top 13% where WB may put promo marks` });

  // --- moderation wording: prices, promo, superlatives, contacts, calls to action (platforms.md "Never on an image").
  // An element with data-audit="text-ok" is skipped (a book title, a quoted phrase).
  const BANNED = [
    [/[₽]|\d\s?(?:руб\.?|рублей|рубля)(?![\p{L}])/iu, 'fail', 'price'],
    [/(?:^|[^\p{L}\p{N}])(?:скидк[а-я]*|распродаж[а-я]*|акци[яию]|промокод[а-я]*|кэшб[эе]к[а-я]*|ценник[а-я]*|цен[аыуе]|дешевле|с доставкой)(?![\p{L}\p{N}])/iu, 'fail', 'promo or price wording'],
    [/(?:^|[^\p{L}\p{N}])[−–-]\s?\d{1,2}\s?%(?![\p{L}\p{N}])/u, 'fail', 'discount badge'],
    [/(?:^|[^\p{L}\p{N}])(?:хит|хиты|хитов|лучш[а-я]*|идеальн[а-я]*|лидер[а-я]*|бестселлер[а-я]*|самы[йея]|самых|№\s?1|#\s?1|номер\s+1)(?![\p{L}\p{N}])/iu, 'fail', 'superlative'],
    // A garment or a signal type is a valid description. Flag promotional phrases, not the noun in a product name.
    [/(?:^|[^\p{L}\p{N}])топ(?:[\s–—-]+(?:продаж|рейтинга|недели|месяца|года)|\s*[–—-]?\s*\d+)(?![\p{L}\p{N}])/iu, 'fail', 'promotional ranking'],
    [/^топ$/iu, 'warn', 'check the context of the product name'],
    [/(?:^|[^\p{L}\p{N}])(?:оригинал[а-я]*|аналог(?:а|у|ом|е|и|ов|ам|ами|ах)?|подобн[а-я]*|заменяющ[а-я]*)(?![\p{L}\p{N}])/iu, 'fail', 'original / analog wording'],
    [/(?:https?:\/\/|www\.|(?:^|[^\p{L}\p{N}])[\w-]+\.(?:ru|com|net|org|su|by|kz)(?![\p{L}\p{N}])|@[\w.]+|telegram|whatsapp|инстаграм[а-я]*|вконтакте|t\.me\/|\+7[\s(-]?\d{3})/iu, 'fail', 'contact or link'],
    [/(?:^|[^\p{L}\p{N}])(?:купи[а-я]*|закажи[а-я]*|заказать|звони[а-я]*|позвони[а-я]*|пиши|напиши|жми|переходи|подпишись|подписывайтесь|оставь отзыв|оставьте отзыв|за отзыв)(?![\p{L}\p{N}])/iu, 'fail', 'call to action'],
    [/(?:^|[^\p{L}\p{N}])(?:доставк[а-я]*|возврат[а-я]*|обмен товара)(?![\p{L}\p{N}])/iu, 'fail', 'delivery / return terms'],
    [/(?:^|[^\p{L}\p{N}])(?:гаранти[а-я]*|успей[а-я]*|только сегодня|последние штуки|в наличии осталось)(?![\p{L}\p{N}])/iu, 'warn', 'borderline promo word: confirm the platform allows it'],
  ];
  for (const block of copy.values()) {
    const text = block.text.replace(/\s+/g, ' ').trim();
    for (const [re, level, kind] of BANNED) {
      const m = text.match(re);
      if (!m) continue;
      const start = Math.max(0, m.index - 24), end = m.index + m[0].length + 24;
      const quote = (start ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
      push(level, 'banned-text', { text: `${m[0].trim()} (${kind})`, quote, rect: round(block.first) });
    }
  }

  // A large number and its small unit can share a baseline but not a font, colour or background.
  // Keep line boxes for layout. Audit each styled fragment separately for readability.
  const parse = (s) => { const m = s.match(/^rgba?\(([^)]+)\)$/); if (!m) return null; const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const over = (c, d) => {
    const back = (1 - c.a) * d.a, a = c.a + back;
    if (!a) return { r: 0, g: 0, b: 0, a: 0 };
    return { r: (c.a * c.r + back * d.r) / a, g: (c.a * c.g + back * d.g) / a, b: (c.a * c.b + back * d.b) / a, a };
  };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  let unverified = 0;
  for (const f of frags) {
    const first = clean(f.family.split(',')[0]);
    if (first && !faceFamilies.has(first.toLowerCase())) notEmbedded.add(first);
    const detail = { text: f.text.replace(/\s+/g, ' ').slice(0, 48), rect: round(f.b), px: Math.round(f.fontSize),
                     thumb: cfg.thumb, thumbPx: Math.round(f.fontSize * cfg.thumb_scale * 10) / 10 };
    if (f.fontSize < cfg.min_font) push('warn', 'small-text', detail);
    let top = parse(f.color), base = { r: 0, g: 0, b: 0, a: 0 };
    if (!top || top.a === 0) { unverified++; continue; }  // e.g. text filled with a gradient
    // Composite the same stack with and without the glyph. CSS opacity affects both as a group.
    for (let e = f.el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') break;
      const bg = parse(cs.backgroundColor);
      if (!bg) break;
      top = over(top, bg); base = over(base, bg);
      top.a *= Number(cs.opacity); base.a *= Number(cs.opacity);
      if (base.a >= 0.999) break;
    }
    if (base.a < 0.999) { unverified++; continue; }
    const l1 = lum(top), l2 = lum(base);
    const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    const large = f.fontSize >= 64 || (f.fontSize >= 48 && parseInt(getComputedStyle(f.el).fontWeight) >= 700);
    if (ratio < (large ? 3 : 4.5)) push('warn', 'low-contrast', { ...detail, ratio: Math.round(ratio * 10) / 10 });
  }

  // --- liquid glass (RefractGL): without WebGL2 the panes stay plain CSS
  if (window.RefractGL && RefractGL.mode === 'unsupported')
    push('warn', 'glass-unsupported', { text: 'RefractGL found no WebGL2: the glass panes rendered as plain CSS' });

  // Product images. An empty text report alone cannot establish that the product survived --cover.
  // Ignore transparent padding and the spare area around an object-fit:contain image. A reduced
  // sample bounds memory even on a very large source. Exact contours still need visual review.
  const visibleProduct = (im, name, required) => {
    const box = im.getBoundingClientRect();
    if (hidden(im) || !box.width || !box.height || !im.naturalWidth || !im.naturalHeight) return false;
    const w = im.naturalWidth, h = im.naturalHeight, s = Math.min(1, 1024 / Math.max(w, h));
    const mask = document.createElement('canvas');
    mask.width = Math.max(1, Math.round(w * s)); mask.height = Math.max(1, Math.round(h * s));
    const ctx = mask.getContext('2d');
    let x0 = mask.width, y0 = mask.height, x1 = 0, y1 = 0, pixels;
    try {
      ctx.drawImage(im, 0, 0, mask.width, mask.height);
      pixels = ctx.getImageData(0, 0, mask.width, mask.height).data;
      for (let y = 0, i = 3; y < mask.height; y++) for (let x = 0; x < mask.width; x++, i += 4) {
        if (pixels[i] <= 8) continue;
        x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1);
        y0 = Math.min(y0, y); y1 = Math.max(y1, y + 1);
      }
    } catch {
      push('warn', 'product-alpha', { text: name + ': cannot read product pixels. Inspect the final image.' });
      x0 = y0 = 0; x1 = mask.width; y1 = mask.height;
    }
    if (x1 <= x0 || y1 <= y0) return false;
    const cs = getComputedStyle(im);
    const contain = Math.min(box.width / w, box.height / h);
    const scale = { contain, cover: Math.max(box.width / w, box.height / h),
                    'scale-down': Math.min(1, contain), none: 1 }[cs.objectFit];
    const rw = scale ? w * scale : box.width, rh = scale ? h * scale : box.height;
    const offset = (value, free) => value.endsWith('%') ? free * parseFloat(value) / 100 : parseFloat(value) || 0;
    const [px, py] = cs.objectPosition.split(/\s+/);
    const x = box.left + offset(px || '50%', box.width - rw), y = box.top + offset(py || '50%', box.height - rh);
    const ink = { left: x + rw * x0 / mask.width, top: y + rh * y0 / mask.height,
                  right: x + rw * x1 / mask.width, bottom: y + rh * y1 / mask.height };
    const clip = { left: Math.max(box.left, 0), top: Math.max(box.top, 0),
                   right: Math.min(box.right, W), bottom: Math.min(box.bottom, H) };
    for (let a = im.parentElement; a && a !== document.documentElement; a = a.parentElement) {
      const ac = getComputedStyle(a), r = a.getBoundingClientRect();
      if (ac.overflowX !== 'visible') { clip.left = Math.max(clip.left, r.left); clip.right = Math.min(clip.right, r.right); }
      if (ac.overflowY !== 'visible') { clip.top = Math.max(clip.top, r.top); clip.bottom = Math.min(clip.bottom, r.bottom); }
    }
    const visible = { left: Math.max(ink.left, clip.left), top: Math.max(ink.top, clip.top),
                      right: Math.min(ink.right, clip.right), bottom: Math.min(ink.bottom, clip.bottom) };
    if (visible.right <= visible.left || visible.bottom <= visible.top) return false;
    const crop = Math.max(visible.left - ink.left, visible.top - ink.top, ink.right - visible.right, ink.bottom - visible.bottom);
    if (cfg.production || required) {
      // A crop can leave only the transparent gap between two parts of a sparse cutout.
      if (pixels && crop > 0) {
        const left = Math.max(x0, Math.floor((visible.left - x) * mask.width / rw));
        const right = Math.min(x1, Math.ceil((visible.right - x) * mask.width / rw));
        const top = Math.max(y0, Math.floor((visible.top - y) * mask.height / rh));
        const bottom = Math.min(y1, Math.ceil((visible.bottom - y) * mask.height / rh));
        let found = false;
        for (let row = top; row < bottom && !found; row++) {
          for (let col = left; col < right; col++) {
            if (pixels[4 * (row * mask.width + col) + 3] > 8) { found = true; break; }
          }
        }
        if (!found) return false;
      }
      if (Math.min(visible.right - visible.left, visible.bottom - visible.top) * cfg.thumb_scale < 1)
        push('warn', 'product-small', { text: name + ' spans less than one thumbnail pixel on one axis', rect: round(visible) });
    }
    if ((cfg.cover || required) && crop > 2)
      push('warn', 'product-crop', { text: name + ' may be clipped', rect: round(ink) });
    return true;
  };
  const products = [...document.querySelectorAll('img[data-product]')];
  for (const im of document.querySelectorAll('img[data-required]:not([data-product])'))
    push('fail', 'missing-required-product', { text: label(im) + ' needs data-product to check this required image.' });
  if (products.length) {
    let anyVisible = false;
    for (const [i, im] of products.entries()) {
      const name = label(im) + ' #' + (i + 1) + (im.alt ? ' (' + im.alt.slice(0, 60) + ')' : '');
      const required = im.hasAttribute('data-required');
      if (visibleProduct(im, name, required)) anyVisible = true;
      else if (required) push('fail', 'missing-required-product', { text: name + ' is not visible.' });
    }
    if (!anyVisible)
      push('fail', 'missing-product', { text: 'All marked products are hidden, transparent, broken or outside the frame.' });
  } else if (cfg.production || cfg.cover) {
    push(cfg.production ? 'fail' : 'warn', 'unmarked-product', { text: 'Mark the actual product with img[data-product] and verify it visually.' });
  }

  // --- images
  for (const im of document.images) {
    const r = im.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    if (!im.naturalWidth) { push('fail', 'broken-image', { text: (im.currentSrc || im.src || 'image').slice(0, 60) }); continue; }
    if (r.width > im.naturalWidth * 1.06 && r.height > im.naturalHeight * 1.06 && !im.closest('[data-audit="skip"]'))
      push('warn', 'upscaled-image', { text: `${label(im)} shown ${Math.round(r.width)}×${Math.round(r.height)} from ${im.naturalWidth}×${im.naturalHeight}px — will look soft` });
  }

  const loaded = {};
  for (const f of faces) if (f.status === 'loaded') { const k = clean(f.family); (loaded[k] = loaded[k] || new Set()).add(f.weight); }
  for (const k of Object.keys(loaded)) loaded[k] = [...loaded[k]].sort((a, b) => a - b).join(',');
  const sizes = frags.map((f) => f.fontSize);
  return {
    issues, unverified,
    stats: {
      lines: lines.length,
      fontSizes: sizes.length ? [Math.round(Math.min(...sizes)), Math.round(Math.max(...sizes))] : null,
      loadedFonts: loaded,
      notEmbedded: [...notEmbedded],
      images: document.images.length
    }
  };
}"""


def parse_size(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d{3,5})\s*[x×,]\s*(\d{3,5})\s*", SIZES.get(text.lower(), text), re.I)
    if not m or min(int(m.group(1)), int(m.group(2))) < 1:
        raise Fail(f"bad size '{text}'", hint="use positive WIDTHxHEIGHT, e.g. 1200x1600, or a preset: " + ", ".join(SIZES))
    return int(m.group(1)), int(m.group(2))


def validate_ratio(size: tuple[int, int], out_size: tuple[int, int]) -> None:
    """A proportional resize cannot change a designed composition into a different format."""
    w, h = size
    ow, oh = out_size
    if w * oh != h * ow:
        raise Fail(f"aspect-ratio: {w}×{h} → {ow}×{oh} would change the aspect ratio",
                   hint="resize proportionally or compose a separate source with the intended --size")


def cap_raster(data: bytes, mime: str, max_side: int) -> bytes:
    """Shrink huge photos to max_side on the long edge; a 6000px scan only bloats a 1200px card."""
    if mime in ("image/gif", "image/svg+xml"):
        return data
    try:
        with Image.open(io.BytesIO(data)) as source:
            if max(source.size) <= max_side:
                return data  # No resampling. Avoid decoding a full photo to read its dimensions.
            has_alpha = "A" in source.getbands() or "transparency" in source.info
            # Resolve indexed and colour-key transparency before resampling. Mixing the
            # key colour with opaque pixels first leaves a fringe or loses the mask.
            im = ImageOps.exif_transpose(source)
            mode = "RGBA" if has_alpha else "RGB"
            if im.mode != mode:
                im = im.convert(mode)
    except Exception:  # noqa: BLE001 — Pillow cannot read it (heic, avif): leave the bytes alone
        return data
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    buf = io.BytesIO()
    if has_alpha or mime == "image/png":
        im.save(buf, "PNG")
    else:
        im.save(buf, "JPEG", quality=92, subsampling=0)
    return buf.getvalue()


class Bundler:
    """Turns everything a source HTML references into data: URIs, using a user-level cache."""

    def __init__(self, src: str, max_side: int):
        self.src_dir = os.path.dirname(os.path.abspath(src))
        self.max_side = max_side
        self.cache: dict[str, bytes] = {}
        self.assets: dict[Path | str, str] = {}
        self.inputs = {Path(src)}

    def local_path(self, url: str, *, parent: Path | None = None) -> Path:
        if url.lower().startswith("file:"):
            path = Path(urllib.request.url2pathname(urllib.parse.urlparse(url).path))
        else:
            path = (parent or Path(self.src_dir)) / urllib.parse.unquote(strip_query(url))
        self.inputs.add(path)
        return path

    def data_uri_for(self, url: str, *, parent: Path | None = None) -> str | None:
        """Local path beside HTML or linked CSS, file:// or https:// URL -> data: URI."""
        url = url.strip()
        if url.lower().startswith("data:") or url.startswith("#"):
            return None
        url, sep, fragment = url.partition("#")
        suffix = sep + fragment
        if re.match(r"^https?://", url, re.I):
            key = url
            if key in self.assets:
                return self.assets[key] + suffix
            name = os.path.basename(strip_query(url)) or "file"
            data = self._remote(url, cache_dir("http"), sha1(url))
        else:
            path = self.local_path(url, parent=parent)
            key = path.resolve()
            if key in self.assets:
                return self.assets[key] + suffix
            if not os.path.isfile(path):
                raise Fail(f"file not found: {url}", hint=f"looked for {path}; check the path relative to its HTML or stylesheet")
            with open(path, "rb") as fh:
                data = fh.read()
            name = os.path.basename(path)
        mime = mime_for(name, data)
        if mime.startswith("image/") and mime not in ("image/gif", "image/svg+xml"):
            data = cap_raster(data, mime, self.max_side)
            mime = mime_for(name, data)
        self.assets[key] = f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
        return self.assets[key] + suffix

    def _remote(self, url: str, folder: str, key: str) -> bytes:
        if key in self.cache:
            return self.cache[key]
        path = os.path.join(folder, key)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            with open(path, "rb") as fh:
                data = fh.read()
        else:
            data, _ = http_get(url, what="asset")
            tmp = path + ".part"
            with open(tmp, "wb") as fh:
                fh.write(data)
            safe_replace(tmp, path)
        self.cache[key] = data
        return data

    def script_code(self, url: str) -> str:
        """A local or remote JS file, returned as text to put inside an inline <script>."""
        url = htmlmod.unescape(url).strip()
        if re.match(r"^https?://", url, re.I):
            data = self._remote(url, cache_dir("http"), sha1(url))
        else:
            path = self.local_path(url)
            if not os.path.isfile(path):
                raise Fail(f"script not found: {url}", hint="put the .js next to the source HTML (copy it from <skill-dir>/assets/vendor/)")
            with open(path, "rb") as fh:
                data = fh.read()
        return data.decode("utf-8", "replace").replace("</script", "<\\/script")

    def icon_svg(self, icon: str, default_set: str) -> str:
        prefix, sep, name = icon.partition(":")
        if not sep:
            prefix, name = default_set or "lucide", icon
        prefix, name = prefix.strip(), name.strip()
        url = f"{ICONIFY}/{urllib.parse.quote(prefix)}/{urllib.parse.quote(name)}.svg"
        svg = self._remote(url, cache_dir("icons"), f"{prefix}--{name}.svg").decode("utf-8", "replace").strip()
        if not svg.startswith("<svg"):
            raise Fail(f"icon not found: {prefix}:{name}", hint=f"icon names cannot be guessed — search: python icons.py search {name.split('-')[0]}")
        return svg

    def emoji_uri(self, char: str, style: str) -> str:
        if style not in EMOJI_STYLES:
            raise Fail(f"unknown emoji style '{style}'", hint=f"data-style must be one of: {', '.join(EMOJI_STYLES)}")
        data = self._remote(f"{EMOJICDN}/{urllib.parse.quote(char)}?style={style}", cache_dir("emoji"), f"{style}-{sha1(char)}.png")
        if not data.startswith(b"\x89PNG"):
            raise Fail(f"emoji not available: '{char}' ({style})", hint="pick another emoji, or try data-style=\"google\"")
        return f"data:image/png;base64,{base64.b64encode(data).decode('ascii')}"

    def font_css(self, href: str, text: str) -> str:
        """Google Fonts stylesheet keeping only the subsets the card's text needs, with fonts inlined."""
        css = http_get(href, headers={"User-Agent": UA}, what="font stylesheet")[0].decode("utf-8", "replace")
        if "@font-face" not in css:
            raise Fail(f"no @font-face in {href}", hint="a 400 from Google Fonts means a bad family or weight: python fonts.py check \"Family\"")
        return self.font_css_from(css, href, text)

    def link_css(self, href: str, text: str) -> str:
        """<link data-embed>: a Google Fonts stylesheet is subset to the card text; any other stylesheet —
        a local .css next to the source or an https URL — is inlined as it is, its url() refs included."""
        href = href.strip()
        remote = bool(re.match(r"^https?://", href, re.I))
        if remote:
            if urllib.parse.urlsplit(href).hostname == "fonts.googleapis.com":
                return self.font_css(href, text)
            css = http_get(href, headers={"User-Agent": UA}, what="stylesheet")[0].decode("utf-8-sig", "replace")
            base = href
        else:
            path = self.local_path(href)
            if not os.path.isfile(path):
                raise Fail(f"stylesheet not found: {href}", hint="put the .css next to the source HTML (or use an https URL)")
            # Preserve the Windows drive or UNC share throughout local relative resolution.
            base = path.parent
            with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
                css = fh.read()

        return self.inline_css(css, base=base)

    def inline_css(self, css: str, *, base: str | Path = "") -> str:
        """Linked styles resolve URLs beside the stylesheet. Inline styles use the HTML."""
        def repl(mm: re.Match) -> str:
            url = (mm.group(1) or mm.group(2) or mm.group(3) or '').strip()
            if not url or url.startswith('#') or url.lower().startswith('data:'):
                return mm.group(0)
            if isinstance(base, Path):
                uri = self.data_uri_for(url, parent=base)
            else:
                uri = self.data_uri_for(urllib.parse.urljoin(base, url) if base else url)
            return f'url("{uri}")' if uri else mm.group(0)

        return URL_RE.sub(repl, css)

    def font_css_from(self, css: str, href: str, text: str) -> str:
        used = ALWAYS | {ord(ch) for ch in text}

        def repl(mm: re.Match) -> str:
            url = (mm.group(1) or mm.group(2) or mm.group(3) or "").strip()
            if not url or url.startswith("#") or url.lower().startswith("data:"):
                return mm.group(0)
            url = urllib.parse.urljoin(href, url)
            data = self._remote(url, cache_dir("fonts"), sha1(url) + ".bin")
            return f'url("data:{mime_for(url, data)};base64,{base64.b64encode(data).decode("ascii")}")'

        faces = []
        for m in re.finditer(r"@font-face\s*\{[^}]*\}", css):
            body = m.group(0)
            subset = re.search(r"/\*\s*([a-z0-9-]+)\s*\*/\s*$", css[:m.start()])
            subset = subset.group(1) if subset else ""
            ranges = re.search(r"unicode-range:\s*([^;]+)", body)
            if ranges and not self._range_used(ranges.group(1), used):
                continue
            faces.append(f"/* {subset} */\n" + URL_RE.sub(repl, body))
        if not faces:
            raise Fail(f"every @font-face was filtered out of {href}", hint="this should not happen; report it as a bug of build.py")
        return "\n".join(faces)

    @staticmethod
    def _range_used(spec: str, used: set[int]) -> bool:
        """Does any code point of the card fall into this unicode-range?"""
        for token in re.split(r"[,\s]+", spec.strip()):
            if not token:
                continue
            token = token[2:] if token.lower().startswith("u+") else token
            try:
                if "-" in token:
                    lo, hi = (int(part, 16) for part in token.split("-", 1))
                elif token.endswith("?"):
                    lo, hi = int(token.rstrip("?") + "0" * token.count("?"), 16), int(token.rstrip("?") + "f" * token.count("?"), 16)
                else:
                    lo = hi = int(token, 16)
            except ValueError:
                return True  # not a syntax we know: keep the face rather than lose glyphs
            if any(lo <= cp <= hi for cp in used):
                return True
        return False


def bundle(page, src: str, max_side: int, destinations: list[Path] | None = None) -> dict:
    """Read the source page and inline every asset it references. Returns counts for the report."""
    b = Bundler(src, max_side)
    d = page.evaluate(DISCOVER_JS)
    ops = []
    for i, ic in enumerate(d["icons"]):
        ops.append({"kind": "icon", "index": i, "svg": b.icon_svg(ic["icon"], ic["set"])})
    for i, em in enumerate(d["emoji"]):
        ops.append({"kind": "emoji", "index": i, "src": b.emoji_uri(em["char"], em["style"]), "alt": em["char"]})
    for im in d["images"]:
        uri = b.data_uri_for(im["url"])
        if uri:
            ops.append({"kind": "image", "index": im["index"], "attr": im["attr"], "src": uri})
    text = d["text"] + "".join(d["styles"]) + "".join(d["inline"])
    for i, href in enumerate(d["links"]):
        ops.append({"kind": "link", "index": i, "href": href, "css": b.link_css(href, text)})
    for i, url in enumerate(d["scripts"]):
        ops.append({"kind": "script", "index": i, "code": b.script_code(url)})
    for kind, key in (("style", "styles"), ("inline", "inline")):
        for i, css in enumerate(d[key]):
            new = b.inline_css(css)
            if new != css:
                ops.append({"kind": kind, "index": i, "text": new})
    if destinations:
        check_outputs(destinations, b.inputs)
    page.evaluate(PATCH_JS, ops)
    return {"icons": len(d["icons"]), "emoji": len(d["emoji"]), "images": len(d["images"]), "fonts": len(d["links"]), "scripts": len(d["scripts"])}


def launch(p):
    last = None
    for kwargs in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return p.chromium.launch(args=["--force-color-profile=srgb"], **kwargs)
        except Exception as e:  # noqa: BLE001 — try the next browser
            last = e
    raise Fail("could not start Chromium for rendering", hint=f"python -m playwright install chromium  ({last})")


def print_report(audit: dict, blocked: list[str], errors: list[str]) -> int:
    issues = audit["issues"] + [{"level": "fail", "type": "external-request", "text": u} for u in blocked] \
        + [{"level": "fail", "type": "js-error", "text": e} for e in errors]
    fails = [i for i in issues if i["level"] == "fail"]
    warns = [i for i in issues if i["level"] == "warn"]
    print(f"audit   : {len(fails)} fail, {len(warns)} warn")
    # Identical words may have different sizes or contrast in the same design.
    def issue_key(issue):
        return issue["type"], issue.get("text"), issue.get("px"), issue.get("ratio")

    counts = Counter(map(issue_key, issues))
    shown = set()
    for issue in sorted(issues, key=lambda i: {"fail": 0, "warn": 1, "info": 2}[i["level"]]):
        key = issue_key(issue)
        if key in shown:
            continue
        shown.add(key)
        same = counts[key]
        extra = f"  (×{same})" if same > 1 else ""
        where = f" @ x{issue['rect'][0]} y{issue['rect'][1]} {issue['rect'][2]}×{issue['rect'][3]}" if issue.get("rect") else ""
        if "thumbPx" in issue:
            contrast = f", contrast {issue['ratio']}" if "ratio" in issue else ""
            note = f" ({issue['px']}px, ~{issue['thumbPx']:.1f}px at {issue['thumb']}px{contrast})"
        elif issue["type"] == "banned-text":
            note = f' in "{issue["quote"]}"'
        elif issue.get("px"):
            note = f" ({issue['px']}px)"
        elif issue.get("zone"):
            note = f" (in the {issue['zone']} zone)"
        else:
            note = ""
        by = f" wider than {issue['by']}" if issue["type"] == "text-overflow-box" and issue.get("by") else f" clipped by {issue['by']}" if issue.get("by") else ""
        print(f"  [{issue['level']}] {issue['type']}: {issue['text']}{where}{note}{by}{extra}")
        if len(shown) >= 16 and len(counts) > len(shown):
            print(f"  ... {len(counts) - len(shown)} more distinct issues")
            break
    stats = audit["stats"]
    print(f"text    : {stats['lines']} lines, font sizes {stats['fontSizes'][0]}–{stats['fontSizes'][1]}px" if stats["fontSizes"] else "text    : none")
    print("fonts   : " + (", ".join(f"{fam} ({w})" for fam, w in stats["loadedFonts"].items()) or "no embedded fonts loaded"))
    if stats["notEmbedded"]:
        print(f"          system fonts in use (not embedded, may differ on another machine): {', '.join(sorted(set(stats['notEmbedded'])))}")
    print(f"contrast: {audit['unverified']} text fragment(s) unverified (gradient, photo or complex colour) — check by eye")
    print("next    : fix the failures above, rebuild, then look at the PNG" if fails else
          "next    : open the PNG and the .thumb.png and run the visual checklist")
    return len(fails)


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Bundle, render and audit a marketplace card.")
    ap.add_argument("source", help="source HTML (the one with data-icon / data-emoji / data-embed tokens)")
    ap.add_argument("-o", "--out", help="output stem or PNG path; dotted variant names such as card.cover are kept")
    ap.add_argument("--size", default=SIZES["wb"], help="viewport WxH or a preset: " + ", ".join(SIZES))
    ap.add_argument("--out-size", help="proportional resize; only legacy sources allow white padding for another ratio")
    ap.add_argument("--scale", type=int, default=2, help="supersampling factor, independent of output size (default 2)")
    ap.add_argument("--thumb", type=int, default=240, help="thumbnail width in px for the catalog-size check (default 240)")
    ap.add_argument("--market", default="all", choices=["all", "ozon", "yandex", "wb", "none"], help="which interface zones to check")
    ap.add_argument("--margin", type=int, default=48, help="safe margin from the edges in px (default 48)")
    ap.add_argument("--margin-bottom", type=int, default=48, help="safe margin from the bottom edge in px (default 48)")
    ap.add_argument("--min-font", type=int, default=26, help="warn below this font size in px (default 26)")
    ap.add_argument("--max-side", type=int, default=3200, help="downscale embedded images larger than this (default 3200)")
    ap.add_argument("--jpg", action="store_true", help="also write a .jpg next to the PNG")
    ap.add_argument("--production", action="store_true",
                    help="require a visible img[data-product], preserve ratio and isolate failed files "
                         "(automatic on html[data-zcode-design])")
    ap.add_argument("--cover", action="store_true", help='set html[data-cover], hide [data-layer="info"] and fail on remaining visible text')
    args = ap.parse_args()
    if Image is None:
        die("Pillow is not installed", hint="pip install pillow")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        die("playwright is not installed", hint="pip install playwright && python -m playwright install chromium")
        return
    src = os.path.abspath(args.source)
    if not os.path.isfile(src):
        die(f"source not found: {src}")
    try:
        W, H = parse_size(args.size)
        out_size = parse_size(args.out_size) if args.out_size is not None else (W, H)
        if args.production:
            validate_ratio((W, H), out_size)
        for flag in ('scale', 'thumb', 'max_side'):
            if getattr(args, flag) < 1:
                raise Fail(f"--{flag.replace('_', '-')} must be a positive integer")
        if args.out:
            base = re.sub(r"\.(png|jpe?g|html?)$", "", os.path.abspath(args.out), flags=re.I)
        else:
            base = re.sub(r"\.src$", "", os.path.splitext(src)[0], flags=re.I) + (".cover" if args.cover else "")
        suffixes = [".html", ".png", ".thumb.png"] + ([".jpg"] if args.jpg else [])
        targets = [Path(base + suffix) for suffix in suffixes]
        check_outputs(targets, {Path(src)})
        out = targets[0].parent
        out.mkdir(parents=True, exist_ok=True)
        zones = [] if args.market == "none" else [
            {"name": n, "x0": z[0], "y0": z[1], "x1": z[2], "y1": z[3]} for n, z in ZONES.items()
            if args.market == "all" or args.market in ("ozon", "yandex")]
        wb_top = (args.market in ("all", "wb")) and {"x0": WB_TOP[0], "y0": WB_TOP[1], "x1": WB_TOP[2], "y1": WB_TOP[3]}
        # Account for legacy letterboxing as well as proportional resizes.
        thumb_scale = min(out_size[0] / W, out_size[1] / H) * args.thumb / out_size[0]
        cfg = {"margin": args.margin, "margin_bottom": args.margin_bottom, "min_font": args.min_font,
               "zones": zones, "wb_top": wb_top, "cover": args.cover,
               "thumb": args.thumb, "thumb_scale": thumb_scale}
        with tempfile.TemporaryDirectory(prefix=".render-", dir=out) as stage, sync_playwright() as p:
            files = [Path(stage) / target.name for target in targets]
            html_path, png_path, thumb_path = files[:3]
            browser = launch(p)
            ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=args.scale)
            blocked: list[str] = []
            ctx.route(re.compile(r"^https?://"), lambda route: (blocked.append(route.request.url), route.abort()))
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e).splitlines()[0]))
            page.goto(Path(src).as_uri(), wait_until="load")
            production = args.production or page.evaluate("() => document.documentElement.hasAttribute('data-zcode-design')")
            if production and not args.production:
                validate_ratio((W, H), out_size)
            cfg["production"] = production
            counts = bundle(page, src, args.max_side, targets)
            if args.cover:
                layers = page.evaluate('''() => {
                  document.documentElement.setAttribute('data-cover', '');
                  const style = document.createElement('style');
                  style.setAttribute('data-cover', '');
                  style.textContent = '[data-layer="info"] { display: none !important; }';
                  document.head.append(style);
                  return document.querySelectorAll('[data-layer="info"]').length;
                }''')
                if not layers:
                    print('note    : no [data-layer="info"] elements — check that this is a photo-only source')
            html_text = page.content()
            with open(html_path, "w", encoding="utf-8") as fh:
                fh.write(html_text)
            blocked.clear()
            errors.clear()  # errors of the unbundled source page (a blocked remote script, a file:// image) do not count
            page.goto(Path(html_path).as_uri(), wait_until="load")
            page.evaluate(READY_JS)
            audit = page.evaluate(AUDIT_JS, cfg)
            # heavy blur layers (tilt-shift text, big filters) raster slowly in software mode: allow two minutes
            frame = page.screenshot(type="png", animations="disabled", caret="hide", timeout=120000)
            browser.close()
            im = Image.open(io.BytesIO(frame)).convert("RGB")
            if W * out_size[1] != H * out_size[0]:
                audit["issues"].append({"level": "warn", "type": "aspect-ratio", "text":
                    f"{W}×{H} → {out_size[0]}×{out_size[1]}: white padding added to avoid stretching. "
                    "Change the layout and --size for an edge-to-edge image."})
                im = ImageOps.pad(im, out_size, method=Image.LANCZOS, color="white")
            elif im.size != out_size:
                im = im.resize(out_size, Image.LANCZOS)
            im.save(png_path, "PNG", optimize=True)
            thumb_size = (args.thumb, max(1, round(im.height * args.thumb / im.width)))
            im.resize(thumb_size, Image.LANCZOS).save(thumb_path, "PNG", optimize=True)
            if args.jpg:
                im.save(files[3], "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
            for artifact in files[1::2]:
                size = artifact.stat().st_size
                if args.market != "none" and size > MAX_FILE_MB * 1_000_000:
                    audit["issues"].append({"level": "warn", "type": "file-size", "text":
                        f"{artifact.name} is {size:,} bytes. Choose an export under {MAX_FILE_MB} MB."})
            failed = bool(blocked or errors or any(i["level"] == "fail" for i in audit["issues"]))
            folder = publish(files, out, failed, legacy_png=not production)
        html_path, png_path, thumb_path = [folder / f.name for f in files[:3]]
        print("== ozon-graphic build ==")
        print(f"source  : {src}")
        print("profile : " + ("production" if production else "legacy"))
        if failed:
            print(f"diagnostic files only: {folder}")
        print(f"html    : {html_path} ({human(os.path.getsize(html_path))}, standalone)")
        scripts = f", {counts['scripts']} script(s)" if counts["scripts"] else ""
        print(f"assets  : {counts['icons']} icon(s), {counts['emoji']} emoji, {counts['images']} image(s), {counts['fonts']} font stylesheet(s){scripts}")
        print(f"png     : {png_path} ({im.width}×{im.height}, {png_path.stat().st_size:,} bytes)")
        if args.jpg:
            jpg_path = folder / files[3].name
            print(f"jpg     : {jpg_path} ({im.width}×{im.height}, {jpg_path.stat().st_size:,} bytes)")
        print(f"thumb   : {thumb_path} ({thumb_size[0]}×{thumb_size[1]})")
        fails = print_report(audit, blocked, errors)
        print(f"result  : {'FAIL' if fails else 'OK'}")
        sys.exit(1 if fails else 0)
    except Fail as e:
        fail_from(e)
    except OSError as e:
        die(f"cannot read or publish files: {e}")


if __name__ == "__main__":
    main()
