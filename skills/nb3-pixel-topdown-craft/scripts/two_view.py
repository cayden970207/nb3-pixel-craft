#!/usr/bin/env python3
"""One place, described once in metres, drawn from two cameras: isometric (2:1) and 3/4 top-down.

  draw     a plan as flat colours in one of the two views          -> what the image model paints over
  card     a window of a picture, enlarged without smoothing       -> picture 1 of an order
  measure  on which grid an answer is REALLY painted (do this with every answer, before anything else)
  take     an answer back to one picture pixel per art pixel, read on its own grid
  strip    the next window: the finished strip of the window above, the flat plan below it
  join     two windows that lie one under the other, along the line where they agree best
  beside   a figure of the game in the picture: is the size right?
  night    the day picture by night: warm lamps, glass that shines, glow in another colour (magic, neon)

Writing a plan:   from two_view import *   and a function place(v) that puts things down. starter/snow_home.py is one.
Needs numpy, scipy and Pillow. Never writes over a file it reads.
"""
import argparse
import importlib.util
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

M = 32                                 # art pixels per metre, across
ISO_X, ISO_Y, ISO_Z = M * math.sqrt(.5), M * math.sqrt(.5) / 2, M * math.cos(math.pi / 6)   # 22.627 11.314 27.713
TOP_Y, TOP_Z = 24, 26                  # from above: a metre of depth and a metre of height


def tone(c, f):
    return tuple(int(min(255, v * f)) for v in c)


