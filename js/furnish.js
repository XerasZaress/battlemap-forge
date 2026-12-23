/* Battlemap Forge — rooms that furnish themselves.
 *
 * A prefab is one arrangement at one size. A theme is a set of rules about what
 * belongs in a kind of room and where it goes — beds with their heads to the
 * wall, the altar opposite the door, stools round the table — so it fits any
 * rectangle you draw, and rolls a different answer each time you ask.
 *
 * Two rules outrank the furniture. The square inside every doorway stays clear,
 * and nothing is placed where it would cut one part of the floor off from
 * another. A room that looks good and cannot be walked through is a bad room.
 */
'use strict';

/* An item is { k: prop key, w, d: footprint along and away from the wall, in
   squares; at: where it goes; n: how many }.

   at:  'head'   centred on the wall facing the door
        'wall'   back against any wall
        'corner' tucked into a corner
        'mid'    laid out in rows across the open floor
        'rug'    flat, in the middle, under everything
        'loose'  anywhere there is space
   n:   a number, or a function of (area, perimeter)
   ring: seats set round the item, [key, distance, per side]
   top: something small standing on it, in the middle unless topAt says where
   any: roll any form of the prop, not just the first

   w and d are measured from the 3D models, and are twice the longer reach from
   the prop's centre: a rack whose back sticks out further than its front needs
   the room behind it. */
const per = (a) => (area) => area / a;

/* Barrels and crates come in four shapes, repeated once per wood, and the
   lying, stacked and broken ones take up more floor than the upright one. */
const FORM_SIZE = {
  barrel: [[0.8, 0.8], [0.8, 0.8], [0.9, 0.8], [1.12, 1.16]],
  crate: [[0.8, 0.8], [0.8, 0.8], [1.18, 0.8], [1.2, 1]]
};

