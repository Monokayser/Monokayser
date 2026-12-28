"""Draws the profile page: the cover, with every app icon in it, and the seven project tiles.

Reads the app icons from the other repositories, which should sit side by side:

    pip install fonttools pillow
    python scripts/build_profile.py

Lettering is Google Sans (SIL Open Font License 1.1) from nova-voice-assistant,
drawn as outlines because README images cannot load fonts.
"""
import base64
import io
import math
import random
import re
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

PROFILE = Path(__file__).resolve().parents[1]
ROOT = PROFILE.parent
OUT = PROFILE / ".github" / "assets"
FONTS = ROOT / "nova-voice-assistant/app/src/main/res/font"

COBALT, ORANGE, GREEN, YELLOW, PINK, VIOLET = "#2f4be0", "#ff6b35", "#0b7a5b", "#ffc530", "#f7a8c4", "#5b2a86"
INK, WHITE = "#1c1326", "#ffffff"


class Face:
    def __init__(self, name):
        f = TTFont(FONTS / name)
        self.glyphs, self.cmap, self.adv, self.upm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm

    def width(self, s, size, track=0.0):
        return sum(self.adv[self.cmap[ord(c)]][0] for c in s) * size / self.upm + track * size * (len(s) - 1)

    def draw(self, s, x, y, size, fill, track=0.0):
        k = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.cmap[ord(c)]
            self.glyphs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.adv[g][0] * k + track * size
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


BOLD, BODY = Face("sans_semibold.ttf"), Face("sans_medium.ttf")


def save(name, w, h, label, body, style=""):
    style = f"<style>{style}</style>" if style else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label, quote=True)}">{style}{body}</svg>\n',
        encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- app icons, all on a 32 x 32 square
# Apps that ship an icon keep it. The others get one in the same plain style.

def shipped_svg(path, key):
    t = re.sub(r"<title.*?</title>|<desc.*?</desc>", "", (ROOT / path).read_text("utf-8"), flags=re.S)
    box = re.search(r'viewBox="([^"]+)"', t)[1]
    inner = t[t.index(">", t.index("<svg")) + 1:t.rindex("</svg>")]
    inner = re.sub(r'\bid="(\w+)"', rf'id="{key}-\1"', inner)
    inner = re.sub(r"url\(#(\w+)\)", rf"url(#{key}-\1)", inner)
    return re.sub(r">\s+<", "><", inner.strip()), box


def shipped_png(path):
    im = Image.open(ROOT / path).convert("RGBA")
    im = im.crop(im.getbbox()).resize((144, 144), Image.LANCZOS)
    buf = io.BytesIO()
    im.quantize(200, method=Image.Quantize.FASTOCTREE).save(buf, "PNG", optimize=True)
    return f'<image width="32" height="32" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>', "0 0 32 32"


def drawn(ground, body):
    return f'<rect width="32" height="32" fill="{ground}"/>{body}', "0 0 32 32"


