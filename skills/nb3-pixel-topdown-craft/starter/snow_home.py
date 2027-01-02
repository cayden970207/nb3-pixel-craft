"""The starter: a small house in the snow with its yard, 14 x 13 metres, once in metres, seen from two cameras.

    python3 SKILL/scripts/two_view.py draw SKILL/starter/snow_home.py --view iso --out iso.png
    python3 SKILL/scripts/two_view.py draw SKILL/starter/snow_home.py --view top --out top.png

Copy it into your project and change one thing after the other. It is a plan, not a drawing: flat colours that say
WHERE a thing is, HOW BIG it is and what outline it has. The image model makes the drawing.
Words in capitals are metres or colours. x to the right along the front wall, y towards the viewer, z up.
"""
SIZE = dict(iso=(448, 456), top=(448, 456))        # the whole picture, art pixels: two windows of 448 x 252 one under the other
AT = dict(iso=(256, 151), top=(160, 119.6))        # where the back left corner of the house (0, 0, 0) lies in the picture
GROUND = (238, 244, 252)

SNOW, TROD, SHADE = (250, 252, 255), (214, 226, 244), (188, 205, 232)
WOOD, DARK, PALE = (138, 90, 58), (92, 58, 44), (216, 178, 130)
STONE, STONE2, PLASTER, PLASTER2 = (150, 154, 166), (118, 122, 138), (240, 226, 196), (214, 196, 164)
RED, GREEN, GOLD, FOX, IRON = (178, 34, 48), (50, 100, 80), (240, 192, 90), (222, 108, 48), (62, 60, 72)
WARM, MAGIC, VIOLET, SLATE, SLATE2, BRICK = (255, 214, 120), (120, 214, 232), (150, 120, 210), (84, 76, 120), (64, 58, 96), (156, 98, 80)

PATH = ((2.2, 4.1), (2.15, 4.8), (2.2, 5.6), (2.6, 6.5), (3.2, 7.4), (3.9, 8.3), (4.5, 9.2), (5.0, 10.2), (5.3, 11.2), (5.4, 12.2), (5.6, 13.3), (6.0, 14.4), (6.6, 15.6), (7.2, 17))
# foot x, y, height, width. Some are seen in one of the two views only: the cameras do not look at the same corners of the land
FIRS = ((-4.4, -2.2, 4.2, 3.0), (-1.6, -3.6, 4.4, 3.0), (3.0, -3.6, 4.2, 3.0), (7.6, -1.9, 4.4, 3.2), (11.2, 3.0, 4.4, 3.2), (12.6, 6.4, 3.8, 2.9), (-3.4, 13.2, 3.6, 2.8))
HX, HY, EAVES, RIDGE = 5.2, 3.6, 2.8, 4.75         # the house: length of the front, depth, heights
WALL_Y = 13.0                                      # the low wall with the gate


def place(v):
    ground(v)
    for f in FIRS:
        v.add("fir", lambda f=f: fir(v, *f), f[0], f[1])
    v.add("fence", lambda: fence(v), order=(-1, -.5))
    v.add("well", lambda: well(v), -3.9, 2.9)
    v.add("pond", lambda: pond(v), order=(-50, -50))           # flat on the ground: before everything that stands
    v.add("stone", lambda: stone(v), -2.9, 5.9)
    v.add("house", lambda: house(v), order=(5, 3.6))           # a big thing: its front corner decides, not one foot
    v.add("wood", lambda: wood(v), order=(5.2, 3.5))
    v.add("block", lambda: block(v), 7.1, 2.9)
    v.add("fox", lambda: fox(v), 6.2, 4.3)
    v.add("scarecrow", lambda: scarecrow(v), 4.95, 5.55)
    v.add("lamp", lambda: lamp(v), 3.7, 6.6)
    v.add("garden", lambda: garden(v), order=(14, 8.2))
    v.add("sledge", lambda: sledge(v), 7.5, 9.9)
    v.add("wall", lambda: wall(v, 1.9, 4.5), order=(14, WALL_Y - .02))
    v.add("gate", lambda: gate(v), order=(19, WALL_Y))
    v.add("letter box", lambda: letter_box(v), 7.3, 12.3, order=(19.3, 12.3))
    v.add("wall", lambda: wall(v, 6.35, 10.2), order=(19.5, WALL_Y - .01))


