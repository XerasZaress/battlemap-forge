"""Battlemap Forge - modelling kit for the 3D prop library.

One Blender unit is one map square (5 ft). Props are built around the origin,
standing on z = 0, seen from straight above. +Y in Blender is "up" on the map.
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

TAU = math.tau


def lin(hexcol):
    h = hexcol.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


# ------------------------------------------------------------------ materials

_mats = {}


def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, bsdf


def _ramp(nt, fac, stops):
    r = nt.nodes.new('ShaderNodeValToRGB')
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (pos, col) in zip(el, stops):
        e.position, e.color = pos, col
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def _mix(nt, fac, a, b, mode='MIX'):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type, n.blend_type = 'RGBA', mode
    socks = [s for s in n.inputs if s.type == 'RGBA']
    fac_in = next(s for s in n.inputs if s.type == 'VALUE')
    for sock, val in ((fac_in, fac), (socks[0], a), (socks[1], b)):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, sock)
        else:
            sock.default_value = val
    return next(s for s in n.outputs if s.type == 'RGBA')


def _noise(nt, scale, stretch=(1, 1, 1), detail=5, rough=0.6):
    """Noise in object space, shifted per object so no two boards match."""
    tc = nt.nodes.new('ShaderNodeTexCoord')
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    mp = nt.nodes.new('ShaderNodeMapping')
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 37.0
    nt.links.new(oi.outputs['Random'], mul.inputs[0])
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mul.outputs[0], mp.inputs['Location'])
    mp.inputs['Scale'].default_value = stretch
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    nt.links.new(mp.outputs[0], n.inputs['Vector'])
    return n.outputs[0]


def _finish(nt, bsdf, col, wear, wearcol, rough, metal, bumpsrc, bump):
    """Worn edges, dirty creases, a per-object tint, and surface bump."""
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    edge = _ramp(nt, geo.outputs['Pointiness'], [(0.52, (0, 0, 0, 1)), (0.62, (1, 1, 1, 1))])
    crease = _ramp(nt, geo.outputs['Pointiness'], [(0.40, (0.45, 0.42, 0.4, 1)), (0.49, (1, 1, 1, 1))])
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    tint = _ramp(nt, oi.outputs['Random'], [(0, (0.8, 0.8, 0.8, 1)), (1, (1.14, 1.12, 1.08, 1))])
    col = _mix(nt, 1.0, col, tint, 'MULTIPLY')
    col = _mix(nt, 1.0, col, crease, 'MULTIPLY')
    if wear:
        amt = nt.nodes.new('ShaderNodeMath')
        amt.operation = 'MULTIPLY'
        amt.inputs[1].default_value = wear
        nt.links.new(edge, amt.inputs[0])
        col = _mix(nt, amt.outputs[0], col, wearcol)
    nt.links.new(col, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if bump:
        b = nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump
        b.inputs['Distance'].default_value = 0.02
        nt.links.new(bumpsrc, b.inputs['Height'])
        nt.links.new(b.outputs[0], bsdf.inputs['Normal'])


def scale_col(c, k):
    return (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), 1)


def wood(col, axis='x', wear=0.55):
    key = ('wood', col, axis, wear)
    if key not in _mats:
        m, nt, bsdf = _nodes('wood')
        st = {'x': (0.9, 9, 9), 'y': (9, 0.9, 9), 'z': (9, 9, 0.9)}[axis]
        n = _noise(nt, 2.6, st, 6, 0.65)
        c = lin(col)
        body = _ramp(nt, n, [(0.3, scale_col(c, 0.38)), (0.47, scale_col(c, 0.9)),
                             (0.56, scale_col(c, 1.15)), (0.72, scale_col(c, 1.6))])
        _finish(nt, bsdf, body, wear, scale_col(c, 2.3), 0.7, 0, n, 0.5)
        _mats[key] = m
    return _mats[key]


def stone(col, wear=0.5, scale=5):
    key = ('stone', col, wear, scale)
    if key not in _mats:
        m, nt, bsdf = _nodes('stone')
        n = _noise(nt, scale, detail=9, rough=0.7)
        c = lin(col)
        body = _ramp(nt, n, [(0.32, scale_col(c, 0.5)), (0.5, c), (0.68, scale_col(c, 1.5))])
        _finish(nt, bsdf, body, wear, scale_col(c, 2.0), 0.9, 0, n, 0.7)
        _mats[key] = m
    return _mats[key]


def metal(col, wear=0.8, rough=0.45):
    key = ('metal', col, wear, rough)
    if key not in _mats:
        m, nt, bsdf = _nodes('metal')
        n = _noise(nt, 7, detail=7)
        c = lin(col)
        body = _ramp(nt, n, [(0.3, scale_col(c, 0.55)), (0.5, c), (0.7, scale_col(c, 1.35))])
        _finish(nt, bsdf, body, wear, scale_col(c, 2.8), rough, 0.35, n, 0.25)
        _mats[key] = m
    return _mats[key]


def cloth(col, wear=0.25):
    key = ('cloth', col, wear)
    if key not in _mats:
        m, nt, bsdf = _nodes('cloth')
        n = _noise(nt, 9, detail=8, rough=0.75)
        c = lin(col)
        body = _ramp(nt, n, [(0.3, scale_col(c, 0.65)), (0.7, scale_col(c, 1.3))])
        _finish(nt, bsdf, body, wear, scale_col(c, 1.8), 0.95, 0, n, 0.35)
        _mats[key] = m
    return _mats[key]


def plain(col, rough=0.5, metal_=0.0):
    key = ('plain', col, rough, metal_)
    if key not in _mats:
        m, nt, bsdf = _nodes('plain')
        bsdf.inputs['Base Color'].default_value = lin(col)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metal_
        _mats[key] = m
    return _mats[key]


def glow(col, strength=1.0):
    key = ('glow', col, strength)
    if key not in _mats:
        m, nt, bsdf = _nodes('glow')
        bsdf.inputs['Base Color'].default_value = (0, 0, 0, 1)
        bsdf.inputs['Emission Color'].default_value = lin(col)
        bsdf.inputs['Emission Strength'].default_value = strength
        _mats[key] = m
    return _mats[key]


# ------------------------------------------------------------------- geometry

def _obj(bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, smooth=False, seg=3):
    me = bpy.data.meshes.new('part')
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('part', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = loc, rot
    me.materials.append(mat)
    if bevel:
        b = ob.modifiers.new('bevel', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, seg, 'ANGLE'
        b.angle_limit = math.radians(38)
        smooth = True
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        if bevel:
            w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
            w.keep_sharp = False
    return ob


def box(x, y, z, w, d, h, mat, bevel=0.015, rot=(0, 0, 0), taper=1.0):
    """A box whose *bottom* centre sits at (x, y, z). Taper scales the top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = taper if v.co.z > 0 else 1
        v.co = Vector((v.co.x * w * k, v.co.y * d * k, v.co.z * h))
    return _obj(bm, mat, (x, y, z + h / 2), rot, min(bevel, w / 3, d / 3, h / 3))


