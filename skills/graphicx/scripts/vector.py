"""Render simple, locally authored SVG or export text as paths. Requires PySide6."""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

# Use the native font database on Windows and macOS. No window is created.
if sys.platform not in ("win32", "darwin"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtCore import QByteArray, QBuffer, QIODevice, QRectF, Qt
    from PySide6.QtGui import (QFont, QFontDatabase, QFontInfo, QFontMetricsF,
                               QGuiApplication, QImage, QPainter, QPainterPath)
    from PySide6.QtSvg import QSvgRenderer
except ImportError:
    sys.exit("Для vector.py нужен PySide6 с QtSvg. Можно экспортировать в исходном редакторе.")

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
TAGS = set("svg title desc defs g rect circle ellipse line polyline polygon path "
           "linearGradient radialGradient stop text".split())
TYPE = set("font-family font-size font-weight font-style text-anchor letter-spacing data-max-width".split())
PAINT = set("id fill fill-opacity stroke stroke-width stroke-opacity stroke-linecap "
            "stroke-linejoin stroke-miterlimit opacity transform".split())


def path_data(path: QPainterPath) -> str:
    """Qt stores a cubic as three consecutive elements. Close each glyph contour."""
    commands = []
    i = 0
    while i < path.elementCount():
        el = path.elementAt(i)
        if el.isMoveTo() and commands:
            commands.append("Z")
        commands.append("M" if el.isMoveTo() else "C" if el.isCurveTo() else "L")
        for _ in range(3 if el.isCurveTo() else 1):
            pt = path.elementAt(i)
            commands.append(f"{pt.x:.4f} {pt.y:.4f}")
            i += 1
    return " ".join(commands) + " Z"


def number(s: str) -> float:
    val = float(s.removesuffix("px"))
    if not math.isfinite(val):
        raise ValueError(f"Некорректная координата {s}")
    return val


def outline(node: ET.Element) -> None:
    text = node.text or ""
    if len(node) or not text.strip() or re.search(r"[\r\n\t]", text):
        raise ValueError("Используйте по одному непустому <text> на строку без вложенных элементов.")
    extra = node.attrib.keys() - TYPE - PAINT - {"x", "y"}
    if extra:
        raise ValueError(f"Неподдерживаемые параметры текста {sorted(extra)}")
    family = node.get("font-family", "").strip()
    size = number(node.get("font-size", "0"))
    if not family or "," in family or not size.is_integer() or not 1 <= size <= 4096:
        raise ValueError("На каждом <text> укажите одну font-family и целый font-size от 1 до 4096.")
    style = node.get("font-style", "normal")
    anchor = node.get("text-anchor", "start")
    if style not in ("normal", "italic") or anchor not in ("start", "middle", "end"):
        raise ValueError("Проверьте font-style и text-anchor.")
    weight = node.get("font-weight", "400")
    weight = int({"bold": "700", "normal": "400"}.get(weight, weight))
    if weight not in range(100, 1000, 100):
        raise ValueError("Допустим font-weight 100–900 с шагом 100.")
    font = QFont(family)
    font.setPixelSize(int(size))
    font.setWeight(QFont.Weight(weight))
    font.setItalic(style == "italic")
    font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    font.setStyleStrategy(QFont.StyleStrategy.NoFontMerging)
    if "letter-spacing" in node.attrib:
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, number(node.get("letter-spacing")))
    info = QFontInfo(font)
    if not info.family():
        raise ValueError(f"Qt не видит шрифты. Подключите нужное начертание {family} через --font.")
    if (info.family().casefold() != family.casefold() or info.weight() != weight
            or info.italic() != font.italic()):
        raise ValueError(f"Запрошено {family} {weight} {style}, Qt выбрал {info.family()} "
                         f"{info.weight()} {info.styleName()}. Укажите доступное начертание.")
    metrics = QFontMetricsF(font)
    missing = sorted({f"U+{ord(c):04X}" for c in text if not metrics.inFontUcs4(ord(c))})
    if missing:
        raise ValueError(f"{family} не содержит {', '.join(missing)}")
    advance = metrics.horizontalAdvance(text)
    x = number(node.get("x", "0")) - {"start": 0, "middle": .5, "end": 1}[anchor] * advance
    y = number(node.get("y", "0"))
    shape = QPainterPath()
    shape.addText(x, y, font, text)
    if shape.isEmpty():
        raise ValueError(f"Нет векторных контуров для строки {text[:32]!r}")
    box = shape.boundingRect()
    limit = node.get("data-max-width")
    if limit and max(advance, box.width()) > number(limit):
        raise ValueError(f"{text[:32]!r} занимает {max(advance, box.width()):.2f} при лимите {limit}. "
                         "Измените компоновку или перенос.")
    print(f"{node.get('id', 'text')}  {family} {weight}  x={box.x():.2f} y={box.y():.2f} "
          f"w={box.width():.2f} h={box.height():.2f}")
    node.tag, node.text = f"{{{SVG}}}path", None
    node.attrib = {k: v for k, v in node.attrib.items() if k in PAINT}
    node.set("fill-rule", "nonzero")
    node.set("d", path_data(shape))