def stroke(d, colour, w=2.6):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def disc(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def icons():
    bar = lambda x, y, w, h, c: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(w, h) / 2 if min(w, h) < 5 else 1.5}" fill="{c}"/>'
    return {
        "formly": shipped_svg("formly-survey/src/app/icon.svg", "fo"),
        "voting": shipped_svg("student-voting-portal/public/favicon.svg", "vo"),
        "nova": shipped_svg("nova-voice-assistant/docs/images/icon.svg", "no"),
        "ecommerce": (shipped_svg("ai-ecommerce-analytics/assets/brand-mark.svg", "ec")[0], "2 2 60 60"),
        "dieline": (shipped_svg("perspective-dieline-generator/public/favicon.svg", "di")[0], "1 1 30 30"),
        "mct": shipped_png("mct-exam/public/icons/icon-512.png"),
        "humscribe": shipped_png("HumScribe/plugin/Resources/icon/icon_1024.png"),
        "freedive": shipped_png("freedive-android11/docs/media/logo.png"),
        "examwatch": drawn("#2557d6", disc(16, 16, 9.6, WHITE) + disc(16, 16, 6.4, "#2557d6") + disc(16, 16, 2.9, WHITE)),
        "education": drawn(PINK, stroke("M10 15.5v5.2c0 1.6 2.7 2.8 6 2.8s6-1.2 6-2.8v-5.2", INK) + f'<path d="M16 7.5 27 13 16 18.500 5 13z" fill="{INK}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'),
        "network": drawn(VIOLET, stroke("M16 16 9 9M16 16l7.500-5M16 16l-5.500 7.500M16 16l6.500 6.500", "#c9a5ea", 2) + disc(16, 16, 4.2, WHITE) + "".join(disc(x, y, 2.7, WHITE) for x, y in ((9, 9), (23.5, 11), (10.5, 23.5), (22.5, 22.5)))),
        "retail": drawn(YELLOW, f'<path d="M8.500 12h15l1.300 12.500H7.200z" fill="{INK}" stroke="{INK}" stroke-width="1.600" stroke-linejoin="round"/>' + stroke("M12 14.500v-3.500a4 4 0 0 1 8 0v3.500", INK, 2.2)),
        "university": drawn(COBALT, f'<path d="M16 6.500 26 12.500H6z" fill="{WHITE}" stroke="{WHITE}" stroke-width="1.600" stroke-linejoin="round"/>' + bar(8.5, 15, 3, 7, WHITE) + bar(14.5, 15, 3, 7, WHITE) + bar(20.5, 15, 3, 7, WHITE) + bar(6.5, 23.5, 19, 2.6, WHITE)),
        "diu": drawn(GREEN, f'<path d="M9.500 8h13A2.500 2.500 0 0 1 25 10.500v8a2.500 2.500 0 0 1-2.500 2.500H16l-4.500 4v-4h-2A2.500 2.500 0 0 1 7 18.500v-8A2.500 2.500 0 0 1 9.500 8z" fill="{WHITE}"/>' + "".join(disc(x, 14.5, 1.4, GREEN) for x in (11.5, 16, 20.5))),
        "thesisdesk": drawn("#f4ede1", f'<path d="M10 7h8.500l4.500 4.500V25H10z" fill="{INK}" stroke="{INK}" stroke-width="1.600" stroke-linejoin="round"/>' + bar(12.5, 14.5, 8, 2, "#f4ede1") + bar(12.5, 19, 5.5, 2, "#f4ede1")),
        "tasks": drawn(ORANGE, bar(7.5, 8, 5, 16, WHITE) + bar(13.7, 8, 5, 8.5, INK) + bar(19.9, 8, 5, 12.5, WHITE)),
        "skills": drawn(INK, bar(8, 8, 7, 7, PINK) + bar(17, 8, 7, 7, YELLOW) + bar(8, 17, 7, 7, "#6f86ff") + disc(20.5, 20.5, 3.6, ORANGE)),
    }


# ---------------------------------------------------------------- cover
# The icons start as a loose pile and sort themselves into a chart of all 17 projects by subject.

SUBJECTS = [
    ("Data", ("ecommerce", "education", "network", "retail", "university")),
    ("Teaching", ("mct", "examwatch", "voting", "diu")),
    ("Voice", ("nova", "humscribe", "freedive")),
    ("Work", ("formly", "thesisdesk", "tasks")),
    ("Design", ("dieline", "skills")),
]
HEADLINE = ("Making data,", "sound and form", "visible.")


def chart(art, x, right, top, size, gap, label, mode):
    ink = INK if mode == "light" else "#f4f1f8"
    ring = "#ffffff38" if mode == "dark" else "#1c13261f"
    widest = max(len(n) for _, n in SUBJECTS)
    x0 = right - widest * size - (widest - 1) * gap
    rng = random.Random(64)
    cols, rows = 6, 3
    pile = [(x + (right - x - size) * c / (cols - 1), top + (5 * size + 4 * gap - size) * (.08 + .84 * r / (rows - 1))) for r in range(rows) for c in range(cols)]
    rng.shuffle(pile)
    body, css, i = "", "", 0
    for r, (name, items) in enumerate(SUBJECTS):
        y = top + r * (size + gap)
        body += f'<g class="n">{BODY.draw(name, x, y + size / 2 + label * .35, label, ink)}</g>'
        for c, key in enumerate(items):
            inner, box = art[key]
            tx = x0 + c * (size + gap)
            px, py = pile[i]
            dx, dy = px - tx + rng.uniform(-9, 9), py - y + rng.uniform(-9, 9)
            css += f"#i{i}{{--m:translate({dx:.0f}px,{dy:.0f}px) rotate({rng.uniform(-16, 16):.0f}deg);animation-delay:{.7 + i * .035:.2f}s}}"
            body += (f'<g transform="translate({tx} {y})"><g id="i{i}" class="i"><g clip-path="url(#k)"><svg width="{size}" height="{size}" viewBox="{box}">{inner}</svg></g>'
                     f'<rect x=".5" y=".5" width="{size - 1}" height="{size - 1}" rx="{size * .235:.1f}" fill="none" stroke="{ring}"/></g></g>')
            i += 1
    css = ("@media (prefers-reduced-motion:no-preference){.i{transform-box:fill-box;transform-origin:center;animation:s 1.1s cubic-bezier(.16,1,.3,1) both}"
           ".n{animation:n .5s ease-out 1.7s both}@keyframes s{from{transform:var(--m)}}@keyframes n{from{opacity:0}}" + css + "}")
    clip = f'<clipPath id="k"><rect width="{size}" height="{size}" rx="{size * .235:.1f}"/></clipPath>'
    return css, clip + body