# ------------------------------------------------------------------ the ground
def ground(v):
    for x, y, r in ((-6, -4, 2.5), (8, -3, 2.2), (11.5, 4, 2.2), (-3, 11, 1.6), (10.5, 10, 2)):
        v.disc(SNOW, x, y, r)
    for x, y in PATH:
        v.disc(TROD, x, y, .8)
    for i, (x, y) in enumerate(PATH[:10]):
        v.disc((176, 178, 190), x + (.12 if i % 2 else -.12), y, .33)


def pond(v):
    v.disc(SHADE, -1.5, 7.4, 1.75)
    v.disc((160, 210, 214), -1.5, 7.4, 1.55)
    v.line((214, 240, 242), (-2.4, 7.5, 0), (-1.2, 7.2, 0))


# ------------------------------------------------------------------ the house: walls, windows, door, roof, tower
def house(v):
    a, mid = v, HY / 2
    if v.iso:
        v.poly(SHADE, (HX, 0), (HX + 1, .5), (HX + 1, HY + .5), (.6, HY + .5), (0, HY))
    else:
        v.poly(SHADE, (0, HY), (HX + .6, HY), (HX + .8, HY + .6), (.2, HY + .6))
    # walls: rough stone below, timber frame above
    a.front_rect(PLASTER, HY, 0, 0, HX, EAVES)
    a.end(PLASTER2, HX, (0, 0), (HY, 0), (HY, EAVES), (mid, RIDGE - .1), (0, EAVES))
    a.front_rect(STONE, HY, 0, 0, HX, .95)
    a.end_rect(STONE2, HX, 0, 0, HY, .95)
    for x in (.95, 2.96, 3.3, 4.56, HX - .16):
        a.front_rect(DARK, HY, x, .95, x + .16, EAVES)
    a.front_rect(DARK, HY, 0, .95, HX, 1.1)
    a.front(DARK, HY, (4.72, 1.1), (4.84, 1.1), (HX - .16, 1.7), (HX - .16, 1.9))
    beam = (78, 49, 37)
    a.end_rect(beam, HX, 0, .95, HY, 1.1)
    a.end_rect(beam, HX, 0, EAVES - .1, HY, EAVES + .06)
    for y in (0, .95, 2.5, HY - .16):
        a.end_rect(beam, HX, y, 1.1, y + .16, EAVES)
    a.end(beam, HX, (.95, EAVES), (1.1, EAVES), (1.1, 3.4), (.95, 3.25))
    a.end(beam, HX, (2.5, EAVES), (2.65, EAVES), (2.65, 3.25), (2.5, 3.4))
    # front window with a box of holly; end window; round window
    a.front_rect((246, 236, 212), HY, 3.46, 1.1, 4.56, 2.3)
    a.front_rect(WARM, HY, 3.54, 1.18, 3.98, 2.22)
    a.front_rect(WARM, HY, 4.04, 1.18, 4.48, 2.22)
    a.box(3.38, HY, 4.64, HY + .22, .86, 1.06, WOOD)
    for i in range(5):
        a.ball((RED, GREEN)[i % 2], 3.5 + i * .26, HY + .12, 1.14, 3)
    a.end_rect((230, 216, 190), HX, 1.18, 1.15, 2.42, 2.2)
    a.end_rect((234, 196, 110), HX, 1.26, 1.23, 1.76, 2.12)
    a.end_rect((234, 196, 110), HX, 1.84, 1.23, 2.34, 2.12)
    if v.iso:
        a.ball(DARK, HX, mid, 3.3, 10, 1.1)
        a.ball(VIOLET, HX, mid, 3.3, 7, 1.1)
    # door with a round top in a frame of stones, step, lantern
    d0, d1, m = 1.72, 2.72, 2.22
    a.front(STONE2, HY, (d0 - .16, 0), (d1 + .16, 0), (d1 + .16, 1.75), (d1 - .1, 2.2), (m, 2.36), (d0 + .1, 2.2), (d0 - .16, 1.75))
    a.front((46, 108, 92), HY, (d0, .1), (d1, .1), (d1, 1.7), (d1 - .18, 2.05), (m, 2.18), (d0 + .18, 2.05), (d0, 1.7))
    a.ball(WARM, m, HY, 1.62, 5)
    a.ball(GOLD, 2.55, HY, .95, 1.6)
    a.box(1.62, HY, 2.84, HY + .5, 0, .14, (196, 200, 212), SNOW)
    # roof: ridge along x, thick snow over slates. In the view from above it needs a line at the back, or snow on snow is lost
    ox, oy = .3, .25
    zl, r0, r1, r2 = EAVES - oy * (RIDGE - EAVES) / mid, (-ox, mid, RIDGE), (HX / 2, mid, RIDGE - .16), (HX + ox, mid, RIDGE + .06)
    e0, e1 = (-ox, HY + oy, zl), (HX + ox, HY + oy, zl)
    y1, z1 = mid + 1.25, RIDGE - 1.25 * (RIDGE - EAVES) / mid
    v.poly(SLATE2, (-ox, -oy, zl), (HX + ox, -oy, zl), r2, r1, r0)
    v.poly(SLATE, r0, r1, r2, e1, e0)
    v.poly(SNOW, r0, r1, r2, (HX + ox, y1, z1), (3.9, y1 + .35, z1 - .4), (3, y1 - .05, z1 + .05), (2, y1 + .3, z1 - .35), (1, y1, z1), (-ox, y1 + .3, z1 - .35))
    v.poly(SNOW, (-ox, HY + oy - .3, zl + .35), (HX + ox, HY + oy - .3, zl + .35), e1, e0)
    v.poly(SHADE, e0, e1, (HX + ox, HY + oy, zl - .14), (-ox, HY + oy, zl - .14))
    if v.iso:
        for (ya, za), (yb, zb) in (((HY + oy, zl), (mid, RIDGE + .06)), ((mid, RIDGE + .06), (-oy, zl))):
            v.end(WOOD, HX + ox, (ya, za - .02), (yb, zb - .02), (yb, zb - .24), (ya, za - .24))
    else:
        for p, q in ((r0, r1), (r1, r2), (r2, e1)):
            v.line(SHADE, p, q)
    dormer(v, 3.9, 3.1)
    v.box(4.2, .9, 4.85, 1.5, 3.7, 4.75, BRICK)                # chimney, a bit crooked
    v.box(4.26, .86, 4.94, 1.46, 4.75, 5.05, BRICK)
    v.box(4.2, .8, 5.0, 1.54, 5.05, 5.17, STONE, SNOW)
    for x in (4.42, 4.78):
        v.cylinder(x, 1.15, .1, 5.17, 5.42, (196, 110, 76))
    tower(v, -.8, 3.0, 1.0, 3.25)
    lantern(v, 3.06, HY + .1, 1.5)
    for i in range(6):
        v.ball((60, 112, 84), .42 + .03 * i, HY + .05, .3 + .38 * i, 5)
    for i in (0, 2, 4):
        v.ball(SNOW, .42 + .03 * i, HY + .05, .45 + .38 * i, 3)


