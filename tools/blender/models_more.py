"""Battlemap Forge - the rest of the prop library: structures, nature, grand
pieces, magic, lights, rugs and vehicles. Same rules as models.py."""
import math
import random

from mathutils import Vector, noise

from kit import (TAU, band, boards, box, cloth, cyl, flame, glow, group, lathe, leaves, line,
                 lump, metal, plain, prism, ring, rock, rod, sheet, spiky, stone, tube, wood)
from models import (BONE, BRASS, EBONY, GOLD, IRON, OAK, PINE, STEEL, STONE, STONE_D, STONE_L,
                    candle, crate_body, model)

MARBLE, MARBLE_D, MARBLE_L = '#a39c8f', '#777166', '#bdb6a8'
ARC, ARC_L, VIOLET = '#4fb8ea', '#bfeeff', '#a06fe8'
VELVET, VELVET_D = '#86282e', '#571a20'
ROPE = '#a38c5c'
pol = lambda r, a: (r * math.cos(a), r * math.sin(a))


def water(r, z, col='#2f6d86', seed=1, glint='#7fb9c9'):
    """A still surface with a few slow ripples in it."""
    cyl(0, 0, z - .03, r, .03, plain(col, .6), bevel=0, seg=64)
    rnd = random.Random(seed)
    for i in range(int(8 * r + 3)):
        a, d, q = rnd.uniform(0, TAU), rnd.uniform(0, r * .7), rnd.uniform(.04, .16) * r
        s = rnd.uniform(0, TAU)
        tube([(d * math.cos(a) + q * math.cos(s + t * .5), d * math.sin(a) + q * math.sin(s + t * .5), z) for t in range(5)],
             .006, plain(glint, .6), .002)


def wheel(x, y, z, r, rot=(math.pi / 2, 0, 0), spokes=8, col=OAK, w=.07):
    def go():
        lathe([(r * .84, -w / 2), (r * .97, -w / 2), (r * .97, w / 2), (r * .84, w / 2), (r * .84, -w / 2)], wood(col, 'x'))
        lathe([(r * .96, -w / 2), (r, -w / 2), (r, w / 2), (r * .96, w / 2)], metal(IRON))
        for i in range(spokes):
            rod((0, 0, 0), (*pol(r * .86, i * TAU / spokes), 0), .022, wood(col, 'x'))
        cyl(0, 0, -w * .8, r * .2, w * 1.6, wood(EBONY, 'z'))
        cyl(0, 0, -w, r * .09, w * 2, metal(IRON))
    group(go, (x, y, z), rot)


def blocks_ring(r, n, z, w, h, col, seed=1, d=.16):
    rnd = random.Random(seed)
    for i in range(n):
        a = i * TAU / n
        box(*pol(r, a), z, d + rnd.uniform(-.01, .01), TAU * r / n - .016, h + rnd.uniform(-.012, .012),
            stone(rnd.choice(col)), .022, rot=(0, 0, a))


# --------------------------------------------------------------- structure

@model('sarcophagus', 2.1)
def sarcophagus():
    box(0, 0, 0, 1.0, 1.94, .12, stone(STONE_D), .03)
    box(0, 0, .12, .86, 1.8, .4, stone(STONE), .03)
    box(0, 0, .5, .96, 1.9, .1, stone(STONE_L), .035)
    box(0, 0, .6, .74, 1.66, .035, stone(STONE), .02)
    m = stone(STONE_L, scale=8)                              # the effigy on the lid
    lump(0, .56, .7, .12, .14, .1, m, .05)
    box(0, .58, .62, .34, .32, .06, stone(STONE), .025)
    lump(0, .2, .67, .22, .26, .1, m, .05)
    lump(0, -.3, .66, .17, .48, .09, m, .05)
    for s in (-1, 1):
        lump(s * .06, -.74, .7, .055, .07, .09, m, .05)
        tube([(s * .21, .32, .7), (s * .2, .12, .72), (s * .03, .1, .77)], .05, m, .04)
    box(0, -.2, .74, .045, .7, .03, metal(STEEL), .01), box(0, .1, .75, .2, .045, .03, metal(GOLD), .01)
    for i in range(6):
        for s in (-1, 1):
            box(s * .425, -.72 + i * .29, .6, .06, .12, .03, stone(STONE_D), .01)


@model('coffin', 1.9)
def coffin():
    def shape(k):
        return [(-.26 * k, .85 * k + (k - 1) * .3), (.26 * k, .85 * k + (k - 1) * .3), (.37 * k, .34), (.22 * k, -.85 * k), (-.22 * k, -.85 * k), (-.37 * k, .34)]
    prism(shape(1), 0, .34, wood(OAK, 'y'), .02)
    prism(shape(1.03), .34, .05, wood('#54371d', 'y'), .015)
    for i, x in enumerate((-.2, 0, .2)):
        top, bot = (.84, -.84) if i == 1 else (.74, -.62)
        box(x, (top + bot) / 2, .385, .15, top - bot, .025, wood(OAK, 'y'), .01)
    box(0, .22, .41, .06, .72, .025, metal(IRON), .008), box(0, .36, .41, .34, .06, .026, metal(IRON), .008)
    for x, y in ((-.23, .8), (.23, .8), (-.33, .34), (.33, .34), (-.19, -.8), (.19, -.8)):
        lump(x, y, .4, .025, .025, .016, metal(STEEL), 0, sub=3)