class View:
    """Metres to art pixels, and flat shapes that look right in both views.

    x runs to the right along the front wall, y towards the viewer, z up. `at` is the picture point of the origin.
    iso: the front (facing y) is the face to the lower left, the end wall (facing x) the one to the lower right.
    top: only fronts and tops exist; whatever faces x is never drawn."""

    def __init__(self, kind, size, at, ground=(238, 244, 252), scale=1.0):
        if kind not in ("iso", "top"):
            raise SystemExit("the view is iso or top")
        self.kind, self.iso, self.q = kind, kind == "iso", scale
        self.size, self.at = size, at
        self.im = Image.new("RGB", size, ground)
        self.d = ImageDraw.Draw(self.im)
        self.flat = .5 if self.iso else .72                # how much a circle on the ground is pressed
        self.things = []

    # ---- where
    def P(self, x, y, z=0):
        if self.iso:
            u, v = self.at[0] + (x - y) * ISO_X, self.at[1] + (x + y) * ISO_Y - z * ISO_Z
        else:
            u, v = self.at[0] + x * M, self.at[1] + y * TOP_Y - z * TOP_Z
        return u * self.q, v * self.q

    def I(self, x, y, z=0):
        u, v = self.P(x, y, z)
        return round(u), round(v)

    # ---- who stands in front: things are put down in any order and drawn from the back to the front
    def add(self, name, draw, x=0., y=0., order=None):
        """x, y: the foot of the thing. order: (iso, top) when the foot is not enough, for a house for example."""
        k = (x + y if self.iso else y) if order is None else order[0 if self.iso else 1]
        self.things.append((k, len(self.things), name, draw))

    def finish(self, skip=()):
        unknown = set(skip) - {t[2] for t in self.things}
        if unknown:
            raise SystemExit("nothing has the name " + ", ".join(sorted(unknown)) + ". There is: " + ", ".join(sorted({t[2] for t in self.things})))
        for _, _, name, draw in sorted(self.things, key=lambda t: t[:2]):
            if name not in skip:
                draw()
        return self.im

    # ---- shapes, all given in metres
    def poly(self, c, *p):
        self.d.polygon([self.I(*q) for q in p], fill=c)

    def front(self, c, y, *xz):
        self.poly(c, *[(x, y, z) for x, z in xz])

    def end(self, c, x, *yz):
        if self.iso:
            self.poly(c, *[(x, y, z) for y, z in yz])

    def front_rect(self, c, y, x0, z0, x1, z1):
        self.front(c, y, (x0, z0), (x1, z0), (x1, z1), (x0, z1))

    def end_rect(self, c, x, y0, z0, y1, z1):
        self.end(c, x, (y0, z0), (y1, z0), (y1, z1), (y0, z1))

    def box(self, x0, y0, x1, y1, z0, z1, c, top=None):
        self.poly(top or c, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        self.front_rect(tone(c, .86), y1, x0, z0, x1, z1)
        self.end_rect(tone(c, .7), x1, y0, z0, y1, z1)

    def disc(self, c, x, y, r, z=0):
        u, v = self.P(x, y, z)
        R = r * M * self.q
        self.d.ellipse([round(u - R), round(v - R * self.flat), round(u + R), round(v + R * self.flat)], fill=c)

    def cylinder(self, x, y, r, z0, z1, c, top=None, r_top=None):
        side, t = tone(c, .8), r_top or r
        self.disc(side, x, y, r, z0)
        (u, v), (_, w) = self.P(x, y, z0), self.P(x, y, z1)
        R, T = r * M * self.q, t * M * self.q
        self.d.polygon([(round(a), round(b)) for a, b in ((u - R, v), (u + R, v), (u + T, w), (u - T, w))], fill=side)
        self.disc(top or c, x, y, t, z1)

    def line(self, c, a, b, w=2):
        self.d.line([self.I(*a), self.I(*b)], fill=c, width=w)

    def post(self, c, x, y, z0, z1, w=3):
        (u, v), (_, t) = self.I(x, y, z0), self.I(x, y, z1)
        self.d.rectangle([u - w // 2, t, u - w // 2 + w - 1, v], fill=c)

    def shadow(self, c, x, y, r):
        self.disc(c, x + (.25 if self.iso else .15), y + .1, r)

    def gable_roof(self, x0, x1, y, half, z0, z1, c, edge, wood):
        """a small roof, ridge along x. In the view from above its back and ends get a line, or snow on snow is lost"""
        self.poly(tone(c, .95), (x0, y - half, z0), (x1, y - half, z0), (x1, y, z1), (x0, y, z1))
        self.poly(c, (x0, y, z1), (x1, y, z1), (x1, y + half, z0), (x0, y + half, z0))
        self.poly(edge, (x0, y + half, z0), (x1, y + half, z0), (x1, y + half, z0 - .12), (x0, y + half, z0 - .12))
        self.end(wood, x1, (y - half, z0), (y, z1), (y + half, z0))
        self.line(edge, (x0, y, z1), (x1, y, z1), 1)
        if not self.iso:
            if (z1 - z0) * TOP_Z < half * TOP_Y:           # a low roof: its back slope is seen
                rim = (((x0, y - half, z0), (x1, y - half, z0)), ((x0, y - half, z0), (x0, y + half, z0)), ((x1, y - half, z0), (x1, y + half, z0)))
            else:
                rim = (((x0, y, z1), (x0, y + half, z0)), ((x1, y, z1), (x1, y + half, z0)))
            for a, b in rim:
                self.line(edge, a, b, 2)

    # ---- small things that face the viewer in both views: given in art pixels round a point
    def ball(self, c, x, y, z, r, press=1):
        u, v = self.P(x, y, z)
        self.d.ellipse([round(u - r), round(v - r * press), round(u + r), round(v + r * press)], fill=c)

    def rect(self, c, x, y, z, u0, v0, u1, v1):
        u, v = self.I(x, y, z)
        self.d.rectangle([u + u0, v + v0, u + u1, v + v1], fill=c)

    def shape(self, c, x, y, z, *uv):
        u, v = self.P(x, y, z)
        self.d.polygon([(round(u + a), round(v + b)) for a, b in uv], fill=c)


# ------------------------------------------------------------------------------------------------ pictures
def rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def save(a, path, *read):
    if os.path.abspath(path) in [os.path.abspath(r) for r in read if r]:
        raise SystemExit("give another name for the result: this file is read")
    Image.fromarray(a).save(path)


def pair(text, what):
    try:
        a, b = (int(v) for v in text.replace("x", ",").split(","))
        return a, b
    except ValueError:
        raise SystemExit(f"{what} wants two whole numbers, for example 0,204 or 448x252")


def edges(a, axis):
    d = np.abs(np.diff(a.astype(float), axis=axis)).sum(-1).mean(1 - axis)
    k = min(41, len(d) | 1)
    return d - np.convolve(d, np.ones(k) / k, "same")


def strength(e, n, length):
    """how well edges that fall on a grid of n squares explain the changes, 0 to 1, and where the first line lies"""
    z = (e * np.exp(-2j * np.pi * (np.arange(len(e)) + 1) * n / length)).sum() / max(np.abs(e).sum(), 1e-9)
    return abs(z), -np.angle(z) / (2 * np.pi)


def measure(a, about, span=.05):
    """(squares across, squares down, strength across, strength down). Every number near `about` is tried, not only the usual ones"""
    h, w = a.shape[:2]
    ex, ey = edges(a, 1), edges(a, 0)
    best = max((strength(ex, n, w)[0], n) for n in np.arange(round(about * (1 - span)), round(about * (1 + span)) + 1))
    down = best[1] * h / w
    bd = max((strength(ey, n, h)[0], n) for n in np.arange(down - 1, down + 1.01, .125))
    return int(best[1]), float(bd[1]), float(best[0]), float(bd[0])


def take(a, across):
    """one colour for every art pixel: the middle of each square, on the grid the answer was painted on"""
    h, w = a.shape[:2]
    p = w / across
    dx = strength(edges(a, 1), across, w)[1]
    dy = strength(edges(a, 0), h / p, h)[1]
    rows = int((h + .25 * p) / p)
    out = []
    for i in (.35, .5, .65):
        for j in (.35, .5, .65):
            y = np.clip(((np.arange(rows) + i + dy) * p).astype(int), 0, h - 1)
            x = np.clip(((np.arange(across) + j + dx) * p).astype(int), 0, w - 1)
            out.append(a[np.ix_(y, x)])
    return np.median(np.stack(out), 0).astype("u1")


def join(upper, lower, at, new=None):
    """lower lies `at` rows below the top of upper. new: where things were put over the finished strip (rows of the whole)"""
    from scipy import ndimage as ndi
    w = min(upper.shape[1], lower.shape[1])
    upper, lower = upper[:, :w], lower[:, :w]
    n = len(upper) - at
    if n < 24:
        raise SystemExit(f"the windows overlap by {n} rows. 48 and more are good, 24 the least")
    d = np.abs(lower[:n].astype(int) - upper[at:]).sum(2)
    hide = np.zeros((n, w), bool)
    if new is not None:                                    # what is new is taken with all that hangs together with it
        m = new[at:at + n, :w]
        hide = ndi.binary_dilation(m, iterations=3)
        hide |= ndi.binary_propagation(hide & (d > 60), mask=ndi.binary_dilation(m, iterations=12) & (d > 60))
        hide = ndi.binary_fill_holes(hide)
    s = min(n // 2, n - 16)                                # the seam runs in the lower half: the finished part is kept
    cost = ndi.uniform_filter1d(d.astype(float), 5, axis=1)[s:]
    h = len(cost)
    acc, way = cost.copy(), np.zeros(w, int)
    for x in range(1, w):
        before = np.pad(acc[:, x - 1], 2, constant_values=1e12)
        acc[:, x] += np.min([before[k:k + h] for k in range(5)], 0)
    way[-1] = acc[:, -1].argmin()
    for x in range(w - 2, -1, -1):
        a = max(0, way[x + 1] - 2)
        way[x] = a + acc[a:min(h, way[x + 1] + 3), x].argmin()
    out = np.zeros((at + len(lower), w, 3), "u1")
    out[:len(upper)] = upper
    out[len(upper):] = lower[n:]
    use = (np.arange(n)[:, None] >= (way + s)[None]) | hide
    out[at:at + n][use] = lower[:n][use]
    return out, float(np.median(d))


_A = np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])
_B = np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])


