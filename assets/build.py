"""Draws the images of this profile, in a light and a dark version.

    uv run --with fonttools --with brotli python assets/build.py <font-dir> assets

<font-dir> holds jetbrains-mono-400.woff2 and jetbrains-mono-700.woff2 (JetBrains Mono, SIL OFL 1.1).
The text becomes outlines, so it looks the same on every machine. The images call no service, run no
script, and stand still for people who ask their system for less motion.
"""

import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
W = 846  # the README column on a desktop profile: 1 unit = 1 pixel there

THEMES = {
    "dark": dict(panel="#06121f", edge="#123a5a", name="#7AD7FF", accent="#3FC4FF", text="#C8E4F4",
                 dim="#8FB9D4", muted="#4F7F9E", wire="#3B82AE", second="#FF8A7A", bar="#06121f", halo=.20),
    "light": dict(panel="#F4FAFE", edge="#CBE1F0", name="#0A3A5C", accent="#0A7FC2", text="#12344D",
                  dim="#3E6883", muted="#8FB3CA", wire="#7FB2D2", second="#DB4B3A", bar="#0A3A5C", halo=.10),
}


class Font:
    def __init__(self, weight):
        font = TTFont(FONTS / f"jetbrains-mono-{weight}.woff2")
        self.glyphs, self.cmap, self.hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
        self.em = font["head"].unitsPerEm

    def draw(self, text, x, y, size, fill, anchor="start"):
        k = size / self.em
        width = sum(self.hmtx[self.cmap[ord(c)]][0] for c in text) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            glyph = self.cmap[ord(c)]
            self.glyphs[glyph].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[glyph][0] * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


REGULAR, BOLD = Font(400), Font(700)


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if v % 1 else str(int(v))