def dormer(v, x, y):
    z = EAVES + (HY - y) * (RIDGE - EAVES) / (HY / 2)
    v.front(PLASTER, y, (x - .55, z - .1), (x + .55, z - .1), (x + .55, z + .55), (x, z + 1.25), (x - .55, z + .55))
    v.front(DARK, y, (x - .3, z), (x + .3, z), (x + .3, z + .5), (x, z + .78), (x - .3, z + .5))
    v.front(WARM, y, (x - .2, z + .07), (x + .2, z + .07), (x + .2, z + .47), (x, z + .66), (x - .2, z + .47))
    for s, c in ((1, (232, 234, 237)), (-1, SNOW)):
        v.poly(c, (x, y + .16, z + 1.36), (x + s * .76, y + .16, z + .44), (x + s * .76, y - .3, z + .44), (x, 1.9, z + 1.36))
    for s in (1, -1):
        v.line(WOOD, (x + s * .76, y + .16, z + .42), (x, y + .16, z + 1.34))


def tower(v, x, y, r, z):
    """round things look alike in both views: only the press of their circles changes"""
    v.cylinder(x, y, r, 0, z - .05, (168, 172, 184))
    v.cylinder(x, y, r + .1, z - .19, z + .01, DARK)
    for zw, c in ((z - .9, VIOLET), (z - 2.25, WARM)):
        v.shape(STONE2, x, y, zw, *oval(-2 if v.iso else 0, 13 if v.iso else 24, 9, 11))
        v.shape(c, x, y, zw, *oval(-2 if v.iso else 0, 13 if v.iso else 24, 6, 8))
    R = (r + .34) * 32
    k = R * v.flat
    brim = ((R, 1), (R * .6, k * .8), (0, k), (-R * .6, k * .8))
    v.disc(SHADE, x, y, r + .34, z)
    v.shape(SLATE, x, y, z, (-R, 1), (-R * .45, -30), (-3, -49), (9, -62), (12, -56), (R * .5, -28), *brim)
    v.shape(SNOW, x, y, z, (-R, 1), (-R * .6, k * .8), (0, k), (R * .6, k * .8), (R, 1), (R * .6, 4), (R * .2, 9), (-R * .3, 5), (-R * .7, 4))
    v.shape(SNOW, x, y, z, (-R * .5, -27), (-3, -49), (9, -62), (10, -47), (2, -34), (-8, -22))
    v.rect((70, 70, 84), x, y, z, 8, -72, 9, -62)              # weather vane: a crescent
    v.shape(GOLD, x, y, z, *oval(9, -75, 6, 6))
    v.shape(GROUND, x, y, z, *oval(12, -77, 5, 5))


