"""Render the prop models to the pictures the map uses.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
        -P tools/blender/render_props.py -- [--out DIR] [--only chest,barrel] [--cpu] [--blend]

Two pictures come out per prop, both seen from straight above:

  NAME.c.png  colour, lit only by an even sky, so nothing in it says where the
              sun is
  NAME.n.png  which way each pixel faces (red, green) and whether it glows (blue)

js/props3d.js puts the sun back in from the second one. That is what lets a
prop turn on the map while its light keeps coming from the same corner.
"""
import argparse
import json
import os
import sys
import traceback

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit      # noqa: E402
import models   # noqa: E402
import models_more  # noqa: E402,F401  (adds the rest of the library to MODELS)

PX = 140          # pixels per map square: the app's largest export size
MAX_PX = 1400

ap = argparse.ArgumentParser()
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
ap.add_argument('--only', default='')
ap.add_argument('--samples', type=int, default=96)
ap.add_argument('--blend', action='store_true', help='also save each model as a .blend')
ap.add_argument('--part', default='1/1')
ap.add_argument('--cpu', action='store_true', help='leave the graphics card alone')
ap.add_argument('--library', default='', help='instead of rendering, lay every model out in this .blend')
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
os.makedirs(args.out, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        if args.cpu:
            raise RuntimeError('asked for')
        pref = bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type = 'METAL'
        pref.get_devices()
        for d in pref.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:                                    # CPU gives the same picture, slower
        print('CPU render:', e)
    sc.cycles.samples = args.samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    vl = bpy.context.view_layer
    vl.use_pass_normal = True
    vl.use_pass_emit = True
    s = sc.render.image_settings
    if hasattr(s, 'media_type'):
        s.media_type = 'MULTI_LAYER_IMAGE'
    s.file_format = 'OPEN_EXR_MULTILAYER'
    s.color_depth = '32'
    # an even sky above, darkness below
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    geo = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    up = nt.nodes.new('ShaderNodeMapRange')
    up.inputs['From Min'].default_value = -0.1
    up.inputs['From Max'].default_value = 0.5
    nt.links.new(geo.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], up.inputs['Value'])
    nt.links.new(up.outputs[0], bg.inputs['Strength'])
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    # and a soft lamp overhead, which sinks the gaps between boards
    li = bpy.data.lights.new('top', 'SUN')
    li.energy, li.angle = 0.9, 0.9
    sc.collection.objects.link(bpy.data.objects.new('top', li))
    return sc


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def save(path, arr):
    a = np.ascontiguousarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    out = oiio.ImageOutput.create(path)
    out.open(path, oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], 'uint8'))
    out.write_image(a)
    out.close()


def render(key, span, build):
    sc = reset()
    build()
    cam = bpy.data.cameras.new('cam')
    cam.type, cam.ortho_scale = 'ORTHO', span
    cam.clip_end = 100
    co = bpy.data.objects.new('cam', cam)
    co.location = (0, 0, 20)
    sc.collection.objects.link(co)
    sc.camera = co
    px = min(MAX_PX, int(np.ceil(span * PX / 4) * 4))
    sc.render.resolution_x = sc.render.resolution_y = px
    sc.render.resolution_percentage = 100
    name = key.replace('#', '-')
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, name + '.blend'), compress=True)
    exr = os.path.join(args.out, name + '.exr')
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)

    im = oiio.ImageInput.open(exr)
    spec, chan = im.spec(), {}
    sub = 0
    while im.seek_subimage(sub, 0):
        sp = im.spec()
        data = np.asarray(im.read_image(sub, 0, 0, sp.nchannels, 'float')).reshape(sp.height, sp.width, sp.nchannels)
        for i, c in enumerate(sp.channelnames):
            chan[c] = data[:, :, i]
        sub += 1
    im.close()
    os.remove(exr)

    def pick(layer, letters):
        out = []
        for ch in letters:
            hit = [c for c in chan if c.split('.')[-2:] == [layer, ch] or c.endswith(f'{layer}.{ch}')]
            if not hit:
                raise KeyError(f'{layer}.{ch} not in {sorted(chan)}')
            out.append(chan[hit[0]])
        return np.stack(out, -1)

    rgba = pick('Combined', 'RGBA')
    a = np.clip(rgba[..., 3:4], 0, 1)
    rgb = rgba[..., :3] / np.maximum(a, 1e-4)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]).max()
    if edge > 0.02:
        print(f'WARNING {key}: touches the edge of its picture, widen its span')
    nrm = pick('Normal', 'XYZ')
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-4)
    emit = pick('Emission' if any('Emission.' in c for c in chan) else 'Emit', 'RGB').max(-1, keepdims=True)
    glow = np.clip(emit * 3, 0, 1)
    # colour space: canvas y runs down the page, Blender's runs up it
    n = np.concatenate([nrm[..., 0:1] * .5 + .5, -nrm[..., 1:2] * .5 + .5, glow], -1)
    flat = np.array([.5, .5, 0.])
    n = np.where(a > 0.01, n, flat)
    save(os.path.join(args.out, name + '.c.png'), np.concatenate([srgb(rgb) * (a > 0.002), a], -1))
    save(os.path.join(args.out, name + '.n.png'), n)
    return {'span': span, 'px': px}


def library(path):
    """Every model in one file, set out in rows, each in a collection of its own."""
    sc = reset()
    x = y = deep = 0
    for key, (span, build) in models.MODELS.items():
        before = set(bpy.data.objects)
        build()
        made = [o for o in bpy.data.objects if o not in before]
        col = bpy.data.collections.new(key)
        sc.collection.children.link(col)
        root = bpy.data.objects.new(key, None)
        col.objects.link(root)
        for o in made:
            sc.collection.objects.unlink(o)
            col.objects.link(o)
            o.parent = root
        if x > 30:
            x, y, deep = 0, y - deep - .5, 0
        root.location = (x + span / 2, y - span / 2, 0)
        x, deep = x + span + .5, max(deep, span)
        col.asset_mark()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True)


if args.library:
    library(args.library)
    sys.exit(0)

# several copies can share the work: --part 1/3, 2/3, 3/3, each with its own --out
part, parts = (int(x) for x in args.part.split('/'))
want = [w for w in args.only.split(',') if w]
meta_path = os.path.join(args.out, 'meta.json')
meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
for key, (span, build) in list(models.MODELS.items())[part - 1::parts]:
    if want and key not in want and key.split('#')[0] not in want:
        continue
    try:
        meta[key] = render(key, span, build)
    except Exception:                                         # one bad model must not cost the rest
        print('FAILED', key)
        traceback.print_exc()
        continue
    json.dump(meta, open(meta_path, 'w'), indent=1)
    print('RENDERED', key, meta[key])
