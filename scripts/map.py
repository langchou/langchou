# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools"]
# ///
"""Draws assets/map-*.svg. Run after changing a line or station: uv run scripts/map.py"""

import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {w: TTFont(ROOT / f"fonts/Barlow-{w}.ttf") for w in ("Medium", "SemiBold", "Bold")}

THEMES = {
    "light": dict(ink="#15181c", muted="#5b6570", paper="#ffffff",
                  agents="#d93a2b", hosted="#00807a", sync="#e09a00"),
    "dark": dict(ink="#f0f3f6", muted="#98a3ae", paper="#0d1117",
                 agents="#ff5d4a", hosted="#1fb5a9", sync="#ffbf2e"),
}
TAGLINE = "Local-first tools for people who code with AI agents."

# Each line: route corners, name pill, seconds per one-way trip.
# Each station: position, label anchor, label offset, interchange flag.
DESKTOP = dict(
    size=(1200, 520), title=(30, 92, 92), tagline=[(32, 140, TAGLINE)], label=27, sub=20, pill=20,
    lines={
        "agents": ([(60, 262), (1140, 262)], "Agents", (32, 262, "start"), 15),
        "sync": ([(60, 356), (566, 356), (794, 128), (980, 128)], "Sync & automate", (32, 356, "start"), 17),
        "hosted": ([(60, 440), (962, 440), (1140, 262)], "Self-hosted", (32, 440, "start"), 19),
    },
    stations=[
        ("claude-babel", "JavaScript", (240, 262), "middle", (0, 42), False),
        ("Worktree View", "VS Code", (450, 262), "middle", (0, 42), False),
        ("Huma", "Rust", (660, 262), "start", (24, 42), True),
        ("app-dissect", "Python", (890, 262), "middle", (0, 42), False),
        ("Keel", "Rust", (1140, 262), "middle", (0, -58), True),
        ("autolongfor", "Python", (345, 356), "middle", (0, 42), False),
        ("marksync", "Swift", (980, 128), "start", (28, 3), False),
        ("airProxyPool", "Python", (490, 440), "middle", (0, 42), False),
        ("tesgazer", "Go", (770, 440), "middle", (0, 42), False),
    ],
)
MOBILE = dict(
    size=(600, 1010), title=(22, 96, 104), tagline=[(26, 150, "Local-first tools for people"), (26, 188, "who code with AI agents.")],
    label=34, sub=25, pill=25,
    lines={
        "agents": ([(80, 270), (80, 900)], "Agents", (22, 270, "start"), 15),
        "sync": ([(372, 270), (372, 508), (290, 590), (80, 590)], "Sync & automate", (300, 270, "start"), 13),
        "hosted": ([(372, 660), (372, 852), (324, 900), (80, 900)], "Self-hosted", (300, 660, "start"), 13),
    },
    stations=[
        ("claude-babel", "JavaScript", (80, 370), "start", (32, 2), False),
        ("Worktree View", "VS Code", (80, 475), "start", (32, 2), False),
        ("Huma", "Rust", (80, 590), "start", (34, 48), True),
        ("app-dissect", "Python", (80, 745), "start", (32, 2), False),
        ("Keel", "Rust", (80, 900), "start", (34, 48), True),
        ("autolongfor", "Python", (372, 370), "start", (30, 2), False),
        ("marksync", "Swift", (372, 465), "start", (30, 2), False),
        ("airProxyPool", "Python", (372, 733), "start", (30, 2), False),
        ("tesgazer", "Go", (372, 815), "start", (30, 2), False),
    ],
)


def text(s, x, y, size, weight, fill, anchor="start"):
    font = FONTS[weight]
    glyphs, cmap, metrics = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(metrics[n][0] for n in names) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += metrics[n][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


def route(points, radius=26):
    """Path through the corners, each rounded."""
    def toward(a, b, dist):
        length = math.dist(a, b)
        return tuple(round(a[i] + (b[i] - a[i]) * dist / length, 1) for i in (0, 1))

    d = f"M{points[0][0]} {points[0][1]}"
    for prev, corner, nxt in zip(points, points[1:], points[2:]):
        (ax, ay), (bx, by) = toward(corner, prev, radius), toward(corner, nxt, radius)
        d += f"L{ax} {ay}Q{corner[0]} {corner[1]} {bx} {by}"
    return d + f"L{points[-1][0]} {points[-1][1]}"


def draw(layout, theme):
    c, (w, h) = THEMES[theme], layout["size"]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">',
        "<title id=\"t\">Transit map of jonty's projects. Agents line: claude-babel, Worktree View, Huma, app-dissect, Keel. "
        "Sync and automate line: autolongfor, Huma, marksync. Self-hosted line: airProxyPool, tesgazer, Keel.</title>",
        "<style>.r{fill:none;stroke-width:12;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;animation:d 1.6s cubic-bezier(.6,0,.2,1)}"
        "@keyframes d{from{stroke-dashoffset:1}}.s{animation:f .5s 1.1s backwards}@keyframes f{from{opacity:0}}"
        "@media(prefers-reduced-motion:reduce){.r,.s{animation:none}.t{display:none}}</style>",
    ]
    x, y, size = layout["title"]
    out.append(text("jonty", x, y, size, "Bold", c["ink"])[0])
    for x, y, s in layout["tagline"]:
        out.append(text(s, x, y, layout["label"] - 1, "Medium", c["muted"])[0])

    for key, (points, *_) in layout["lines"].items():
        out.append(f'<path class="r" pathLength="1" stroke="{c[key]}" d="{route(points)}"/>')
    for key, (points, _, _, secs) in layout["lines"].items():
        # The train waits at each end, then runs back.
        out.append(
            f'<rect class="t" x="-17" y="-3" width="34" height="6" rx="3" fill="{c["paper"]}">'
            f'<animateMotion dur="{secs * 2}s" repeatCount="indefinite" rotate="auto" calcMode="spline" path="{route(points)}" '
            'keyPoints="0;1;1;0;0" keyTimes="0;.47;.5;.97;1" keySplines=".3 0 .7 1;0 0 1 1;.3 0 .7 1;0 0 1 1"/></rect>')

    out.append('<g class="s">')
    for key, (_, name, (x, y, _), _) in layout["lines"].items():
        size = layout["pill"]
        ph = size * 1.7
        glyphs, tw = text(name, x + size * 0.75, y + size * 0.35, size, "Bold", THEMES["dark"]["paper"] if key == "sync" or theme == "dark" else "#ffffff")
        out.append(f'<rect x="{x}" y="{y - ph / 2:.1f}" width="{tw + size * 1.5:.1f}" height="{ph:.1f}" rx="{ph / 2:.1f}" fill="{c[key]}"/>{glyphs}')
    for name, lang, (x, y), anchor, (dx, dy), interchange in layout["stations"]:
        r = 16 if interchange else 10
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c["paper"]}" stroke="{c["ink"]}" stroke-width="{6 if interchange else 5}"/>')
        out.append(text(name, x + dx, y + dy, layout["label"], "Bold" if interchange else "SemiBold", c["ink"], anchor)[0])
        out.append(text(lang, x + dx, y + dy + layout["sub"] * 1.2, layout["sub"], "Medium", c["muted"], anchor)[0])
    out.append("</g></svg>")
    return "\n".join(out)


for kind, layout in (("wide", DESKTOP), ("tall", MOBILE)):
    for theme in THEMES:
        path = ROOT / f"assets/map-{kind}-{theme}.svg"
        path.write_text(draw(layout, theme) + "\n")
        print(path.relative_to(ROOT), f"{path.stat().st_size / 1024:.0f} KB")
