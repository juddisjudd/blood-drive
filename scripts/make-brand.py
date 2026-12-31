"""Builds the logo, fonts and app icon in assets/.
Run: uv run --no-project --with pillow --with numpy --with fonttools --with brotli --with potracer scripts/make-brand.py LOGO.jpg INTER.woff2"""
import io, struct, sys
from pathlib import Path

import numpy as np
import potrace
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "assets"
CRIMSON = (0xE0, 0x1B, 0x35)
MIDDLE, TOP, BOTTOM = 706.5, 275, 1085
UNIT = 1000 / (BOTTOM - TOP)
RING = (706.5, 801.5, 237.5, 249.5)
WHEEL = (706.5, 801, 215.5, 226)
HUB = (707, 810.5, 67, 70)
CURSOR = [(686, 766), (741, 815), (718, 819), (733, 850), (720, 857), (705, 825), (686, 845)]


def place(p):
    return (500 + (p[0] - MIDDLE) * UNIT, (BOTTOM - p[1]) * UNIT)


def ellipse(cx, cy, rx, ry):
    k = 0.5523
    at = lambda x, y: (cx + x * rx, cy + y * ry)
    return [at(1, 0), (at(1, k), at(k, 1), at(0, 1)), (at(-k, 1), at(-1, k), at(-1, 0)), (at(-1, -k), at(-k, -1), at(0, -1)), (at(k, -1), at(1, -k), at(1, 0))]


def traced(mask):
    out = []
    for curve in potrace.Bitmap(~mask).trace(turdsize=200, alphamax=1.0, opttolerance=1.0):
        xy = lambda p: (p.x / 2, p.y / 2)
        path = [xy(curve.start_point)]
        for s in curve.segments:
            path += [xy(s.c), xy(s.end_point)] if s.is_corner else [(xy(s.c1), xy(s.c2), xy(s.end_point))]
        out.append(path)
    return out


def area(path):
    p = [q if isinstance(q[0], (int, float)) else q[2] for q in path]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def turned(path, clockwise):
    if (area(path) > 0) == clockwise:
        return path
    ends = [q if isinstance(q[0], (int, float)) else q[2] for q in path]
    back = [ends[-1]]
    for i in range(len(path) - 1, 0, -1):
        q = path[i]
        back.append(ends[i - 1] if isinstance(q[0], (int, float)) else (q[1], q[0], ends[i - 1]))
    return back


def draw(pen, solids, holes):
    for path, solid in [(p, True) for p in solids] + [(p, False) for p in holes]:
        path = turned(path, solid)
        pen.moveTo(place(path[0]))
        for q in path[1:]:
            pen.lineTo(place(q)) if isinstance(q[0], (int, float)) else pen.curveTo(*map(place, q))
        pen.closePath()


def shapes(logo):
    a = np.array(Image.open(logo).convert("L").resize((2816, 2816), Image.LANCZOS)).astype(float)
    c = round(MIDDLE * 2)
    half = min(c, 2816 - c)
    a[:, c - half : c + half] = (a[:, c - half : c + half] + a[:, c - half : c + half][:, ::-1]) / 2
    ink = np.array(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(3))) < 140
    yy, xx = np.mgrid[0:2816, 0:2816] / 2
    inside = lambda e, grow: ((xx - e[0]) / (e[2] + grow)) ** 2 + ((yy - e[1]) / (e[3] + grow)) ** 2 < 1
    drop = traced(ink | inside(RING, 4))
    windows = traced(~ink & inside(WHEEL, -8) & ~inside(HUB, 4))
    assert len(drop) == 1 and len(windows) == 3, (len(drop), len(windows))
    return drop, windows


def steered(path, degrees):
    a = np.radians(degrees)
    cx, cy, rx, ry = WHEEL

    def turn(p):
        x, y = (p[0] - cx) / rx, (p[1] - cy) / ry
        return (cx + rx * (x * np.cos(a) - y * np.sin(a)), cy + ry * (x * np.sin(a) + y * np.cos(a)))

    return [turn(q) if isinstance(q[0], (int, float)) else tuple(map(turn, q)) for q in path]


