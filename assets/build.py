"""Draws the images of this profile, in a light and a dark version.

    uv run --with fonttools --with brotli python assets/build.py <font-dir> assets

<font-dir> holds jetbrains-mono-400.woff2 and jetbrains-mono-700.woff2 (JetBrains Mono, SIL OFL 1.1).
The text becomes outlines, so it looks the same on every machine. The images call no service, run no
script, and stand still for people who ask their system for less motion.
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
W = 846  # the README column on a desktop profile: 1 unit = 1 pixel there

THEMES = {
    "dark": dict(panel="#06121f", edge="#123a5a", name="#7AD7FF", accent="#3FC4FF", text="#C8E4F4",
                 dim="#8FB9D4", muted="#4F7F9E", wire="#3B82AE", second="#FF8A7A", track="#2b4a60", halo=.20),
    "light": dict(panel="#F4FAFE", edge="#CBE1F0", name="#0A3A5C", accent="#0A7FC2", text="#12344D",
                  dim="#3E6883", muted="#8FB3CA", wire="#7FB2D2", second="#DB4B3A", track="#C4DAE8", halo=.10),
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


TRANSLATE = ' type="translate"'


def animate(attr, times, values, total, splines=None, kind="animate", extra=""):
    keys = ";".join(f"{t / total:.5f}".rstrip("0").rstrip(".") or "0" for t in times)
    mode = f' calcMode="spline" keySplines="{";".join(splines)}"' if splines else ""
    return (f'<{kind} attributeName="{attr}"{extra} dur="{n(total)}s" repeatCount="indefinite" '
            f'keyTimes="{keys}" values="{";".join(values)}"{mode}/>')


# ---------------------------------------------------------------- the hero: a net that reduces
# Two mirrored trees of agents. Equal agents that meet by the tip cancel out and their wires join
# straight through (Lafont, 1997), so three rounds leave eight straight wires.

LOOP = 12.0
ROUNDS = [(1.3, 1.75, 1.95, 2.65), (3.1, 3.55, 3.75, 4.45), (4.9, 5.35, 5.55, 6.25)]
RESET = 10.85
TIMES = [0] + [t for r in ROUNDS for t in r] + [RESET, RESET + .001, LOOP]
HOLD, PULL, FADE, SETTLE = "0 0 1 1", ".5 0 .9 .5", "0 0 1 1", ".2 .7 .2 1"
SPLINES = [HOLD] + [PULL, FADE, SETTLE, HOLD] * 3 + [HOLD, HOLD]
DEPTH = (28, 70, 110)      # distance of each level from the centre
EDGE, HEIGHT, BASE, GAP = 146, 21, 24, 26


def level_x(level, step):
    """Distance from the centre at key step 0 to 12, or None once the pair is gone.

    Each round has four steps: rest, meet tip to tip, fade, settle.
    """
    r, phase = divmod(step - 1, 4) if step else (0, 0)
    if step > 12:
        r, phase = 3, 0
    done = r if phase < 3 else r + 1            # rounds whose annihilation has finished
    if phase in (1, 2) and level == r:
        return HEIGHT / 2                        # the pair meets, tip to tip
    if level < done or (level == r and phase == 3):
        return None
    return DEPTH[level - done]


def net_states():
    """Position of every agent and both ends of every wire of the left half, for each key step."""
    leaf_y = [(k - 3.5) * GAP for k in range(8)]
    y3 = [(leaf_y[2 * k] + leaf_y[2 * k + 1]) / 2 for k in range(4)]
    y2 = [(y3[2 * k] + y3[2 * k + 1]) / 2 for k in range(2)]
    ys = [[0.0], y2, y3]
    steps = list(range(13)) + [12, 0, 0]
    agents, wires = {}, {}
    for level in range(3):
        for i, y in enumerate(ys[level]):
            track, last = [], DEPTH[level]
            for s in steps:
                x = level_x(level, s)
                gone = x is None or (x == HEIGHT / 2 and (s - 1) % 4 == 2)
                last = x if x is not None else HEIGHT / 2
                track.append((last, 0 if gone else 1))
            agents[level, i] = (y, track)
    for level in range(1, 4):                    # wires from a child's tip (or a loose end) to its parent
        for i, y in enumerate(ys[level] if level < 3 else leaf_y):
            parent_y, parent = agents[level - 1, i // 2]
            port = parent_y + (-BASE / 4 if i % 2 == 0 else BASE / 4)
            track = []
            for k, s in enumerate(steps):
                start = (agents[level, i][1][k][0] - HEIGHT / 2) if level < 3 else EDGE
                x, alive = parent[k]
                if alive:
                    end = (x + HEIGHT / 2, port)
                else:                            # the parent is gone: this wire joins its mirror at the centre
                    fading = (s - 1) % 4 == 2 and (s - 1) // 4 == level - 1
                    end = (0, (port + y) / 2) if fading else (0, y)
                if level < 3 and start < end[0]:
                    start = end[0]
                track.append((start, y, end[0], end[1]))
            wires[level, i] = track
    return agents, wires


def wire_path(x0, y0, x1, y1, side):
    mid = (x0 - x1) / 2
    return "M" + " ".join(map(n, (side * x0, y0))) + "C" + " ".join(
        map(n, (side * (x0 - mid), y0, side * (x1 + mid), y1, side * x1, y1)))


def hero(c):
    cx, cy, height = 682, 145, 290
    agents, wires = net_states()
    colour = [c["accent"], c["second"], c["accent"]]
    live, still = [], []
    for side in (-1, 1):
        for track in wires.values():
            paths = [wire_path(*p, side) for p in track]
            attrs = f'fill="none" stroke="{c["wire"]}" stroke-width="2"'
            live.append(f'<path {attrs} d="{paths[0]}">{animate("d", TIMES, paths, LOOP, SPLINES)}</path>')
            still.append(f'<path {attrs} d="{paths[0]}"/>')
    for level in range(3):
        start, meet, gone, settle = ROUNDS[level]
        born = 0 if level == 0 else ROUNDS[level - 1][3]
        for i in range(2 ** level):
            y, track = agents[level, i]
            hot = f'stroke="{colour[level]}" stroke-width="3.2" stroke-linecap="round"'
            tip = DEPTH[0] - HEIGHT / 2
            line = [f'M{n(-tip)} {n(y)}H{n(tip)}', f'M-.1 {n(y)}H.1']
            times = [0, max(born - .25, .001), max(born, .002), start, meet, meet + .01, LOOP]
            shown = ["1" if level == 0 else "0", "1" if level == 0 else "0", "1", "1", "1", "0", "0"]
            live.append(f'<path {hot} d="{line[0]}" opacity="{shown[0]}">'
                        f'{animate("opacity", times, shown, LOOP)}'
                        f'{animate("d", [0, start, meet, LOOP], [line[0], line[0], line[1], line[1]], LOOP)}</path>')
            if level == 0:
                still.append(f'<path {hot} d="{line[0]}"/>')
            flash = [0, meet - .02, meet + .05, gone + .45, LOOP]
            live.append(f'<circle cx="0" cy="{n(y)}" r="0" fill="none" stroke="{colour[level]}" stroke-width="2.4">'
                        f'{animate("r", flash, ["2", "2", "4", "30", "30"], LOOP)}'
                        f'{animate("opacity", flash, ["0", "0", ".95", "0", "0"], LOOP)}</circle>')
            for side in (-1, 1):
                shape = f'M{n(-side * HEIGHT / 2)} 0L{n(side * HEIGHT / 2)} {n(-BASE / 2)}V{n(BASE / 2)}Z'
                look = (f'fill="{c["panel"]}" stroke="{colour[level]}" stroke-width="2.4" stroke-linejoin="round"')
                tint = f'<path d="{shape}" {look}/><path d="{shape}" fill="{colour[level]}" fill-opacity=".28"/>'
                spots = [f"{n(side * x)} {n(y)}" for x, _ in track]
                live.append(f'<g transform="translate({spots[0]})">{tint}'
                            f'{animate("transform", TIMES, spots, LOOP, SPLINES, "animateTransform", TRANSLATE)}'
                            f'{animate("opacity", TIMES, [str(a) for _, a in track], LOOP, SPLINES)}</g>')
                still.append(f'<g transform="translate({spots[0]})">{tint}</g>')
    for k in range(8):                           # the answer: light runs twice down eight straight wires
        y, first = (k - 3.5) * GAP, 6.35 + k * .11
        run = [0, first, first + 1.15, first + 1.9, first + 3.05, LOOP]
        offsets = ["36", "36", "-294", "36", "-294", "-294"]
        ease = [HOLD, ".4 0 .6 1", "0 0 0 1", ".4 0 .6 1", HOLD]
        blink = [0] + [first + d for d in (0, .1, 1.05, 1.15, 1.9, 2, 2.95, 3.05)] + [LOOP]
        live.append(f'<path d="M{-EDGE} {n(y)}H{EDGE}" stroke="{c["name"]}" stroke-width="2.6" stroke-linecap="round" '
                    f'stroke-dasharray="34 900" stroke-dashoffset="36">'
                    f'{animate("stroke-dashoffset", run, offsets, LOOP, ease)}'
                    f'{animate("opacity", blink, list("0011001100"), LOOP)}</path>')
    breathe = animate("opacity", [0, 10.3, 10.8, 10.95, 11.6, LOOP], ["1", "1", "0", "0", "1", "1"], LOOP)
    x = 38
    cursor = x + 22 + 22 * 15.6 + 8
    body = (
        f'<defs><radialGradient id="h"><stop offset="0" stop-color="{c["accent"]}" stop-opacity="{c["halo"]}"/>'
        f'<stop offset="1" stop-color="{c["accent"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="e"><stop offset="0" stop-color="#000"/><stop offset=".14" stop-color="#fff"/>'
        f'<stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="m" maskUnits="userSpaceOnUse" x="{-EDGE - 4}" y="-140" width="{2 * EDGE + 8}" height="280">'
        f'<rect x="{-EDGE - 4}" y="-140" width="{2 * EDGE + 8}" height="280" fill="url(#e)"/></mask></defs>'
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{height - 1.5}" rx="14" fill="{c["panel"]}" '
        f'stroke="{c["edge"]}" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="142" fill="url(#h)"/>'
        + REGULAR.draw("$", x, 76, 21, c["accent"]) + REGULAR.draw("whoami", x + 25.2, 76, 21, c["dim"])
        + BOLD.draw("Filipe Andrade", x - 3, 142, 58, c["name"])
        + REGULAR.draw("Software engineer", x, 193, 26, c["text"])
        + f'<path d="M{x + 1} 211.500V226.500L{x + 14} 219Z" fill="{c["second"]}"/>'
        + REGULAR.draw("from problem to impact", x + 22, 228, 26, c["text"])
        + f'<g fill="{c["accent"]}"><rect class="still" x="{n(cursor)}" y="207" width="13" height="25"/>'
        f'<rect class="live" x="{n(cursor)}" y="207" width="13" height="25"><animate attributeName="opacity" dur="1.2s" '
        f'repeatCount="indefinite" calcMode="discrete" keyTimes="0;.55" values="1;0"/></rect></g>'
        f'<g transform="translate({cx} {cy})" mask="url(#m)"><g class="live">{breathe}{"".join(live)}</g>'
        f'<g class="still">{"".join(still)}</g></g>')
    return svg(height, "Filipe Andrade, software engineer: from problem to impact",
               "Beside the name, two mirrored trees of interaction combinators meet and cancel out, round by round, "
               "until only straight wires are left.", body)


# ---------------------------------------------------------------- 8h15 against 3m30, to scale

def query(c):
    left, full, before, after = 128, W - 128 - 2, 495.0, 3.5
    small = full * after / before                # both bars share one scale, so this one is 5 units wide
    loop, run = 12.5, 8.25                       # one second here is one hour there
    rows = (4, 60)

    def bar(y, w, fill, inner=""):
        return f'<rect x="{left}" y="{y}" width="{n(w)}" height="40" rx="3" fill="{fill}">{inner}</rect>'

    grow = animate("width", [0, .15, .15 + run, loop - .3, loop - .299, loop], ["0", "0", n(full), n(full), "0", "0"], loop)
    body = (
        BOLD.draw("8h15", 0, rows[0] + 31, 34, c["dim"]) + BOLD.draw("3m30", 0, rows[1] + 31, 34, c["accent"])
        + bar(rows[0], full, c["track"])
        + f'<g class="live">{bar(rows[0], full, c["muted"], grow)}</g>'
        + f'<g class="still">{bar(rows[0], full, c["muted"])}</g>' + bar(rows[1], small, c["accent"])
        + REGULAR.draw("before", left + 18, rows[0] + 29, 25, c["text"])
        + REGULAR.draw("after", left + 18, rows[1] + 29, 25, c["text"]))
    return svg(106, "One production query, before and after, drawn to scale",
               "Before: 8 hours 15 minutes. After: 3 minutes 30 seconds.", body)


# ---------------------------------------------------------------- one dot, one run

def runs(c):
    step, cols, lines = 6.7, 40, 23
    block, gap = cols * step, (W - 3 * cols * step) / 2
    body = (f'<defs><pattern id="p" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step / 2}" cy="{step / 2}" r="2.25" fill="{c["accent"]}"/></pattern></defs>')
    for k, workers in enumerate((2, 4, 8)):
        x = k * (block + gap)
        body += (f'<g transform="translate({n(x)} 4)"><rect width="{n(block)}" height="{n(lines * step)}" fill="url(#p)"/></g>'
                 + BOLD.draw(f"{workers} workers", x + 1, 192, 24, c["text"])
                 + REGULAR.draw("920 runs", x + block - 1, 192, 20, c["dim"], "end"))
    return svg(202, "2,760 runs, no mismatch",
               "One dot per run: 920 runs with 2 workers, 920 with 4 and 920 with 8. All dots have the same colour, "
               "because every run matched the single-machine result.", body)


# ---------------------------------------------------------------- the line an AI agent works on

def line(c):
    spots = [("issue", 58), ("agent", 240), ("checks", 423), ("review", 606), ("main", 788)]
    y, loop = 60, 10.0
    xs = [x for _, x in spots]
    body = f'<path d="M{xs[0]} {y}H{xs[4]}" stroke="{c["muted"]}" stroke-width="2.5"/>'
    body += (f'<path d="M{xs[2]} {y - 21}C{xs[2]} {y - 48} {xs[1]} {y - 48} {xs[1]} {y - 26}" fill="none" '
             f'stroke="{c["second"]}" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"/>'
             f'<path d="M{xs[1] - 6} {y - 34}L{xs[1]} {y - 25}L{xs[1] + 6} {y - 34}" fill="none" stroke="{c["second"]}" '
             f'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    glow = {2: ([0, 2.3, 2.45, 3.1, 3.4, 5.3, 5.45, 6.1, 6.4, loop], [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]),
            3: ([0, 6.7, 6.85, 7.4, 7.7, loop], [0, 0, 1, 1, 0, 0]),
            4: ([0, 8.1, 8.25, 9.4, 9.7, loop], [0, 0, 1, 1, 0, 0])}
    for k, (name, x) in enumerate(spots):
        body += f'<circle cx="{x}" cy="{y}" r="17" fill="{c["panel"]}" stroke="{c["accent"] if k else c["muted"]}" stroke-width="2.5"/>'
        if k in glow:
            times, values = glow[k]
            body += (f'<g class="live"><circle cx="{x}" cy="{y}" r="17" fill="{c["accent"]}" opacity="0">'
                     f'{animate("opacity", times, [str(v) for v in values], loop)}</circle></g>')
        body += REGULAR.draw(name, x, y + 52, 25, c["text"], "middle")
    red = [0, 2.3, 2.31, 2.45, 3.1, 3.4, loop]
    body += (f'<g class="live"><circle cx="{xs[2]}" cy="{y}" r="17" fill="{c["second"]}" opacity="0">'
             f'{animate("opacity", red, ["0", "0", "0", "1", "1", "0", "0"], loop)}</circle></g>')
    back = []                                    # five points of the curve a failed change follows home
    for k in range(5):
        s = k / 4
        w = ((1 - s) ** 3, 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s, s ** 3)
        back.append((3.15 + .18 * k, (w[0] + w[1]) * xs[2] + (w[2] + w[3]) * xs[1],
                     w[0] * (y - 21) + (w[1] + w[2]) * (y - 48) + w[3] * (y - 26)))
    path = [(0, xs[0], y), (.5, xs[0], y), (1.1, xs[1], y), (1.7, xs[1], y), (2.35, xs[2], y), (3.05, xs[2], y)]
    path += back + [(4.0, xs[1], y), (4.7, xs[1], y), (5.35, xs[2], y)]
    path += [(6.1, xs[2], y), (6.75, xs[3], y), (7.45, xs[3], y), (8.15, xs[4], y), (loop, xs[4], y)]
    body += (f'<g class="live"><circle r="8" fill="{c["name"]}" transform="translate({xs[0]} {y})">'
             + animate("transform", [p[0] for p in path], [f"{n(p[1])} {n(p[2])}" for p in path], loop, None,
                       "animateTransform", TRANSLATE)
             + animate("opacity", [0, .3, 9.4, 9.7, loop], ["0", "1", "1", "0", "0"], loop)
             + f'</circle></g><g class="still"><circle cx="{xs[4]}" cy="{y}" r="8" fill="{c["name"]}"/></g>')
    return svg(124, "Issue, agent, checks, review, main",
               "An issue goes to an AI agent, then through checks and a review, and then into main. "
               "A change that fails a check goes back to the agent.", body)


OUT.mkdir(parents=True, exist_ok=True)
for theme, colours in THEMES.items():
    for name, draw in (("hero", hero), ("query", query), ("runs", runs), ("line", line)):
        (OUT / f"{name}-{theme}.svg").write_text(draw(colours), encoding="utf-8")