def prepare(source: Path) -> tuple[bytes, float, float]:
    data = source.read_text(encoding="utf-8-sig")
    if "<!DOCTYPE" in data or "<!ENTITY" in data:
        raise ValueError("Используйте автономный SVG без DTD.")
    root = ET.fromstring(data)
    if root.tag != f"{{{SVG}}}svg":
        raise ValueError(f'Укажите xmlns="{SVG}" на корневом svg.')
    view = re.split(r"[,\s]+", root.get("viewBox", "").strip())
    if len(view) != 4:
        raise ValueError('Нужен viewBox с четырьмя числами, например viewBox="0 0 960 540".')
    _, _, vw, vh = map(number, view)
    w, h = number(root.get("width", str(vw))), number(root.get("height", str(vh)))
    if min(w, h, vw, vh) <= 0 or not math.isclose(w / h, vw / vh, rel_tol=1e-6):
        raise ValueError("Размеры холста и viewBox должны быть положительными и пропорциональными.")
    ids, refs = set(), set()
    for node in root.iter():
        tag = node.tag.removeprefix(f"{{{SVG}}}")
        if tag not in TAGS or (tag == "svg" and node is not root):
            raise ValueError(f"Элемент {tag} не поддерживается. Используйте исходный редактор.")
        for key, val in node.items():
            if (key.startswith(("on", "{")) or key in ("style", "href", "filter", "mask", "clip-path")
                    or (tag != "text" and key in TYPE)):
                raise ValueError(f"Неподдерживаемый атрибут {tag}/{key}")
            if key == "id":
                if val in ids:
                    raise ValueError(f"Повторяется id {val}")
                ids.add(val)
            if "url(" in val.lower():
                match = re.fullmatch(r"url\(#([A-Za-z_][\w.-]*)\)", val)
                if not match:
                    raise ValueError("Допустимы только ссылки вида url(#id).")
                refs.add(match[1])
        if tag == "text":
            outline(node)
    if refs - ids:
        raise ValueError(f"Отсутствуют определения {sorted(refs - ids)}")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), w, h


def rasterize(data: bytes, w: int, h: int) -> bytes:
    if min(w, h) < 1 or max(w, h) > 32767 or w * h > 64_000_000:
        raise ValueError("Для PNG выберите положительный размер до 64 Мп и 32767 пикселей по стороне.")
    renderer = QSvgRenderer(QByteArray(data))
    if not renderer.isValid() or renderer.animated():
        raise ValueError("Не удалось прочитать статичный SVG.")
    image = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    if image.isNull():
        raise ValueError("Не хватает памяти для холста.")
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    try:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(painter, QRectF(0, 0, w, h))
    finally:
        painter.end()
    buf = QBuffer()
    if not buf.open(QIODevice.OpenModeFlag.WriteOnly) or not image.save(buf, "PNG"):
        raise ValueError("Ошибка кодирования PNG.")
    return bytes(buf.data())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--width", type=int, help="Ширина PNG, высота пропорциональна")
    parser.add_argument("--font", type=Path, action="append", default=[], help="Локальный файл шрифта")
    args = parser.parse_args()
    target = args.output
    ext = target.suffix.lower()
    if ext not in (".svg", ".png") or (args.width is not None and ext != ".png"):
        parser.error("Укажите новый файл .png либо .svg. --width доступен только для PNG.")
    if target.exists() or target.is_symlink():
        parser.error(f"Путь занят. Выберите новое имя для {target}")
    app = QGuiApplication.instance() or QGuiApplication(["graphicx"])
    for font in args.font:
        if QFontDatabase.addApplicationFont(str(font)) < 0:
            raise ValueError(f"Не удалось подключить {font}")
    data, width, height = prepare(args.source)
    if ext == ".png":
        w = round(width) if args.width is None else args.width
        h = round(w * height / width)
        data = rasterize(data, w, h)
        print(f"{w}x{h} PNG")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as file:
        file.write(data)
    print(f"{target}  {len(data)} B")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        main()
    except (ValueError, OSError, ET.ParseError, OverflowError) as error:
        sys.exit(f"GraphicX — {error}")