def cyl(x, y, z, r, h, mat, r2=None, bevel=0.012, rot=(0, 0, 0), seg=40):
    """Cylinder standing on (x, y, z); with a rotation it turns about its middle."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    return _obj(bm, mat, (x, y, z + h / 2), rot, min(bevel, h / 3, r / 3), smooth=True)


def rod(a, b, r, mat, r2=None, seg=16):
    """A round bar between two points."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length)
    return _obj(bm, mat, (a + b) / 2, d.to_track_quat('Z', 'Y').to_euler(), r * 0.25, smooth=True)


def lathe(profile, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=56, bevel=0):
    """Spin an (r, z) outline about Z. The outline may double back to hollow it."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r <= 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z))
                          for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            vs = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            vs = list(dict.fromkeys(vs))
            if len(vs) > 2:
                bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, mat, loc, rot, bevel, smooth=True)


def ring(x, y, z, r, t, mat, rot=(0, 0, 0), flat=1.0):
    """A torus of radius r and tube t; `flat` squashes it into a band."""
    bm = bmesh.new()
    n, k = 56, 12
    vs = [[bm.verts.new(((r + t * math.cos(TAU * j / k)) * math.cos(TAU * i / n),
                         (r + t * math.cos(TAU * j / k)) * math.sin(TAU * i / n),
                         t * flat * math.sin(TAU * j / k))) for j in range(k)] for i in range(n)]
    for i in range(n):
        for j in range(k):
            bm.faces.new((vs[i][j], vs[(i + 1) % n][j], vs[(i + 1) % n][(j + 1) % k], vs[i][(j + 1) % k]))
    return _obj(bm, mat, (x, y, z), rot, smooth=True)


def lump(x, y, z, sx, sy, sz, mat, rough=0.25, freq=1.6, seed=0, sub=4, rot=(0, 0, 0), faceted=False):
    """A noisy ellipsoid: sacks, stones, cushions, flames. Centre at (x, y, z)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    off = Vector((seed * 7.13, seed * 3.7, seed * 1.9))
    for v in bm.verts:
        n = noise.noise(v.co * freq + off)
        if faceted:
            n = round(n * 5) / 5
        k = 1 + n * rough
        v.co = Vector((v.co.x * sx * k, v.co.y * sy * k, v.co.z * sz * k))
    return _obj(bm, mat, (x, y, z), rot, smooth=not faceted)


