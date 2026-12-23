"""Battlemap Forge - the 3D props themselves.

Each builder makes one prop out of kit.py parts. MODELS maps the key the app
uses (`chest`, or `barrel#5` for the sixth form of a family) to a builder and
the width in squares its picture has to cover.
"""
import math
import random

from kit import (TAU, boards, box, cloth, cyl, flame, glow, group, lathe, lump,
                 metal, plain, prism, ring, rock, rod, sheet, stone, wood)

OAK, PINE, EBONY = '#6e4c28', '#a87d48', '#3b2a20'
IRON, STEEL, GOLD, BRASS = '#4b4c4f', '#9ba0a5', '#c99a2e', '#b0823a'
STONE, STONE_D, STONE_L = '#736d61', '#524d45', '#857e6e'

MODELS = {}


def model(key, span):
    def wrap(fn):
        MODELS[key] = (span, fn)
        return fn
    return wrap


def family(key, axes, build):
    """Same variant order as defFamily in js/props.js: first axis outermost."""
    combos = [()]
    for ax in axes:
        combos = [c + (v,) for c in combos for v in ax]
    for i, c in enumerate(combos):
        MODELS[f'{key}#{i}'] = (build(*c)[0], build(*c)[1])


# ------------------------------------------------------------------- tables

def table(col, form):
    span = {'round': 1.45, 'long': 2.2, 'square': 1.15}[form]

    def go():
        if form == 'round':
            n, r = 7, 0.62
            each = 2 * r / n
            for i in range(n):
                a, b = -r + each * i + 0.006, -r + each * (i + 1) - 0.006
                top = [(math.sqrt(max(0, r * r - y * y)), y) for y in [a + (b - a) * k / 8 for k in range(9)]]
                prism(top + [(-x, y) for x, y in reversed(top)], 0.42, 0.06, wood(col, 'x'), 0.012)
            lathe([(r - 0.012, 0.415), (r + 0.022, 0.415), (r + 0.022, 0.475), (r - 0.012, 0.475)], metal(IRON), seg=80)
            cyl(0, 0, 0, 0.09, 0.42, wood(col, 'z'))
            for a in range(4):
                rod((0, 0, 0.12), (0.4 * math.cos(a * TAU / 4), 0.4 * math.sin(a * TAU / 4), 0.03), 0.045, wood(col, 'x'))
            return
        w, d = (2.0, 0.9) if form == 'long' else (0.96, 0.96)
        boards(0, 0, 0.42, w - 0.2, d, 0.06, 5, col, 'x', seed=3)
        for s in (-1, 1):                                   # breadboard ends, pegged
            box(s * (w / 2 - 0.055), 0, 0.42, 0.1, d + 0.02, 0.068, wood(col, 'y'), 0.016)
            for k in (-0.3, 0, 0.3):
                cyl(s * (w / 2 - 0.055), k * d, 0.48, 0.014, 0.014, wood(EBONY, 'z'), seg=12)
            for t in (-1, 1):
                box(s * (w / 2 - 0.14), t * (d / 2 - 0.12), 0, 0.09, 0.09, 0.42, wood(col, 'z'))
    return span, go


family('table', [(OAK, PINE, EBONY), ('round', 'long', 'square')], table)