def oval(u, w, a, b, n=20):
    from math import cos, pi, sin
    return [(u + a * cos(2 * pi * i / n), w + b * sin(2 * pi * i / n)) for i in range(n)]


# ------------------------------------------------------------------ things round the house
def fir(v, x, y, height, width):
    v.shadow(SHADE, x, y, width * .42)
    v.post(DARK, x, y, 0, .6, 7)
    h, r = height * 27, width * 16
    for i in range(4):
        a, t = r * (1 - .22 * i), -i * h * .22
        v.shape((46, 100, 82), x, y, .45, (-a, t), (a, t), (a * .2, t - h * .36), (-a * .2, t - h * .36))
        v.shape(SNOW, x, y, .45, (-a * .7, t - h * .1), (a * .5, t - h * .1), (a * .16, t - h * .36), (-a * .16, t - h * .36))


def lantern(v, x, y, z):
    v.rect((56, 54, 64), x, y, z, -3, -9, 3, 0)
    v.rect(WARM, x, y, z, -2, -7, 2, -2)


def fence(v):
    for z in (.35, .68):
        v.line(WOOD, (-4.9, -.6, z), (-4.9, 7.4, z), 3)
    for i in range(9):
        v.post(WOOD, -4.9, i - .6, 0, .9, 4)
        v.post(SNOW, -4.9, i - .6, .88, .96, 5)


def well(v, x=-3.9, y=2.9):
    v.shadow(SHADE, x, y, .75)
    v.cylinder(x, y, .58, 0, .62, STONE, (206, 210, 222))
    v.disc((60, 84, 120), x, y, .4, .62)
    for s in (-.5, .5):
        v.post(WOOD, x + s, y, .5, 1.75)
    v.line(DARK, (x - .55, y, 1.35), (x + .55, y, 1.35), 3)
    v.gable_roof(x - .75, x + .75, y, .5, 1.65, 2.2, SNOW, SHADE, WOOD)
    v.rect(PALE, x, y, 1, -4, -5, 4, 2)


def stone(v, x=-2.9, y=5.9):
    v.shadow(SHADE, x, y, .5)
    v.shape(STONE2, x, y, 0, (-13, 0), (13, 0), (10, -36), (2, -44), (-9, -38))
    v.shape(MAGIC, x, y, 0, *oval(0, -23, 5, 5))
    v.shape(STONE2, x, y, 0, *oval(0, -23, 3, 3))
    v.rect(MAGIC, x, y, 0, -1, -32, 0, -12)
    v.shape(SNOW, x, y, 0, (11, -35), (2, -46), (-10, -38), (-2, -38))
    for a, b, s in ((.75, .1, 5), (1.1, -.25, 4), (.95, .5, 3)):
        v.rect((236, 240, 246), x + a, y + b, 0, -1, -s - 2, 1, 0)
        v.shape(MAGIC, x + a, y + b, 0, *oval(0, -s - 2, s, 3))


def wood(v):
    """against the end wall: in the view from above the house would hide it, so there it stands beside the corner"""
    if v.iso:
        v.box(HX + .06, .25, HX + .55, 2.3, 0, .85, PALE, SNOW)
    else:
        v.box(HX + .12, 2.9, HX + 1.5, 3.4, 0, .85, PALE, SNOW)


def block(v, x=7.1, y=2.9):
    v.shadow(SHADE, x, y, .42)
    v.cylinder(x, y, .33, 0, .42, WOOD, PALE)
    v.shape(WOOD, x, y, .42, (-1, 1), (12, -18), (15, -16), (2, 3))
    v.rect((170, 178, 190), x, y, .42, -5, -6, 4, 0)
    v.cylinder(x + .75, y + .35, .13, 0, .25, PALE)