def cover():
    art = icons()
    label = " ".join(HEADLINE) + " 17 projects: " + "; ".join(f"{n} {len(k)}" for n, k in SUBJECTS)
    for mode, ink in (("light", INK), ("dark", "#f4f1f8")):
        # Desktop: capitals line up with the first row of icons, the last baseline with the last row,
        # and the labels start where the right-hand column of tiles starts.
        css, body = chart(art, 773, 1280, 2, 56, 8, 25, mode)
        words = "".join(BOLD.draw(t, -5, 76 + 119 * i, 104, ink, -.025) for i, t in enumerate(HEADLINE))
        save(f"cover-{mode}.svg", 1280, 342, label, words + body, css)
        css, body = chart(art, 0, 640, 286, 74, 11, 34, mode)
        words = "".join(BOLD.draw(t, -4, 64 + 90 * i, 88, ink, -.025) for i, t in enumerate(HEADLINE))
        save(f"cover-{mode}-phone.svg", 640, 722, label, words + body, css)


# ---------------------------------------------------------------- tiles, drawn from each project

def rrect(x, y, w, h, r, fill):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"/>'


def art_dieline():
    """A tuck-end carton laid flat: solid cuts, dashed folds."""
    x, y, a, b, h = 259, 122, 62, 32, 104
    x1, x2, x3, x4 = x + a, x + a + b, x + 2 * a + b, x + 2 * (a + b)
    cut = (f"M{x} {y}V{y - 34}q0-10 10-10h{a - 20}q10 0 10 10V{y}l5-22h{b - 10}l5 22H{x3}l5-22h{b - 10}l5 22V{y + h}l-5 22h-{b - 10}l-5-22"
           f"v34q0 10-10 10h-{a - 20}q-10 0-10-10v-34l-5 22h-{b - 10}l-5-22H{x}l-12-10V{y + 10}z")
    fold = f"M{x} {y}V{y + h}M{x1} {y}V{y + h}M{x2} {y}V{y + h}M{x3} {y}V{y + h}M{x} {y}H{x1}M{x1} {y}H{x2}M{x3} {y}H{x4}M{x1} {y + h}H{x4}"
    return (f'<path d="{cut}" fill="#ffd9c7" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="{fold}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="7 5"/>')


def art_melody():
    """A hummed pitch line, snapped to notes on a piano roll."""
    notes = [(0, 3, 2), (2, 5, 1), (3, 6, 3), (6, 4, 1), (7, 5, 2), (9, 2, 2), (11, 3, 1)]
    step, row, x0, base = 28, 34, 344, 286
    y = lambda p: base - p * row
    roll = "".join(rrect(x0 + s * step, y(p) - 12, d * step - 5, 24, 6, INK) for s, p, d in notes)
    pts = [(x0 + (s + d / 2) * step - 2, y(p) + (-5 if i % 2 else 5)) for i, (s, p, d) in enumerate(notes)]
    pts = [(x0 - 16, y(2.4))] + pts + [(x0 + 12 * step + 8, y(3.6))]
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        m = (ax + bx) / 2
        d += f"C{m:.0f} {ay:.0f} {m:.0f} {by:.0f} {bx:.0f} {by:.0f}"
    return roll + f'<path d="{d}" fill="none" stroke="#e2432a" stroke-width="5" stroke-linecap="round"/>'


def art_voice():
    n = 27
    level = lambda i: 16 + 176 * math.exp(-((i - 13) / 6.2) ** 2) * (.6 + .4 * math.cos((i - 13) * 1.9))
    return "".join(rrect(371 + i * 11.88, 150 - level(i) / 2, 7, level(i), 3.5, YELLOW if i == 13 else "#8b9bf5") for i in range(n))


