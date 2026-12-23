/* Battlemap Forge — props that are 3D models.
 *
 * The models are built in Blender (tools/blender) and photographed from straight
 * above into js/models.js: one picture of their colour under an even sky, and
 * one that records which way every pixel faces. This file puts the sun back in.
 *
 * It can't simply be baked into the picture. A baked highlight turns with the
 * prop, so a row of barrels at different angles would each be lit from
 * somewhere else, which is exactly what makes stock map art look pasted on. By
 * lighting each prop at the angle it actually stands at, every one on the map
 * agrees with the shadow js/shading.js throws from it.
 *
 * A model takes over the `draw` of the prop with the same key. Everything else
 * about that prop — size, height, light, whether it blocks sight — stays where
 * it was, in js/props.js, so saved maps and the generators never notice.
 */
'use strict';

/** How steeply the light falls when modelling form. Lower than the shadow's sun,
 *  because a near-vertical light shows no shape at all from straight above. */
const FORM_LIGHT_TILT = 0.64;
const FORM_AMBIENT = 0.42;
const FORM_KEY = 0.75;

/** Turns are lit in this many steps; the seam between two is below noticing. */
const LIT_STEPS = 32;
const LIT_CACHE_PX = 48e6;            // total pixels held, about 190 MB at worst

const _models = {};                   // key -> { span, levels: [{ side, c: colour, n: facing }] }
const _lit = new Map();
let _litPx = 0;

/** The pixels of a model, halved `level` times. Halving here rather than letting
 *  drawImage shrink a big picture is what keeps small zooms from shimmering. */
function modelLevel(m, level) {
  while (m.levels.length <= level) {
    const s = m.levels[m.levels.length - 1];
    const side = s.side >> 1;
    const c = new Uint8ClampedArray(side * side * 4), n = new Uint8ClampedArray(side * side * 4);
    for (let y = 0; y < side; y++) for (let x = 0; x < side; x++) {
      const o = (y * side + x) * 4;
      let a = 0, c0 = 0, c1 = 0, c2 = 0, n0 = 0, n1 = 0, n2 = 0;
      for (let k = 0; k < 4; k++) {
        const q = ((y * 2 + (k >> 1)) * s.side + x * 2 + (k & 1)) * 4, w = s.c[q + 3];
        a += w;
        c0 += s.c[q] * w; c1 += s.c[q + 1] * w; c2 += s.c[q + 2] * w;
        n0 += s.n[q] * w; n1 += s.n[q + 1] * w; n2 += s.n[q + 2] * w;
      }
      if (!a) continue;
      c[o] = c0 / a; c[o + 1] = c1 / a; c[o + 2] = c2 / a; c[o + 3] = a / 4;
      n[o] = n0 / a; n[o + 1] = n1 / a; n[o + 2] = n2 / a;
    }
    m.levels.push({ side, c, n });
  }
  return m.levels[level];
}

/** One model lit for one angle, as a canvas. */
function litModel(key, m, level, step, flip) {
  const id = `${key}|${level}|${step}|${flip ? 1 : 0}`;
  const hit = _lit.get(id);
  if (hit) { _lit.delete(id); _lit.set(id, hit); return hit; }

  const { side, c, n } = modelLevel(m, level);
  // carry the sun into the prop's own frame rather than every normal out of it
  const a = step / LIT_STEPS * Math.PI * 2, cs = Math.cos(a), sn = Math.sin(a);
  const wx = -SUN.x * FORM_LIGHT_TILT, wy = -SUN.y * FORM_LIGHT_TILT;
  const lx = (wx * cs + wy * sn) * (flip ? -1 : 1), ly = -wx * sn + wy * cs;
  const lz = Math.sqrt(1 - FORM_LIGHT_TILT * FORM_LIGHT_TILT);

  const cv = makeCanvas(side, side), ctx = cv.getContext('2d');
  const out = ctx.createImageData(side, side), d = out.data;
  for (let p = 0; p < d.length; p += 4) {
    const al = c[p + 3];
    if (al <= 0) continue;
    const nx = n[p] / 127.5 - 1, ny = n[p + 1] / 127.5 - 1, g = n[p + 2] / 255;
    const nz = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny));
    let l = FORM_AMBIENT + FORM_KEY * Math.max(0, nx * lx + ny * ly + nz * lz);
    l = l * (1 - g) + g;                       // embers and flames light themselves
    d[p] = c[p] * l; d[p + 1] = c[p + 1] * l; d[p + 2] = c[p + 2] * l; d[p + 3] = al;
  }
  ctx.putImageData(out, 0, 0);

  _lit.set(id, cv);
  _litPx += side * side;
  while (_litPx > LIT_CACHE_PX && _lit.size > 1) {
    const [k, old] = _lit.entries().next().value;
    _lit.delete(k); _litPx -= old.width * old.height;
  }
  return cv;
}