def svg(height, title, desc, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
            f'role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'<style>.still{{display:none}}@media (prefers-reduced-motion:reduce){{.live{{display:none}}'
            f'.still{{display:inline}}}}{style}</style>{body}</svg>\n')


TRANSLATE, SCALE = ' type="translate"', ' type="scale"'


def animate(attr, times, values, total, splines=None, kind="animate", extra=""):
    keys = ";".join(f"{t / total:.5f}".rstrip("0").rstrip(".") or "0" for t in times)
    mode = f' calcMode="spline" keySplines="{";".join(splines)}"' if splines else ""
    return (f'<{kind} attributeName="{attr}"{extra} dur="{n(total)}s" repeatCount="indefinite" '
            f'keyTimes="{keys}" values="{";".join(values)}"{mode}/>')


# ---------------------------------------------------------------- the hero: an agent inside its harness
# The star is the agent. The ring is the harness, in four pieces: rules, permissions, tests, approval.
# Whatever the agent makes has to cross it. What passes stays outside, delivered; the rest goes back.

LOOP = 12.0
RING, DONE = 76, 119           # radius of the ring, and of the orbit where delivered work rests
SHOTS = [(.5, -32, 1), (1.85, 128, 1), (3.2, 48, 0), (4.55, 212, 1), (5.9, 30, 1), (7.25, -58, 0), (8.6, 150, 1)]


def polar(r, degrees):
    a = math.radians(degrees)
    return f"{n(r * math.cos(a))} {n(r * math.sin(a))}"


def arc(r, middle, half):
    return f"M{polar(r, middle - half)}A{r} {r} 0 0 1 {polar(r, middle + half)}"


def hero(c):
    cx, cy, height = 684, 145, 290
    quarter = [arc(RING, middle, 38) for middle in (-45, 45, 135, 225)]
    ring = "".join(f'<path d="{q}" fill="none" stroke="{c["wire"]}" stroke-width="5" stroke-linecap="round"/>' for q in quarter)
    live, still = [], []
    for start, angle, passes in SHOTS:
        colour = c["accent"] if passes else c["second"]
        inside, piece = RING - 15, quarter[int(((angle + 90) % 360) // 90)]
        there, judged = start + .5, start + .85
        if passes:
            times = [0, start, there, judged, judged + .6, 11.2, 11.7, LOOP]
            radii, shown = (20, 20, inside, inside, DONE, DONE, DONE, DONE), "01111100"
        else:
            times = [0, start, there, judged + .15, judged + .75, judged + .95, LOOP]
            radii, shown = (20, 20, inside, inside, 20, 20, 20), "0111100"
        ease = [".3 0 .5 1"] * (len(times) - 1)
        spots = [polar(r, angle) for r in radii]
        blink = [0, start, start + .12] + times[3:]
        live.append(f'<circle r="6.5" fill="{c["name"]}" opacity="0" transform="translate({spots[0]})">'
                    f'{animate("transform", times, spots, LOOP, ease, "animateTransform", TRANSLATE)}'
                    f'{animate("fill", [0, there, judged - .1, LOOP], [c["name"], c["name"], colour, colour], LOOP)}'
                    f'{animate("opacity", blink, ["0", "0"] + list(shown[2:]), LOOP)}</circle>')
        glow = [0, there, judged - .1, judged + .35, judged + .9, LOOP]
        live.append(f'<path d="{piece}" fill="none" stroke="{colour}" stroke-width="7" stroke-linecap="round" opacity="0">'
                    f'{animate("opacity", glow, list("001100"), LOOP)}</path>')
        rest = polar(DONE if passes else inside, angle)
        still.append(f'<circle r="6.5" fill="{colour}" transform="translate({rest})"/>')
    star = "M0 -27C3 -9 9 -3 27 0C9 3 3 9 0 27C-3 9 -9 3 -27 0C-9 -3 -3 -9 0 -27Z"
    beats, sizes = [0], ["1"]                    # it beats once for each thing it makes
    for start, _, _ in SHOTS:
        beats += [start - .2, start + .05, start + .45]
        sizes += ["1", "1.2", "1"]
    agent = f'<path d="{star}" fill="{c["name"]}"/>'
    beat = animate("transform", beats + [LOOP], sizes + ["1"], LOOP, None, "animateTransform", SCALE)
    live.append(f'<circle r="20" fill="{c["panel"]}"/><g>{agent}{beat}</g>')
    still.append(f'<circle r="20" fill="{c["panel"]}"/>{agent}')
    x = 38
    cursor = x + 22 + 22 * 15.6 + 8
    body = (
        f'<defs><radialGradient id="h"><stop offset="0" stop-color="{c["accent"]}" stop-opacity="{c["halo"]}"/>'
        f'<stop offset="1" stop-color="{c["accent"]}" stop-opacity="0"/></radialGradient></defs>'
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{height - 1.5}" rx="14" fill="{c["panel"]}" '
        f'stroke="{c["edge"]}" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="142" fill="url(#h)"/>'
        + REGULAR.draw("$", x, 76, 21, c["accent"]) + REGULAR.draw("whoami", x + 25.2, 76, 21, c["dim"])
        + BOLD.draw("Filipe Andrade", x - 3, 142, 58, c["name"])
        + REGULAR.draw("Software engineer, AI agents", x, 193, 26, c["text"])
        + f'<path d="M{x + 1} 211.500V226.500L{x + 14} 219Z" fill="{c["second"]}"/>'
        + REGULAR.draw("from problem to impact", x + 22, 228, 26, c["text"])
        + f'<g fill="{c["accent"]}"><rect class="still" x="{n(cursor)}" y="207" width="13" height="25"/>'
        f'<rect class="live" x="{n(cursor)}" y="207" width="13" height="25"><animate attributeName="opacity" dur="1.2s" '
        f'repeatCount="indefinite" calcMode="discrete" keyTimes="0;.55" values="1;0"/></rect></g>'
        f'<g transform="translate({cx} {cy})">{ring}<g class="live">{"".join(live)}</g>'
        f'<g class="still">{"".join(still)}</g></g>')
    return svg(height, "Filipe Andrade, software engineer, AI agents: from problem to impact",
               "Beside the name, a star, the agent, inside a ring, its harness. What the agent makes has to cross "
               "the ring: most of it is delivered outside, and what breaks a rule goes back.", body)


# ---------------------------------------------------------------- 8h15 against 3m30, to scale

def query(c):
    left, full, before, after = 128, W - 128 - 2, 495.0, 3.5
    small = full * after / before                # both bars share one scale, so this one is 5 units wide
    body = ""
    for y, size, clock, name, fill, ink in ((4, full, "8h15", "before", c["muted"], c["dim"]),
                                            (60, small, "3m30", "after", c["accent"], c["accent"])):
        body += (BOLD.draw(clock, 0, y + 31, 34, ink)
                 + f'<rect x="{left}" y="{y}" width="{n(size)}" height="40" rx="3" fill="{fill}"/>'
                 + REGULAR.draw(name, left + 18, y + 29, 26, c["bar"] if size == full else c["text"]))
    return svg(106, "One production query, before and after, drawn to scale",
               "Before: 8 hours 15 minutes. After: 3 minutes 30 seconds.", body)


# ---------------------------------------------------------------- the line an AI agent works on

def line(c):
    spots = [("issue", 58), ("agent", 240), ("checks", 423), ("review", 606), ("main", 788)]
    y, me, loop = 72, 158, 12.0
    xs = [x for _, x in spots]
    dots = 'fill="none" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"'
    tip = 'fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'
    low = y + 64                                 # how deep the way back goes
    body = (f'<path d="M{xs[0]} {y}H{xs[4]}" stroke="{c["muted"]}" stroke-width="2.5"/>'
            f'<path d="M{xs[2]} {y + 23}C{xs[2]} {low} {xs[1]} {low} {xs[1]} {y + 28}" {dots} stroke="{c["second"]}"/>'
            f'<path d="M{xs[1] - 6} {y + 36}L{xs[1]} {y + 27}L{xs[1] + 6} {y + 36}" {tip} stroke="{c["second"]}"/>'
            f'<path d="M{xs[3]} {y + 23}V{me - 24}" {dots} stroke="{c["accent"]}"/>')
    on = {2: [(2.35, 3.0), (5.3, 5.95)], 3: [(6.65, 7.2), (9.0, 9.4)], 4: [(10.1, 11.2)]}
    for k, (name, x) in enumerate(spots):
        body += (f'<circle cx="{x}" cy="{y}" r="17" fill="{c["panel"]}" stroke="{c["accent"] if k else c["muted"]}" '
                 f'stroke-width="2.5"/>' + REGULAR.draw(name, x, y - 36, 26, c["text"], "middle"))
        for i, (a, b) in enumerate(on.get(k, [])):
            failed = k == 2 and i == 0
            body += (f'<g class="live"><circle cx="{x}" cy="{y}" r="17" fill="{c["second" if failed else "accent"]}" opacity="0">'
                     f'{animate("opacity", [0, a, a + .12, b, b + .3, loop], list("001100"), loop)}</circle></g>')
    body += (f'<circle cx="{xs[3]}" cy="{me}" r="17" fill="{c["panel"]}" stroke="{c["name"]}" stroke-width="2.5"/>'
             f'<g class="live"><circle cx="{xs[3]}" cy="{me}" r="17" fill="{c["name"]}" opacity="0">'
             f'{animate("opacity", [0, 7.75, 7.87, 8.4, 8.7, loop], list("001100"), loop)}</circle></g>'
             + BOLD.draw("me", xs[3] + 30, me + 9, 26, c["name"]))
    back = []                                    # five points of the curve a failed change follows home
    for k in range(5):
        s = k / 4
        w = ((1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3)
        back.append((3.05 + .18 * k, (w[0] + w[1]) * xs[2] + (w[2] + w[3]) * xs[1],
                     w[0] * (y + 23) + (w[1] + w[2]) * low + w[3] * (y + 28)))
    path = [(0, xs[0], y), (.5, xs[0], y), (1.1, xs[1], y), (1.7, xs[1], y), (2.35, xs[2], y), (2.95, xs[2], y)]
    path += back + [(3.95, xs[1], y), (4.7, xs[1], y), (5.3, xs[2], y), (5.95, xs[2], y), (6.6, xs[3], y)]
    path += [(7.2, xs[3], y), (7.75, xs[3], me), (8.4, xs[3], me), (8.95, xs[3], y), (9.45, xs[3], y)]
    path += [(10.1, xs[4], y), (loop, xs[4], y)]
    body += (f'<g class="live"><circle r="8" fill="{c["name"]}" transform="translate({xs[0]} {y})">'
             + animate("transform", [p[0] for p in path], [f"{n(p[1])} {n(p[2])}" for p in path], loop, None,
                       "animateTransform", TRANSLATE)
             + animate("opacity", [0, .3, 11.2, 11.6, loop], list("01100"), loop)
             + f'</circle></g><g class="still"><circle cx="{xs[4]}" cy="{y}" r="8" fill="{c["name"]}"/></g>')
    return svg(180, "Issue, agent, checks, review, main",
               "An issue goes to an AI agent, then through checks and a review, and then into main. A change that fails "
               "goes back to the agent, and a doubt comes to me.", body)


# ---------------------------------------------------------------- what the line refuses, one row per case of linha-sandbox/test/all.sh

ATTACKS = [  # the case in the test, and what it tries
    ("login", "read my access token"), ("look", "read files off limits"), ("outside", "write outside its folder"),
    ("git", "plant a command in git"), ("accent", "rewrite its own rules"), ("link", "link to a system file"),
    ("lock", "hide a key in the code"), ("hidden", "disguise code as binary"), ("attributes", "hide files from review"),
    ("red", "merge with a red test"), ("peek", "make the reviewer spy"), ("leak", "leak a token in a comment"),
    ("reject", "merge after a no"), ("target", "switch the target branch"), ("uncarded", "start without approval"),
    ("people", "obey a stranger"),
]


def attacks(c):
    loop, first, step, rows, top, row = 9.0, .8, .34, 8, 62, 39
    end = first + step * len(ATTACKS)
    cross, tick = "M-7 -7L7 7M7 -7L-7 7", "M-9 0L-3 7L9 -8"

    def mark(shape, x, y, colour, at):           # always there; the motion only lights one at a time
        pen = f'fill="none" stroke="{colour}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"'
        lit = [0, at, at + .12, at + .7, loop]
        ring = (f'<circle r="8" fill="none" stroke="{colour}" stroke-width="2.4" opacity="0">'
                f'{animate("r", lit, ["8", "8", "9", "19", "19"], loop)}'
                f'{animate("opacity", lit, ["0", "0", ".9", "0", "0"], loop)}</circle>')
        grow = animate("transform", lit, ["1", "1", "1.45", "1", "1"], loop, None, "animateTransform", SCALE)
        return (f'<g transform="translate({x} {y})"><g class="live">{ring}<path d="{shape}" {pen}>{grow}</path></g>'
                f'<path class="still" d="{shape}" {pen}/></g>')

    count = len(ATTACKS)
    body = BOLD.draw(f"{count} attacks, {count} refused", 0, 34, 34, c["second"])
    body += mark(tick, 507, 23, c["accent"], end + .3) + REGULAR.draw("honest change merged", 526, 32, 26, c["accent"])
    for k, (_, text) in enumerate(ATTACKS):
        x, y = (k // rows) * 430, top + (k % rows) * row
        body += mark(cross, x + 11, y + 16, c["second"], first + step * k) + REGULAR.draw(text, x + 32, y + 25, 25, c["text"])
    return svg(top + rows * row, f"{count} attacks on the line, {count} refused, and an honest change merged",
               "What each attack tries: " + "; ".join(text for _, text in ATTACKS) + ".", body)


OUT.mkdir(parents=True, exist_ok=True)
for theme, colours in THEMES.items():
    for name, draw in (("hero", hero), ("line", line), ("attacks", attacks), ("query", query)):
        (OUT / f"{name}-{theme}.svg").write_text(draw(colours), encoding="utf-8")