def art_answers():
    """A question's results, the way Formly shows them."""
    return "".join(rrect(247, 66 + i * 48, 200, 24, 12, "#2f8d71") + rrect(247, 66 + i * 48, w, 24, 12, YELLOW if i == 0 else "#a9e3cf")
                   for i, w in enumerate((168, 120, 74, 44)))


def art_seats():
    """An exam hall seen from above, two groups seated alternately."""
    return "".join(rrect(245 + c * 32, 58 + r * 32, 24, 24, 6, INK if (r + c) % 2 else "#c2185b") for r in range(6) for c in range(4))


def art_vote():
    """The app's own tick and line, drawn large."""
    return (f'<path d="M254 134l36 36 68-76" fill="none" stroke="{WHITE}" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M254 214h104" stroke="{ORANGE}" stroke-width="20" stroke-linecap="round"/>')


def art_phone():
    """The assistant's cursor at work on a phone."""
    return (f'<rect x="265.500" y="52.500" width="97" height="195" rx="18" fill="{WHITE}" stroke="{INK}" stroke-width="5"/>'
            + rrect(280, 80, 68, 14, 7, "#bcd9ee") + rrect(280, 104, 46, 14, 7, "#bcd9ee") + rrect(280, 204, 68, 26, 13, COBALT)
            + f'<path d="M306 140l37 15-16 6-7 16z" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')


WIDE, NARROW, THIRD = 720, 480, 400
SKY = "#9fd2f5"
# file, ground, lettering, name in one or two lines, what it does, artwork
ROWS = [
    ((WIDE, "nova", COBALT, WHITE, ("Nova",), ("Offline voice assistant", "in English and Bangla"), art_voice),
     (NARROW, "dieline", ORANGE, INK, ("Perspective", "Dieline"), ("Package photo", "to flat cut file"), art_dieline)),
    ((NARROW, "formly", "#0d6b50", WHITE, ("Formly",), ("Forms in two", "languages, with", "charts and reports"), art_answers),
     (WIDE, "humscribe", YELLOW, INK, ("HumScribe",), ("Hum a tune,", "get editable MIDI"), art_melody)),
    ((THIRD, "mct-exam", PINK, INK, ("MCT Exam",), ("Exam routines,", "duties and seats"), art_seats),
     (THIRD, "voting", VIOLET, WHITE, ("Voting", "System"), ("Classroom votes", "for video research"), art_vote),
     (THIRD, "freedive", SKY, INK, ("Freedive",), ("Larry Wang\u2019s app,", "now on Android 11"), art_phone)),
]


def tiles():
    # The gaps are part of each picture, so the README can place tiles edge to edge.
    gap = 10
    for full, name, ground, ink, title, line_, art, n, count in ((*t, n, len(row)) for row in ROWS for n, t in enumerate(row)):
        k = .62 if full == WIDE else .5
        w, shift = full - gap * (count - 1) / count, gap * n / count
        big = "".join(BOLD.draw(s, 28, 62 + 42 * i, 40, ink, -.02) for i, s in enumerate(title))
        big += "".join(BODY.draw(s, 30, 300 - 32 - 27 * (len(line_) - 1 - i), 21, ink) for i, s in enumerate(line_))
        # On a page under 500 px the small line would be unreadable, so the name grows and the art steps back.
        size = min(70, 0.86 * w / max(BOLD.width(s, 1, -.02) for s in title))
        small = "".join(BOLD.draw(s, 28, 78 + size * 1.02 * i, size, ink, -.02) for i, s in enumerate(title))
        body = (f'<g transform="translate({shift:.2f} 0)"><clipPath id="c"><rect width="{w:.2f}" height="300" rx="14"/></clipPath><g clip-path="url(#c)">{rrect(0, 0, w, 300, 0, ground)}'
                f'<g class="a">{art()}</g><g class="l">{big}</g><g class="s">{small}</g></g></g>')
        save(f"tile-{name}.svg", full, 300 + gap, " ".join(title) + ": " + " ".join(line_), body,
             ".s{display:none}@media (max-width:%dpx){.s{display:block}.l{display:none}.a{transform:translate(%dpx,%.0fpx) scale(%.2f)}}" % (full / 2.4, (w - 8) * (1 - k), 300 * (1 - k), k))


if __name__ == "__main__":
    cover()
    tiles()