function makeModelDrawFn(key) {
  return function (ctx, u) {
    const m = _models[key];
    if (!m) return;                             // still unpacking; a redraw follows
    // the context already carries the prop's turn, stretch and mirroring
    const t = ctx.getTransform();
    const flip = t.a * t.d - t.b * t.c < 0;
    const ang = flip ? Math.atan2(-t.b, -t.a) : Math.atan2(t.b, t.a);
    const step = ((Math.round(ang / (Math.PI * 2) * LIT_STEPS) % LIT_STEPS) + LIT_STEPS) % LIT_STEPS;
    const w = m.span * u;
    const onScreen = w * Math.max(Math.hypot(t.a, t.b), Math.hypot(t.c, t.d));
    let level = 0, side = m.levels[0].side;
    while (side >= onScreen * 2 && side > 16) { side >>= 1; level++; }
    ctx.save();
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(litModel(key, m, level, step, flip), -w / 2, -w / 2, w, w);
    ctx.restore();
  };
}

function modelPixels(src) {
  return new Promise((ok, fail) => {
    const img = new Image();
    img.onload = () => {
      const cv = makeCanvas(img.naturalWidth, img.naturalHeight);
      const c = cv.getContext('2d', { willReadFrequently: true });
      c.drawImage(img, 0, 0);
      ok({ side: cv.width, px: c.getImageData(0, 0, cv.width, cv.height).data });
    };
    img.onerror = () => fail(new Error('a prop model could not be read'));
    img.src = src;
  });
}

async function unpackModel(key) {
  const src = PROP_MODELS[key];
  const [col, nrm] = await Promise.all([modelPixels(src.c), modelPixels(src.n)]);
  _models[key] = { span: src.span, levels: [{ side: col.side, c: col.px, n: nrm.px }] };
}

/** Hand every modelled prop its new draw function. `barrel#5` is form 5 of the
 *  barrel family; old aliases such as `chair` inherit from the form they name. */
function installModels() {
  const plain = {};
  for (const key of Object.keys(PROP_MODELS)) {
    const [fam, vi] = key.split('#');
    const def = vi === undefined ? PROPS[fam] : propDefFor(PROPS[fam], +vi);
    if (!def) continue;
    def.draw = makeModelDrawFn(key);
    def.model = key;
    if (vi === '0') plain[fam] = def.draw;
  }
  for (const fam of Object.keys(plain)) PROPS[fam].draw = plain[fam];
}

installModels();

/** Resolves once every model can be drawn. */
const modelsReady = Promise.all(Object.keys(PROP_MODELS).map(k =>
  unpackModel(k).catch(e => console.error(k, e)))).then(() => {
  // anything rasterised in the meantime was rasterised empty
  clearPropSprites();
  if (typeof state === 'undefined') return;                 // the contact sheet
  for (const k of Object.keys(objThumbCache)) delete objThumbCache[k];
  if (state.map) { refresh(false); buildLayerPanel(true); }
  buildPropPanel();
  syncTransformUI();
});