def rock(x, y, z, r, mat, seed=0, squash=0.75):
    """A chipped stone: the hull of a few random points, bevelled."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for _ in range(16):
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        bm.verts.new(v * r * rnd.uniform(0.8, 1.1))
    res = bmesh.ops.convex_hull(bm, input=bm.verts)
    junk = [g for g in res['geom_interior'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=junk, context='VERTS')
    for v in bm.verts:
        v.co.z *= squash
    return _obj(bm, mat, (x, y, z), (0, 0, rnd.uniform(0, TAU)), r * 0.09)


def prism(pts, z, h, mat, bevel=0.012, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Extrude a flat outline of (x, y) points upward."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z)) for x, y in pts]
    hi = [bm.verts.new((x, y, z + h)) for x, y in pts]
    n = len(pts)
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(bm, mat, loc, rot, bevel)


def sheet(w, d, z, mat, nx=60, ny=60, fn=None, thick=0.02, loc=(0, 0), rot=0):
    """Cloth: a grid whose height at (x, y) comes from fn."""
    bm = bmesh.new()
    g = [[bm.verts.new((w * (i / nx - 0.5), d * (j / ny - 0.5), 0)) for j in range(ny + 1)]
         for i in range(nx + 1)]
    for col in g:
        for v in col:
            v.co.z = fn(v.co.x, v.co.y) if fn else 0
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    ob = _obj(bm, mat, (loc[0], loc[1], z), (0, 0, rot), smooth=True)
    s = ob.modifiers.new('thick', 'SOLIDIFY')
    s.thickness, s.offset = thick, 1
    return ob


def boards(x, y, z, w, d, h, n, col, along='x', gap=0.012, seed=1, jitter=0.0, bevel=0.012):
    """A deck of n separate planks filling w by d, running along one axis."""
    rnd = random.Random(seed)
    m = wood(col, along)
    span = d if along == 'x' else w
    each = span / n
    for i in range(n):
        c = -span / 2 + each * (i + 0.5)
        dz = rnd.uniform(-0.006, 0.006)
        trim = rnd.uniform(0, jitter)
        if along == 'x':
            box(x + rnd.uniform(-jitter, jitter) / 2, y + c, z + dz, w - trim, each - gap, h, m, bevel)
        else:
            box(x + c, y + rnd.uniform(-jitter, jitter) / 2, z + dz, each - gap, d - trim, h, m, bevel)


def group(fn, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Build with fn, then move everything it made as one piece."""
    before = set(bpy.context.scene.objects)
    fn()
    m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.context.scene.objects if o not in before]:
        ob.matrix_world = m @ ob.matrix_world


def flame(x, y, z, r, h, seed=0):
    """Nested tongues: deep orange skirt, amber body, pale core."""
    for i, (col, k, s) in enumerate((('#e2480c', 1.0, 1.0), ('#ff9420', 0.68, 1.25), ('#ffe69a', 0.34, 1.5))):
        rnd = random.Random(seed * 10 + i)
        for j in range(5 if i < 2 else 2):
            a = TAU * j / 5 + rnd.uniform(-0.4, 0.4)
            d = r * k * 0.42
            lump(x + math.cos(a) * d, y + math.sin(a) * d, z + h * 0.3 * s,
                 r * k * rnd.uniform(0.42, 0.62), r * k * rnd.uniform(0.42, 0.62), h * 0.45 * s,
                 glow(col), 0.34, 1.3, seed * 5 + j + i * 9, sub=4)