const FURNISH_THEMES = {
  tavern: {
    label: 'Tavern', floor: T.WOOD, items: [
      { k: 'bar_counter', w: 3, d: 0.9, at: 'head', n: 1, min: 20 },
      { k: 'fireplace', w: 1.9, d: 1.06, at: 'wall', n: 1, min: 16 },
      { k: 'table_round', w: 1.3, d: 1.3, at: 'mid', n: per(11), ring: ['stool', 0.95, 4], top: 'candles' },
      { k: 'keg', w: 1, d: 0.75, at: 'wall', n: per(20) },
      { k: 'barrel', w: 0.8, d: 0.8, at: 'corner', n: 2 }]
  },
  bedroom: {
    label: 'Bedroom', floor: T.WOOD, items: [
      { k: 'rug', w: 2.3, d: 1.6, at: 'rug', n: 1, min: 12 },
      { k: 'bed', w: 1.15, d: 1.9, at: 'wall', n: (a) => a < 24 ? 1 : a / 18 },
      { k: 'wardrobe', w: 1.3, d: 0.7, at: 'wall', n: 1, min: 12 },
      { k: 'desk', w: 1.4, d: 0.75, at: 'wall', n: 1, min: 12, ring: ['chair', 0.7, 1], top: 'candles', topAt: [-0.48, 0.05] },
      { k: 'chest', w: 0.95, d: 0.65, at: 'wall', n: per(16) }]
  },
  kitchen: {
    label: 'Kitchen', floor: T.STONE, items: [
      { k: 'fireplace', w: 1.9, d: 1.06, at: 'head', n: 1 },
      { k: 'table_long', w: 2, d: 0.9, at: 'mid', n: per(20) },
      { k: 'cauldron', w: 0.9, d: 0.8, at: 'wall', n: 1 },
      { k: 'barrel', w: 0.8, d: 0.8, at: 'wall', n: per(10) },
      { k: 'pot', w: 0.5, d: 0.5, at: 'wall', n: per(8) },
      { k: 'sack', w: 0.6, d: 0.6, at: 'corner', n: per(10) }]
  },
  study: {
    label: 'Study & library', floor: T.WOOD, items: [
      { k: 'rug', w: 2.3, d: 1.6, at: 'rug', n: 1, min: 12 },
      { k: 'desk', w: 1.4, d: 0.75, at: 'mid', n: per(22), ring: ['chair', 0.7, 1], top: 'candles', topAt: [-0.48, 0.05] },
      { k: 'bookshelf', w: 1.5, d: 0.6, at: 'wall', n: (a, p) => p / 2.6 },
      { k: 'lectern', w: 0.8, d: 0.7, at: 'loose', n: 1, min: 25 }]
  },
  storeroom: {
    label: 'Storeroom', floor: T.STONE, items: [
      { k: 'lantern', w: 0.5, d: 0.5, at: 'wall', n: 1 },
      { k: 'crates_stack', w: 1.45, d: 1.45, at: 'corner', n: per(9) },
      { k: 'crate', w: 0.85, d: 0.85, at: 'wall', n: per(5), any: true },
      { k: 'barrel', w: 0.85, d: 0.85, at: 'wall', n: per(5), any: true },
      { k: 'sack', w: 0.6, d: 0.6, at: 'loose', n: per(12) }]
  },
  barracks: {
    label: 'Barracks', floor: T.WOOD, items: [
      { k: 'lantern', w: 0.5, d: 0.5, at: 'wall', n: per(30) },
      { k: 'bed', w: 1.15, d: 1.9, at: 'wall', n: (a, p) => p / 3.6 },
      { k: 'weapon_rack', w: 1.3, d: 0.8, at: 'wall', n: per(24) },
      { k: 'table_round', w: 1.3, d: 1.3, at: 'mid', n: per(30), ring: ['stool', 0.95, 4] },
      { k: 'chest', w: 0.95, d: 0.65, at: 'wall', n: per(12) }]
  },
  smithy: {
    label: 'Smithy', floor: T.STONE, items: [
      { k: 'fireplace', w: 1.9, d: 1.06, at: 'head', n: 1 },
      { k: 'anvil', w: 0.9, d: 0.7, at: 'mid', n: per(22) },
      { k: 'weapon_rack', w: 1.3, d: 0.8, at: 'wall', n: per(12) },
      { k: 'barrel', w: 0.8, d: 0.8, at: 'wall', n: per(14) },
      { k: 'crate', w: 0.85, d: 0.85, at: 'corner', n: per(16) }]
  },
  lab: {
    label: 'Alchemy lab', floor: T.STONE, items: [
      { k: 'alchemy_bench', w: 2.1, d: 0.9, at: 'head', n: 1, min: 12 },
      { k: 'cauldron', w: 0.9, d: 0.8, at: 'mid', n: per(24) },
      { k: 'bookshelf', w: 1.5, d: 0.6, at: 'wall', n: per(10) },
      { k: 'crystal', w: 0.7, d: 0.7, at: 'corner', n: per(18) },
      { k: 'candles', w: 0.4, d: 0.4, at: 'wall', n: 1 },
      { k: 'pot', w: 0.5, d: 0.5, at: 'wall', n: per(9) }]
  },
  shrine: {
    label: 'Shrine', floor: T.STONE, items: [
      { k: 'altar', w: 1.5, d: 0.9, at: 'head', n: 1, flank: ['brazier', 0.8] },
      { k: 'bench', w: 1.5, d: 0.5, at: 'mid', n: per(9), row: 1.3 },
      { k: 'statue', w: 0.9, d: 0.9, at: 'corner', n: 2, min: 25 },
      { k: 'candles', w: 0.4, d: 0.4, at: 'wall', n: per(12) }]
  },
  crypt: {
    label: 'Crypt', floor: T.STONE, items: [
      { k: 'brazier', w: 0.8, d: 0.8, at: 'head', n: 1 },
      { k: 'sarcophagus', w: 1.1, d: 2, at: 'mid', n: per(12), row: 2.6 },
      { k: 'gravestone', w: 0.75, d: 0.88, at: 'wall', n: per(12) },
      { k: 'spiderweb', w: 1.2, d: 1.2, at: 'corner', n: 2, flat: true },
      { k: 'bones', w: 0.7, d: 0.7, at: 'loose', n: per(14), flat: true },
      { k: 'skull', w: 0.4, d: 0.4, at: 'loose', n: per(18), flat: true }]
  },
  throne: {
    label: 'Throne room', floor: T.STONE, items: [
      { k: 'throne', w: 0.95, d: 1.12, at: 'head', n: 1, flank: ['brazier', 0.8] },
      { k: 'pillar', w: 0.9, d: 0.9, at: 'aisle', n: per(14), min: 25 },
      { k: 'statue_warrior', w: 1.2, d: 1.2, at: 'corner', n: 2, min: 48 },
      { k: 'weapon_rack', w: 1.3, d: 0.8, at: 'wall', n: per(40) }]
  },
  prison: {
    label: 'Prison', floor: T.STONE, items: [
      { k: 'torch', w: 0.4, d: 0.4, at: 'wall', n: per(20) },
      { k: 'cage', w: 1.3, d: 1.3, at: 'wall', n: (a, p) => p / 4.5 },
      { k: 'table_round', w: 1.3, d: 1.3, at: 'mid', n: 1, min: 30, ring: ['stool', 0.95, 2] },
      { k: 'bones', w: 0.7, d: 0.7, at: 'loose', n: per(14), flat: true },
      { k: 'skull', w: 0.4, d: 0.4, at: 'loose', n: 1, flat: true }]
  },
  treasury: {
    label: 'Treasury', floor: T.STONE, items: [
      { k: 'treasure_pile', w: 1.5, d: 1.5, at: 'mid', n: per(16) },
      { k: 'display_case', w: 1.4, d: 0.8, at: 'wall', n: per(14) },
      { k: 'chest', w: 0.95, d: 0.65, at: 'wall', n: per(6) },
      { k: 'brazier', w: 0.8, d: 0.8, at: 'corner', n: 2 }]
  }
};