def lab(a):
    c = np.asarray(a, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.cbrt(c @ _A) @ _B


def unlab(o):
    c = np.clip(((np.asarray(o, float) @ np.linalg.inv(_B)) ** 3) @ np.linalg.inv(_A), 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255


def night(day, lamps=(), glass=(), glow=()):
    """Equal squares stay equal, nothing gets soft: only the colour of each square changes.

    lamps  [x, y, radius, strength]            a warm pool on the ground
    glass  [x0, y0, x1, y1]                    warm glass and flames in this box stay as bright as by day
    glow   [x, y, size, radius, [r, g, b]]     a thing that shines in its own colour, and its light round it.
                                               size 0: only the light, for a reflection"""
    h, w = day.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    g = day.astype(int)
    r, gg, b = g[..., 0], g[..., 1], g[..., 2]
    lit = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in glass:                           # 84: yellow glass, but not cream plaster
        lit[y0:y1, x0:x1] |= ((r > 190) & (r > b + 84) & (gg > 110))[y0:y1, x0:x1]
    for x, y, size, _, colour in glow:
        c = np.array(colour, float) - np.mean(colour)
        q = g - g.mean(2, keepdims=True)
        like = (q @ c) / (np.linalg.norm(q, axis=2) * np.linalg.norm(c) + 1e-9) > .8
        lit |= (np.hypot(xx - x, yy - y) < size) & like & (np.ptp(g, 2) > 30) & (g.max(2) > 120)
    q = lab(day.reshape(-1, 3)).reshape(h, w, 3)
    o, green = q.copy(), np.clip((-q[..., 1] - .03) / .06, 0, 1)
    o[..., 0], o[..., 1], o[..., 2] = q[..., 0] * .54 + .03, q[..., 1] * .60 - .004, q[..., 2] * .48 - .046
    warm = np.stack([q[..., 0] * .97 + .02, q[..., 1] * (.92 - .22 * green) + .030, q[..., 2] * (.92 - .14 * green) + .062], 2)
    pool = np.zeros((h, w))
    for x, y, R, k in lamps:
        pool = 1 - (1 - pool) * (1 - np.clip(k * .9 * np.clip(1 - np.hypot(xx - x, (yy - y) * 1.6) / R, 0, 1) ** 1.35, 0, .9))
    pool = (np.round(pool * 30) / 30)[..., None]           # rings, not a gradient
    out = unlab((o * (1 - pool) + warm * pool).reshape(-1, 3)).reshape(h, w, 3)
    out[lit] = day[lit]
    for x, y, _, R, colour in glow:
        k = np.round(np.clip(1 - np.hypot(xx - x, (yy - y) * 1.5) / R, 0, 1) ** 1.4 * .5 * 24)[..., None] / 24 * ~lit[..., None]
        c = np.array(colour, float)
        out = out * (1 - k) + (day * .45 * (c / 255) + c * .22 + out * .35) * k
    return np.round(out.clip(0, 255)).astype("u1")


# ------------------------------------------------------------------------------------------------ commands
def load(path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    s = importlib.util.spec_from_file_location("plan", path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    for n in ("SIZE", "AT", "place"):
        if not hasattr(m, n):
            raise SystemExit(f"{path} has no {n}. See starter/snow_home.py")
    return m


def draw(plan, view, skip=(), scale=1.0):
    m = load(plan)
    v = View(view, m.SIZE[view], m.AT[view], getattr(m, "GROUND", (238, 244, 252)), scale)
    m.place(v)
    return np.asarray(v.finish(skip))


def cmd_draw(o):
    a = draw(o.plan, o.view, [s for s in o.skip.split(",") if s], o.scale)
    save(a, o.out, o.plan)
    print(f"{o.out}: {a.shape[1]}x{a.shape[0]} art pixels, seen {'from the corner' if o.view == 'iso' else 'from the front and above'}")


def cmd_card(o):
    a, (x, y), (w, h) = rgb(o.picture), pair(o.at, "--at"), pair(o.size, "--size")
    if x < 0 or y < 0 or x + w > a.shape[1] or y + h > a.shape[0]:
        raise SystemExit(f"the window {x},{y} + {w}x{h} does not lie inside the picture ({a.shape[1]}x{a.shape[0]})")
    save(a[y:y + h, x:x + w].repeat(o.scale, 0).repeat(o.scale, 1), o.out, o.picture)
    print(f"{o.out}: {w}x{h} art pixels, each {o.scale} picture pixels")


def cmd_measure(o):
    bad = 0
    for f in o.files:
        a, d, s, t = measure(rgb(f), o.about)
        clear = min(s, t) >= .2
        bad += not clear
        print(f"{f}: {a} across, {d:g} down, strength {s:.2f} {t:.2f}. " + ("NO CLEAR GRID, do not use it" if not clear else "as ordered" if a == o.about else
              f"NOT {o.about}: read it with  take --across {a}  and draw the plan of the next window with  --scale {a / o.about:.5f}"))
    return 1 if bad else 0


def cmd_take(o):
    g = take(rgb(o.answer), o.across)
    save(g, o.out, o.answer)
    print(f"{o.out}: {g.shape[1]}x{g.shape[0]} art pixels")


def new_things(o, rows, cols):
    if not o.flat or not o.without:
        return None
    a, b = rgb(o.flat), rgb(o.without)
    if a.shape != b.shape:
        raise SystemExit("--flat and --without must be the same plan, once with all things and once with --skip")
    m = np.zeros((rows, cols), bool)
    d = (a != b).any(2)[:rows, :cols]
    m[:d.shape[0], :d.shape[1]] = d
    return m


def cmd_strip(o):
    done, flat, (w, h) = rgb(o.done), rgb(o.flat).copy(), pair(o.size, "--size")
    m = new_things(o, *flat.shape[:2])
    r, c = min(len(done), len(flat)), min(done.shape[1], flat.shape[1])
    keep = np.ones((r, c), bool) if m is None else ~m[:r, :c]
    flat[:r, :c][keep] = done[:r, :c][keep]
    if o.at + h > len(flat) or w > flat.shape[1]:
        raise SystemExit(f"the window ends at row {o.at + h}, the plan has {len(flat)}")
    if m is not None:
        cut = m[o.at - 1, :w] & m[o.at, :w] if o.at else np.zeros(1, bool)
        if cut.any():
            print(f"CUT: something new goes on above the window, at column {int(np.nonzero(cut)[0][0])}. Begin higher than row {o.at}.")
    save(flat, o.whole, o.done, o.flat, o.without) if o.whole else None
    save(flat[o.at:o.at + h, :w].repeat(o.scale, 0).repeat(o.scale, 1), o.out, o.done, o.flat, o.without)
    print(f"{o.out}: the first {r - o.at} rows are finished, the rest is plan")


def cmd_join(o):
    u, l = rgb(o.upper), rgb(o.lower)
    a, d = join(u, l, o.at, new_things(o, o.at + len(l), max(u.shape[1], l.shape[1])))
    save(a, o.out, o.upper, o.lower)
    print(f"{o.out}: {a.shape[1]}x{a.shape[0]}. In the overlap the two differ by {d:.0f} in the middle (sum of three colours). Up to 10 good; over 25 something has moved")


def cmd_beside(o):
    a, f = Image.open(o.picture).convert("RGBA"), Image.open(o.figure).convert("RGBA")
    f = f.crop(f.getbbox())
    for at in o.at:
        x, y = pair(at, "--at")
        a.alpha_composite(f, (max(x - f.width // 2, 0), max(y - f.height, 0)))
    save(np.asarray(a.convert("RGB")).repeat(o.zoom, 0).repeat(o.zoom, 1), o.out, o.picture, o.figure)
    print(f"{o.out}: the figure is {f.height} pixels tall. This picture is for looking only")


def cmd_night(o):
    z = json.load(open(o.lights))
    z = z.get(o.view, z) if o.view else z
    if not any(k in z for k in ("lamps", "glass", "glow")):
        raise SystemExit("no lamps, glass or glow in this file. Does it hold two views? Then say --view iso or --view top")
    save(night(rgb(o.picture), z.get("lamps", ()), z.get("glass", ()), z.get("glow", ())), o.out, o.picture)
    print(o.out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)

    def cmd(name, f, **args):
        c = s.add_parser(name)
        for k, v in args.items():
            c.add_argument("--" + k, **v)
        c.set_defaults(f=f)
        return c
    need, size = dict(required=True), dict(default="448x252")
    cmd("draw", cmd_draw, view=dict(choices=("iso", "top"), required=True), out=need, skip=dict(default="", help="names of things to leave out, with commas"),
        scale=dict(type=float, default=1.0, help="only when `measure` tells you to")).add_argument("plan")
    cmd("card", cmd_card, picture=need, at=dict(default="0,0"), size=size, scale=dict(type=int, default=6), out=need)
    cmd("measure", cmd_measure, about=dict(type=int, default=448)).add_argument("files", nargs="+")
    cmd("take", cmd_take, answer=need, across=dict(type=int, required=True, help="what `measure` says"), out=need)
    both = dict(flat=dict(help="the whole plan"), without=dict(help="the plan the upper window was painted from (--skip)"))
    cmd("strip", cmd_strip, done=need, flat=need, without=both["without"], at=dict(type=int, required=True, help="first row of the new window"), size=size,
        scale=dict(type=int, default=6), whole=dict(help="also save the whole plan with the finished part in it"), out=need)
    cmd("join", cmd_join, upper=need, lower=need, at=dict(type=int, required=True), out=need, **both)
    cmd("beside", cmd_beside, picture=need, figure=need, at=dict(action="append", required=True, help="where the feet stand, may be given several times"), zoom=dict(type=int, default=4), out=need)
    cmd("night", cmd_night, picture=need, lights=need, view=dict(choices=("iso", "top"), help="when the file holds the lights of both"), out=need)
    o = p.parse_args(argv)
    return o.f(o) or 0


if __name__ == "__main__":
    sys.exit(main())