def marks(logo):
    drop, windows = shapes(logo)
    hub = ellipse(*HUB)
    # Blood cannot turn text on Windows, so each angle of the wheel is its own glyph.
    turns = {f"turn{i}": (0xE100 + i, drop + [CURSOR], [hub] + [steered(w, i * 2 - 60) for w in windows]) for i in range(61)}
    return {
        **turns,
        "logo": (0xE000, drop + [CURSOR], [hub] + windows),
        # The cursor would smear at the smallest sizes.
        "small": (0xE001, drop, windows),
    }


def mark_font(all_marks):
    glyphs, names = {}, [".notdef", *all_marks]
    glyphs[".notdef"] = TTGlyphPen(None).glyph()
    for name, (_, solids, holes) in all_marks.items():
        pen = TTGlyphPen(None)
        draw(Cu2QuPen(pen, 0.6, reverse_direction=False), solids, holes)
        glyphs[name] = pen.glyph()
    f = FontBuilder(1000, isTTF=True)
    f.setupGlyphOrder(names)
    f.setupCharacterMap({code: name for name, (code, _, _) in all_marks.items()})
    f.setupGlyf(glyphs)
    f.setupHorizontalMetrics({n: (1000, getattr(glyphs[n], "xMin", 0) or 0) for n in names})
    f.setupHorizontalHeader(ascent=1000, descent=0)
    f.setupNameTable({"familyName": "Blood Drive Marks", "styleName": "Regular"})
    f.setupOS2(sTypoAscender=1000, sTypoDescender=0, sTypoLineGap=0, usWinAscent=1000, usWinDescent=0)
    f.setupPost()
    f.save(ASSETS / "marks.ttf")


def inter(source):
    for name, weight in (("Regular", 400), ("Medium", 500), ("SemiBold", 600)):
        f = instantiateVariableFont(TTFont(source), {"wght": weight})
        for record in f["name"].names:
            if record.nameID in (1, 16):
                record.string = f"Blood Drive Inter {name}"
        f["OS/2"].usWeightClass = 400
        f.flavor = None
        f.save(ASSETS / f"inter-{name.lower()}.ttf")


def svg(all_marks):
    pen = SVGPathPen(None)
    draw(pen, *all_marks["logo"][1:])
    color = "#%02x%02x%02x" % CRIMSON
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="150 0 700 1000"><g transform="matrix(1 0 0 -1 0 1000)">'
        f'<path fill="{color}" d="{pen.getCommands()}"/></g></svg>\n'
    )


def tile(size):
    n = 1024
    font = ImageFont.truetype(str(ASSETS / "marks.ttf"), 760)
    face = Image.new("RGBA", (n, n), (16, 16, 18, 255))
    pen = ImageDraw.Draw(face)
    at = ((n - 760) // 2, (n - 760) // 2 - 12)
    if size > 32:
        pen.text(at, "\ue000", font=font, fill=CRIMSON)
    else:
        font = ImageFont.truetype(str(ASSETS / "marks.ttf"), 900)
        at = ((n - 900) // 2, (n - 900) // 2 - 14)
        pen.text(at, "\ue001", font=font, fill=CRIMSON)
    cut = Image.new("L", (n, n), 0)
    ImageDraw.Draw(cut).rounded_rectangle((24, 24, n - 24, n - 24), 230, fill=255)
    face.putalpha(cut)
    return face.resize((size, size), Image.LANCZOS)


def png(image):
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


def icons():
    sizes = (16, 20, 24, 32, 40, 48, 64, 256)
    pictures = [png(tile(s)) for s in sizes]
    entry = lambda s, p: struct.pack("<BBBBHHI", s % 256, s % 256, 0, 0, 1, 32, len(p))
    head = struct.pack("<HHH", 0, 1, len(sizes))
    at, ico = 6 + 16 * len(sizes), head
    for s, p in zip(sizes, pictures):
        ico += entry(s, p) + struct.pack("<I", at)
        at += len(p)
    (ASSETS / "blood-drive.ico").write_bytes(ico + b"".join(pictures))
    tile(512).save(ASSETS / "logo.png")


if __name__ == "__main__":
    found = marks(sys.argv[1])
    mark_font(found)
    inter(sys.argv[2])
    (ASSETS / "logo.svg").write_text(svg(found))
    icons()