/* Quarter turns that put a prop's back to each wall. Every prop in the library
   is drawn with its back to the top of its own box. */
const WALL_TURN = { n: 0, e: 1, s: 2, w: 3 };

/**
 * Furniture for a w×h room, as prefab prop rows in room-local squares.
 * doors: [{x, y, side}] — the squares just inside each doorway.
 * fill: 0.4 sparse … 1.6 packed.
 */
function furnishRoom(w, h, themeKey, seed, doors, fill) {
  const theme = FURNISH_THEMES[themeKey];
  if (!theme) return [];
  const rng = new RNG(seed);
  const area = w * h, perim = 2 * (w + h);
  const amount = fill === undefined ? 1 : fill;
  const placed = [];                       // solid footprints {x0,y0,x1,y1}
  const rows = [];
  doors = doors || [];

  const doorBoxes = doors.map(d => ({ x0: d.x, y0: d.y, x1: d.x + 1, y1: d.y + 1 }));
  const hits = (a, b, m) => a.x0 < b.x1 + m && a.x1 > b.x0 - m && a.y0 < b.y1 + m && a.y1 > b.y0 - m;
  const box = (x, y, bw, bd, q) => {
    const sw = q % 2 ? bd : bw, sd = q % 2 ? bw : bd;
    return { x0: x - sw / 2, y0: y - sd / 2, x1: x + sw / 2, y1: y + sd / 2 };
  };

  /* Can you still walk everywhere? A square counts as blocked once furniture
     covers more than half of it; the rest must stay one connected piece. */
  const walkable = (extra) => {
    const blocked = new Uint8Array(area);
    for (const b of extra ? placed.concat(extra) : placed)
      for (let y = Math.max(0, Math.floor(b.y0)); y < Math.min(h, Math.ceil(b.y1)); y++)
        for (let x = Math.max(0, Math.floor(b.x0)); x < Math.min(w, Math.ceil(b.x1)); x++) {
          const ox = Math.min(b.x1, x + 1) - Math.max(b.x0, x), oy = Math.min(b.y1, y + 1) - Math.max(b.y0, y);
          if (ox * oy > 0.5) blocked[y * w + x] = 1;
        }
    let start = -1, free = 0;
    for (let i = 0; i < area; i++) if (!blocked[i]) { free++; if (start < 0) start = i; }
    if (!free) return false;
    const seen = new Uint8Array(area), stack = [start];
    seen[start] = 1;
    let got = 0;
    while (stack.length) {
      const i = stack.pop(), x = i % w, y = (i / w) | 0;
      got++;
      for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
        const j = ny * w + nx;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h || seen[j] || blocked[j]) continue;
        seen[j] = 1; stack.push(j);
      }
    }
    return got === free;
  };

  const inside = (b) => b.x0 >= 0.04 && b.y0 >= 0.04 && b.x1 <= w - 0.04 && b.y1 <= h - 0.04;
  const fits = (b, gap) => inside(b) &&
    !doorBoxes.some(d => hits(b, d, 0)) && !placed.some(p => hits(b, p, gap));

  const put = (it, x, y, q, flat) => {
    const def = PROPS[it.k];
    if (!def) return false;
    const b = box(x, y, it.w, it.d, q);
    if (!flat) {
      if (!fits(b, it.gap === undefined ? 0.08 : it.gap) || !walkable([b])) return false;
      placed.push(b);
    } else if (it.at === 'loose' ? !fits(b, 0) : !inside(b)) return false;   // no bones on the tomb
    rows.push([it.k, +x.toFixed(2), +y.toFixed(2), q, 1, 1, 0, it.vi || 0]);
    return true;
  };

  /** An item with its form rolled, at the size that form really is. */
  const rollForm = (it) => {
    const def = PROPS[it.k];
    if (!it.any || !def || !def.variants) return it;
    const vi = rng.int(0, def.variants.length - 1), sizes = FORM_SIZE[it.k];
    const size = sizes ? sizes[vi % sizes.length] : [it.w, it.d];
    return Object.assign({}, it, { vi, w: size[0], d: size[1] });
  };

  const putTop = (it, x, y, q) => {
    if (!it.top) return;
    const [ox, oy] = it.topAt || [0, 0], c = Math.cos(q * Q), s = Math.sin(q * Q);
    rows.push([it.top, +(x + ox * c - oy * s).toFixed(2), +(y + ox * s + oy * c).toFixed(2), 0, 1, 1, 0, 0]);
  };

  /* The head of the room is the wall facing the way in, so the thing that
     matters is the first thing the party sees. */
  const opposite = { n: 's', s: 'n', e: 'w', w: 'e' };
  const head = doors.length ? opposite[doors[0].side]
    : (w >= h ? rng.pick(['n', 'e', 'w']) : 'n');
  const against = (side, along, depth) =>
    side === 'n' ? [along, depth / 2 + 0.08] : side === 's' ? [along, h - depth / 2 - 0.08]
      : side === 'w' ? [depth / 2 + 0.08, along] : [w - depth / 2 - 0.08, along];
  const wallLen = (side) => side === 'n' || side === 's' ? w : h;

  for (const item of theme.items) {
    let it = item;
    if (it.min && area < it.min) continue;
    let want = typeof it.n === 'function' ? it.n(area, perim) * amount : it.n;
    want = Math.floor(want) + (rng.chance(want % 1) ? 1 : 0);
    if (it.at === 'head') want = 1;

    if (it.at === 'rug') {
      const q = w >= h ? 0 : 1;
      put(it, w / 2, h / 2, q, true);
      continue;
    }

    if (it.at === 'head') {
      // its own wall first, then any other it fits on
      for (const side of [head].concat(rng.shuffle(['n', 'e', 's', 'w'].filter(s => s !== head)))) {
        const mid = wallLen(side) / 2;
        const [x, y] = against(side, mid, it.d);
        if (!put(it, x, y, WALL_TURN[side])) continue;
        if (it.flank) {
          const off = it.w / 2 + it.flank[1];
          for (const s of [-off, off]) {
            const [fx, fy] = against(side, mid + s, 0.9);
            put({ k: it.flank[0], w: 0.8, d: 0.8 }, fx, fy, WALL_TURN[side]);
          }
        }
        break;
      }
      continue;
    }

    if (it.at === 'aisle') {
      // two files leading up to the head, clear down the middle
      const vertical = head === 'n' || head === 's';
      const run = vertical ? h : w, cross = vertical ? w : h;
      const inset = Math.max(0.9, cross * 0.22);
      const pairs = Math.max(1, Math.min(Math.round(want / 2), Math.floor((run - 2) / 1.8)));
      for (let i = 0; i < pairs; i++) {
        const t = 1.6 + (run - 2.6) * (pairs === 1 ? 0.5 : i / (pairs - 1));
        const along = head === 'n' || head === 'w' ? t : run - t;
        for (const c of [inset, cross - inset])
          put(it, vertical ? c : along, vertical ? along : c, 0);
      }
      continue;
    }

    if (it.at === 'mid') {
      // rows across the open floor, turned to face the head of the room
      const q = WALL_TURN[head];
      const pitchW = it.w + (it.ring ? 1.7 : 0.7), pitchD = Math.max(it.row || 0, it.d + (it.ring ? 1.7 : 1));
      const sx = q % 2 ? pitchD : pitchW, sy = q % 2 ? pitchW : pitchD;
      const m = it.ring && it.ring[2] > 1 ? 1.2 : 1;
      const cols = Math.max(1, Math.floor((w - 2 * m) / sx + 0.35));
      const rowsN = Math.max(1, Math.floor((h - 2 * m) / sy + 0.35));
      const spots = [];
      for (let j = 0; j < rowsN; j++) for (let i = 0; i < cols; i++)
        spots.push([w / 2 + (i - (cols - 1) / 2) * sx, h / 2 + (j - (rowsN - 1) / 2) * sy]);
      // near the middle first, but not so strictly that every roll agrees
      const roll = new Map(spots.map(s => [s, Math.hypot(s[0] - w / 2, s[1] - h / 2) + rng.range(0, 2.5)]));
      spots.sort((a, b) => roll.get(a) - roll.get(b));
      let n = Math.max(1, want);
      for (const [x, y] of spots) {
        if (n <= 0) break;
        if (!put(it, x, y, q)) continue;
        n--;
        putTop(it, x, y, q);
        seatRound(it, x, y, q);
      }
      continue;
    }

    for (let n = 0; n < want; n++) {
      it = rollForm(item);
      for (let tries = 0; tries < 26; tries++) {
        let x, y, q;
        if (it.at === 'corner') {
          const e = rng.chance(0.5), s = rng.chance(0.5);
          x = e ? w - it.w / 2 - 0.08 : it.w / 2 + 0.08;
          y = s ? h - it.d / 2 - 0.08 : it.d / 2 + 0.08;
          q = s ? 2 : 0;
          if (tries > 8) {               // corners taken: slide out along the wall
            if (rng.chance(0.5)) x = rng.range(it.w / 2 + 0.08, w - it.w / 2 - 0.08);
            else y = rng.range(it.d / 2 + 0.08, h - it.d / 2 - 0.08);
          }
        } else if (it.at === 'wall') {
          const side = rng.pick(['n', 'e', 's', 'w']), len = wallLen(side);
          if (len < it.w + 0.16) continue;
          // half-square stops, so neighbours line up instead of jostling
          const along = clamp(Math.round(rng.range(it.w / 2, len - it.w / 2) * 2) / 2, it.w / 2 + 0.08, len - it.w / 2 - 0.08);
          [x, y] = against(side, along, it.d);
          q = WALL_TURN[side];
        } else {
          x = rng.range(it.w / 2 + 0.2, Math.max(it.w / 2 + 0.2, w - it.w / 2 - 0.2));
          y = rng.range(it.d / 2 + 0.2, Math.max(it.d / 2 + 0.2, h - it.d / 2 - 0.2));
          q = rng.int(0, 3);
        }
        if (!put(it, x, y, q, it.flat)) continue;
        putTop(it, x, y, q);
        seatRound(it, x, y, q);
        break;
      }
    }
  }

  function seatRound(it, x, y, q) {
    if (!it.ring) return;
    const [key, dist, count] = it.ring;
    const seat = { k: key, w: 0.5, d: 0.5, gap: -0.12 };
    // one seat goes in front; more go round, a quarter turn apart, backs outward
    const turns = count === 1 ? [2] : count === 2 ? [1, 3] : [0, 1, 2, 3];
    for (const t of turns) {
      if (count > 2 && rng.chance(0.15)) continue;       // somebody has moved one
      const r = (q + t) % 4;
      const dx = [0, 1, 0, -1][r], dy = [-1, 0, 1, 0][r];
      put(seat, x + dx * dist, y + dy * dist, r);
    }
  }

  return rows;
}