def seat(col, form):
    span = {'chair': 0.85, 'stool': 0.55, 'bench': 1.65}[form]

    def go():
        if form == 'stool':
            lathe([(0, 0.32), (0.13, 0.325), (0.19, 0.345), (0.21, 0.335), (0.21, 0.29), (0, 0.29)], wood(col, 'x'))
            for a in range(3):
                t = a * TAU / 3 + 0.5
                rod((0.1 * math.cos(t), 0.1 * math.sin(t), 0.3), (0.22 * math.cos(t), 0.22 * math.sin(t), 0), 0.025, wood(col, 'z'))
            return
        if form == 'bench':
            boards(0, 0, 0.3, 1.5, 0.38, 0.06, 2, col, 'x', gap=0.016, seed=5, bevel=0.016)
            for s in (-1, 1):
                box(s * 0.58, 0, 0, 0.07, 0.32, 0.3, wood(col, 'z'))
                box(s * 0.58, 0, 0.35, 0.05, 0.3, 0.018, wood(EBONY, 'y'), 0.006)
            return
        boards(0, -0.01, 0.33, 0.48, 0.46, 0.05, 4, col, 'y', gap=0.014, seed=2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(sx * 0.21, sy * 0.2, 0, 0.055, 0.055, 0.34, wood(col, 'z'))
            # the back leans out, so its slats can be read from above
            rod((sx * 0.22, 0.2, 0.34), (sx * 0.235, 0.31, 0.78), 0.032, wood(col, 'z'))
            lump(sx * 0.235, 0.312, 0.79, 0.04, 0.04, 0.045, wood(col, 'x'), 0)
        for z, y in ((0.5, 0.245), (0.62, 0.275)):
            box(0, y, z, 0.42, 0.035, 0.05, wood(col, 'x'), rot=(-0.25, 0, 0))
        box(0, 0.305, 0.72, 0.44, 0.045, 0.08, wood(col, 'x'), rot=(-0.25, 0, 0))
    return span, go


family('seat', [(OAK, PINE, EBONY), ('chair', 'stool', 'bench')], seat)


# --------------------------------------------------------- barrels and crates

def staves(col, band, h=0.7, r=0.3, belly=0.07, n=14, lid=True, keep=None, seed=1):
    """A barrel from real staves, so the seams are gaps rather than lines."""
    rnd = random.Random(seed)
    m = wood(col, 'z')
    rad = lambda t: r + belly * (1 - (2 * t - 1) ** 2)
    import bmesh
    from kit import _obj
    for i in range(n):
        if keep and i not in keep:
            continue
        top = keep[i] if keep else 1.0
        bm = bmesh.new()
        a0, a1 = TAU * i / n + 0.018, TAU * (i + 1) / n - 0.018
        rows = []
        for k in range(9):
            t = k / 8 * top
            row = []
            for q in range(4):
                a = a0 + (a1 - a0) * q / 3
                jag = rnd.uniform(-0.05, 0.05) if (keep and k == 8 and top < 1) else 0
                for rr in (rad(t), rad(t) - 0.035):
                    row.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), h * t + jag)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for q in range(3):
                bm.faces.new((a[q * 2], a[q * 2 + 2], b[q * 2 + 2], b[q * 2]))
                bm.faces.new((a[q * 2 + 1], b[q * 2 + 1], b[q * 2 + 3], a[q * 2 + 3]))
            bm.faces.new((a[0], b[0], b[1], a[1]))
            bm.faces.new((a[6], a[7], b[7], b[6]))
        for row, flip in ((rows[0], 1), (rows[-1], 0)):
            for q in range(3):
                bm.faces.new((row[q * 2], row[q * 2 + 2], row[q * 2 + 3], row[q * 2 + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        _obj(bm, m, bevel=0.007)
    bm_ = metal(band)
    for t in ((0.06, 0.28, 0.72, 0.94) if not keep else (0.08,)):
        rr = rad(t)
        lathe([(rr - 0.01, h * t - 0.028), (rr + 0.014, h * t - 0.028), (rr + 0.014, h * t + 0.028), (rr - 0.01, h * t + 0.028)], bm_, seg=64)
    if lid:
        for z in (h * 0.95, h * 0.03):
            ri, k = r - 0.03, 5
            for i in range(k):
                a, b = -ri + 2 * ri * i / k + 0.005, -ri + 2 * ri * (i + 1) / k - 0.005
                e = [(math.sqrt(max(0, ri * ri - y * y)), y) for y in [a + (b - a) * j / 6 for j in range(7)]]
                prism(e + [(-x, y) for x, y in reversed(e)], z - 0.03, 0.03, wood(col, 'x'), 0.006)


def barrel(w, form):
    col, band = w
    span = {'shut': 0.85, 'open': 0.85, 'side': 0.95, 'broken': 1.2}[form]

    def go():
        if form == 'shut':
            staves(col, band)
            cyl(0.12, 0.06, 0.66, 0.028, 0.03, wood(EBONY, 'z'), seg=16)
        elif form == 'open':
            staves(col, band, lid=False)
            cyl(0, 0, 0.02, 0.31, 0.47, plain('#22343c', 0.7), bevel=0)
            ring(0.05, 0.04, 0.49, 0.1, 0.005, plain('#3f5964', 0.7))
            ring(0.05, 0.04, 0.49, 0.17, 0.004, plain('#34505b', 0.7))
        elif form == 'side':
            group(lambda: staves(col, band, h=0.88), (-0.44, 0, 0.37), (0, math.pi / 2, 0))
            for s in (-1, 1):
                prism([(-0.36, s * 0.24), (0.36, s * 0.24), (0.36, s * 0.37), (-0.36, s * 0.37)], 0, 0.1, wood(EBONY, 'x'))
        else:
            staves(col, band, h=0.6, lid=False, seed=4,
                   keep={0: .55, 1: .8, 2: .7, 3: .35, 5: .2, 8: .3, 9: .6, 10: .9, 11: .65, 12: .75, 13: .45})
            cyl(0, 0, 0.0, 0.27, 0.03, wood(col, 'x'))
            for i, (x, y, a) in enumerate(((0.42, -0.2, 0.5), (0.3, -0.42, 1.4), (-0.36, -0.34, 2.4), (0.05, -0.05, 0.9), (-0.42, 0.3, 0.2))):
                box(x, y, 0.02, 0.3 - i * 0.03, 0.1, 0.03, wood(col, 'x'), rot=(0.08, 0.05, a))
            ring(0.2, -0.3, 0.035, 0.27, 0.014, metal(band), rot=(0.06, 0.08, 0), flat=1.4)
    return span, go


family('barrel', [((OAK, IRON), (PINE, IRON), (EBONY, BRASS)), ('shut', 'open', 'side', 'broken')], barrel)


def crate_body(col, iron, s=0.72, h=0.58, lid=True, sides=True):
    dark = {PINE: OAK, OAK: '#4e321b'}.get(col, EBONY)
    if sides:
        for k in range(4):
            def wall():
                for j in range(3):
                    box(0, s / 2 - 0.03, 0.02 + j * (h - 0.04) / 3, s - 0.04, 0.035, (h - 0.04) / 3 - 0.014, wood(col, 'x'), 0.008)
            group(wall, rot=(0, 0, k * TAU / 4))
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(sx * (s / 2 - 0.03), sy * (s / 2 - 0.03), 0, 0.085, 0.085, h, metal(iron) if iron else wood(dark, 'z'))
    box(0, 0, 0.01, s - 0.06, s - 0.06, 0.03, wood(col, 'x'))
    for sy in (-1, 1):                                       # rails round the rim
        box(0, sy * (s / 2 - 0.035), h - 0.02, s, 0.075, 0.05, wood(dark, 'x'), 0.012)
        box(sy * (s / 2 - 0.035), 0, h - 0.02, 0.075, s - 0.15, 0.05, wood(dark, 'y'), 0.012)
    if lid:
        boards(0, 0, h - 0.04, s - 0.12, s - 0.12, 0.035, 5, col, 'x', gap=0.014, seed=7, bevel=0.008)
        L = (s - 0.15) * math.sqrt(2) - 0.05
        box(0, 0, h - 0.01, L, 0.075, 0.035, wood(dark, 'x'), 0.01, rot=(0, 0, math.pi / 4))
    if iron:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(sx * (s / 2 - 0.075), sy * (s / 2 - 0.075), h + 0.024, 0.17, 0.17, 0.014, metal(iron), 0.006)
                for q in ((0.045, 0.045), (-0.045, -0.045)):
                    lump(sx * (s / 2 - 0.075) + q[0], sy * (s / 2 - 0.075) + q[1], h + 0.04, 0.016, 0.016, 0.012, metal(STEEL), 0)


def crate(w, form):
    col, iron = w
    span = {'shut': 0.85, 'open': 0.95, 'tipped': 1.3, 'broken': 1.35}[form]

    def straw(x, y, z, r, n, seed):
        rnd = random.Random(seed)
        for _ in range(n):
            a, px, py = rnd.uniform(0, TAU), rnd.uniform(-r, r), rnd.uniform(-r, r)
            L = rnd.uniform(0.06, 0.13)
            rod((x + px, y + py, z + rnd.uniform(0, .04)), (x + px + L * math.cos(a), y + py + L * math.sin(a), z + rnd.uniform(0, .05)),
                0.006, plain(rnd.choice(('#c7a552', '#a98636', '#dcc177')), 0.9), seg=6)

    def go():
        if form == 'shut':
            crate_body(col, iron)
        elif form == 'open':
            crate_body(col, iron, lid=False)
            box(0, 0, 0.1, 0.56, 0.56, 0.2, plain('#6b5220', 0.95))
            straw(0, 0, 0.3, 0.2, 150, 2)
            for i, (x, y) in enumerate(((-0.1, 0.1), (0.13, 0.06), (0.02, -0.14))):
                lathe([(0, 0), (.06, 0), (.085, .05), (.07, .11), (.03, .14), (.035, .17), (.02, .17), (.018, .1)],
                      stone(('#a3603f', '#5f7a6b', '#8a6a3f')[i]), loc=(x, y, 0.29), rot=(0.3 - i * .25, 0.25 * i, 0))
        elif form == 'tipped':
            group(lambda: crate_body(col, iron, lid=False), (-0.36, 0, 0.36), (0, math.pi / 2 - 0.12, 0))
            boards(0.42, 0.02, 0.0, 0.3, 0.6, 0.03, 4, col, 'y', seed=4, jitter=0.04)
            straw(0.33, 0, 0.03, 0.2, 60, 5)
        else:
            box(0, 0, 0.0, 0.66, 0.6, 0.03, wood(EBONY, 'x'))
            rnd = random.Random(11)
            for i in range(5):
                box(rnd.uniform(-.06, .06), -0.27 + i * 0.13, 0.04 + 0.03 * (i % 2), rnd.uniform(.5, .74), 0.11, 0.03, wood(col, 'x'),
                    rot=(rnd.uniform(-.1, .1), rnd.uniform(-.12, .12), rnd.uniform(-.2, .2)))
            for x, y, a, L in ((.44, .3, .7, .36), (-.42, -.36, 2.2, .3), (.4, -.36, 1.3, .26), (-.45, .28, 1.0, .32)):
                box(x, y, 0.0, L, 0.09, 0.03, wood(col, 'x'), rot=(0, 0.06, a))
            for sx, sy, h in ((-1, 1, .34), (1, 1, .2), (-1, -1, .27)):
                box(sx * .3, sy * .27, 0, .08, .08, h, metal(iron) if iron else wood(EBONY, 'z'), rot=(.12 * sy, .15 * sx, 0))
            straw(0, 0, 0.08, 0.3, 50, 8)
    return span, go


family('crate', [((PINE, None), (OAK, None), ('#6b543a', IRON)), ('shut', 'open', 'tipped', 'broken')], crate)


# ---------------------------------------------------------------- furniture

@model('bed', 2.2)
def bed():
    w, h = 1.06, 1.92
    for s in (-1, 1):
        box(s * (w / 2 - .03), 0, .12, .07, h - .1, .14, wood(OAK, 'y'))
        for t in (-1, 1):
            box(s * (w / 2 - .02), t * (h / 2 - .04), 0, .1, .1, .5 if t > 0 else .38, wood(OAK, 'z'))
            lump(s * (w / 2 - .02), t * (h / 2 - .04), .53 if t > 0 else .41, .055, .055, .05, wood(OAK, 'x'), 0)
    box(0, h / 2 - .035, .12, w - .1, .06, .4, wood(OAK, 'x'))
    box(0, -h / 2 + .035, .12, w - .1, .06, .24, wood(OAK, 'x'))
    lump(0, 0, .22, .475, .9, .12, cloth('#cbbd9c'), .03, 2)
    box(0, 0, .16, .93, 1.76, .16, cloth('#cbbd9c'), .05)
    lump(-.2, .68, .37, .23, .16, .085, cloth('#ece5d2'), .18, 2.2, 3)
    lump(.22, .67, .37, .23, .16, .085, cloth('#ece5d2'), .18, 2.2, 5, rot=(0, 0, -.12))

    def fold(x, y):
        from mathutils import Vector, noise
        n = noise.noise(Vector((x * 3.5, y * 1.6, 2))) * .06 + noise.noise(Vector((x * 8 + y * 5, y * 3, 5))) * .022
        return n - max(0, abs(x) - .42) ** 1.2 * 1.6
    sheet(1.03, 1.2, .355, cloth('#7b3236'), fn=fold, loc=(0, -.28))
    lump(0, .31, .385, .5, .085, .045, cloth('#d9ceb2'), .15, 3, 8)
    for s in (-1, 1):
        sheet(1.03, .035, .362, cloth('#c39a3a'), ny=4, fn=lambda x, y, s=s: fold(x, y - .28 + .28 + (-.4 if s < 0 else -.5)) + .012, loc=(0, -.68 if s < 0 else -.78))


@model('bookshelf', 1.75)
def bookshelf():
    w, d, h = 1.52, .56, 1.2
    box(0, d / 2 - .03, 0, w, .05, h, wood(OAK, 'z'))
    for s in (-1, 1):
        box(s * (w / 2 - .035), 0, 0, .07, d, h, wood(OAK, 'y'))
    box(0, d / 2 - .06, h - .03, w + .06, .15, .05, wood(OAK, 'x'), .018)
    boards(0, -.02, h - .35, w - .12, d - .1, .04, 2, OAK, 'x')
    box(0, -d / 2 + .02, h - .34, w - .1, .045, .06, wood(OAK, 'x'))
    rnd = random.Random(6)
    cols = ('#7d2f2f', '#2f4f7d', '#2f6b48', '#8a6a2a', '#51336f', '#6b4a2b', '#8f8468')
    x = -w / 2 + .1
    while x < w / 2 - .13:
        t = rnd.uniform(.045, .085)
        if rnd.random() < .09:
            x += .09
            continue
        c, bd, bh, y = rnd.choice(cols), rnd.uniform(.28, .37), rnd.uniform(.2, .3), rnd.uniform(-.05, .01)
        tilt = rnd.uniform(-.05, .05)
        z = h - .3
        box(x + t / 2, y + .012, z, t - .03, bd - .03, bh - .012, plain('#cdbf98', .9), .002, rot=(0, tilt, 0))
        for s in (-1, 1):
            box(x + t / 2 + s * (t / 2 - .009), y, z, .018, bd, bh, cloth(c), .003, rot=(0, tilt, 0))
        box(x + t / 2, y - bd / 2, z, t, .05, bh, cloth(c), .008, rot=(0, tilt, 0))
        x += t + .006


def candle(x, y, z, h, r=.035):
    lathe([(0, h * .93), (r * .5, h * .93), (r * .85, h), (r, h * .95), (r * 1.05, h * .3), (r * 1.4, 0), (0, 0)], plain('#eadfbf', .6), loc=(x, y, z), seg=24)
    lump(x, y, z + h + .02, r * .55, r * .55, .035, glow('#ffc24a'), .1, sub=3)
    lump(x, y, z + h + .045, r * .28, r * .28, .02, glow('#fff3c8'), .1, sub=2)


@model('desk', 1.6)
def desk():
    boards(0, 0, .46, 1.32, .76, .055, 4, OAK, 'x', seed=9)
    for s in (-1, 1):
        box(s * .68, 0, .46, .06, .78, .06, wood(OAK, 'y'))
        box(s * .5, .02, 0, .32, .66, .46, wood(OAK, 'z'))
    box(-.14, 0, .517, .56, .4, .006, cloth('#3f5a44'), .002)
    box(-.17, .0, .525, .25, .32, .008, plain('#e6dab8', .9), .002, rot=(0, 0, .12))
    box(.02, .02, .528, .22, .3, .008, plain('#d8c999', .9), .002, rot=(0, 0, -.2))
    for i in range(6):
        box(-.165 - i * .003, .1 - i * .036, .5335, .17 if i % 3 else .13, .008, .001, plain('#4a3c2a', .9), 0, rot=(0, 0, .12))
    lathe([(0, 0), (.055, 0), (.06, .03), (.035, .06), (.035, .075), (.02, .075), (.018, .03)], plain('#1a1c26', .15), loc=(.32, .12, .516))
    rod((.32, .12, .56), (.48, .24, .7), .006, plain('#e8e4da'))
    lump(.45, .22, .67, .085, .022, .008, plain('#ece8dd', .8), .1, rot=(0, -.6, .65))
    for i, (c, a) in enumerate((('#7d2f2f', .1), ('#2f4f7d', -.15))):
        box(.5, -.16, .517 + i * .06, .2, .26, .055, cloth(c), .008, rot=(0, 0, a))
    candle(-.55, .2, .517, .1)


@model('bar_counter', 3.2)
def bar_counter():
    box(0, -.03, 0, 2.84, .62, .72, wood(EBONY, 'z'))
    boards(0, .03, .72, 2.9, .62, .06, 4, '#7d522c', 'x', seed=12)
    box(0, -.35, .71, 3.0, .13, .09, wood(OAK, 'x'), .03)
    for s in (-1, 1):
        box(s * 1.46, .03, .72, .08, .68, .07, wood(OAK, 'y'), .02)
    def mug(x, y, a):
        def go():
            lathe([(0, .02), (.055, .02), (.06, .14), (.075, .14), (.075, 0), (0, 0)], wood(PINE, 'z'), seg=24)
            cyl(0, 0, .02, .056, .095, plain('#d9a441', .3), bevel=0)
            for i in range(7):
                lump(.03 * math.cos(i), .03 * math.sin(i), .125, .024, .024, .014, plain('#f6ecd2', .9), .1, sub=2)
            ring(.095, 0, .07, .04, .011, metal(IRON), rot=(math.pi / 2, 0, 0))
            ring(0, 0, .11, .075, .007, metal(IRON))
        group(go, (x, y, .78), (0, 0, a), 1.15)
    mug(-1.05, .05, .4), mug(-.82, -.12, 2.2), mug(.55, .1, -.7)
    lathe([(0, 0), (.14, 0), (.17, .035), (.16, .035), (.13, .015), (0, .015)], metal('#8a8f96'), loc=(-.2, .02, .78))
    lump(-.23, .04, .83, .085, .06, .05, cloth('#b07a3a'), .15, seed=2)
    prism([(-.06, -.05), (.07, -.02), (-.04, .07)], 0, .05, plain('#e4bb4c', .6), loc=(-.13, -.03, .797))
    for i, c in enumerate(('#2f5b3a', '#6b2a2a', '#35506b')):
        lathe([(0, 0), (.05, 0), (.052, .16), (.02, .22), (.02, .28), (0, .28)], plain(c, .12), loc=(1.0 + i * .15, .16 - i * .06, .78))
        cyl(1.0 + i * .15, .16 - i * .06, 1.05, .016, .03, wood(PINE, 'z'), seg=12)


@model('fireplace', 2.15)
def fireplace():
    # In plan: a chimney breast against the wall (+Y) with its flue open on top, a
    # mantel along the front of it, and a hearth of flagstones out on the floor.
    rnd = random.Random(2)
    m = [stone(c, scale=6) for c in (STONE_D, STONE, '#696254')]
    top = [stone(c, scale=6) for c in (STONE, STONE_L, '#7a7365')]
    def block(x0, x1, y0, y1, z, h, mats, bev=.02):
        box((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0 - .014, y1 - y0 - .014, h + rnd.uniform(-.012, .012), rnd.choice(mats), bev)
    def course(x0, x1, y0, y1, z, h, n, mats):
        cut = [x0] + [x0 + (x1 - x0) * (i + rnd.uniform(-.16, .16)) / n for i in range(1, n)] + [x1]
        for a, b in zip(cut, cut[1:]):
            block(a, b, y0, y1, z, h, mats)
    # chimney: rings stepping in and up to the flue, mitred at the corners, which is
    # what tells a stack seen from above apart from a wall seen from the front
    cx, cy = 0, .31
    def rim(w, d, t, z, h, mats, split):
        for sx, sy, half, off in ((1, 0, d, w), (-1, 0, d, w), (0, 1, w, d), (0, -1, w, d)):
            n = split if sy else 1
            for i in range(n):
                a, b = i / n * 2 - 1, (i + 1) / n * 2 - 1
                g = .006
                P = lambda k, r: (cx + sx * (off - r) + (k * (half - r) if sy else 0), cy + sy * (off - r) + (k * (half - r) if sx else 0))
                q = [P(a, 0), P(b, 0), P(b, t), P(a, t)]
                mx, my = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
                q = [(x + math.copysign(g, mx - x), y + math.copysign(g, my - y)) for x, y in q]
                if sum(q[k][0] * q[(k + 1) % 4][1] - q[(k + 1) % 4][0] * q[k][1] for k in range(4)) < 0:
                    q.reverse()
                prism(q, z, h + rnd.uniform(-.008, .008), rnd.choice(mats), .014)
    box(cx, cy, 0, 1.3, .4, 1.0, m[0], .01)
    rim(.68, .225, .1, 0, 1.12, m, 4)
    rim(.57, .165, .085, 1.0, .42, top, 3)
    box(cx, cy, 1.0, .96, .16, .05, plain('#0a0807', 1), 0)
    for i in range(9):
        rock(rnd.uniform(-.36, .36), cy + rnd.uniform(-.04, .04), 1.05, .014, glow('#a8330a', .5), i)
    # shoulders stepping out either side of the breast
    for s in (-1, 1):
        course(min(s * .69, s * .9), max(s * .69, s * .9), .2, .52, 0, .8, 1, m)
    # the hearth: flagstones with the outer corners cut off, inside a raised kerb
    edge = lambda y: .9 if y > -.22 else .9 - (-.22 - y) * 1.15
    box(0, -.2, 0, 1.0, .56, .02, plain('#2a2622', 1), 0)
    for y0, y1, n in ((-.14, .1, 5), (-.33, -.14, 4), (-.5, -.33, 3)):
        w0, w1 = edge(y0), edge(y1)
        for i in range(n):
            a, b = i / n * 2 - 1, (i + 1) / n * 2 - 1
            g = .009
            prism([(a * w0 + g, y0 + g), (b * w0 - g, y0 + g), (b * w1 - g, y1 - g), (a * w1 + g, y1 - g)], 0, .06 + rnd.uniform(-.006, .006), rnd.choice(top), .012)
    # soot, and the fire drawn out to the mouth of the firebox
    lump(0, -.03, .055, .42, .14, .02, plain('#1c1816', 1), .3, 3, 4)
    for s in (-1, 1):
        rod((s * .3, .04, .13), (s * .3, -.17, .13), .018, metal(IRON)), lump(s * .3, -.18, .15, .032, .032, .04, metal(IRON), 0)
    for a, b in (((-.4, -.02, .13), (.38, .0, .13)), ((-.36, -.11, .13), (.4, -.09, .14)), ((-.2, -.13, .21), (.24, .0, .22))):
        rod(a, b, .045, wood('#33231a', 'x'))
    for i in range(34):
        rock(rnd.gauss(0, .17), rnd.uniform(-.13, .04), .09, .028, glow(rnd.choice(('#ff5a12', '#b32c06', '#ff8a2b'))), i)
    flame(-.12, -.04, .2, .1, .22, 3), flame(.1, -.05, .2, .12, .26, 5), flame(.01, -.02, .22, .08, .2, 8)
    # mantel: one long beam over the front, with the things people leave on it
    box(0, .08, .86, 1.62, .15, .09, wood(OAK, 'x'), .018)
    candle(-.68, .08, .95, .12), candle(.7, .09, .95, .08), candle(.61, .06, .95, .05)
    # a poker left on the stones, and a few logs by the side
    rod((.5, -.36, .08), (.72, -.02, .08), .011, metal(IRON)), ring(.735, .005, .08, .026, .009, metal(IRON))
    for i, (x, y, z) in enumerate(((-.78, -.02, .1), (-.69, -.03, .1), (-.735, -.02, .17))):
        rod((x, y - .1, z), (x + .01, y + .1, z), .042, wood('#5b4127', 'y'))


@model('weapon_rack', 1.45)
def weapon_rack():
    box(0, .1, 0, 1.24, .1, .1, wood(OAK, 'x')), box(0, -.12, 0, 1.24, .1, .1, wood(OAK, 'x'))
    for s in (-1, 1):
        box(s * .58, 0, 0, .09, .42, .08, wood(OAK, 'y'))
        box(s * .58, .1, 0, .08, .08, .7, wood(OAK, 'z'))
    box(0, .1, .62, 1.24, .08, .08, wood(OAK, 'x'))
    st, da = metal(STEEL, .9, .3), wood(EBONY, 'y')
    # weapons lean well back so their shape reads from overhead
    def lean(x, fn):
        group(fn, (x, -.2, .12), (math.radians(-52), 0, 0))
    def sword():
        prism([(-.035, .2), (.035, .2), (.03, .72), (0, .82), (-.03, .72)], -.01, .02, st, .008)
        box(0, .19, -.02, .19, .035, .04, metal(GOLD))
        rod((0, .04, 0), (0, .18, 0), .02, cloth('#5a2a22')), lump(0, .02, 0, .035, .035, .035, metal(GOLD), 0)
    def axe():
        rod((0, 0, 0), (0, .78, 0), .022, da)
        prism([(.0, .58), (.09, .52), (.17, .5), (.2, .63), (.17, .76), (.09, .74), (0, .69)], -.018, .036, st, .012)
        prism([(0, .6), (-.1, .635), (0, .67)], -.015, .03, st)
    def mace():
        rod((0, 0, 0), (0, .62, 0), .022, da)
        lump(0, .68, 0, .075, .085, .075, metal(IRON), 0)
        for i in range(6):
            a = i * TAU / 6
            rod((0, .68, 0), (.12 * math.cos(a), .68, .12 * math.sin(a)), .024, st, .003)
    # rotate from lying (+Y) to leaning back
    for x, f in ((-.42, sword), (-.17, axe), (.13, mace), (.4, sword)):
        group(f, (x, -.24, .14), (math.radians(38), 0, 0))


@model('throne', 1.35)
def throne():
    m, g = stone(STONE), metal(GOLD)
    box(0, -.02, 0, .92, .96, .1, stone(STONE_D), .03)
    box(0, -.02, .1, .8, .8, .28, m, .03)
    lump(0, -.08, .4, .27, .3, .07, cloth('#8c2530'), .05)
    for s in (-1, 1):
        box(s * .34, -.05, .38, .14, .7, .2, m, .03)
        lump(s * .34, -.38, .6, .075, .075, .06, g, 0)
        box(s * .34, -.02, .57, .09, .5, .025, cloth('#8c2530'), .01)
    box(0, .38, .1, .84, .16, 1.0, m, .03, taper=.92)
    prism([(-.4, .32), (.4, .32), (.4, .46), (.2, .5), (0, .56), (-.2, .5), (-.4, .46)], 1.04, .07, m, .02)
    for x in (-.32, 0, .32):
        lump(x, .41 + (.05 if x == 0 else 0), 1.14, .06, .06, .06, g, 0)
    box(0, .285, .5, .5, .04, .5, cloth('#8c2530'), .015)


# ----------------------------------------------------------------- dressing

@model('chest', 1.0)
def chest():
    w, d = .8, .54
    box(0, 0, 0, w - .03, d - .03, .26, wood(OAK, 'x'))
    # a barrel lid of separate slats
    n = 7
    for i in range(n):
        a = math.pi * (i + .5) / n
        y, z = math.cos(a) * d * .49, .27 + math.sin(a) * .17
        t = math.atan2(math.sin(a) * d * .49, math.cos(a) * .17)
        box(0, y, z - .02, w - .02, .115, .04, wood(OAK, 'x'), .01, rot=(math.atan2(-math.cos(a) * .17, math.sin(a) * d * .49), 0, 0))
    for x, mw in ((-.34, .085), (-.12, .05), (.12, .05), (.34, .085)):
        for i in range(14):
            a = math.pi * (i + .5) / 14
            y, z = math.cos(a) * (d * .5 + .015), .275 + math.sin(a) * .195
            box(x, y, z - .01, mw, .075, .02, metal(IRON), .005, rot=(math.atan2(-math.cos(a) * .18, math.sin(a) * d * .5), 0, 0))
            if i % 3 == 1 and mw > .06:
                lump(x, y, z + .014, .014, .014, .012, metal(STEEL), 0, sub=2)
    box(0, -d / 2 - .02, .16, .14, .05, .18, metal(GOLD), .012)
    box(0, -d / 2 + .02, .335, .1, .13, .03, metal(GOLD), .01, rot=(.6, 0, 0))
    for s in (-1, 1):
        ring(s * (w / 2 + .015), 0, .17, .07, .013, metal(IRON), rot=(0, 1.0 * s, 0))


@model('keg', 1.2)
def keg():
    group(lambda: staves('#7d522c', IRON, h=.84, r=.24, belly=.06), (-.42, 0, .36), (0, math.pi / 2, 0))
    for x in (-.26, .26):
        box(x, 0, 0, .09, .66, .09, wood(EBONY, 'y'))
        for s in (-1, 1):
            box(x, s * .27, .05, .08, .11, .13, wood(EBONY, 'y'), rot=(.5 * s, 0, 0))
    rod((.4, 0, .22), (.52, 0, .22), .022, metal(BRASS))
    rod((.48, -.05, .26), (.48, .05, .26), .014, metal(BRASS))
    cyl(0, 0, .65, .032, .04, wood(PINE, 'z'), seg=16)


@model('sack', .72)
def sack():
    lump(0, -.03, .17, .25, .23, .2, cloth('#a08656'), .32, 1.5, 2)
    lump(0, .05, .38, .085, .08, .08, cloth('#a08656'), .4, 3, 4)
    ring(0, .05, .36, .068, .018, wood(OAK, 'x'), rot=(.2, 0, 0))
    for i in range(7):
        a = i * TAU / 7
        lump(.07 * math.cos(a), .06 + .07 * math.sin(a), .45, .045, .03, .05, cloth('#b39a68'), .3, 2, i, rot=(0, .5, a), sub=3)


@model('pot', .6)
def pot():
    lathe([(0, .03), (.13, .03), (.185, .18), (.12, .31), (.105, .34), (.135, .385), (.15, .39), (.15, .37), (.13, .33),
           (.15, .3), (.225, .19), (.16, .02), (0, 0)], stone('#a85f3c', scale=9))
    for r, z in ((.205, .245), (.219, .215)):
        ring(0, 0, z, r, .008, stone('#e0c59a'))
    for s in (-1, 1):
        ring(s * .175, 0, .3, .055, .017, stone('#a85f3c', scale=9), rot=(math.pi / 2, 0, 0))
    cyl(0, 0, .05, .11, .02, plain('#1a100b', 1), bevel=0)


BONE = '#d8ceb0'


@model('skull', .5)
def skull():
    b = stone(BONE, .3, 9)
    lump(0, .035, .13, .145, .165, .13, b, .06)
    lump(0, -.09, .085, .1, .09, .075, b, .08)
    for s in (-1, 1):
        lump(s * .055, -.1, .155, .04, .036, .03, plain('#17110c', 1), .1)
        lump(s * .105, -.06, .1, .035, .06, .03, b, .1)
    prism([(-.018, -.15), (.018, -.15), (0, -.115)], .13, .03, plain('#17110c', 1), .002)
    for i in range(6):
        box(-.045 + i * .018, -.185, .03, .014, .024, .04, b, .004)


@model('bones', .95)
def bones():
    b = stone(BONE, .3, 9)
    def bone(x, y, a, L, z=.03):
        c, s = math.cos(a) * L / 2, math.sin(a) * L / 2
        rod((x - c, y - s, z), (x + c, y + s, z), .02, b)
        for e in (-1, 1):
            for k in (-1, 1):
                lump(x + e * c - k * math.sin(a) * .022, y + e * s + k * math.cos(a) * .022, z, .03, .03, .028, b, .1, sub=3)
    bone(-.14, .1, .5, .44), bone(.13, .13, 2.2, .4, .06), bone(.05, -.2, .1, .36), bone(-.24, -.14, 1.8, .3)
    for i in range(4):
        ring(.2, -.03 - i * .045, .0, .09 - i * .008, .009, b, rot=(1.2, 0, .3))
    group(skull, (-.02, .02, .02), (0, 0, .5), .72)


@model('rubble_pile', 1.15)
def rubble():
    rnd = random.Random(4)
    for i in range(60):
        d = abs(rnd.gauss(0, .24))
        a = rnd.uniform(0, TAU)
        r = max(.022, rnd.uniform(.07, .16) * (1 - d * 1.25))
        if d > .47:
            continue
        rock(d * math.cos(a), d * math.sin(a), max(.02, .2 - d * .45), r, stone(rnd.choice((STONE, STONE_D, STONE_L))), i)


@model('cauldron', 1.0)
def cauldron():
    m = metal('#33373e')
    lathe([(0, .08), (.2, .1), (.3, .22), (.315, .36), (.27, .47), (.3, .5), (.345, .51), (.345, .48), (.31, .455),
           (.36, .36), (.34, .2), (.22, .05), (0, .02)], m)
    cyl(0, 0, .3, .285, .1, plain('#3f8a4a', .15), bevel=0)
    rnd = random.Random(3)
    for i in range(16):
        a, d, r = rnd.uniform(0, TAU), rnd.uniform(0, .22), rnd.uniform(.014, .045)
        lump(d * math.cos(a), d * math.sin(a), .4, r, r, r * .7, plain(rnd.choice(('#6cc46a', '#9be38a', '#4fa556')), .1), 0, sub=3)
    rod((.05, .02, .35), (.3, .26, .68), .018, wood(PINE, 'z'))
    for i in range(3):
        a = i * TAU / 3 + .5
        rod((.24 * math.cos(a), .24 * math.sin(a), .12), (.3 * math.cos(a), .3 * math.sin(a), 0), .035, m, .02)
    for s in (-1, 1):
        ring(s * .37, 0, .45, .06, .016, m, rot=(.5, 0, 0))


@model('anvil', 1.0)
def anvil():
    m = metal('#4b5058', .9, .35)
    cyl(0, 0, 0, .3, .24, wood(OAK, 'z'), bevel=.02)
    ring(0, 0, .17, .3, .012, metal(IRON), flat=2)
    box(-.02, 0, .24, .34, .24, .06, m)
    box(-.02, 0, .29, .2, .14, .1, m)
    prism([(-.3, -.095), (.16, -.095), (.16, .095), (-.3, .095)], .38, .11, m, .016)
    lathe([(.09, 0), (.075, .1), (.045, .2), (0, .27), (0, 0)], m, loc=(.15, 0, .435), rot=(0, math.pi / 2, 0))
    cyl(-.22, .03, .488, .022, .004, plain('#121316'), bevel=0, seg=16)
    rod((-.12, -.2, .52), (.12, .04, .52), .016, wood(PINE, 'x'))
    box(.12, .04, .48, .08, .15, .075, metal(STEEL), .012, rot=(0, 0, .8))


# ---------------------------------------------------------------- structure

@model('pillar', 1.05)
def pillar():
    m = stone(STONE)
    box(0, 0, 0, .86, .86, .14, stone(STONE_D), .03)
    lathe([(0, .14), (.4, .14), (.42, .19), (.4, .24), (.34, .27), (.33, .34), (0, .34)], m)
    pts = []
    for i in range(128):
        a = TAU * i / 128
        r = .315 - .028 * abs(math.sin(a * 8))
        pts.append((r * math.cos(a), r * math.sin(a)))
    prism(pts, .3, 1.85, m, .015)
    # what the eye actually lands on: the broken-off top drum, not a ceiling
    lathe([(0, 2.17), (.12, 2.18), (.2, 2.165), (.265, 2.17), (.28, 2.15)], stone(STONE_L))
    lathe([(.3, 2.0), (.345, 2.03), (.345, 2.08), (.3, 2.11)], m)


@model('pillar_broken', 1.15)
def pillar_broken():
    m = stone(STONE)
    box(0, 0, 0, .78, .78, .12, stone(STONE_D), .03)
    lathe([(0, .12), (.36, .12), (.38, .17), (.34, .22), (.3, .25), (0, .25)], m)
    import bmesh
    from kit import _obj
    from mathutils import Vector, noise
    bm = bmesh.new()
    n, k = 96, 16
    lo, prev = None, None
    top = lambda x, y: .66 + .5 * x + .28 * y + .16 * noise.noise(Vector((x * 5, y * 5, 3))) + .06 * noise.noise(Vector((x * 14, y * 14, 7)))
    for j in range(k, 0, -1):
        row = []
        for i in range(n):
            a = TAU * i / n
            r = (.29 - .024 * abs(math.sin(a * 8))) * j / k
            x, y = r * math.cos(a), r * math.sin(a)
            row.append(bm.verts.new((x, y, top(x, y))))
        if prev is None:
            base = [bm.verts.new((v.co.x, v.co.y, .2)) for v in row]
            for i in range(n):
                bm.faces.new((base[i], base[(i + 1) % n], row[(i + 1) % n], row[i]))
        else:
            for i in range(n):
                bm.faces.new((prev[i], prev[(i + 1) % n], row[(i + 1) % n], row[i]))
        prev = row
    bm.faces.new(prev)
    _obj(bm, m, bevel=.008)
    for i, (x, y, r) in enumerate(((-.4, -.3, .13), (-.46, -.05, .07), (-.2, -.46, .09), (.4, -.38, .06), (.05, -.47, .05), (-.4, .38, .06))):
        rock(x, y, r * .6, r, stone(STONE_L), i + 3)


@model('altar', 1.65)
def altar():
    box(0, 0, 0, 1.44, .84, .1, stone(STONE_D), .03)
    box(0, 0, .1, 1.2, .62, .5, stone(STONE), .03)
    box(0, 0, .6, 1.4, .8, .12, stone(STONE_L), .03)
    sheet(.5, .9, .728, cloth('#7a2229'), fn=lambda x, y: -max(0, abs(y) - .4) * 5 + .006 * math.sin(x * 30), thick=.01)
    for s in (-1, 1):
        sheet(.03, .9, .738, metal(GOLD), nx=3, fn=lambda x, y: -max(0, abs(y) - .4) * 5, thick=.006, loc=(s * .21, 0))
    lathe([(0, .02), (.1, .03), (.15, .08), (.165, .08), (.12, .015), (.06, 0), (0, 0)], metal(GOLD), loc=(0, 0, .75))
    cyl(0, 0, .775, .125, .03, plain('#5a0f14', .1), bevel=0)
    for x, y, h in ((-.55, .22, .16), (-.46, .27, .1), (.55, .22, .14), (.5, -.26, .08), (-.56, -.25, .07)):
        candle(x, y, .72, h, .04)


# ------------------------------------------------------------------- lights

@model('brazier', 1.0)
def brazier():
    m = metal(IRON)
    lathe([(0, .5), (.2, .52), (.29, .62), (.3, .7), (.35, .71), (.35, .68), (.33, .6), (.22, .47), (0, .44)], m)
    for i in range(4):
        a = i * TAU / 4 + .78
        rod((.2 * math.cos(a), .2 * math.sin(a), .5), (.36 * math.cos(a), .36 * math.sin(a), 0), .024, m)
        lump(.345 * math.cos(a), .345 * math.sin(a), .72, .035, .035, .045, m, 0)
    rnd = random.Random(1)
    for i in range(46):
        a, d = rnd.uniform(0, TAU), rnd.uniform(0, .25) ** .8 * .8
        hot = rnd.random() < .6
        rock(d * math.cos(a), d * math.sin(a), .6, .045, glow(rnd.choice(('#ff6a18', '#c23a08'))) if hot else stone('#26211e'), i)
    flame(0, 0, .62, .19, .32, 1)


@model('campfire', 1.05)
def campfire():
    rnd = random.Random(8)
    cyl(0, 0, 0, .33, .015, stone('#25201c'), bevel=0)
    for i in range(11):
        a = i * TAU / 11 + rnd.uniform(-.1, .1)
        rock(.38 * math.cos(a), .38 * math.sin(a), .045, rnd.uniform(.075, .1), stone(rnd.choice((STONE, STONE_D))), i)
    for i in range(5):
        a = i * TAU / 5 + .3
        rod((.29 * math.cos(a), .29 * math.sin(a), .04), (-.04 * math.cos(a), -.04 * math.sin(a), .2), .042, wood('#4a301c', 'x'))
    for i in range(20):
        a, d = rnd.uniform(0, TAU), rnd.uniform(0, .2)
        rock(d * math.cos(a), d * math.sin(a), .03, .03, glow(rnd.choice(('#ff5a12', '#b32c06'))), i)
    flame(0, 0, .12, .17, .34, 2)


@model('torch', .62)
def torch():
    box(0, .02, .3, .12, .035, .2, metal(IRON))
    rod((0, .0, .36), (0, -.2, .3), .026, wood(OAK, 'y'), .02)
    ring(0, -.02, .36, .05, .013, metal(IRON), rot=(math.pi / 2, 0, 0))
    lump(0, .05, .4, .065, .075, .065, cloth('#3d3025'), .3, 3)
    flame(0, .1, .42, .105, .2, 4)


@model('lantern', .55)
def lantern():
    m = metal(IRON)
    box(0, 0, 0, .26, .26, .035, m)
    box(0, 0, .03, .15, .15, .2, glow('#ffb84a'), .02)
    for x in (-1, 1):
        for y in (-1, 1):
            box(x * .105, y * .105, .03, .03, .03, .22, m)
    for i in range(4):
        group(lambda: box(0, .115, .25, .28, .05, .025, m, .008), rot=(0, 0, i * TAU / 4))
    # an open-work cap, so the light still shows from above
    for i in range(4):
        def rib():
            rod((.12, .12, .27), (0, 0, .36), .014, m)
        group(rib, rot=(0, 0, i * TAU / 4))
    lump(0, 0, .25, .07, .07, .03, glow('#ffe9b0'), 0)
    cyl(0, 0, .345, .035, .03, m, seg=20)
    ring(0, .03, .4, .055, .01, metal(BRASS), rot=(.6, 0, 0))


@model('candles', .56)
def candles():
    lathe([(0, .012), (.15, .012), (.175, .035), (.19, .035), (.17, 0), (0, 0)], metal(BRASS))
    ring(.2, 0, .03, .035, .01, metal(BRASS))
    lump(0, 0, .015, .13, .12, .02, plain('#e6dab6', .7), .4, 3)
    candle(-.05, .055, .015, .2, .045), candle(.07, .02, .015, .13, .042), candle(-.02, -.075, .015, .09, .045)


# --------------------------------------------------------------------- rugs

@model('rug', 2.5)
def rug():
    w, h = 2.3, 1.6
    f = lambda x, y: .003 * math.sin(x * 4 + y * 3)
    sheet(w - .12, h, .004, cloth('#6d2226'), fn=f, thick=.012)
    for k, c in ((.1, '#c39a3a'), (.15, '#6d2226'), (.27, '#c39a3a'), (.3, '#8a3035')):
        sheet(w - .12 - k * 2, h - k * 2, .004 + k * .03, cloth(c), fn=f, thick=.012)
    for i in range(12):                                       # border lozenges
        for s in (-1, 1):
            x = -.86 + i * 1.72 / 11
            prism([(x - .045, 0), (x, -.04), (x + .045, 0), (x, .04)], .024, .01, cloth('#d8b868'), .003, loc=(0, s * (h / 2 - .21), 0))
    for r, c, z in ((.42, '#c39a3a', .03), (.37, '#2f3f5c', .034), (.2, '#c39a3a', .038), (.15, '#8a3035', .042)):
        pts = [((r * (1 + .12 * math.cos(8 * a)) * 1.25 * math.cos(a)), r * (1 + .12 * math.cos(8 * a)) * math.sin(a)) for a in [TAU * i / 96 for i in range(96)]]
        prism(pts, z, .006, cloth(c), .002)
    rnd = random.Random(1)
    for s in (-1, 1):
        for i in range(46):
            y = -h / 2 + .02 + (h - .04) * i / 45
            rod((s * (w / 2 - .07), y, .012), (s * (w / 2 + .01), y + rnd.uniform(-.014, .014), .006), .008, cloth('#d9c48e'), seg=6)