@model('gravestone', 1.0)
def gravestone():
    # From above a headstone is only its thickness: the top edge falling away to
    # either side, and a sliver of its face. The mound in front says what it is.
    rnd = random.Random(5)
    lump(0, -.1, 0, .23, .3, .1, cloth('#4a3a26'), .14, 3, 2), lump(0, -.1, .035, .17, .23, .09, cloth('#5c4930'), .2, 5, 6)
    for i in range(26):
        a = rnd.uniform(0, TAU)
        rock(.21 * math.cos(a) * rnd.uniform(.5, 1.1), -.1 + .27 * math.sin(a) * rnd.uniform(.5, 1.1), .05, rnd.uniform(.012, .028), rnd.choice((stone(STONE_D), cloth('#4a3a26'))), i)
    box(0, .285, 0, .62, .22, .1, stone(STONE_D), .025)
    n = 20
    out = [(-.25, 0), (.25, 0)] + [(.25 * math.cos(math.pi * i / n), .4 + .2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    def slab():
        prism(out, -.065, .13, stone(STONE_L), .028)
        box(0, .36, .064, .04, .24, .012, stone(STONE_D), .004), box(0, .42, .064, .15, .04, .012, stone(STONE_D), .004)
    group(slab, (0, .275, .09), (math.radians(80), 0, .03))
    leaves([(-.27, .19, .02, .055), (.28, .24, .02, .05), (.21, -.3, .01, .05), (-.19, -.33, .01, .045)], 110, .045, ('#33502a', '#48703a', '#5c8848'), 3, 2.4)
    for i, c in enumerate(('#d9d2bd', '#b8574f', '#d9d2bd', '#c9a24a')):           # a few flowers left on it
        x, y = -.05 + i * .035, .03 + (i % 2) * .035
        rod((x, y, .15), (x + .02, y - .12, .14), .006, plain('#48703a', .8), seg=5), lump(x, y, .155, .022, .022, .014, plain(c, .7), .3, 6, i, 2)


@model('statue', 1.05)
def statue():
    lathe([(0, 0), (.42, 0), (.42, .12), (.36, .15), (.34, .4), (.4, .44), (.4, .5), (0, .5)], stone(STONE_D), bevel=.015)
    figure(stone(STONE_L, scale=8), .5, 1.0)


def figure(m, z, k, cape=None, arms='rest'):
    """A standing figure facing -Y, built to be recognised from overhead."""
    def go():
        lathe([(0, 0), (.2, 0), (.17, .3), (.12, .62), (0, .62)], m)
        for i in range(9):
            a = i * TAU / 9
            rod((*pol(.19, a), .01), (*pol(.12, a), .6), .03, m, .02)
        lump(0, 0, .72, .2, .125, .2, m, .05)
        for s in (-1, 1):
            lump(s * .18, 0, .83, .08, .085, .08, m, .05)
        lump(0, -.02, 1.03, .085, .1, .11, m, .05), lump(0, .03, 1.06, .095, .09, .1, m, .25, 4)
        if arms == 'rest':
            for s in (-1, 1):
                tube([(s * .2, 0, .82), (s * .22, -.12, .62), (s * .05, -.2, .58)], .05, m, .035)
        if cape:
            sheet(.42, .3, .4, cape, fn=lambda x, y: .42 - max(0, y + .05) * 1.4 + .02 * math.sin(x * 40), loc=(0, .16))
    group(go, (0, 0, z), scale=k)


@model('cart', 2.25)
def cart():
    boards(-.1, 0, .42, 1.5, .84, .05, 6, OAK, 'x', seed=3)
    for s in (-1, 1):
        for z in (.48, .6):
            box(-.1, s * .43, z, 1.54, .04, .1, wood(OAK, 'x'))
        for x in (-.8, -.1, .6):
            box(x, s * .46, .4, .06, .05, .36, wood(EBONY, 'z'))
        wheel(-.2, s * .58, .33, .33)
        rod((.6, s * .3, .42), (1.05, s * .22, .36), .035, wood(OAK, 'x'), .028)
    for z in (.48, .6):
        box(-.86, 0, z, .04, .86, .1, wood(OAK, 'y'))
    rod((-.2, -.6, .33), (-.2, .6, .33), .035, wood(EBONY, 'y'))
    rod((1.02, -.24, .37), (1.02, .24, .37), .025, wood(OAK, 'y'))
    rnd = random.Random(4)
    for i, (x, y) in enumerate(((-.55, .16), (-.5, -.18), (-.2, .1))):
        lump(x, y, .6, .2, .17, .15, cloth(('#a08656', '#8f7a50', '#ad9464')[i]), .3, 1.6, i, rot=(0, 0, i))
        ring(x + .1, y + .05, .72, .035, .012, wood(OAK, 'x'))


@model('ladder', 1.65)
def ladder():
    for s in (-1, 1):
        rod((s * .24, -.76, .06), (s * .21, .76, .1), .042, wood(PINE, 'y'))
    for i in range(7):
        y = -.64 + i * .214
        rod((-.27, y, .08), (.27, y, .08), .026, wood(OAK, 'x'))
        for s in (-1, 1):
            tube([(s * .235 + .045 * math.cos(t), y + .025 * math.sin(t * 2), .09 + .045 * math.sin(t)) for t in [k * TAU / 8 for k in range(8)]], .009, cloth(ROPE), closed=True)


@model('stairs_up', 2.1)
def stairs():
    n = 7
    for i in range(n):
        y = -.95 + (i + .5) * 1.9 / n
        rnd = random.Random(i)
        x, k = -.63, 0
        while x < .6:
            w = min(rnd.uniform(.3, .5), .63 - x)
            if .63 - x - w < .16:
                w = .63 - x
            # each tread runs back under the next one up
            box(x + w / 2, y, i * .11, w - .012, 1.9 / n + .02, .13, stone(rnd.choice((STONE, '#7b7467', STONE_D))), .022)
            x += w
    for s in (-1, 1):
        for i in range(4):
            box(s * .69, -.95 + (i + .5) * 1.9 / 4, i * .2, .13, 1.9 / 4 - .012, .34, stone(STONE_L), .025)


@model('well', 1.8)
def well():
    blocks_ring(.55, 16, 0, .2, .3, (STONE, STONE_D), 1, .22), blocks_ring(.55, 14, .32, .2, .16, (STONE_L, STONE), 2, .25)
    cyl(0, 0, -.02, .45, .02, plain('#0d1418', 1), bevel=0)
    group(lambda: water(.44, .06, '#1f4452', 3, '#4a7f90'))
    for s in (-1, 1):
        box(s * .56, 0, .4, .1, .12, .62, wood(OAK, 'z'))
    rod((-.7, 0, .92), (.74, 0, .92), .05, wood(OAK, 'x'))
    for i in range(9):
        ring(-.12 + i * .03, 0, .92, .058, .015, cloth(ROPE), rot=(0, math.pi / 2, 0))
    tube([(.74, 0, .92), (.76, -.16, .92), (.86, -.17, .92)], .018, metal(IRON))
    rod((.0, -.05, .9), (.02, -.06, .5), .012, cloth(ROPE))
    lathe([(0, .02), (.1, .02), (.12, .2), (.14, .2), (.12, 0), (0, 0)], wood(OAK, 'z'), loc=(.3, -.5, .48)), ring(.3, -.5, .63, .13, .01, metal(IRON), flat=1.6)
    cyl(.3, -.5, .5, .108, .1, plain('#274a58', .6), bevel=0)


@model('fountain', 2.0)
def fountain():
    blocks_ring(.84, 20, 0, .2, .34, (MARBLE, STONE_L), 4, .2)
    lathe([(.72, .33), (.95, .33), (.97, .37), (.95, .42), (.72, .42), (.7, .37)], stone(MARBLE_L), seg=90)
    group(lambda: water(.75, .28, '#34788f', 5))
    lathe([(0, 0), (.24, 0), (.2, .2), (.12, .3), (.1, .55), (.2, .6), (.34, .68), (.36, .72), (.3, .72), (.18, .66), (0, .64)], stone(MARBLE))
    cyl(0, 0, .66, .29, .035, plain('#4d95ab', .6), bevel=0)
    lathe([(0, .6), (.07, .6), (.05, .8), (.09, .86), (.05, .93), (0, .95)], stone(MARBLE_L))
    for i in range(8):
        a = i * TAU / 8
        tube([(*pol(.33, a), .72), (*pol(.43, a), .68), (*pol(.5, a), .3)], .016, plain('#b9e0ea', .5), .028)
        ring(*pol(.51, a), .29, .05, .007, plain('#b9e0ea', .5))


@model('cage', 1.3)
def cage():
    m = metal(IRON)
    boards(0, 0, 0, 1.06, 1.06, .07, 5, OAK, 'x', seed=6)
    for z in (.07, .95):
        for s in (-1, 1):
            box(0, s * .52, z, 1.12, .06, .05, m), box(s * .52, 0, z, .06, 1.0, .05, m)
    for i in range(7):
        for s in (-1, 1):
            t = -.51 + i * .17
            rod((t, s * .52, .1), (t, s * .52, .98), .018, m), rod((s * .52, t, .1), (s * .52, t, .98), .018, m)
        rod((-.51 + i * .17, -.52, .985), (-.51 + i * .17, .52, .985), .02, m)
    box(0, 0, .98, 1.06, .05, .03, m), box(.12, -.56, .5, .13, .05, .15, metal(BRASS))
    for i in range(3):
        ring(-.2 + i * .07, .1, .1, .05, .013, m, rot=(.5 * (i % 2), .4, i))
    lump(.2, -.2, .09, .22, .2, .03, plain('#a98a3f', .95), .6, 5, 2)


@model('banner', 1.05)
def banner():
    f = lambda x, y: .025 * math.sin(x * 15) + .03
    group(lambda: sheet(.52, .74, 0, cloth('#6d2230'), fn=f, thick=.01), (0, .04, .02))
    prism([(-.26, -.32), (.26, -.32), (.0, -.48)], .03, .012, cloth('#6d2230'), .004)
    for s in (-1, 1):
        group(lambda: sheet(.03, .74, .012, cloth('#c9a440'), fn=lambda x, y: f(x + s * .22, y), thick=.01), (s * .22, .04, .02))
    line([(-.24, -.31), (0, -.455), (.24, -.31)], .042, .022, cloth('#c9a440'))
    prism(spiky(.14, 8, .55), .075, .012, cloth('#d8b554'), .004), cyl(0, 0, .087, .05, .012, cloth('#6d2230'), seg=24)
    rod((-.36, .43, .06), (.36, .43, .06), .026, wood(OAK, 'x'))
    for s in (-1, 1):
        lump(s * .38, .43, .06, .04, .04, .04, metal(GOLD), 0)


@model('spiderweb', 1.45)
def spiderweb():
    m, n = plain('#c9ccd4', .8), 11
    rnd = random.Random(2)
    ang = [i * TAU / n + rnd.uniform(-.12, .12) for i in range(n)]
    ends = [rnd.uniform(.56, .7) for _ in ang]
    for a, e in zip(ang, ends):
        rod((0, 0, .02), (*pol(e, a), .01), .0055, m, seg=6)
    for k in range(1, 9):
        t = k / 8.6
        for i in range(n):
            a, b = ang[i], ang[(i + 1) % n] + (TAU if i == n - 1 else 0)
            ra, rb = ends[i] * t * rnd.uniform(.97, 1.03), ends[(i + 1) % n] * t
            tube([(*pol(ra, a), .02), (*pol((ra + rb) / 2 * .88, (a + b) / 2), .015), (*pol(rb, b), .02)], .0045, m, res=2)
    lump(.16, .1, .035, .03, .042, .025, plain('#1b1715', .4), 0, sub=3), lump(.16, .155, .035, .02, .022, .018, plain('#1b1715', .4), 0, sub=3)
    for i in range(8):
        s, y = (-1 if i % 2 else 1), .13 + (i // 2) * .014
        tube([(.16, y, .035), (.16 + s * .05, y + (i // 2 - 1.5) * .025, .06), (.16 + s * .085, y + (i // 2 - 1.5) * .06, .015)], .004, plain('#1b1715', .4), res=2)


@model('mast', 1.3)
def mast():
    lathe([(0, 0), (.27, 0), (.27, .1), (.19, .14), (.17, 3.0), (0, 3.0)], wood(OAK, 'z'))
    cyl(0, 0, 3.0, .165, .015, wood(PINE, 'x'))
    for z in (.4, 1.4, 2.4, 2.85):
        lathe([(.17, z), (.2, z), (.2, z + .08), (.17, z + .08)], metal(IRON))
    for i in range(6):
        ring(0, 0, .16 + i * .045, .215, .026, cloth(ROPE))
    rod((0, -.58, 2.3), (0, .58, 2.3), .05, wood(OAK, 'y'))
    for i in range(9):
        lump(0.06, -.48 + i * .12, 2.27, .085, .075, .085, cloth('#d6cbb0'), .2, 3, i)
    for i in range(4):
        ring(.05, -.42 + i * .28, 2.28, .09, .012, cloth(ROPE), rot=(math.pi / 2, 0, 0))


def crate_stack():
    small = lambda c, iron=None: (lambda: crate_body(c, iron, s=.62, h=.48))
    group(small(OAK), (-.27, -.2, 0), (0, 0, .12)), group(small(PINE), (.36, .02, 0), (0, 0, -.2))
    group(lambda: crate_body('#6b543a', IRON, s=.54, h=.42), (-.12, .34, 0), (0, 0, .5))
    group(small(PINE), (.02, -.02, .52), (0, 0, .42))


model('crates_stack', 1.55)(crate_stack)


@model('market_stall', 2.35)
def market_stall():
    for s in (-1, 1):
        for y in (-.5, .5):
            box(s * .98, y, 0, .08, .08, 1.35, wood(OAK, 'z'))
    n = 9
    for i in range(n):
        x = -1.05 + (i + .5) * 2.1 / n
        def f(px, y):
            return -abs(y) * .42 - .02 * math.cos(px * TAU / .233)
        sheet(2.1 / n + .002, 1.1, 1.62, cloth('#8f3034' if i % 2 == 0 else '#d9ceb0'), nx=10, fn=f, loc=(x, .12), thick=.015)
        cyl(x, -.43, 1.36, 2.1 / n / 2, .03, cloth('#8f3034' if i % 2 == 0 else '#d9ceb0'), seg=24)
    rod((-1.1, .12, 1.63), (1.1, .12, 1.63), .03, wood(OAK, 'x'))
    boards(0, -.56, .55, 2.0, .3, .05, 2, OAK, 'x')          # the counter shows in front
    rnd = random.Random(2)
    for j, (x, c) in enumerate(((-.7, '#b5352c'), (-.23, '#d08a2a'), (.24, '#6f9a3a'), (.7, '#c9b45a'))):
        box(x, -.6, .6, .4, .2, .05, wood(PINE, 'x'))
        for i in range(12):
            lump(x - .15 + (i % 6) * .06, -.64 + (i // 6) * .075, .68, .036, .036, .034, plain(c, .5), .08, seed=i, sub=2)


@model('tent', 2.3)
def tent():
    c = cloth('#93825c')
    for s in (-1, 1):
        sheet(1.0, 1.7, 0, c, fn=lambda x, y, s=s: 1.25 - (x * s + .5) * 1.22 - .07 * math.sin(math.pi * (x * s + .5)) + .015 * math.sin(y * 11 + x * 4) - abs(y) ** 4 * .1, loc=(s * .5, 0), thick=.02)
        sheet(1.0, .05, .015, cloth('#6e5f40'), ny=3, fn=lambda x, y, s=s: 1.25 - (x * s + .5) * 1.22 - .07 * math.sin(math.pi * (x * s + .5)), loc=(s * .5, -.8), thick=.02)
        for y in (-.75, 0, .75):
            rod((s * .96, y, .05), (s * 1.09, y * 1.12, 0), .01, cloth(ROPE)), box(s * 1.09, y * 1.12, 0, .04, .04, .07, wood(OAK, 'z'))
        rod((0, s * .82, 1.25), (0, s * 1.08, 0), .01, cloth(ROPE))
        # flaps folded back at the mouth
        prism([(0, 0), (s * .3, -.17), (s * .42, -.02)], .3, .03, cloth('#a8966c'), .01, loc=(s * .06, -.84, 0))
    rod((0, -.93, 1.25), (0, .93, 1.25), .032, wood(OAK, 'y'))
    for i in range(7):
        lump(0, -.75 + i * .25, 1.27, .035, .02, .02, cloth(ROPE), .1, sub=2)


def marker(col, rim, star=False):
    lathe([(0, .04), (.23, .04), (.24, .055), (.27, .055), (.28, .03), (.27, 0), (0, 0)], metal(rim, .5, .3))
    cyl(0, 0, .035, .232, .01, plain(col, .3), bevel=0)


@model('marker_a', .8)
def marker_a():
    marker('#b82a2a', '#e8e4da')
    group(lambda: (box(-.05, 0, 0, .042, .25, .02, plain('#f4efe2'), .004, rot=(0, 0, -.38)), box(.05, 0, 0, .042, .25, .02, plain('#f4efe2'), .004, rot=(0, 0, .38)),
                   box(0, -.035, 0, .11, .036, .02, plain('#f4efe2'), .004)), (0, 0, .045))


@model('marker_num', .8)
def marker_num():
    marker('#23232e', GOLD)
    prism(spiky(.13, 4, .4, math.pi / 4), .045, .02, metal(GOLD), .005), prism(spiky(.17, 4, .3), .05, .02, metal('#e8c56a'), .005)


# ------------------------------------------------------------------ nature

GREENS = ('#22401c', '#33602a', '#467a37', '#5f9648')


@model('tree_oak', 2.4)
def tree_oak():
    rnd = random.Random(5)
    lathe([(0, 0), (.2, 0), (.13, .25), (.11, 1.6), (0, 1.6)], wood('#4a3524', 'z'))
    b = [(0, 0, 2.3, .62)]
    for i in range(7):
        a = i * TAU / 7 + rnd.uniform(-.2, .2)
        b.append((*pol(rnd.uniform(.5, .64), a), rnd.uniform(1.75, 2.05), rnd.uniform(.36, .48)))
    for i in range(4):
        b.append((*pol(.32, i * TAU / 4 + .4), 2.5, .34))
    leaves(b, 5200, .085, GREENS, 3)


@model('tree_pine', 2.1)
def tree_pine():
    rnd = random.Random(2)
    rod((0, 0, 0), (0, 0, 3.4), .1, wood('#4a3524', 'z'), .02)
    cols = [plain(c, .8) for c in ('#1b3a22', '#25502c', '#326838', '#437d45')]
    for t in range(10):
        f = t / 9
        r, z, n = .86 * (1 - f) + .07, .5 + 2.75 * f, 19 - t
        # shade under the boughs, so the floor doesn't show through the tree
        lathe([(0, z + .1), (r * .4, z), (r * .74, z - .3 * r), (r * .7, z - .36 * r), (0, z - .1)], cloth('#16301c'))
        for i in range(n):
            a = i * TAU / n + t * .37 + rnd.uniform(-.1, .1)
            L = r * rnd.uniform(.88, 1.06)
            c, s = math.cos(a), math.sin(a)
            # one bough: a spine with needles swept forward off both sides
            for k in range(15):
                q = (k + 1) / 15
                p = Vector((c * L * q, s * L * q, z - q * q * .28 * r))
                w = .2 * L ** .5 * (1.12 - q) + .025
                for side in (-1, 1):
                    e = p + Vector((c * .55 - s * side, s * .55 + c * side, -.12)) * w
                    rod(p, e, .021, cols[min(3, int(f * 2.4 + rnd.random() * 1.6))], .003, seg=5)
            rod((0, 0, z), (c * L, s * L, z - .28 * r), .014, cols[1], .004, seg=5)


@model('tree_dead', 2.4)
def tree_dead():
    rnd = random.Random(7)
    m = wood('#5b4c3c', 'z', .8)
    lathe([(0, 0), (.17, 0), (.12, .2), (.1, .84), (0, .9)], m)
    for i in range(6):
        tube([(0, 0, .1), (*pol(.16, i * 1.05), .06), (*pol(.3, i * 1.05 + .2), 0)], .05, m, .012)
    def limb(p, a, L, r, z, depth):
        pts = [p]
        for k in range(1, 4):
            a += rnd.uniform(-.35, .35)
            p = (p[0] + math.cos(a) * L / 3, p[1] + math.sin(a) * L / 3, p[2] + z / 3)
            pts.append(p)
            if depth and k < 4:
                limb(p, a + rnd.choice((-1, 1)) * rnd.uniform(.5, .9), L * rnd.uniform(.4, .6), r * .5, z * .5, depth - 1)
        tube(pts, r, m, r * .3, res=3)
    for i in range(6):
        limb((*pol(.05, i * 1.05), .8), i * TAU / 6 + rnd.uniform(-.25, .25), rnd.uniform(.58, .74), .062, rnd.uniform(.7, 1.3), 2)


@model('palm', 2.1)
def palm():
    rnd = random.Random(4)
    tube([(0, -.06, 0), (.03, -.03, 1), (0, 0, 2.2)], .12, wood('#7a5d3c', 'z'), .08)
    g = [plain(c, .6) for c in ('#2f6630', '#40803c', '#57984a')]
    for i in range(11):
        a, L, zz = i * TAU / 11 + rnd.uniform(-.12, .12), rnd.uniform(.78, .95), 2.25 + (i % 3) * .06
        P = lambda q: Vector((*pol(L * q, a + .12 * q), zz + .22 * q - .75 * q * q))
        tube([P(q / 5) for q in range(6)], .017, plain('#8a9a4a', .7), .004)
        for k in range(2, 19):
            q = k / 19
            p, w = P(q), .23 * math.sin(math.pi * min(1, q * .82 + .17)) + .02
            for s in (-1, 1):
                d = Vector((*pol(1, a + s * 1.05), -.3)) * w
                rod(p, p + d, .014, g[(i + (k % 2)) % 3], .002, seg=5)
    for i in range(4):
        lump(*pol(.085, i * 1.6), 2.2, .055, .055, .06, wood('#4f3820', 'z'), .05)


@model('bush', 1.1)
def bush():
    leaves([(0, 0, .3, .3), (.2, .1, .22, .22), (-.2, .12, .22, .22), (.05, -.23, .2, .21), (-.17, -.15, .2, .2), (.24, -.12, .18, .17), (0, .26, .18, .18)], 1500, .075, GREENS, 6)
    rnd = random.Random(1)
    for i in range(9):
        lump(*pol(rnd.uniform(.05, .33), rnd.uniform(0, TAU)), .5 - rnd.uniform(0, .1), .02, .02, .02, plain('#b23a3a', .4), 0, sub=2)


@model('flowers', .8)
def flowers():
    rnd = random.Random(9)
    for i in range(80):
        x, y = pol(.34 * math.sqrt(rnd.random()), rnd.uniform(0, TAU))
        a = rnd.uniform(0, TAU)
        rod((x, y, 0), (x + .07 * math.cos(a), y + .07 * math.sin(a), .05), .007, plain(rnd.choice(GREENS[1:]), .8), .002, seg=5)
    for i in range(13):
        x, y = pol(.31 * math.sqrt((i + .5) / 13), i * 2.4)
        c, n, r = rnd.choice(('#e0c23a', '#d8689a', '#8d70da', '#e6e2da')), rnd.choice((5, 6)), rnd.uniform(.022, .031)
        for k in range(n):
            q = k * TAU / n
            lump(x + r * math.cos(q), y + r * math.sin(q), .08, r * .75, r * .5, .008, plain(c, .6), .05, sub=2, rot=(0, -.3, q))
        lump(x, y, .088, r * .5, r * .5, .012, plain('#c98a1e' if c != '#e0c23a' else '#7a4a1a', .8), 0, sub=2)


@model('rock', 1.15)
def boulder():
    rock(0, .02, .28, .43, stone('#6d675d'), 21, .9), rock(.26, -.24, .13, .2, stone('#79725f'), 5), rock(-.33, -.2, .1, .15, stone(STONE_D), 8)
    for i, (x, y) in enumerate(((.42, .1), (-.1, -.43), (-.42, .12))):
        rock(x, y, .03, .05, stone(STONE_L), i)
    lump(-.12, .16, .56, .17, .13, .05, cloth('#4f6b33'), .6, 5, 3)


@model('rock_small', .85)
def rocks():
    for i, (x, y, r) in enumerate(((-.12, .1, .15), (.17, -.04, .12), (-.03, -.2, .09), (.18, .22, .06), (-.28, -.1, .06), (.05, .02, .05), (.3, -.2, .04))):
        rock(x, y, r * .55, r, stone(('#6d675d', STONE_L, STONE_D)[i % 3]), i + 30)


@model('stalagmite', 1.0)
def stalagmite():
    for i, (x, y, r, h) in enumerate(((-.05, .06, .26, 1.4), (.22, -.17, .15, .8), (-.24, -.2, .12, .55), (.24, .2, .09, .35))):
        m = stone(('#6b6357', '#786f60')[i % 2])
        prof = [(0, h)] + [(r * (t ** 1.5) * (1 + .09 * math.sin(t * 31 + i)) + .012, h * (1 - t)) for t in [k / 22 for k in range(23)]]
        ob = lathe(prof, m, loc=(x, y, 0))
        for v in ob.data.vertices:
            k = 1 + .22 * noise.noise(Vector((v.co.x * 9, v.co.y * 9, v.co.z * 2 + i * 5)))
            v.co.x *= k
            v.co.y *= k
        lump(x, y, .0, r * 1.25, r * 1.25, .06, m, .3, 4, i)


def shroom(x, y, r, h, cap, spot=None, tilt=0, lit=False):
    def go():
        rod((0, 0, 0), (0, 0, h), r * .28, plain('#d9cdb0', .8), r * .2)
        m = glow(cap, .8) if lit else cloth(cap)
        lathe([(0, h + r * .55), (r * .5, h + r * .46), (r * .88, h + r * .18), (r, h - r * .06), (r * .92, h - r * .1), (0, h)], m, seg=32)
        rnd = random.Random(int(x * 100 + r * 1000))
        if spot:
            for i in range(9):
                a, d = i * 2.4, r * .85 * math.sqrt((i + .3) / 9)
                z = h + r * .55 * (1 - (d / r) ** 2)
                lump(d * math.cos(a), d * math.sin(a), z, r * rnd.uniform(.08, .16), r * .12, r * .05, glow(spot) if lit else plain(spot, .8), .1, sub=2)
    group(go, (x, y, 0), (tilt, tilt * .6, 0))


SHROOMS = ((-.1, .08, .13, .2), (.12, .0, .1, .15), (-.02, -.15, .08, .11), (.13, .17, .055, .08), (-.2, -.08, .05, .07))


@model('mushroom', .65)
def mushrooms():
    for i, (x, y, r, h) in enumerate(SHROOMS):
        shroom(x, y, r, h, ('#a8372a', '#a8372a', '#96603a')[i % 3], '#eee3cc', .12 * (-1) ** i)
    leaves([(0, 0, .0, .12)], 60, .05, GREENS[:3], 2, 2.2)


@model('mushroom_glow', .75)
def mushrooms_glow():
    for i, (x, y, r, h) in enumerate(SHROOMS + ((.25, -.17, .07, .09), (-.24, .2, .045, .06))):
        shroom(x, y, r, h, ('#1f8f7a', '#2aa58a')[i % 2], '#c4ffee', .12 * (-1) ** i, True)


@model('reeds', .95)
def reeds():
    rnd = random.Random(3)
    for i in range(150):
        d, a = .24 * rnd.random() ** .6, rnd.uniform(0, TAU)
        x, y = d * math.cos(a), d * math.sin(a) * .85
        a += rnd.uniform(-.7, .7)
        L = rnd.uniform(.08, .2)
        tube([(x, y, 0), (x + L * .4 * math.cos(a), y + L * .4 * math.sin(a), .4), (x + L * math.cos(a), y + L * math.sin(a), .45)], .017, plain(rnd.choice(('#5e7a34', '#7a943f', '#93a356', '#4c6a2e')), .8), .002, res=2)
    for i in range(6):
        x, y, a = rnd.gauss(0, .12), rnd.gauss(0, .1), rnd.uniform(0, TAU)
        t = Vector((x + .13 * math.cos(a), y + .13 * math.sin(a), .6))
        rod((x, y, 0), t, .007, plain('#8a9a55', .8), seg=6)
        rod(t, t + Vector((.075 * math.cos(a), .075 * math.sin(a), .1)), .026, cloth('#6b4222'))


@model('lilypad', 1.0)
def lilypad():
    for i, (x, y, r, a) in enumerate(((-.16, .12, .2, .4), (.2, .05, .16, 2.2), (.0, -.24, .15, 4), (.23, .3, .09, 5), (-.33, -.14, .1, 1))):
        m = plain(('#39702f', '#4a8439', '#417a40')[i % 3], .55)
        pts = [(0, 0)] + [pol(r * (1 + .03 * math.sin(t * 9)), a + .22 + (TAU - .44) * t / 40) for t in range(41)]
        prism(pts, .0, .014, m, .005, loc=(x, y, 0))
        for k in range(9):
            q = a + .4 + (TAU - .8) * k / 8
            rod((x, y, .014), (x + r * .85 * math.cos(q), y + r * .85 * math.sin(q), .013), .005, plain('#7fae5c', .7), .002, seg=6)
    for lay, (n, r, c) in enumerate(((8, .075, '#e8a7c0'), (6, .05, '#f3cfdc'))):
        for k in range(n):
            q = k * TAU / n + lay * .3
            lump(.2 + r * .65 * math.cos(q), .05 + r * .65 * math.sin(q), .04 + lay * .02, r * .6, r * .27, .014, plain(c, .6), 0, sub=3, rot=(0, -.45, q))
    lump(.2, .05, .075, .02, .02, .016, plain('#e2b23a', .7), 0, sub=2)


@model('log', 1.7)
def log():
    bark = wood('#5a4430', 'x', .7)
    ob = cyl(0, 0, -.56 + .19, .18, 1.44, bark, rot=(0, math.pi / 2, 0), bevel=0, seg=64)
    ob.location = (0, 0, .18)
    rod((-.74, 0, .18), (.74, 0, .18), .165, wood(PINE, 'x'))
    rnd = random.Random(2)
    for i in range(26):
        a = -1.2 + 2.4 * rnd.random()
        x = rnd.uniform(-.6, .45)
        rod((x, .178 * math.sin(a), .18 + .178 * math.cos(a)), (x + rnd.uniform(.15, .3), .178 * math.sin(a + .05), .18 + .178 * math.cos(a + .05)), .017, bark, .006, seg=8)
    rod((.2, .1, .25), (.3, .34, .32), .045, bark, .03), rod((-.3, -.1, .25), (-.36, -.27, .3), .035, bark, .025)
    lump(-.12, .02, .345, .3, .11, .04, cloth('#4f6b33'), .6, 5, 1), lump(.42, -.04, .34, .13, .08, .03, cloth('#5d7a3b'), .6, 5, 4)
    group(lambda: shroom(0, 0, .05, .05, '#b9793f'), (.12, -.13, .3), (.5, 0, 0)), group(lambda: shroom(0, 0, .035, .04, '#b9793f'), (.2, -.14, .29), (.5, 0, 0))


@model('stump', .95)
def stump():
    pts = [pol(.27 * (1 + .07 * math.sin(3 * a + 1) + .05 * math.sin(7 * a) + .02 * math.sin(17 * a)), a) for a in [TAU * i / 96 for i in range(96)]]
    prism(pts, 0, .27, wood('#5a4430', 'z', .7), .015)
    prism([(x * .87, y * .87) for x, y in pts], .27, .012, wood('#b08a58', 'x'), .004)
    for k in (.72, .56, .4, .25, .12):
        tube([(x * k, y * k, .283) for x, y in pts[::8]], .0045, wood('#6e4e2c', 'x'), closed=True, res=2)
    line([(.02, .01), (.12, .09), (.22, .12)], .28, .012, plain('#2c1d10', 1), h=.005)
    for i in range(6):
        a = i * TAU / 6 + .3
        tube([(*pol(.22, a), .14), (*pol(.33, a), .06), (*pol(.42, a + .15), 0)], .065, wood('#5a4430', 'x', .7), .015)


@model('cactus', 1.05)
def cactus():
    g, sp = plain('#3f7a45', .6), plain('#e8e0c0', .7)
    def arm(a, b, r):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        rod(a, b, r * .86, g, seg=24), lump(*b, r * .86, r * .86, r * .86, g, 0)
        for i in range(10):
            q = u * math.cos(i * TAU / 10) + v * math.sin(i * TAU / 10)
            tube([a + q * r * .86, b + q * r * .86, b + q * r * .55 + d * r * .6, b + d * r * .88], r * .15, plain('#4f8f52', .6), res=3)
            for k in range(int((b - a).length / .08) + 2):
                p = a + (b - a) * min(1, k * .08 / max(.01, (b - a).length)) + q * r
                rod(p, p + q * .035, .004, sp, .001, seg=4)
        for i in range(5):
            q = u * math.cos(i * TAU / 5) + v * math.sin(i * TAU / 5)
            rod(b + q * r * .5 + d * r * .75, b + q * r * .75 + d * r * 1.05, .004, sp, .001, seg=4)
    arm((0, 0, 0), (0, 0, 1.1), .19)
    for s, h, y in ((-1, .5, .05), (1, .7, -.06)):
        arm((s * .16, y, h), (s * .33, y, h + .02), .095), arm((s * .35, y, h), (s * .35, y, h + .3), .095)
    for i in range(5):
        lump(*pol(.04, i * 1.26), 1.29, .04, .022, .02, plain('#d9527f', .6), 0, sub=2, rot=(0, -.5, i * 1.26))


def crystals(cols, spec, lit=0, z=0):
    """Six-sided points fanning out of a common base."""
    for i, (a, d, r, L, tilt) in enumerate(spec):
        c = cols[i % len(cols)]
        m = glow(c, lit) if lit else plain(c, .25)
        def go():
            hexa = lambda k: [pol(k, q * TAU / 6) for q in range(6)]
            prism(hexa(r), 0, L * .72, m, .006)
            lathe([(r, 0), (0, L * .3)], m, loc=(0, 0, L * .72), seg=6).data.polygons.foreach_set('use_smooth', [False] * 6)
        group(go, (*pol(d, a), z), (0, tilt, a))


SHARDS = [(.3, .04, .13, .85, .5), (2.4, .05, .11, .72, .6), (4.4, .05, .12, .66, .7), (1.4, .1, .08, .46, .85), (3.4, .1, .08, .5, .8), (5.4, .12, .07, .4, .9), (0, 0, .13, 1.0, .08)]


@model('ice_shard', 1.35)
def ice_shard():
    crystals(('#a9d8e8', '#c4e8f2', '#8cc4dc'), SHARDS)
    lump(0, 0, 0, .34, .34, .08, plain('#dcebf0', .8), .4, 4, 2)


@model('crystal', .95)
def crystal():
    lump(0, 0, 0, .3, .3, .05, glow('#8fe4ff', .5), .4, 4, 2)          # light pooling at the root
    group(lambda: crystals(('#5cc8ff', '#9be4ff', '#3aa6ec'), SHARDS), scale=.66)
    for i in range(7):
        rock(*pol(.24, i * .9), .03, .07, stone(STONE_D), i)


def hull(L, B, z, col, bow=1.0, n=40, h=.4, w=.07, stern=.72):
    """Clinker planking either side of a keel. Bow points to +X."""
    half = lambda t: B / 2 * (stern + (1 - stern) * math.sin(math.pi * min(1, t * 1.25) / 1.0 if t < .4 else math.pi / 2)) * (1 - max(0, (t - .4) / .6) ** 2.3 * bow)
    P = lambda t, k, zz: (-L / 2 + L * t, k * half(t), zz)
    for s in (-1, 1):
        for q in range(5):
            f = q / 4
            tube([P(t / n, s * (.72 + .28 * f), z + h * f + .06 * (t / n) ** 3) for t in range(0, n + 1, 4)], w * .62, wood(col, 'x'), res=3)
        tube([P(t / n, s, z + h + .05 + .08 * (t / n) ** 3) for t in range(0, n + 1, 4)], w * .72, wood(OAK if col != OAK else '#8a6238', 'x'), res=4)
    return half


@model('boat', 2.55)
def boat():
    def go():
        half = hull(2.2, .95, .06, OAK, h=.3, w=.06)
        out = [(-1.1 + 2.2 * t / 30, half(t / 30) * .74) for t in range(31)]
        prism(out + [(x, -y) for x, y in reversed(out)], .03, .03, wood('#4f351d', 'x'), 0)
        for i in range(5):
            y = -.24 + i * .12
            x1 = .62 - abs(y) * 1.2
            box((-1.02 + x1) / 2, y, .06, x1 + 1.02, .105, .025, wood('#7a5530', 'x'), .008)
        for x in (-.62, 0, .5):
            w = 2 * half((x + 1.1) / 2.2) - .04
            box(x, 0, .27, .19, w, .04, wood(PINE, 'y'), .012)
        box(-1.08, 0, .08, .06, .72, .32, wood(OAK, 'y'))
        for s in (-1, 1):
            rod((-.75, s * .2, .33), (.55, s * .24, .33), .02, wood(PINE, 'x'))
            prism([(.5, -.045), (.86, -.06), (.88, .06), (.5, .045)], .315, .025, wood(PINE, 'x'), .01, loc=(0, s * .25, 0))
            ring(.05, s * .47, .42, .035, .01, metal(IRON), rot=(math.pi / 2, 0, 0))
        for i in range(4):
            ring(-.85, .02, .1 + i * .02, .12 - i * .018, .014, cloth(ROPE))
    group(go, rot=(0, 0, math.pi / 2))


@model('anchor', .95)
def anchor():
    m = metal(IRON)
    rod((0, -.3, .06), (0, .27, .06), .036, m, .03), ring(0, .32, .06, .055, .016, m)
    rod((-.18, .19, .06), (.18, .19, .06), .026, wood(OAK, 'x'))
    for s in (-1, 1):
        lump(s * .19, .19, .06, .032, .032, .032, m, 0)
        tube([(0, -.31, .06), (s * .13, -.27, .06), (s * .24, -.15, .06), (s * .28, -.03, .06)], .04, m, .022)
        prism([(s * .2, -.09), (s * .36, -.07), (s * .29, .07)], .04, .04, m, .01)
    for i in range(9):
        a = 1.2 + i * .42
        ring(.0 + (.1 + i * .028) * math.cos(a) + .12, .3 + (.08 + i * .008) * math.sin(a) - .02, .03, .034, .01, m, rot=(1.2 * (i % 2), 0, a + 1.57))


# ------------------------------------------------------------------- grand

def plinth(r, z=.3, sq=False, c=MARBLE_D):
    if sq:
        box(0, 0, 0, r * 2, r * 2, z * .4, stone(c), .03), box(0, 0, z * .4, r * 1.7, r * 1.7, z * .6, stone(MARBLE), .025)
    else:
        lathe([(0, 0), (r, 0), (r, z * .35), (r * .92, z * .45), (r * .86, z * .5), (r * .86, z * .9), (r * .9, z), (0, z)], stone(c), bevel=.012, seg=72)


@model('statue_angel', 1.6)
def angel():
    plinth(.6)
    m = stone(MARBLE_L, scale=8)
    group(lambda: figure(m, .3, 1.15), (0, -.08, 0))
    for s in (-1, 1):
        for row, (n, L0, w, c) in enumerate(((9, .62, .06, MARBLE), (7, .4, .055, MARBLE_L), (5, .22, .05, '#cfc8ba'))):
            for i in range(n):
                q = i / (n - 1)
                a = math.pi / 2 - s * (1.75 - q * 1.35)
                L = L0 * (.7 + .3 * math.sin(math.pi * (.25 + q * .6)))
                p = Vector((s * (.08 + .05 * (1 - q)), .1, 1.3 - .06 * q + row * .04))
                e = p + Vector((*pol(L, a), -.12 - .1 * q))
                mid = (p + e) / 2
                lump(*mid, L / 2, w, .018, stone(c, scale=8), .03, sub=3, rot=(0, (.12 + .1 * q) / L, a))
        tube([(s * .06, .08, 1.36), (s * .3, .13, 1.44), (s * .58, .02, 1.32)], .04, m, .02)
    ring(0, -.07, 1.72, .14, .013, metal(GOLD))


@model('statue_warrior', 1.35)
def warrior():
    plinth(.54)
    m = stone(MARBLE, scale=8)
    group(lambda: figure(m, .3, 1.1, cape=stone(MARBLE_D, scale=8), arms=None), (0, 0, 0))
    lump(0, -.0, 1.46, .115, .13, .12, m, 0), box(0, .02, 1.53, .035, .28, .1, stone(MARBLE_D), .012)
    tube([(.21, 0, 1.18), (.3, -.13, .98), (.25, -.28, 1.0)], .06, m, .05), tube([(-.21, 0, 1.18), (-.33, -.08, 1.0), (-.3, -.2, 1.0)], .06, m, .05)
    st = metal(STEEL)
    prism([(-.035, -.33), (0, -.42), (.035, -.33), (.03, .05), (-.03, .05)], 1.03, .03, st, .008, loc=(.25, -.1, 0), rot=(0, 0, .15))
    box(.255, -.06, 1.03, .18, .04, .045, metal(GOLD), rot=(0, 0, .15)), rod((.25, -.04, 1.05), (.24, .08, 1.05), .02, cloth('#4a2a1e'))
    lathe([(0, .06), (.05, .055), (.06, .035), (.14, .025), (.17, .0), (.17, -.02), (0, 0)], st, loc=(-.33, -.24, 1.0), rot=(.75, -.25, 0)), 


@model('statue_dragon', 2.1)
def dragon():
    plinth(.88, .3)
    m, d = stone('#7d7466', scale=8), stone('#665e52', scale=8)
    c = [(*pol(.44 + .02 * math.sin(k), .6 + k * .46), .42 + k * .012) for k in range(11)]
    tail = [(*pol(.58, .2), .36), (*pol(.7, -.35), .33), (*pol(.74, -.8), .33)]
    tube(tail[::-1] + c, .035, m, .15, res=8)
    for i, p in enumerate(c):
        a = math.atan2(p[1], p[0])
        for q in (0, .23):
            lathe([(.04, 0), (0, .11)], d, loc=(*pol(.45, a + q), .5 + i * .02), seg=6)
    hx, hy = pol(.44, .6 + 10.4 * .46)
    tube([c[-1], (*pol(.3, .6 + 10.9 * .46), .85), (.08, -.16, 1.1), (.2, -.36, 1.05)], .15, m, .085, res=8)
    lump(.24, -.42, 1.05, .1, .15, .08, m, .1, rot=(0, 0, .45)), lump(.3, -.56, 1.02, .06, .1, .05, m, .1, rot=(0, 0, .45))
    for s in (-1, 1):
        tube([(.22 + s * .05, -.36, 1.12), (.17 + s * .1, -.22, 1.2), (.1 + s * .13, -.1, 1.2)], .024, stone(BONE, scale=8), .005)
        lump(.245 + s * .062, -.46, 1.1, .018, .018, .015, glow('#ff7a2a'), 0, sub=2)
        root, tip = Vector((0, .12, .95)), Vector((s * .72, .42, 1.15))
        bones = [Vector((s * .78, .02, .85)), Vector((s * .55, -.12, .8)), Vector((s * .27, -.08, .8))]
        tube([root, Vector((s * .35, .45, 1.2)), tip], .04, m, .018)
        prev = tip
        import bmesh
        from kit import _obj
        bm = bmesh.new()
        el = bm.verts.new(Vector((s * .35, .42, 1.18)))
        for b in bones + [root]:
            if b is not root:
                tube([(s * .35, .43, 1.19), b], .02, m, .008)
            mid = (prev + b) / 2
            mid = mid + (Vector((s * .35, .42, 1.18)) - mid) * .2 - Vector((0, 0, .05))
            bm.faces.new((el, bm.verts.new(prev), bm.verts.new(mid), bm.verts.new(b)))
            prev = b
        _obj(bm, d).modifiers.new('t', 'SOLIDIFY').thickness = .015


@model('statue_bust', 1.0)
def bust():
    plinth(.33, .5, True)
    m = stone(MARBLE_L, scale=8)
    lathe([(0, .5), (.13, .5), (.08, .58), (.1, .62), (0, .62)], m)
    lump(0, 0, .72, .21, .12, .12, m, .08), rod((0, 0, .78), (0, -.01, .92), .055, m)
    lump(0, -.02, 1.0, .09, .115, .12, m, .05), lump(0, .02, 1.04, .102, .11, .105, m, .4, 5, 3)
    lump(0, -.14, .99, .02, .03, .03, m, 0, sub=2)
    for i in range(12):
        a = math.pi * (i / 11) - .1
        lump(.105 * math.cos(a), .02 + .1 * math.sin(a), 1.09, .03, .014, .01, metal(GOLD), 0, sub=2, rot=(0, 0, a + 1.2))


@model('gargoyle', 1.05)
def gargoyle():
    plinth(.37, .25)
    m, d = stone('#6b665e', scale=8), stone('#524e47', scale=8)
    lump(0, .04, .5, .17, .2, .22, m, .12), lump(0, -.16, .72, .11, .13, .1, m, .12), lump(0, -.27, .68, .065, .06, .05, m, .1)
    for s in (-1, 1):
        lump(s * .15, -.02, .42, .09, .15, .13, m, .1), tube([(s * .14, -.05, .6), (s * .17, -.2, .45), (s * .12, -.28, .28)], .05, m, .04)
        for k in range(3):
            rod((s * .12 + (k - 1) * .03, -.28, .28), (s * .12 + (k - 1) * .045, -.35, .25), .015, d, .004)
        tube([(s * .06, -.12, .8), (s * .13, -.03, .88), (s * .17, .05, .84)], .025, d, .005)
        lump(s * .045, -.24, .76, .018, .018, .014, glow('#e8582a'), 0, sub=2)
        E, tips = Vector((s * .27, .24, .95)), [Vector((s * .46, .26, .88)), Vector((s * .46, .05, .75)), Vector((s * .33, -.04, .68)), Vector((s * .1, .06, .68))]
        tube([(s * .08, .1, .7), E], .03, m, .02)
        import bmesh
        from kit import _obj
        bm = bmesh.new()
        e = bm.verts.new(E)
        for a, b in zip(tips, tips[1:]):
            mid = (a + b) / 2 + (E - (a + b) / 2) * .22
            bm.faces.new((e, bm.verts.new(a), bm.verts.new(mid), bm.verts.new(b)))
        _obj(bm, d).modifiers.new('t', 'SOLIDIFY').thickness = .012
        for t in tips[:3]:
            tube([E, t], .017, m, .006)
    tube([(0, .2, .35), (.1, .33, .3), (.25, .3, .28)], .035, m, .012)


@model('obelisk', 1.0)
def obelisk():
    box(0, 0, 0, .8, .8, .14, stone(MARBLE_D), .03), box(0, 0, .14, .62, .62, .12, stone(STONE), .025)
    box(0, 0, .26, .48, .48, 2.3, stone('#6e685c'), .02, taper=.62), box(0, 0, 2.56, .3, .3, .3, metal(GOLD), .008, taper=.02)
    g = glow(ARC, .9)
    for k in range(4):
        def runes():
            for i in range(5):                        # cut into the lean of each face
                t = .1 + i * .17
                w = .24 - .092 * t
                box(0, -w - .002, .26 + 2.3 * t, .085 if i % 2 else .05, .012, .16, g, .003)
        group(runes, rot=(0, 0, k * TAU / 4))
    line([(-.33, -.33), (.33, -.33), (.33, .33), (-.33, .33)], .138, .022, g, True)


@model('column_ornate', 1.05)
def column():
    box(0, 0, 0, .88, .88, .14, stone(MARBLE_D), .03)
    lathe([(0, .14), (.4, .14), (.42, .19), (.39, .24), (.35, .28), (0, .28)], stone(MARBLE), seg=72)
    pts = [pol(.29 - .026 * abs(math.sin(a * 10)), a) for a in [TAU * i / 160 for i in range(160)]]
    prism(pts, .28, 1.9, stone(MARBLE_L), .01)
    lathe([(.0, 2.12), (.3, 2.12), (.33, 2.17), (.3, 2.22), (0, 2.22)], metal(GOLD), seg=72)
    for i in range(12):
        a = i * TAU / 12
        lump(*pol(.31, a), 2.3, .075, .045, .085, stone(MARBLE_L), .05, sub=3, rot=(0, .5, a))
    lathe([(0, 2.42), (.1, 2.42), (.13, 2.39), (.24, 2.39), (.27, 2.35), (.25, 2.28), (0, 2.28)], stone(MARBLE), seg=72)
    prism(spiky(.2, 8, .6), 2.39, .012, stone(MARBLE_L), .004), lump(0, 0, 2.42, .07, .07, .04, metal(GOLD), 0)


@model('fountain_grand', 2.8)
def fountain_grand():
    blocks_ring(1.2, 28, 0, .2, .3, (MARBLE_D, MARBLE), 7, .22)
    lathe([(1.08, .3), (1.33, .3), (1.35, .34), (1.33, .4), (1.08, .4), (1.06, .35)], stone(MARBLE_L), seg=128)
    group(lambda: water(1.1, .26, '#2f718c', 8))
    lathe([(0, 0), (.3, 0), (.24, .3), (.2, .5), (.42, .58), (.6, .7), (.62, .76), (.55, .76), (.4, .68), (0, .66)], stone(MARBLE), seg=96)
    cyl(0, 0, .69, .52, .03, plain('#3f8aa5', .6), bevel=0, seg=72)
    lathe([(0, .6), (.12, .6), (.09, .95), (.2, 1.02), (.27, 1.1), (.23, 1.1), (.12, 1.05), (0, 1.05)], stone(MARBLE_L), seg=72)
    cyl(0, 0, 1.05, .215, .025, plain('#5aa6bd', .6), bevel=0)
    lathe([(0, 1.0), (.045, 1.0), (.04, 1.22), (.08, 1.28), (0, 1.38)], metal(GOLD))
    w = plain('#b9e0ea', .5)
    for i in range(8):
        a = i * TAU / 8
        tube([(*pol(.58, a), .76), (*pol(.72, a), .7), (*pol(.8, a), .28)], .02, w, .034), ring(*pol(.81, a), .27, .07, .008, w), ring(*pol(.81, a), .27, .11, .005, w)
        tube([(*pol(.24, a + .4), 1.1), (*pol(.33, a + .4), 1.05), (*pol(.38, a + .4), .74)], .012, w, .02)
        lump(*pol(1.21, a + .39), .43, .07, .07, .06, metal(GOLD), 0)


@model('throne_grand', 1.75)
def throne_grand():
    m, g, v = stone('#6b655a'), metal(GOLD), cloth(VELVET)
    box(0, -.05, 0, 1.3, 1.4, .1, stone(STONE_D), .03), box(0, -.02, .1, 1.05, 1.1, .1, m, .03), box(0, 0, .2, .9, .86, .3, m, .03)
    lump(0, -.08, .52, .3, .34, .08, v, .05)
    for s in (-1, 1):
        box(s * .41, -.06, .5, .16, .8, .2, m, .03), box(s * .41, -.02, .7, .1, .56, .03, v, .012)
        lump(s * .41, -.44, .73, .085, .085, .07, g, .1), box(s * .52, .43, .2, .14, .18, 1.3, m, .03), lathe([(.08, 0), (.09, .04), (0, .22)], g, loc=(s * .52, .43, 1.5))
    box(0, .45, .2, .92, .15, 1.2, m, .03), box(0, .35, .6, .6, .05, .7, v, .02)
    crest = [(-.5, 0), (.5, 0), (.38, .12), (.2, .13), (0, .24), (-.2, .13), (-.38, .12)]
    prism(crest, 1.4, .07, g, .02, loc=(0, .4, 0)), prism(spiky(.13, 5, .45, math.pi / 2), 1.47, .04, metal('#e8cf72'), .01, loc=(0, .5, 0))
    lump(0, .5, 1.52, .04, .04, .03, plain('#b3202e', .15), 0)
    for s in (-1, 1):
        lump(s * .27, .46, 1.48, .032, .032, .025, plain('#2c5fae', .15), 0)


@model('dais', 3.4)
def dais():
    for i, c in enumerate((MARBLE_D, MARBLE, MARBLE_L)):
        w, h, q = 3.2 - i * .52, 2.4 - i * .52, .24
        box(0, 0, i * .12, w - .2, h - .2, .11, stone(c), .01)
        rnd = random.Random(i)
        for axis, L, off in ((0, w, h), (1, h, w)):       # each step edged in cut stone
            n = max(4, round(L / .5))
            for k in range(n):
                t = -L / 2 + L * (k + .5) / n
                for s in (-1, 1):
                    if axis and (k == 0 or k == n - 1):
                        continue
                    p = (t, s * (off / 2 - q / 2)) if not axis else (s * (off / 2 - q / 2), t)
                    box(*p, i * .12, (L / n - .012) if not axis else q, q if not axis else (L / n - .012), .12 + rnd.uniform(0, .004), stone(rnd.choice((c, c, MARBLE))), .018)
    line([(-.83, -.43), (.83, -.43), (.83, .43), (-.83, .43)], .352, .035, metal(GOLD), True)
    band(.3, .03, .352, metal(GOLD)), prism(spiky(.28, 8, .5), .35, .01, metal(GOLD), .003)


@model('altar_grand', 2.15)
def altar_grand():
    box(0, 0, 0, 1.96, 1.06, .12, stone(MARBLE_D), .03), box(0, 0, .12, 1.6, .74, .6, stone(MARBLE), .03), box(0, 0, .72, 1.86, .96, .12, stone(MARBLE_L), .03)
    f = lambda x, y: -max(0, abs(x) - .9) * 5 - max(0, -y - .46) * 6 + .004 * math.sin(x * 30)
    sheet(1.6, .56, .846, cloth(VELVET), fn=lambda x, y: .003 * math.sin(x * 30), loc=(0, -.12), thick=.008)
    for y in (-.37, .13):
        sheet(1.6, .035, .855, metal(GOLD), ny=3, fn=lambda x, y: .003 * math.sin(x * 30), loc=(0, y), thick=.006)
    for x in (-.55, .55):
        prism(spiky(.12, 4, .35), .856, .008, metal(GOLD), .003, loc=(x, -.12, 0))
    lathe([(0, 0), (.09, 0), (.08, .02), (.025, .05), (.025, .12), (.11, .18), (.12, .26), (.1, .26), (.085, .19), (0, .16)], metal(GOLD), loc=(0, .14, .85)), cyl(0, .14, 1.05, .095, .02, plain('#5a0f14', .3), bevel=0)
    box(0, -.17, .86, .34, .26, .04, cloth('#40261b'), .01)
    for s in (-1, 1):
        box(s * .08, -.17, .9, .145, .22, .02, plain('#e6dab8', .9), .006, rot=(0, s * .1, 0))
        for i in range(5):
            box(s * .08, -.095 - i * .032, .921, .1, .008, .002, plain('#5a4a36', .9), 0, rot=(0, s * .1, 0))
        for x, h in ((.8, .22), (.66, .14)):
            lathe([(0, 0), (.06, 0), (.03, .03), (.055, .05), (0, .05)], metal(GOLD), loc=(s * x, .3, .84)), candle(s * x, .3, .89, h, .036)


@model('menhir', 1.05)
def menhir():
    rock(0, .02, .7, .36, stone('#6a6459'), 12, 2.1)
    g = glow(ARC, .85)
    tube([(-.05, -.2, 1.16), (.06, -.12, 1.3), (-.06, -.03, 1.42), (.06, .06, 1.45)], .013, g)
    for i in range(6):
        rock(*pol(.38, i * 1.1), .04, .08 + .02 * (i % 2), stone(STONE_D), i + 40)
    leaves([(*pol(.36, a), .02, .07) for a in (.5, 2.2, 3.9, 5.2)], 130, .05, GREENS[:3], 4, 2.4)
    lump(.13, .15, 1.27, .12, .1, .05, cloth('#4f6b33'), .6, 5, 3)


@model('great_bell', 1.35)
def great_bell():
    b = metal(BRASS, .9, .3)
    lathe([(0, 1.02), (.14, 1.0), (.24, .93), (.29, .78), (.32, .5), (.4, .25), (.54, .08), (.56, .02), (.5, .02), (.36, .22), (0, .3)], b, seg=96)
    for r, z in ((.545, .1), (.43, .22), (.335, .47), (.29, .82)):
        ring(0, 0, z, r, .014, metal(GOLD))
    for i in range(12):
        lump(*pol(.365, i * TAU / 12), .37, .03, .03, .03, metal(GOLD), 0, sub=3)
    ring(0, 0, 1.08, .1, .032, metal(IRON), rot=(math.pi / 2, 0, 0))
    for s in (-1, 1):
        ring(s * .07, 0, 1.03, .06, .02, metal(IRON), rot=(math.pi / 2, 0, math.pi / 2))


@model('tapestry', 1.75)
def tapestry():
    f = lambda x, y: .02 + .018 * math.sin(x * 14) + .006 * math.sin(y * 9)
    for k, c in ((0, VELVET_D), (.07, '#b99038'), (.095, VELVET)):
        sheet(1.0 - 2 * k, 1.42 - 2 * k, .003 + k * .15, cloth(c), fn=f, thick=.01)
    g = cloth('#d2ac48')
    prism(spiky(.23, 8, .45, math.pi / 8), .06, .01, g, .003), cyl(0, 0, .07, .09, .012, cloth('#2f3f5c'), seg=32), prism(spiky(.07, 4, .4), .08, .01, g, .002)
    for s in (-1, 1):
        prism([(-.12, 0), (0, -.07), (.12, 0), (0, .07)], .058, .01, g, .003, loc=(0, s * .43, 0))
        for t in (-1, 1):
            prism(spiky(.06, 4, .4), .058, .01, g, .003, loc=(t * .28, s * .47, 0))
        lump(s * .57, .74, .05, .04, .04, .04, metal(GOLD), 0)
    rod((-.56, .74, .05), (.56, .74, .05), .026, wood(OAK, 'x'))
    for i in range(24):
        rod((-.48 + i * .0417, -.7, .03), (-.48 + i * .0417, -.79, .02), .011, g, seg=6)


# ------------------------------------------------------------------ arcane

def runes(r, n, z, size, mat, seed=1):
    rnd = random.Random(seed)
    for i in range(n):
        a = i * TAU / n
        pts = [(rnd.choice((-1, 0, 1)) * size * .32, y * size * .5) for y in (-1, 0, 1)]
        def go():
            line(pts, 0, size * .13, mat), line([(-size * .25, rnd.choice((-.2, .2)) * size), (size * .25, 0)], 0, size * .12, mat)
        group(go, (*pol(r, a), z), (0, 0, a - math.pi / 2))


@model('magic_circle', 2.85)
def magic_circle():
    a, b = glow('#39a5dc', .9), glow(ARC_L)
    for r, w in ((1.35, .035), (1.08, .025), (.74, .03), (.3, .03)):
        band(r, w, 0, a)
    runes(1.215, 22, .001, .15, b, 4)
    for t in (0, math.pi / 3):
        line([pol(1.08, t + k * TAU / 3 + math.pi / 2) for k in range(3)], .002, .025, a, True)
    for k in range(6):
        p = pol(.9, k * TAU / 6 + math.pi / 2)
        group(lambda: (band(.1, .018, 0, b), prism(spiky(.05, 4, .4), 0, .006, b, 0)), (*p, .004))
    line(spiky(.72, 6, .58, math.pi / 2), .003, .022, b, True), prism(spiky(.24, 8, .4), .004, .006, b, 0)


@model('summoning_circle', 2.65)
def summoning_circle():
    a, b = glow('#c22a1c', .9), glow('#ff9a72')
    for r, w in ((1.26, .045), (1.03, .03), (.42, .03)):
        band(r, w, 0, a)
    runes(1.145, 18, .001, .14, b, 9)
    line([pol(1.03, math.pi / 2 + k * 2 * TAU / 5) for k in range(5)], .002, .04, b, True)
    prism(spiky(.16, 3, .4, math.pi / 2), .003, .006, b, 0)
    for k in range(5):
        x, y = pol(1.03, math.pi / 2 + k * TAU / 5)
        lump(x, y, .004, .11, .1, .012, plain('#2a0d0c', .7), .5, 4, k), candle(x, y, .01, .09 + .03 * (k % 2), .045)


@model('scrying_pool', 2.25)
def scrying_pool():
    blocks_ring(.96, 20, 0, .2, .1, (MARBLE_D, MARBLE), 3, .24)
    lathe([(.8, .09), (.9, .09), (.9, .13), (.8, .13)], metal(GOLD), seg=96)
    cyl(0, 0, 0, .81, .03, plain('#0f3344', .6), bevel=0, seg=72)
    for i, r in enumerate((.18, .36, .54, .7)):
        band(r, .02 - i * .003, .03, glow(('#8fdcf5', '#4ba9cf', '#2f7fa3', '#205f7e')[i], .8))
    rnd = random.Random(5)
    for i in range(34):
        s = rnd.uniform(.006, .016)
        lump(*pol(.76 * math.sqrt(rnd.random()), rnd.uniform(0, TAU)), .034, s, s, .004, glow('#c9f2ff', .9), 0, sub=2)
    prism(spiky(.1, 4, .3), .032, .006, glow(ARC_L), 0)
    group(lambda: runes(.97, 10, 0, .13, glow(ARC, .8), 6), (0, 0, .112))


@model('portal_arch', 2.05)
def portal_arch():
    for s in (-1, 1):
        box(s * .72, 0, 0, .42, .62, .14, stone(MARBLE_D), .03)
        for i in range(4):
            box(s * .7, 0, .14 + i * .3, .3, .42, .285, stone((MARBLE, MARBLE_D)[i % 2]), .025)
    n = 9
    for i in range(n):                                  # voussoirs, leaning toward the reader
        a = math.pi * (i + .5) / n
        box(.7 * math.cos(a), -.02, 1.36 + .55 * math.sin(a), .3, .44, .24, stone((MARBLE, MARBLE_L)[i % 2]), .02, rot=(0, math.pi / 2 - a, 0))
    # the gate itself spills out over the floor in front and behind
    for i, (k, c, st) in enumerate(((1, '#3a1c66', .8), (.8, '#5f35a3', .85), (.58, '#8a5bd6', .95), (.34, '#c3a0f5', 1), (.14, '#f1e6ff', 1))):
        for s in (-1, 1):
            pts = [(.53 * k * math.cos(q), s * (.2 + .32 * k * math.sin(q) * (1 + .08 * math.sin(q * 7 + i)))) for q in [math.pi * t / 32 for t in range(33)]]
            prism(pts if s > 0 else pts[::-1], .01 + i * .01, .008, glow(c, st), 0)
    for i, s in enumerate((-1, 1)):
        lump(s * .7, -.23, .9, .05, .03, .05, glow(VIOLET), 0)
    box(0, -.02, 2.0, .26, .5, .1, metal(GOLD), .02), lump(0, -.02, 2.12, .08, .1, .05, glow('#c9a5ff'), 0)


@model('crystal_ball', .75)
def crystal_ball():
    b = metal(BRASS)
    lathe([(0, 0), (.27, 0), (.28, .03), (.24, .06), (.17, .08), (.15, .12), (0, .12)], b)
    for i in range(4):
        a = i * TAU / 4 + .78
        tube([(*pol(.25, a), .04), (*pol(.24, a), .16), (*pol(.19, a), .26)], .026, metal(GOLD), .012), lump(*pol(.27, a), .02, .035, .035, .03, metal(GOLD), 0)
    lump(0, 0, .28, .2, .2, .2, plain('#5fa9c9', .2), 0, sub=5)
    for i in range(4):
        q = i * 1.6
        tube([(*pol(.03 + .03 * k, q + k * .5), .28 + math.sqrt(max(0, .2 ** 2 - (.03 + .03 * k) ** 2)) + .001) for k in range(5)], .012, glow('#bfeeff'), .002)
    lump(-.06, .07, .455, .04, .03, .01, glow('#f2fcff'), 0, sub=3, rot=(-.4, -.35, .6))


@model('orrery', 1.55)
def orrery():
    lathe([(0, 0), (.68, 0), (.7, .04), (.66, .1), (0, .1)], wood(OAK, 'x'), seg=80), cyl(0, 0, .1, .6, .015, cloth('#1f2a47'), bevel=0, seg=80)
    b = metal(BRASS)
    lathe([(.59, .1), (.63, .1), (.63, .13), (.59, .13)], metal(GOLD), seg=96)
    rnd = random.Random(3)
    for i in range(46):
        lump(*pol(.56 * math.sqrt(rnd.random()), rnd.uniform(0, TAU)), .117, .007, .007, .003, plain('#e8d9a0'), 0, sub=1)
    for i in range(24):
        box(*pol(.655, i * TAU / 24), .1, .04 if i % 6 else .06, .012, .012, metal(GOLD), .002, rot=(0, 0, i * TAU / 24))
    rod((0, 0, .1), (0, 0, .5), .025, b), lump(0, 0, .55, .1, .1, .1, metal('#e8c94a', .5, .25), 0)
    for i in range(10):
        lathe([(.018, 0), (0, .06)], metal(GOLD), loc=(*pol(.095, i * TAU / 10), .55), rot=(0, math.pi / 2, i * TAU / 10), seg=8)
    for r, a, q, c, t in ((.2, .4, .032, '#b98a5a', .05), (.32, 2.1, .046, '#4f86b8', -.08), (.43, 3.9, .038, '#b0452e', .06), (.54, 5.4, .06, '#c9a878', -.04)):
        ring(0, 0, .5, r, .008, b, rot=(t, t * .7, 0)), rod((0, 0, .46), (*pol(r, a), .5), .008, b), lump(*pol(r, a), .53, q, q, q, stone(c, .1, 9), 0)
    ring(*pol(.54, 5.4), .53, .085, .008, metal(GOLD), rot=(.4, .2, 0), flat=.4), lump(*pol(.385, 2.18), .53, .014, .014, .014, stone(BONE), 0, sub=2)


def open_book(w, d, z, cover, tilt=0, lit=False):
    def go():
        box(0, 0, 0, w * 2 + .04, d + .04, .02, cloth(cover), .008)
        for s in (-1, 1):
            sheet(w, d, .02, plain('#e4d8b6' if s < 0 else '#d9cca6', .9), nx=20, ny=4, fn=lambda x, y: .035 * math.sin(math.pi * min(1, (s * x / w + .5) * .9 + .1)) ** .6, loc=(s * w / 2, 0), thick=.01)
            for i in range(6):
                L = w * (.68 if i != 5 else .4)
                box(s * w / 2, d * (.33 - i * .125), .065, L, d * .035, .002, glow(ARC) if lit and i % 2 else plain('#5a4a36', .9), 0, rot=(0, s * .05, 0))
        box(.02, -d / 2 - .03, .05, .025, .1, .004, cloth(VELVET), 0)
    group(go, (0, 0, z), (tilt, 0, 0))


@model('lectern', .85)
def lectern():
    box(0, .02, 0, .46, .4, .07, wood(OAK, 'x'), .02), box(0, .04, .07, .13, .13, .65, wood(OAK, 'z'))
    group(lambda: (box(0, 0, 0, .6, .42, .04, wood('#7d5630', 'x'), .014), box(0, -.21, .02, .6, .04, .05, wood(OAK, 'x'), .012)), (0, 0, .74), (.3, 0, 0))
    group(lambda: open_book(.23, .3, 0, '#5a2620'), (0, .0, .79), (.3, 0, 0))
    candle(.255, .16, .84, .08, .026)


def flask(x, y, z, c, r=.08, tall=False):
    if tall:
        lathe([(0, 0), (r * .6, 0), (r * .62, .2), (r * .75, .21), (r * .5, .21), (r * .45, .02)], plain('#bcd2d6', .2), loc=(x, y, z)), cyl(x, y, z + .02, r * .5, .13, plain(c, .3), bevel=0, seg=24)
        return
    lathe([(0, 0), (r * .7, 0), (r, r * .7), (r * .7, r * 1.4), (r * .3, r * 1.8), (r * .3, r * 2.4), (r * .42, r * 2.5)], plain(c, .15), loc=(x, y, z), seg=36)
    ring(x, y, z + r * 2.4, r * .36, r * .1, plain('#d8e6e8', .2)), cyl(x, y, z + r * 2.2, r * .26, r * .25, plain('#1f1a18'), bevel=0, seg=20)


@model('alchemy_bench', 2.15)
def alchemy_bench():
    boards(0, 0, .5, 1.84, .84, .055, 5, OAK, 'x', seed=8)
    for s in (-1, 1):
        box(s * .95, 0, .5, .09, .86, .062, wood(OAK, 'y')), [box(s * .88, t * .32, 0, .1, .1, .5, wood(OAK, 'z')) for t in (-1, 1)]
    lump(.42, .1, .556, .18, .12, .004, plain('#2d2016', .9), .5, 4, 2)
    for x, y, c, r in ((-.72, .2, '#2f9a7a', .095), (-.5, .27, '#b8446a', .07), (-.33, .15, '#3c74c4', .085), (-.12, .28, '#c9a93a', .065)):
        flask(x, y, .555, c, r)
    box(.12, .3, .555, .3, .09, .1, wood(PINE, 'x'))
    for i, c in enumerate(('#a43fb8', '#4fb85a', '#d0702c')):
        flask(.03 + i * .09, .3, .6, c, .06, True)
    ring(.66, -.02, .74, .11, .014, metal(IRON)), [rod((.66 + .11 * math.cos(a), -.02 + .11 * math.sin(a), .74), (.66 + .14 * math.cos(a), -.02 + .14 * math.sin(a), .55), .01, metal(IRON)) for a in (0, 2.1, 4.2)]
    flame(.66, -.02, .57, .04, .1, 3)
    lathe([(0, .02), (.09, .03), (.13, .1), (.12, .16), (.14, .17), (.155, .1), (.1, 0), (0, 0)], metal(IRON), loc=(.66, -.02, .75)), cyl(.66, -.02, .82, .12, .02, plain('#58a85e', .3), bevel=0)
    lathe([(0, .02), (.05, .03), (.085, .1), (.1, .1), (.07, 0), (0, 0)], stone(MARBLE), loc=(.3, -.2, .555)), rod((.3, -.2, .6), (.37, -.13, .74), .018, stone(MARBLE_L), .012)
    group(lambda: open_book(.15, .22, 0, '#2f4a3a'), (-.42, -.2, .555), (0, 0, .12)), candle(-.78, -.22, .555, .1)
    for i in range(7):
        lump(.02 + .05 * (i % 4), -.28 + .04 * (i // 4), .56, .016, .03, .006, plain('#5a8a3a', .8), .1, sub=2, rot=(0, 0, i))


@model('rune_stone', .85)
def rune_stone():
    rock(0, 0, .22, .3, stone('#5b564d'), 27, 1.05)
    g = glow(ARC)
    from kit import bpy
    bpy.context.view_layer.update()
    top = bpy.context.scene.objects[-1]
    dg = bpy.context.evaluated_depsgraph_get()
    def drape(pts, w):                                   # lay the rune on the stone
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(8):
                x, y = x0 + (x1 - x0) * k / 7, y0 + (y1 - y0) * k / 7
                ok, p, *_ = bpy.context.scene.ray_cast(dg, (x, y, 5), (0, 0, -1))
                if ok:
                    out.append((x, y, p.z + .004))
        for a, b in zip(out, out[1:]):
            if a != b:
                rod(a, b, w, g, seg=8)
    drape([(-.09, .14), (.07, .03), (-.06, -.04), (.09, -.15)], .013), drape([(-.13, .0), (-.06, -.04)], .01), drape([(.07, .03), (.14, .08)], .01)
    for i in range(6):
        rock(*pol(.31, i * 1.05), .02, .06, stone(STONE_D), i + 9)


@model('arcane_pylon', 1.0)
def arcane_pylon():
    plinth(.36, .3, True)
    line([(-.26, -.26), (.26, -.26), (.26, .26), (-.26, .26)], .3, .022, glow(VIOLET, .9), True)
    for i in range(4):
        a = i * TAU / 4 + math.pi / 4
        tube([(*pol(.32, a), .3), (*pol(.3, a), .8), (*pol(.17, a), 1.15)], .05, stone(MARBLE_D), .025), lump(*pol(.165, a), 1.17, .03, .03, .035, metal(GOLD), 0)
    def gem(r, h, m):
        lathe([(0, -h), (r, 0), (0, h)], m, seg=6).data.polygons.foreach_set('use_smooth', [False] * 12)
    for i, c in enumerate(('#8a55d8', '#b48aef')):
        group(lambda: gem(.17 - i * .06, .36 + i * .05, glow(c, .85 + i * .15)), (0, 0, 1.2), (0, 0, i * .5))
    prism(spiky(.12, 6, .3), 1.58, .004, glow('#f3eaff'), 0)
    for i in range(3):
        crystals(('#a06fe8',), [(i * 2.1 + .6, .0, .025, .1, .5)], .9, .3)


@model('mirror_tall', .95)
def mirror():
    def frame():
        lathe([(0, .02), (.34, .02), (.34, .0), (0, 0)], plain('#8fb0bf', .3), seg=72), lathe([(.33, 0), (.33, .035), (.37, .055), (.41, .03), (.41, 0)], metal(GOLD), seg=72)
        for k in range(3):
            box(-.16 + k * .1, .05 - k * .02, .021, .035, .34 - k * .1, .002, plain('#d3e4ea', .3), 0, rot=(0, 0, -.6))
        for i in range(16):
            lump(*pol(.385, i * TAU / 16), .05, .03, .03, .02, metal('#e2c660'), 0, sub=2)
    # standing on its frame, leaned back a little, so its face is a sliver
    before = lambda: group(frame, scale=.7)
    group(before, (0, .06, .75), (1.27, 0, 0))
    for o_s in (-1, 1):
        rod((o_s * .32, -.14, 0), (o_s * .31, .1, .9), .024, wood(EBONY, 'z')), rod((o_s * .32, .3, 0), (o_s * .31, .1, .9), .02, wood(EBONY, 'z')), lump(o_s * .31, .1, .93, .035, .035, .035, metal(GOLD), 0)
        rod((o_s * .32, -.2, .02), (o_s * .32, .32, .02), .024, wood(EBONY, 'y'))
    lump(0, .15, 1.06, .05, .03, .04, metal(GOLD), 0)


@model('spell_tome', .72)
def spell_tome():
    open_book(.23, .33, 0, '#4a2338', lit=True)
    for x in (-1, 1):
        for y in (-1, 1):
            box(x * .225, y * .16, .012, .06, .06, .02, metal(GOLD), .006)
    prism(spiky(.05, 6, .4), .07, .004, glow(ARC_L), 0, loc=(.115, .0, 0))
    rnd = random.Random(2)
    for i in range(12):
        s = rnd.uniform(.005, .011)
        lump(*pol(rnd.uniform(.05, .28), rnd.uniform(0, TAU)), .14, s, s, s, glow('#9fe4ff'), 0, sub=1)


# ------------------------------------------------------------------ lights

def chand(r, n, z, m, g):
    ring(0, 0, z, r, .028, m, flat=1.4)
    for i in range(n):
        x, y = pol(r, i * TAU / n)
        lathe([(0, 0), (.05, .01), (.075, .04), (.06, .04), (0, .02)], g, loc=(x, y, z + .02)), candle(x, y, z + .04, .11, .03)


@model('chandelier', 1.5)
def chandelier():
    m, g = metal(BRASS), metal(GOLD)
    chand(.58, 8, 2.0, m, g)
    lathe([(0, 1.9), (.05, 1.92), (.1, 2.0), (.06, 2.1), (.04, 2.3), (0, 2.32)], g)
    for i in range(4):
        a = i * TAU / 4 + TAU / 16
        tube([(*pol(.06, a), 2.02), (*pol(.3, a), 1.92), (*pol(.57, a), 2.0)], .024, m), rod((*pol(.55, a), 2.03), (0, 0, 2.5), .009, metal(IRON))
    ring(0, 0, 2.52, .04, .012, metal(IRON))


@model('chandelier_grand', 2.35)
def chandelier_grand():
    m, g = metal(BRASS), metal(GOLD)
    chand(1.0, 12, 2.0, g, g), chand(.6, 8, 2.25, g, g)
    lathe([(0, 1.9), (.08, 1.92), (.15, 2.05), (.09, 2.2), (.12, 2.32), (.05, 2.4), (0, 2.6)], g)
    for i in range(6):
        a = i * TAU / 6 + TAU / 24
        tube([(*pol(.1, a), 2.06), (*pol(.5, a), 1.9), (*pol(.99, a), 2.0)], .028, m), tube([(*pol(.08, a + .5), 2.3), (*pol(.35, a + .5), 2.2), (*pol(.59, a + .5), 2.25)], .02, m)
        rod((*pol(.97, a), 2.03), (0, 0, 2.62), .008, m)
    c = plain('#cfe6ee', .1)
    for i in range(24):                                   # swags of cut glass between the arms
        a = i * TAU / 24 + .13
        lump(*pol(.8 - .05 * math.cos(i * math.pi), a), 1.95, .028, .02, .045, c, 0, sub=1), lump(*pol(.4, a), 2.2, .018, .014, .03, c, 0, sub=1)


@model('candelabra', .8)
def candelabra():
    b, g = metal(BRASS), metal(GOLD)
    lathe([(0, 0), (.19, 0), (.2, .03), (.15, .05), (.05, .08), (.028, .14), (.025, .5), (.05, .54), (.02, .6), (0, .6)], b, loc=(0, -.03, 0))
    for x, y, h in ((-.27, .07, .56), (-.14, -.0, .6), (.14, .0, .6), (.27, .07, .56), (0, -.03, .66)):
        tube([(0, -.03, .42), (x * .55, y * .5 - .03, .4), (x, y, h)], .02, b, .015), lathe([(0, 0), (.045, .01), (.058, .035), (.045, .035), (0, .015)], g, loc=(x, y, h)), candle(x, y, h + .02, .12, .03)


@model('wall_sconce', .62)
def wall_sconce():
    b = metal(BRASS)
    box(0, -.215, .05, .2, .03, .34, b, .01), box(0, -.19, .15, .09, .03, .14, metal(GOLD), .01)
    tube([(0, -.19, .22), (0, -.1, .16), (0, -.0, .24)], .02, b)
    for s in (-1, 1):                                          # scrolls bracing the arm
        tube([(s * .07, -.2, .2), (s * .075, -.13, .2), (s * .03, -.09, .2)], .01, b)
    lathe([(0, 0), (.05, .02), (.11, .09), (.13, .1), (.12, .12), (.09, .11), (0, .07)], metal(GOLD), loc=(0, .02, .22))
    flame(0, .03, .3, .085, .18, 6)


@model('hanging_lantern', .72)
def hanging_lantern():
    m = metal(IRON)
    for z, r in ((1.75, .2), (2.02, .19)):
        ring(0, 0, z, r, .022, m)
    lump(0, 0, 1.85, .13, .13, .14, glow('#ffb545'), 0), lump(0, 0, 1.98, .06, .06, .03, glow('#fff0c4'), 0)
    for i in range(6):
        a = i * TAU / 6
        rod((*pol(.2, a), 1.75), (*pol(.19, a), 2.02), .014, m), tube([(*pol(.19, a), 2.02), (*pol(.12, a), 2.13), (*pol(.02, a), 2.18)], .013, m)
    lump(0, 0, 2.19, .04, .04, .035, m, 0), ring(0, 0, 2.26, .045, .01, m, rot=(1.2, 0, 0))


@model('brazier_grand', 1.3)
def brazier_grand():
    b, g = metal(BRASS), metal(GOLD)
    lathe([(0, .62), (.22, .64), (.36, .76), (.38, .84), (.45, .86), (.45, .82), (.42, .72), (.26, .56), (0, .54)], b, seg=72)
    for i in range(3):
        a = i * TAU / 3 + .5
        tube([(*pol(.3, a), .62), (*pol(.48, a), .5), (*pol(.4, a), .25), (*pol(.55, a), .02)], .04, b, .03), lump(*pol(.56, a), .035, .06, .05, .04, g, .1, rot=(0, 0, a))
    for i in range(12):
        lump(*pol(.445, i * TAU / 12), .865, .026, .026, .02, g, 0, sub=2)
    rnd = random.Random(4)
    for i in range(60):
        hot = rnd.random() < .65
        rock(*pol(.33 * math.sqrt(rnd.random()), rnd.uniform(0, TAU)), .74, .055, glow(rnd.choice(('#ff6a18', '#c23a08'))) if hot else stone('#26211e'), i)
    flame(0, 0, .76, .26, .42, 7)


@model('fire_pit', 2.0)
def fire_pit():
    blocks_ring(.8, 18, 0, .2, .2, (STONE, STONE_D, STONE_L), 9, .24)
    cyl(0, 0, 0, .7, .02, stone('#221c18'), bevel=0)
    rnd = random.Random(6)
    for i in range(110):
        d = .64 * math.sqrt(rnd.random())
        rock(*pol(d, rnd.uniform(0, TAU)), .03, .05, glow(rnd.choice(('#ff5a12', '#b32c06', '#7a1c04'))) if rnd.random() < .85 - d else stone(rnd.choice(('#26211e', '#4a443e'))), i)
    for i in range(7):
        a = i * TAU / 7 + .2
        rod((*pol(.52, a), .06), (*pol(-.06, a), .34), .07, wood('#3f2a1a', 'x'), .06)
    flame(0, 0, .22, .32, .5, 8)
    for i in range(3):
        flame(*pol(.24, i * 2.1 + .7), .14, .12, .24, i + 11)


@model('will_o_wisp', .6)
def wisp():
    for i, (c, r) in enumerate((('#2f9f7c', .12), ('#5fd8ac', .085), ('#e6fff6', .05))):
        lump(0, 0, 1.2 + i * .1, r, r, r, glow(c, .8 + i * .1), .1, sub=4)
        for k in range(3):
            q = k * TAU / 3 + i * .7
            tube([(*pol(r * .7, q), 1.2 + i * .1), (*pol(r * 1.5, q + .6), 1.2 + i * .1), (*pol(r * 1.9, q + 1.3), 1.2 + i * .1)], r * .3, glow(c, .8 + i * .1), .002)


# -------------------------------------------------------------------- rugs

def fringe(w, h, sides, col, n=40, L=.08):
    rnd = random.Random(2)
    for s in (-1, 1):
        for i in range(n):
            t = (i / (n - 1) - .5) * .98
            j = rnd.uniform(-.012, .012)
            if sides == 'x':
                rod((s * (w / 2 - .01), t * h, .014), (s * (w / 2 + L), t * h + j, .006), .009, cloth(col), seg=6)
            else:
                rod((t * w, s * (h / 2 - .01), .014), (t * w + j, s * (h / 2 + L), .006), .009, cloth(col), seg=6)


def layers(w, h, steps):
    for i, (k, c) in enumerate(steps):
        box(0, 0, i * .005, w - k * 2, h - k * 2, .016, cloth(c), .004)
    return len(steps) * .005 + .011


@model('rug_ornate', 3.55)
def rug_ornate():
    w, h, g = 3.2, 2.2, '#c39a3a'
    z = layers(w, h, ((0, VELVET_D), (.09, g), (.12, '#26334f'), (.32, g), (.35, VELVET)))
    G = cloth('#d2ac48')
    for axis, L, off, n in ((0, w - .5, h / 2 - .22, 17), (1, h - .5, w / 2 - .22, 11)):
        for i in range(n):
            t = -L / 2 + L * i / (n - 1)
            for s in (-1, 1):
                p = (t, s * off) if axis == 0 else (s * off, t)
                prism(spiky(.06, 4, .45, 0 if i % 2 else math.pi / 4), z - .012, .01, G if i % 2 else cloth('#a8474a'), .002, loc=(*p, 0))
    for i, (r, n, k, c) in enumerate(((.62, 12, .8, g), (.57, 12, .8, '#26334f'), (.42, 8, .55, g), (.36, 8, .55, '#a8474a'), (.17, 8, .7, g), (.12, 8, .7, '#26334f'))):
        prism([(x * 1.3, y) for x, y in spiky(r, n, k)], z + i * .005, .006, cloth(c), .001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube([(sx * (1.16 - .3 * t), sy * (.66 - .22 * math.sin(t * 3)), z + .003) for t in [k / 6 for k in range(7)]], .012, G, .006)
            for k in range(5):
                lump(sx * (1.1 - .13 * k), sy * (.6 - .16 * math.sin(k * .75)), z, .05, .024, .008, cloth('#7f9a6a' if k % 2 else '#d2ac48'), 0, sub=2, rot=(0, 0, k + sx))
    fringe(w, h, 'y', '#d9c48e', 60)


@model('rug_round', 2.6)
def rug_round():
    g = '#c39a3a'
    for i, (r, c) in enumerate(((1.2, '#27405c'), (1.1, g), (1.07, '#39608a'), (.82, g), (.79, '#27405c'))):
        cyl(0, 0, i * .005, r, .016, cloth(c), bevel=.004, seg=120)
    for i in range(24):
        prism(spiky(.07, 4, .4, i * TAU / 24), .024, .008, cloth('#d2ac48' if i % 2 else '#8fb0cc'), .002, loc=(*pol(.945, i * TAU / 24), 0))
    for i, (r, n, k, c) in enumerate(((.72, 12, .62, g), (.67, 12, .62, '#4a7aa6'), (.42, 12, .7, '#d9ceb0'), (.37, 12, .7, '#27405c'), (.2, 8, .5, g), (.07, 8, .9, '#d9ceb0'))):
        prism(spiky(r, n, k), .038 + i * .005, .006, cloth(c), .001)
    for i in range(110):
        rod((*pol(1.19, i * TAU / 110), .012), (*pol(1.26, i * TAU / 110 + .01), .005), .01, cloth('#d9c48e'), seg=6)


@model('rug_runner', 4.1)
def rug_runner():
    w, h, g = 3.8, .95, '#b58f3a'
    z = layers(w, h, ((0, '#43203b'), (.07, g), (.1, '#2b2440'), (.19, g), (.21, '#6b3559')))
    for i in range(9):
        x = -1.52 + i * .38
        for k, (r, c) in enumerate(((.2, g), (.17, '#43203b'), (.09, '#d2ac48'))):
            prism([(-r * .85, 0), (0, -r), (r * .85, 0), (0, r)], z + k * .005, .006, cloth(c), .001, loc=(x, 0, 0))
    for i in range(33):
        for s in (-1, 1):
            prism(spiky(.028, 4, .5), .018, .008, cloth('#d2ac48'), .001, loc=(-1.68 + i * .105, s * .33, 0))
    fringe(w, h, 'x', '#d9c48e', 26)


@model('mosaic_floor', 2.95)
def mosaic():
    cyl(0, 0, 0, 1.4, .02, stone('#6f675a'), bevel=.006, seg=120)
    rnd = random.Random(3)
    cols = ('#8f6238', '#3b6876', '#873c3a', '#bb9630', '#55744a', '#a79f8d')
    rows = 15
    for k in range(rows):
        r = .22 + k * (1.36 - .22) / rows + .035
        n = int(TAU * r / .082)
        for i in range(n):
            a = i * TAU / n
            wave = math.cos(8 * a)
            if k in (5, 6, 14):
                c = '#b3ab99'
            elif k < 5:
                c = cols[3] if wave > .2 + k * .12 else cols[1]
            elif k < 13:
                c = cols[2] if abs(((a * 12 / TAU) % 1) - .5) * 2 > (k - 7) / 6 else (cols[0] if k % 2 else cols[4])
            else:
                c = cols[1]
            box(*pol(r, a), .014, .066 + rnd.uniform(-.006, .004), TAU * r / n - .012, .014 + rnd.uniform(0, .005), stone(c, .2, 9), .004, rot=(0, 0, a + rnd.uniform(-.04, .04)))
    cyl(0, 0, .012, .2, .02, metal(GOLD), seg=60), prism(spiky(.17, 8, .5), .03, .01, stone('#2f5866'), .003), cyl(0, 0, .036, .05, .012, metal(GOLD))


# ---------------------------------------------------------- grand furniture

@model('banquet_table', 4.15)
def banquet_table():
    boards(0, 0, .42, 3.8, 1.06, .06, 6, '#7a5230', 'x', seed=5)
    for s in (-1, 1):
        box(s * 1.93, 0, .42, .12, 1.08, .07, wood(OAK, 'y'), .02)
        for x in (-1.6, -.5, .5, 1.6):
            box(x, s * .4, 0, .1, .1, .42, wood(OAK, 'z'))
    sheet(3.7, .34, .487, cloth('#cfc4a6'), fn=lambda x, y: .003 * math.sin(x * 20), thick=.006)
    for s in (-1, 1):
        sheet(3.7, .025, .494, cloth('#8f3034'), ny=3, fn=lambda x, y: .003 * math.sin(x * 20), loc=(0, s * .14), thick=.005)
    for i in range(8):
        x = -1.65 + i * 3.3 / 7
        for s in (-1, 1):
            y = s * .36
            lathe([(0, .006), (.07, .008), (.11, .022), (.115, .018), (.075, 0), (0, 0)], metal('#a9adb2', .5, .3), loc=(x, y, .482), seg=36)
            food = (i + (s > 0) * 3) % 4
            if food == 0:
                lump(x, y, .505, .05, .035, .03, cloth('#8a4f28'), .2, seed=i), rod((x + .03, y, .505), (x + .085, y + .02, .505), .009, plain(BONE))
            elif food == 1:
                lump(x, y, .5, .05, .04, .02, cloth('#b5823f'), .15, seed=i)
            elif food == 2:
                [lump(x + .025 * math.cos(q), y + .025 * math.sin(q), .5, .018, .018, .016, plain('#6f8f3a', .5), 0, sub=2) for q in (0, 2, 4)]
            lathe([(0, 0), (.028, 0), (.01, .015), (.01, .04), (.032, .06), (.034, .1), (.026, .1), (.02, .06), (0, .05)], metal(GOLD), loc=(x + .15, y - s * .07, .48), seg=20)
            box(x - .145, y, .482, .012, .13, .008, metal(STEEL), .003)
    for x in (-1.15, 0, 1.15):
        lathe([(0, 0), (.08, 0), (.03, .03), (.08, .06), (0, .06)], metal(GOLD), loc=(x, 0, .49)), candle(x, 0, .55, .13, .035)
    lathe([(0, .01), (.2, .015), (.26, .04), (.265, .03), (.2, 0), (0, 0)], metal('#a9adb2', .5, .3), loc=(.57, 0, .495)), lump(.57, 0, .58, .17, .11, .09, cloth('#9a5a2a'), .15, seed=2)
    for s in (-1, 1):
        lump(.52, s * .09, .57, .075, .035, .04, cloth('#a8652f'), .1, rot=(0, 0, s * .5)), rod((.45, s * .11, .57), (.39, s * .13, .57), .012, plain(BONE))
    lathe([(0, .02), (.13, .03), (.18, .08), (.19, .08), (.14, 0), (0, 0)], wood(OAK, 'x'), loc=(-.57, 0, .495))
    for i in range(9):
        lump(-.57 + (.09 if i else 0) * math.cos(i), (.09 if i else 0) * math.sin(i), .56 + (.03 if not i else 0), .045, .045, .043, plain(('#a8352a', '#6f8f3a', '#c98a2a')[i % 3], .45), .05, sub=3)


@model('four_poster_bed', 2.55)
def four_poster():
    w, h = 1.52, 2.3
    box(0, 0, .15, w - .06, h - .06, .2, wood(EBONY, 'y')), box(0, 0, .3, w - .16, h - .2, .16, cloth('#cbbd9c'), .05)
    box(0, h / 2 - .05, .15, w - .1, .08, .9, wood(EBONY, 'x'), .025)
    for s in (-1, 1):
        lump(s * .32, .82, .55, .3, .19, .1, cloth('#ece5d2'), .15, 2, 3 + s), lump(s * .27, .64, .57, .19, .13, .09, cloth(VELVET), .12, 2, 6 + s)
    F = lambda x, y: noise.noise(Vector((x * 3, y * 1.5, 4))) * .06 + noise.noise(Vector((x * 8 + y * 5, y * 3, 2))) * .02 - max(0, abs(x) - .62) ** 1.2 * 1.5
    sheet(1.46, 1.42, .5, cloth(VELVET), fn=F, loc=(0, -.34)), lump(0, .38, .54, .7, .09, .05, cloth('#d9ceb2'), .15, 3, 8)
    for t in (-.2, -1.0):
        sheet(1.46, .045, .512, cloth('#c39a3a'), ny=4, fn=lambda x, y, t=t: F(x, t + .34 + y), loc=(0, t))
    for i in range(12):
        x, y = -.45 + (i % 4) * .3, -.36 - (i // 4) * .22
        prism(spiky(.05, 4, .4), .5 + F(x, y + .34) + .022, .01, cloth('#c39a3a'), .002, loc=(x, y, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - .06), sy * (h / 2 - .06)
            lathe([(0, 0), (.09, 0), (.09, .5), (.05, .55), (.045, 1.4), (.08, 1.45), (.08, 1.5), (0, 1.5)], wood(EBONY, 'z'), loc=(x, y, 0)), lump(x, y, 1.55, .06, .06, .07, metal(GOLD), 0)
            for k in range(5):                               # curtains gathered to the posts
                q = math.atan2(-sy, -sx) + (k - 2) * .5
                lump(x + .09 * math.cos(q), y + .09 * math.sin(q), .9, .045, .045, .5, cloth(VELVET_D), .1, seed=k, sub=3)
        rod((sx * (w / 2 - .06), -h / 2 + .06, 1.42), (sx * (w / 2 - .06), h / 2 - .06, 1.42), .025, wood(EBONY, 'y')), rod((-w / 2 + .06, sx * (h / 2 - .06), 1.42), (w / 2 - .06, sx * (h / 2 - .06), 1.42), .025, wood(EBONY, 'x'))


@model('pipe_organ', 2.85)
def pipe_organ():
    box(0, .2, 0, 2.6, .66, 1.0, wood(OAK, 'x'), .03), box(0, -.18, 0, 1.7, .5, .55, wood(OAK, 'x'), .03)
    box(0, .5, 1.0, 2.66, .08, .3, wood(EBONY, 'x'), .02)
    for row, (n, y, r, c) in enumerate(((17, .33, .066, BRASS), (16, .16, .05, '#a9a18c'))):
        for i in range(n):
            q = i / (n - 1)
            hh = 1.0 + (.35 + .9 * abs(q - .5) * 2) * (1 - row * .45)
            x = (q - .5) * (2.4 - row * .1)
            lathe([(r * .72, 1.0), (r, 1.1), (r, hh), (r * .76, hh), (r * .76, 1.1)], metal(c, .9, .3), loc=(x, y, 0), seg=28), cyl(x, y, 1.0, r * .72, .02, plain('#0e0b09', 1), bevel=0, seg=20)
    for t in range(2):                                       # two manuals, stepped
        y, z = -.2 - t * .13, .66 - t * .06
        box(0, y, z - .1, 1.3, .13, .1, wood(EBONY, 'x'), .008)
        for i in range(30):
            box(-.609 + i * .042, y - .005, z, .038, .115, .018, plain('#e6dfc9', .4), .004)
            if i % 7 not in (2, 6) and i < 29:
                box(-.588 + i * .042, y + .018, z + .016, .02, .07, .014, plain('#17130f', .4), .004)
    for s in (-1, 1):
        for i in range(6):
            cyl(s * .75, -.36 + i * .05 + (i % 2) * .0, .55, .017, .035, plain('#e6dfc9', .4), seg=12)
        candle(s * .78, -.02, .55, .16, .03)
    boards(0, -.56, .3, .9, .2, .05, 2, OAK, 'x')


@model('harp', 1.1)
def harp():
    g = metal(GOLD, .9, .3)
    def go():
        tube([(-.3, -.36, .05), (-.36, .0, .05), (-.25, .3, .05), (-.1, .4, .05)], .045, g, .035), tube([(-.1, .4, .05), (.05, .3, .05), (.2, .34, .05), (.34, .22, .05)], .04, g, .05)
        tube([(.34, .22, .06), (.1, -.1, .06), (-.24, -.38, .06)], .055, wood('#7d4a22', 'x'), .085)
        for i in range(13):
            q = i / 12
            a, b = Vector((.3 - .5 * q, .17 - .5 * q, .1)), Vector((.27 - .36 * q, .3 + .05 * math.sin(q * 6) + .03 * q, .08))
            rod(a, b, .005, plain('#efe4c0', .4), seg=5)
        lump(-.1, .41, .07, .065, .06, .055, g, 0), lump(-.3, -.38, .05, .09, .06, .05, g, .1)
    # upright on its foot; only the lean shows the shape of it
    box(-.02, -.13, 0, .5, .2, .06, wood('#5a3418', 'x'), .02)
    group(go, (0, 0, .45), (1.12, 0, 0))


@model('wardrobe', 1.4)
def wardrobe():
    box(0, 0, 0, 1.12, .52, 1.4, wood(OAK, 'x'), .02)
    lathe_top = [(-.62, -.33), (.62, -.33), (.62, .3), (-.62, .3)]
    prism(lathe_top, 1.4, .07, wood(EBONY, 'x'), .025), boards(0, 0, 1.45, 1.12, .52, .035, 4, OAK, 'x', seed=4)
    prism([(-.62, -.34), (-.3, -.38), (0, -.44), (.3, -.38), (.62, -.34), (.62, -.28), (-.62, -.28)], 1.44, .09, wood(EBONY, 'x'), .02), prism(spiky(.07, 8, .6), 1.53, .025, metal(GOLD), .006, loc=(0, -.35, 0))
    for s in (-1, 1):
        lump(s * .56, .24, 1.52, .05, .05, .05, wood(EBONY, 'x'), 0), lump(s * .56, -.27, 1.55, .05, .05, .05, metal(GOLD), 0)
    # what always ends up on top of a wardrobe
    box(-.22, .04, 1.485, .42, .3, .13, cloth('#6b4326'), .02, rot=(0, 0, .12)), [box(-.22 + q, .04, 1.49, .035, .32, .135, metal(BRASS), .006, rot=(0, 0, .12)) for q in (-.12, .12)]
    cyl(.28, .05, 1.485, .15, .1, cloth('#3b4f6b'), bevel=.02), lathe([(.13, 1.58), (.16, 1.58), (.16, 1.61), (.13, 1.61)], cloth('#c39a3a')), 


@model('grand_clock', .95)
def grand_clock():
    # a tall narrow case: from above, the stepped cornice and pitched hood
    box(0, .04, 0, .5, .36, .3, wood(OAK, 'x'), .02), box(0, .06, .3, .38, .28, 1.0, wood(OAK, 'z'), .02)
    box(0, .05, 1.3, .54, .38, .05, wood(EBONY, 'x'), .015), box(0, .06, 1.35, .46, .32, .32, wood(OAK, 'x'), .015), box(0, .05, 1.67, .56, .4, .045, wood(EBONY, 'x'), .016)
    for s in (-1, 1):                                          # the two slopes of the hood
        box(s * .125, .06, 1.75, .27, .33, .03, wood(OAK, 'y'), .01, rot=(0, s * .42, 0))
        lump(s * .225, -.1, 1.75, .034, .034, .06, metal(GOLD), 0), rod((s * .2, -.135, 1.36), (s * .2, -.135, 1.66), .02, metal(GOLD))
    rod((0, -.12, 1.82), (0, .24, 1.82), .02, wood(EBONY, 'y')), lump(0, -.1, 1.86, .042, .042, .07, metal(GOLD), 0)
    def face():
        lathe([(0, .0), (.17, .0), (.17, .02), (.19, .03), (.2, 0), (0, -.01)], metal(GOLD), seg=64), cyl(0, 0, .002, .168, .01, plain('#eae0c4', .6), bevel=0, seg=64)
        for i in range(12):
            box(*pol(.14, i * TAU / 12), .012, .03, .014, .004, plain('#1f1a18'), 0, rot=(0, 0, i * TAU / 12))
    group(face, (0, -.15, 1.5), (1.35, 0, 0))


@model('display_case', 1.45)
def display_case():
    box(0, 0, 0, 1.3, .64, .62, wood(OAK, 'x'), .025), box(0, 0, .6, 1.14, .48, .03, cloth('#3a1a2c'), .01)
    for s in (-1, 1):
        box(0, s * .285, .6, 1.3, .07, .14, wood(EBONY, 'x'), .014), box(s * .615, 0, .6, .07, .5, .14, wood(EBONY, 'y'), .014)
        for t in (-1, 1):
            box(s * .6, t * .27, .73, .11, .11, .02, metal(GOLD), .006)
    lathe([(.1, 0), (.105, .07), (.115, .07), (.12, 0)], metal(GOLD), loc=(-.36, 0, .64), seg=48)
    for i in range(8):
        x, y = pol(.11, i * TAU / 8)
        lathe([(.025, 0), (0, .05)], metal(GOLD), loc=(-.36 + x, y, .7), seg=8), lump(-.36 + x * 1.06, y * 1.06, .67, .014, .014, .014, plain('#b3202e', .1), 0, sub=2)
    def dagger():
        prism([(-.2, 0), (-.13, .03), (.07, .025), (.07, -.025), (-.13, -.03)], 0, .02, metal(STEEL, .9, .25), .006), box(.08, 0, 0, .025, .12, .03, metal(GOLD), .006), rod((.09, 0, .015), (.19, 0, .015), .018, cloth('#22385c')), lump(.2, 0, .015, .025, .025, .02, plain('#2c5fae', .1), 0, sub=2)
    group(dagger, (.05, .02, .64), (0, 0, .6))
    lump(.36, .02, .655, .12, .1, .03, cloth('#c9bda0'), .2, 3, 4), lathe([(0, -.04), (.055, 0), (.04, .035), (0, .035)], plain('#2f9a6a', .1), loc=(.36, .02, .71), seg=8)
    for k in range(3):                                        # glints on the glass
        box(-.4 + k * .09, .0, .75, .02 - k * .004, .42, .001, plain('#e6f2f5', .2), 0, rot=(0, 0, -.7))


@model('bookshelf_grand', 2.6)
def bookshelf_grand():
    w, d, h = 2.4, .74, 1.6
    box(0, 0, 0, w, .06, h, wood(EBONY, 'x'))
    for s in (-1, 1):
        box(s * (w / 2 - .035), 0, 0, .07, d, h + .03, wood(EBONY, 'y')), lump(s * (w / 2 - .035), 0, h + .07, .06, .06, .06, metal(GOLD), 0)
        box(0, s * .2, h - .36, w - .1, .34, .04, wood(OAK, 'x')), box(0, s * (d / 2 - .02), h - .37, w - .1, .04, .08, wood(OAK, 'x'), .01)
        for xx in (-.4, .4):
            box(xx, s * .2, h - .33, .04, .33, .33, wood(EBONY, 'y'))
    box(0, 0, h, w - .1, .07, .03, wood(OAK, 'x'), .01)
    cols = ('#7d2f2f', '#2f4f7d', '#2f6b48', '#8a6a2a', '#51336f', '#6b4a2b', '#8f8468')
    for s in (-1, 1):
        rnd = random.Random(20 + s)
        x = -w / 2 + .09
        while x < w / 2 - .14:
            t = rnd.uniform(.04, .08)
            if any(x < q + .025 and x + t > q - .025 for q in (-.4, .4)) or rnd.random() < .06:
                x += .05
                continue
            c, bd, bh = rnd.choice(cols), rnd.uniform(.22, .28), rnd.uniform(.2, .3)
            y, z = s * (.05 + .28 - bd / 2 + rnd.uniform(-.02, .01)), h - .32
            box(x + t / 2, y - s * .01, z, t - .026, bd - .03, bh - .01, plain('#cdbf98', .9), .002)
            for q in (-1, 1):
                box(x + t / 2 + q * (t / 2 - .008), y, z, .016, bd, bh, cloth(c), .003)
            box(x + t / 2, y + s * bd / 2, z, t, .045, bh, cloth(c), .008)
            x += t + .006


@model('treasure_pile', 1.6)
def treasure():
    rnd = random.Random(7)
    lump(0, 0, 0, .56, .5, .26, metal('#a5811c'), .3, 3, 2)
    H = lambda x, y: .27 * max(0, 1 - (x / .62) ** 2 - (y / .56) ** 2) ** .7
    m = [metal(c, .5, .25) for c in (GOLD, '#e2bf45', '#b38a1e', '#d8d3c4')]
    for i in range(620):
        d, a = math.sqrt(rnd.random()), rnd.uniform(0, TAU)
        k = 1.1 if i % 9 == 0 else 1
        x, y = .6 * d * math.cos(a) * k, .54 * d * math.sin(a) * k
        cyl(x, y, H(x, y) + rnd.uniform(-.005, .02), rnd.uniform(.022, .034), .009, m[rnd.choices((0, 1, 2, 3), (5, 3, 3, 1))[0]], bevel=.002, seg=14,
            rot=(rnd.uniform(-.45, .45), rnd.uniform(-.45, .45), 0))
    gem = lambda x, y, r, c: lathe([(0, -r * .6), (r, 0), (r * .65, r * .5), (0, r * .5)], plain(c, .1), loc=(x, y, H(x, y) + r * .6), rot=(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0), seg=8)
    for x, y, r, c in ((-.2, .17, .045, '#b3202e'), (.29, -.13, .05, '#2c6fbe'), (-.35, -.15, .04, '#2f9a5a'), (.08, .3, .038, '#8a35a8'), (.42, .15, .04, '#b3202e'), (-.06, -.36, .042, '#2f9a5a')):
        gem(x, y, r, c)
    lathe([(0, 0), (.06, 0), (.02, .03), (.02, .09), (.075, .14), (.085, .21), (.07, .21), (0, .12)], metal(GOLD), loc=(.13, .06, .25), rot=(.9, .5, 0)), lathe([(.1, 0), (.105, .06), (.115, .06), (.12, 0)], metal('#e2bf45', .5, .25), loc=(-.13, -.05, .27), rot=(.25, -.2, 0), seg=40)
    for i in range(7):
        x, y = pol(.11, i * TAU / 7)
        lathe([(.024, 0), (0, .05)], metal('#e2bf45', .5, .25), loc=(-.13 + x, -.05 + y, .33), seg=8)
    tube([(.2, -.33, .15), (.05, -.2, .24), (-.03, -.27, .22), (-.16, -.22, .2), (-.28, -.32, .12)], .012, plain('#efe8da', .3))
    prism([(-.03, 0), (.03, 0), (.025, .4), (0, .47), (-.025, .4)], 0, .018, metal(STEEL, .9, .25), .006, loc=(-.32, .12, .2), rot=(.1, -.3, .9)), box(-.32, .12, .2, .16, .03, .03, metal(IRON), .006, rot=(0, 0, .9))


# ---------------------------------------------------------------- vehicles

def fan(x, y, s, L, W, n=5, z=.25):
    """A canvas wing on ribs, reaching out from the hull."""
    import bmesh
    from kit import _obj
    ends = [Vector((x + L * (.42 - 1.05 * i / (n - 1)), y + s * W * (.72 + .28 * math.sin(math.pi * i / (n - 1) * .8 + .5)), z - .1)) for i in range(n)]
    roots = [Vector((x + L * (.35 - .7 * i / (n - 1)), y, z)) for i in range(n)]
    for a, b in zip(roots, ends):
        tube([a, (a + b) / 2 + Vector((0, 0, .05)), b], .035 * W ** .5 + .01, wood(OAK, 'x'), .012)
    for i in range(n - 1):
        bm = bmesh.new()
        g = []
        for u in range(9):
            row = []
            for v in range(9):
                a, b = roots[i].lerp(roots[i + 1], u / 8), ends[i].lerp(ends[i + 1], u / 8)
                sag = math.sin(math.pi * u / 8) * v / 8
                p = a.lerp(b, v / 8 * (1 - .12 * math.sin(math.pi * u / 8)))
                row.append(bm.verts.new(p - Vector((0, 0, sag * .12 * W))))
            g.append(row)
        for u in range(8):
            for v in range(8):
                bm.faces.new((g[u][v], g[u + 1][v], g[u + 1][v + 1], g[u][v + 1]))
        _obj(bm, cloth('#b8a271' if i % 2 else '#a8925f'), smooth=True)


def deck(L, half, z, col, n, inset=.93, seed=1, x0=0):
    """Planking cut to the line of the hull."""
    rnd = random.Random(seed)
    B = max(half(t / 60) for t in range(61)) * 2 * inset
    each = B / n
    for i in range(n):
        y = -B / 2 + each * (i + .5)
        xs = [-L / 2 + L * t / 120 for t in range(121) if half(t / 120) * inset > abs(y) + each / 2]
        if len(xs) < 3:
            continue
        a, b = xs[0], xs[-1]
        while a < b - .05:
            e = min(b, a + rnd.uniform(1.4, 2.4))
            if b - e < .5:
                e = b
            box((a + e) / 2, y, z, e - a - .014, each - .014, .05 + rnd.uniform(0, .008), wood(col, 'x'), .01)
            a = e


@model('ships_wheel', .95)
def ships_wheel():
    m = wood('#7d5230', 'x')
    def go():
        lathe([(.25, -.03), (.34, -.03), (.35, 0), (.34, .03), (.25, .03), (.24, 0), (.25, -.03)], m, seg=80), ring(0, 0, .03, .295, .009, metal(BRASS))
        for i in range(8):
            a = i * TAU / 8
            rod((*pol(.05, a), 0), (*pol(.33, a), 0), .02, m), tube([(*pol(.33, a), 0), (*pol(.39, a), 0), (*pol(.44, a), 0)], .017, m, .024), lump(*pol(.29, a), .035, .015, .015, .008, metal(BRASS), 0, sub=2)
        cyl(0, 0, -.06, .085, .12, wood(EBONY, 'x')), cyl(0, 0, .055, .05, .025, metal(BRASS))
    group(go, (0, 0, .6), (.3, 0, .1)), box(0, .03, 0, .2, .16, .5, wood(OAK, 'z'), .02)


@model('sky_skiff', 5.0)
def sky_skiff():
    L, B = 4.4, 1.5
    half = hull(L, B, .1, OAK, h=.35, w=.09, stern=.74)
    out = [(-L / 2 + L * t / 40, half(t / 40) * .98) for t in range(41)]
    prism(out + [(x, -y) for x, y in reversed(out)], .05, .1, wood('#4a3018', 'x'), 0), deck(L, half, .16, '#80582f', 9)
    box(-L / 2 + .02, 0, .1, .1, 1.1, .5, wood(OAK, 'y'), .03)
    for s in (-1, 1):
        fan(-.25, s * .72, s, 1.1, .75, 5, .35)
        box(-1.0, s * .42, .2, .7, .24, .2, wood(OAK, 'x'), .02)
    box(1.05, 0, .2, .24, .8, .16, wood(PINE, 'y'), .02)
    cyl(-.25, 0, .15, .13, 1.9, wood(OAK, 'z'), .1)
    rod((-.25, -.85, 1.7), (-.25, .85, 1.7), .045, wood(OAK, 'y'))
    sheet(.75, 1.6, 1.45, cloth('#d9ceb0'), fn=lambda x, y: .32 * math.sin(math.pi * (x / .75 + .5)) ** .8 * (1 - (y / .95) ** 2) + .012 * math.sin(y * 26) - max(0, x) * .6, loc=(.13, 0), thick=.02)
    for s in (-1, 1):
        rod((-.25, s * .8, 1.7), (-1.6, s * .5, .5), .012, cloth(ROPE)), rod((-.25, 0, 2.0), (1.9, 0, .55), .01, cloth(ROPE))
    group(ships_wheel, (-1.55, 0, .15), (0, 0, math.pi / 2), .75), rod((-2.1, 0, .5), (-2.45, 0, .4), .05, wood(OAK, 'x'))
    for i in range(4):
        ring(1.5, .0, .22 + i * .03, .15 - i * .02, .022, cloth(ROPE))


@model('skyship', 14.2)
def skyship():
    L, B = 11.0, 3.3
    def ship():
        half = hull(L, B, .2, OAK, h=.8, w=.16, stern=.7)
        out = [(-L / 2 + L * t / 60, half(t / 60) * .98) for t in range(61)]
        prism(out + [(x, -y) for x, y in reversed(out)], .1, .2, wood('#4a3018', 'x'), 0), deck(L, half, .3, '#80582f', 17, .94)
        for s in (-1, 1):                                       # rail posts and guns
            for i in range(19):
                t = .04 + i * .047
                box(-L / 2 + L * t, s * (half(t) - .1), .35, .09, .09, .75, wood(EBONY, 'z'))
            for i in range(4):
                x = -2.0 + i * 1.15
                y = half((x + L / 2) / L) - .5
                box(x, s * y, .35, .34, .5, .16, wood(OAK, 'y')), rod((x, s * (y - .28), .6), (x, s * (y + .42), .62), .12, metal('#3a3e46'), .085), ring(x, s * (y + .42), .62, .075, .03, metal('#3a3e46'), rot=(math.pi / 2, 0, 0))
            fan(-.3, s * 1.6, s, 2.0, 1.25, 6, .7)
        # the raised stern, with its own deck, stair and helm
        box(-4.35, 0, .3, 1.9, 2.36, .55, wood(OAK, 'x'), .04), boards(-4.35, 0, .85, 1.9, 2.36, .06, 13, '#8f6637', 'x', seed=4)
        for s in (-1, 1):
            box(-4.35, s * 1.16, .9, 1.9, .08, .26, wood(EBONY, 'x'), .02), lathe([(0, 0), (.1, 0), (.08, .05), (.1, .22), (0, .3)], glow('#ffc05a'), loc=(-5.2, s * 1.1, 1.1)), ring(-5.2, s * 1.1, 1.16, .1, .02, metal(IRON))
            for i in range(4):
                box(-3.32 + i * .17, s * .75, .3, .18, .55, .44 - i * .12, wood(PINE, 'y'), .014)
        box(-5.28, 0, .9, .1, 2.36, .4, wood(EBONY, 'y'), .02), group(ships_wheel, (-4.0, 0, .9), (0, 0, math.pi / 2), 1.0)
        box(-4.75, 0, .9, .5, .7, .3, wood(OAK, 'y'), .02), box(-4.75, 0, 1.2, .36, .5, .01, plain('#d8c999', .9), .002, rot=(0, 0, .1))
        # hatch
        box(.3, 0, .34, 1.1, 1.0, .1, wood(EBONY, 'x'), .02), box(.3, 0, .42, .94, .84, .03, plain('#120d09', 1), 0)
        for i in range(6):
            box(-.08 + i * .152, 0, .44, .045, .86, .035, wood(OAK, 'y'), .008)
            box(.3, -.35 + i * .14, .445, .94, .045, .035, wood(OAK, 'x'), .008)
        for mx, sw in ((-1.75, 1.45), (1.35, 1.25)):
            lathe([(0, .3), (.3, .3), (.3, .4), (.23, .44), (.19, 3.2), (0, 3.2)], wood(OAK, 'z'), loc=(mx, 0, 0)), [ring(mx, 0, q, .24, .025, metal(IRON), flat=1.6) for q in (.6, 1.6, 3.1)]
            rod((mx, -sw, 2.7), (mx, sw, 2.7), .075, wood(OAK, 'y'))
            n = 17
            for i in range(n):                                   # furled canvas, tied down
                y = -sw * .94 + 2 * sw * .94 * i / (n - 1)
                lump(mx + .12, y, 2.66, .15, sw / n * 1.35, .14, cloth('#d6cbb0'), .22, 3, i)
                if i % 2:
                    ring(mx + .07, y + .06, 2.68, .165, .016, cloth('#7d6a45'), rot=(math.pi / 2, 0, 0), flat=.8)
            for s in (-1, 1):
                for k in range(3):
                    rod((mx, s * .15, 3.0), (mx - .5 + k * .5, s * (half((mx + L / 2) / L) - .08), 1.05), .014, cloth(ROPE))
        for i, (x, y) in enumerate(((2.55, .5), (2.6, -.45), (3.1, .1))):
            group(lambda: crate_body((PINE, OAK, PINE)[i], None, s=.6, h=.45), (x, y, .35), (0, 0, i * .5))
        from models import staves
        for x, y in ((-2.75, 1.05), (-2.7, -1.05), (-.9, -1.15)):
            group(lambda: staves(OAK, IRON, h=.6), (x, y, .35))
        for x, y in ((3.6, .3), (-.75, 1.1)):
            for i in range(5):
                ring(x, y, .38 + i * .045, .24 - i * .02, .035, cloth(ROPE))
        rod((4.6, 0, .9), (6.8, 0, 1.3), .12, wood(OAK, 'x'), .06), [ring(5.3 + k * .5, 0, 1.03 + k * .09, .12 - k * .015, .022, cloth(ROPE), rot=(0, math.pi / 2, 0)) for k in range(3)]
        lathe([(0, 0), (.12, .05), (.16, .2), (.08, .42), (0, .5)], metal(GOLD), loc=(5.35, 0, 1.05), rot=(0, 1.2, 0))
        for s in (-1, 1):
            rod((6.6, 0, 1.27), (4.3, s * .75, 1.1), .014, cloth(ROPE))
    ship()


@model('ballista', 1.75)
def ballista():
    m = wood(OAK, 'x')
    for s in (-1, 1):
        box(-.05, s * .2, .2, 1.1, .1, .1, m, .016), wheel(-.35, s * .33, .2, .2, w=.06, spokes=6), wheel(.3, s * .33, .2, .2, w=.06, spokes=6)
        rod((.18, 0, .5), (.12, s * .45, .5), .04, wood(EBONY, 'y'), .035), tube([(.12, s * .42, .5), (.05, s * .58, .5), (-.02, s * .68, .5)], .038, wood(EBONY, 'y'), .018)
        cyl(.17, s * .16, .38, .065, .24, cloth(ROPE)), [ring(.17, s * .16, q, .066, .012, metal(IRON)) for q in (.4, .5, .6)]
        rod((-.02, s * .68, .5), (-.36, 0, .52), .01, plain('#e0d6b8', .8))
    for x in (-.45, .05, .42):
        box(x, 0, .22, .09, .46, .09, wood(EBONY, 'y'))
    box(.0, 0, .38, 1.3, .16, .09, wood('#80582f', 'x'), .016), box(.17, 0, .36, .12, .52, .05, metal(IRON)), box(.17, 0, .6, .1, .5, .04, metal(IRON))
    rod((-.34, 0, .51), (.66, 0, .51), .02, wood(PINE, 'x')), prism([(.62, -.055), (.8, 0), (.62, .055), (.66, 0)], .5, .025, metal(STEEL), .006)
    for s in (-1, 1):
        prism([(-.34, 0), (-.2, 0), (-.26, s * .07), (-.36, s * .07)], .505, .01, cloth('#8f3034'), .002)
    rod((-.58, -.24, .44), (-.58, .24, .44), .03, m)
    for s in (-1, 1):
        [rod((-.58, s * .24, .44), (-.58 + .13 * math.cos(q), s * .24, .44 + .13 * math.sin(q)), .014, m) for q in (0, 1.57, 3.14, 4.71)]


@model('catapult', 2.05)
def catapult():
    m = wood(OAK, 'x')
    for s in (-1, 1):
        box(0, s * .32, .24, 1.5, .12, .13, m, .018), wheel(-.48, s * .49, .26, .26, w=.08), wheel(.5, s * .49, .26, .26, w=.08)
        rod((-.4, s * .32, .34), (.0, s * .32, .95), .045, m), rod((.4, s * .32, .34), (.0, s * .32, .95), .045, m)
    for x in (-.7, -.25, .28, .7):
        box(x, 0, .26, .11, .62, .1, wood(EBONY, 'y'))
    rod((0, -.4, .95), (0, .4, .95), .06, wood(EBONY, 'y')), lump(.0, 0, 1.0, .08, .15, .07, cloth('#6b4326'), .1)
    rod((-.28, -.36, .42), (-.28, .36, .42), .06, cloth(ROPE)), [ring(-.28, -.25 + i * .05, .42, .062, .012, cloth(ROPE), rot=(math.pi / 2, 0, 0)) for i in range(11)]
    rod((-.32, 0, .42), (.66, 0, .56), .06, wood('#80582f', 'x'), .05)
    lathe([(0, .02), (.12, .04), (.19, .12), (.22, .12), (.15, 0), (0, 0)], wood(EBONY, 'x'), loc=(.76, 0, .52)), rock(.76, 0, .66, .145, stone(STONE_L), 3, .95)
    rod((-.78, -.3, .42), (-.78, .3, .42), .04, m)
    for s in (-1, 1):
        [rod((-.78, s * .3, .42), (-.78 + .15 * math.cos(q), s * .31, .42 + .15 * math.sin(q)), .016, m) for q in (.3, 1.87, 3.44, 5.0)]
        rod((-.78, s * .04, .46), (.5, s * .04, .58), .01, cloth(ROPE))
    for i, (x, y) in enumerate(((-.05, -.02), (.08, .13))):
        rock(x + .4, y - .15, .4, .08, stone(STONE), i + 5)


@model('wagon_covered', 3.3)
def wagon_covered():
    boards(0, 0, .5, 2.6, 1.14, .06, 7, OAK, 'x', seed=2)
    for s in (-1, 1):
        for z in (.56, .7):
            box(0, s * .58, z, 2.62, .05, .12, wood(OAK, 'x'))
        wheel(-.8, s * .72, .42, .42, spokes=10), wheel(.82, s * .72, .34, .34, spokes=8)
        box(s * 1.3, 0, .56, .05, 1.14, .24, wood(OAK, 'y'))
    c = lambda x, y: .72 * math.sqrt(max(0, 1 - (y / .605) ** 2)) + .035 * abs(math.sin(math.pi * (x + 1.02) / .408)) * -1 + .012 * noise.noise(Vector((x * 6, y * 6, 1)))
    sheet(2.04, 1.2, .8, cloth('#cfc4a4'), nx=100, fn=c, loc=(-.18, 0), thick=.02)
    for i in range(6):
        x = -1.2 + i * .408
        tube([(x, .605 * math.cos(q), .82 + .72 * math.sin(q)) for q in [math.pi * k / 10 for k in range(11)]], .02, cloth('#ded4b8'))
    box(1.02, 0, .8, .26, 1.0, .06, wood(PINE, 'y'), .016), box(.9, 0, .82, .05, 1.0, .2, wood(OAK, 'y'), .014)
    lump(1.03, .22, .88, .11, .16, .04, cloth('#7b3236'), .15)
    rod((1.3, 0, .42), (1.5, 0, .38), .04, wood(OAK, 'x')), lathe([(0, 0), (.05, 0), (.05, .1), (0, .14)], glow('#ffc05a'), loc=(1.22, -.48, .85)), ring(1.22, -.48, .9, .055, .012, metal(IRON))
    staves_at = (-1.38, 0, .5)
    from models import staves
    group(lambda: staves(OAK, IRON, h=.4, r=.12, belly=.03), (-1.36, .3, .45))


@model('gangplank', 2.6)
def gangplank():
    rnd = random.Random(4)
    for s in (-1, 1):
        box(0, s * .2, 0, 2.42, .08, .05, wood(EBONY, 'x'))
    for i in range(15):
        box(-1.12 + i * .16, rnd.uniform(-.01, .01), .05 + rnd.uniform(0, .006), .145, .56 + rnd.uniform(-.02, .02), .035, wood(OAK if i % 4 else '#80582f', 'y'), .01, rot=(0, 0, rnd.uniform(-.015, .015)))
        for s in (-1, 1):
            lump(-1.12 + i * .16, s * .2, .09, .011, .011, .006, metal(IRON), 0, sub=2)
    for i in range(7):
        box(-.96 + i * .32, 0, .088, .035, .46, .022, wood(PINE, 'y'), .008)
    for s in (-1, 1):
        for x in (-1.2, 1.2):
            ring(x, s * .22, .09, .04, .011, metal(IRON))