/** The squares just inside a placed room's doorways, in room-local terms. */
function roomDoorways(map, pl) {
  const out = [];
  for (let i = 0; i < pl.w; i++) {
    if (isEdgeDoor(map.getH(pl.x + i, pl.y))) out.push({ x: i, y: 0, side: 'n' });
    if (isEdgeDoor(map.getH(pl.x + i, pl.y + pl.h))) out.push({ x: i, y: pl.h - 1, side: 's' });
  }
  for (let j = 0; j < pl.h; j++) {
    if (isEdgeDoor(map.getV(pl.x, pl.y + j))) out.push({ x: 0, y: j, side: 'w' });
    if (isEdgeDoor(map.getV(pl.x + pl.w, pl.y + j))) out.push({ x: pl.w - 1, y: j, side: 'e' });
  }
  return out;
}

/**
 * Give a drawn room its furniture, replacing whatever it had.
 *
 * The room gets a definition of its own each time rather than having the old
 * one edited: undo keeps copies of the map and not of the definitions, so an
 * edited one would leave an undone room with the wrong furniture the next time
 * it was moved.
 */
function furnishPlacement(map, pl, themeKey, seed, fill) {
  const old = ROOMS[pl.key], theme = FURNISH_THEMES[themeKey];
  if (!old || !old.adhoc || !theme) return null;
  const def = Object.assign({}, old, {
    key: 'adhoc_' + Math.random().toString(36).slice(2, 9),
    label: theme.label + ' ' + pl.w + '×' + pl.h,
    theme: themeKey
  });
  // work in the room as it stands now, so the doors are where they look
  if (pl.rot || pl.flip) {
    const t = transformRoom(pl.key, pl.rot, pl.flip);
    Object.assign(def, { w: t.w, h: t.h, cells: t.cells, hw: t.hw, vw: t.vw });
  }
  if (old.theme !== themeKey) { def.floor = theme.floor; def.cells = new Array(def.w * def.h).fill(theme.floor); }
  def.props = furnishRoom(def.w, def.h, themeKey, seed, roomDoorways(map, pl), fill);
  registerAdhocRoom(def);

  pl.key = def.key; pl.rot = 0; pl.flip = false;
  map.props = map.props.filter(p => p.pid !== pl.id);
  if (old.theme !== themeKey) {
    map.fillRect(pl.x, pl.y, pl.x + pl.w - 1, pl.y + pl.h - 1, theme.floor);
    // anything standing on top of this room keeps its own floor
    const at = map.placements.indexOf(pl);
    for (const other of map.placements.slice(at + 1))
      if (rectsOverlap(placementRect(other), placementRect(pl)))
        stampRoom(map, other.key, other.x, other.y, { rot: other.rot, flip: other.flip, props: false, pid: other.id });
  }
  for (const r of def.props) {
    if (!PROPS[r[0]]) continue;
    map.addProp(r[0], pl.x + r[1], pl.y + r[2], { rot: r[3] * Q, vi: r[7], pid: pl.id });
  }
  syncLightsFromProps(map);
  return def;
}