def fox(v, x=6.2, y=4.3):
    v.shadow(SHADE, x, y, .4)
    for o in (oval(0, -7, 8, 7), oval(4, -21, 7, 6), [(-2, -24), (-1, -32), (3, -26)], [(5, -26), (9, -32), (10, -23)], oval(-12, -5, 8, 4)):
        v.shape(FOX, x, y, 0, *o)
    v.shape((250, 244, 236), x, y, 0, *oval(3, -11, 4, 5))


def scarecrow(v, x=4.95, y=5.55):
    v.shadow(SHADE, x, y, .35)
    v.post(WOOD, x, y, 0, 1.5)
    v.line(WOOD, (x - .55, y, 1.15), (x + .55, y, 1.15), 3)
    v.rect((70, 92, 140), x, y, 1.2, -8, 0, 8, 17)
    v.shape((236, 210, 154), x, y, 1.2, *oval(0, -7, 6, 6))
    v.shape(SLATE2, x, y, 1.2, (-11, -11), (11, -11), (4, -17), (6, -29), (-5, -17))
    v.rect(RED, x, y, 1.2, -7, -1, 7, 3)


def lamp(v, x=3.7, y=6.6):
    v.shadow(SHADE, x, y, .28)
    v.post(IRON, x, y, 0, 1.8)
    lantern(v, x, y, 1.75)
    v.post(SNOW, x, y, 2.06, 2.14, 7)


def garden(v, x0=5.2, y0=5.9, x1=8.1, y1=8.2):
    v.shadow(SHADE, (x0 + x1) / 2 - .1, y1 - .3, 1.5)
    v.box(x0, y0, x1, y1, 0, .2, WOOD, (110, 78, 60))
    v.poly(SNOW, (x0, y0, .2), (x1, y0, .2), (x1, y0 + .25, .2), (x0, y0 + .25, .2))
    v.poly(SNOW, (x0, y0, .2), (x0 + .25, y0, .2), (x0 + .25, y1, .2), (x0, y1, .2))
    for i in range(5):
        v.ball((150, 196, 150), x0 + .5 + i * .52, y0 + .65, .34, 6, .8)
        v.ball(SNOW, x0 + .5 + i * .52, y0 + .62, .46, 3, .8)
    for i in range(6):
        v.ball((64, 128, 92), x0 + .45 + i * .43, y0 + 1.3, .4, 4, 1.5)
    for i in range(5):
        v.ball((190, 150, 220), x0 + .5 + i * .52, y0 + 1.92, .34, 6, .8)
        v.ball(MAGIC, x0 + .5 + i * .52, y0 + 1.92, .44, 3)


def sledge(v, x=7.5, y=9.9):
    v.shadow(SHADE, x, y, .8)
    v.box(x - .7, y - .25, x + .7, y + .25, .25, .33, PALE)
    v.line(RED, (x - .9, y + .25, .05), (x + .8, y + .25, .05), 3)
    v.box(x - .45, y - .2, x + .5, y + .2, .33, .7, (150, 110, 70))
    v.ball(GOLD, x, y, .75, 4)


def wall(v, x0, x1):
    v.box(x0, WALL_Y - .35, x1, WALL_Y, 0, .62, STONE, SNOW)


def gate(v):
    """an English lych gate: stone feet, oak posts, a steep little roof of snow, an owl on it"""
    y = WALL_Y
    for x in (4.55, 6.05):
        for b in (y - .75, y - .05):
            v.box(x, b - .2, x + .2, b, 0, 1.95, WOOD)
        v.box(x - .06, y - .9, x + .28, y + .02, 0, .5, STONE)
    v.box(4.4, y - .2, 6.4, y - .02, 1.9, 2.05, DARK)
    lantern(v, 5.4, y - .1, 1.62)
    v.gable_roof(4.2, 6.6, y - .45, .72, 2.05, 3.0, SNOW, SHADE, WOOD)
    v.shape((190, 186, 196), 4.75, y - .45, 2.95, *oval(0, -7, 6, 7))
    v.shape((246, 242, 236), 4.75, y - .45, 2.95, *oval(0, -7, 5, 6))
    for u in (-3, 2):
        v.rect(DARK, 4.75, y - .45, 2.95, u, -11, u + 1, -10)


def letter_box(v, x=7.3, y=12.3):
    v.shadow(SHADE, x, y, .4)
    v.cylinder(x, y, .32, 0, .25, (50, 44, 48))
    v.cylinder(x, y, .29, .25, 1.35, (206, 40, 44))
    v.disc(SNOW, x, y, .37, 1.4)
    v.rect((50, 30, 34), x, y, 1.05, -6, 5, 6, 7)