/* ---------------- interface ---------------- */

/** A sensible first guess for a room nobody has named yet. */
function guessTheme(pl) {
  const a = pl.w * pl.h;
  return a < 14 ? 'storeroom' : a < 26 ? 'bedroom' : a < 45 ? 'study' : 'tavern';
}

function canFurnish(pl) { const r = pl && ROOMS[pl.key]; return !!(r && r.adhoc); }

/** Furnish the selected room, or roll it again. */
function furnishSelected(themeKey) {
  const pl = selectedRoom();
  if (!canFurnish(pl)) { toast('Draw a room with the Room tool first, then furnish it.', 3200); return; }
  const key = themeKey || ROOMS[pl.key].theme || $('roomTheme').value || guessTheme(pl);
  snapshot();
  furnishPlacement(state.map, pl, key, (Math.random() * 4294967296) >>> 0, num('roomFill'));
  syncRoomSelUI();
  refresh(true);
}

function clearFurniture() {
  const pl = selectedRoom();
  if (!canFurnish(pl) || !ROOMS[pl.key].theme) return;
  snapshot();
  const def = Object.assign({}, ROOMS[pl.key], {
    key: 'adhoc_' + Math.random().toString(36).slice(2, 9), props: [], theme: null, label: 'Room ' + pl.w + '×' + pl.h
  });
  registerAdhocRoom(def);
  pl.key = def.key;
  state.map.props = state.map.props.filter(p => p.pid !== pl.id);
  syncLightsFromProps(state.map);
  syncRoomSelUI();
  refresh(true);
}

function setupFurnish() {
  for (const id of ['roomTheme', 'selTheme']) {
    const sel = $(id);
    const none = document.createElement('option');
    none.value = ''; none.textContent = id === 'roomTheme' ? 'Nothing — bare floor' : 'Bare floor';
    sel.appendChild(none);
    for (const key in FURNISH_THEMES) {
      const o = document.createElement('option');
      o.value = key; o.textContent = FURNISH_THEMES[key].label;
      sel.appendChild(o);
    }
  }
  $('selTheme').addEventListener('change', () => {
    if ($('selTheme').value) furnishSelected($('selTheme').value); else clearFurniture();
  });
  // with the room you just drew still selected, the choice applies to it too
  $('roomTheme').addEventListener('change', () => {
    if (!canFurnish(selectedRoom())) return;
    if ($('roomTheme').value) furnishSelected($('roomTheme').value); else clearFurniture();
  });
  $('roomFill').addEventListener('input', () => { $('roomFillLbl').textContent = num('roomFill').toFixed(1) + '×'; });
  $('selReroll').addEventListener('click', () => furnishSelected());
}
