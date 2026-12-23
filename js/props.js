/* Battlemap Forge — prop library.
   What each prop is called, how big it is and how it behaves. What it looks like
   is a 3D model, built in tools/blender and drawn by js/props3d.js, which hands
   every entry here its `draw` function. Footprint is roughly `size` grid squares.

   Props also declare `h`: how tall they stand, in grid units, where one unit is
   one 5 ft square. A dining table is about 0.5, a bookshelf 1.2, a stone pillar
   2.4. The model doesn't decide it — it is read by js/shading.js, which
   turns it into the cast shadow, the side face and the contact shading that make
   the prop sit on the floor. Leave it out and the prop takes its category's
   default; set `under: true` and it lies flat and gets none of them. */
'use strict';

const PROPS = {};
const PROP_LIST = [];

/** Stands in until js/props3d.js supplies the model. */
function drawNothing() {}

function defProp(key, label, cat, opts) {
  const p = Object.assign({ key, label, cat, size: 1, draw: drawNothing, rand: true }, opts || {});
  // Built things line up with the architecture; natural things sit at any angle.
  if (p.snap === undefined) p.snap = cat === 'furniture' || cat === 'structure';
  PROPS[key] = p; PROP_LIST.push(p);
  return p;
}

/**
 * A family is one prop that knows several forms of itself: three woods by four
 * shapes is twelve barrels. Each form has a model of its own, `barrel#0` to
 * `barrel#11`, numbered in the order the axes cross with the first outermost.
 *
 * Axes are crossed to make the variant list, so `{ wood: [3], form: [4] }` is
 * twelve. The family occupies a single entry in the picker — cycling happens
 * there — because four hundred picker cells is a worse library than a hundred.
 */
function defFamily(key, label, cat, opts) {
  const axes = opts.axes || {};
  const names = Object.keys(axes);
  let variants = [{}];
  for (const n of names) {
    const grown = [];
    for (const base of variants) for (const val of axes[n]) grown.push(Object.assign({}, base, { [n]: val }));
    variants = grown;
  }
  if (opts.pick) variants = variants.filter(opts.pick);
  variants.forEach((v, i) => {
    v.i = i;
    v.label = names.map(n => v[n].label || v[n]).join(' ');
    v.over = {};
    // a variant may stand shorter than its family — a broken barrel is a third
    // the height of a whole one, and its shadow has to know
    for (const n of names) if (v[n] && v[n].over) Object.assign(v.over, v[n].over);
  });
  return defProp(key, label, cat, Object.assign({}, opts, { variants }));
}

/**
 * The index of a form, choosing the axes you care about and rolling the rest.
 *
 * A tavern wants a long table or a round one — it has no opinion on the wood.
 */
function familyPick(famKey, sel, rng) {
  const fam = PROPS[famKey];
  if (!fam || !fam.variants) return 0;
  const fits = fam.variants.filter(v => Object.keys(sel).every(a => v[a] && v[a].key === sel[a]));
  const pool = fits.length ? fits : fam.variants;
  return pool[rng ? rng.int(0, pool.length - 1) : 0].i;
}

/**
 * An old prop key kept alive as one form of a family.
 *
 * `chair` and `table_long` are written into saved maps, prefab room specs and
 * the generators, and they should go on meaning exactly the chair and the long
 * table they always did. The alias is a real entry in PROPS so all of that
 * keeps working, but it stays out of PROP_LIST, so the picker shows the family
 * once rather than the family plus its ancestors.
 */
function aliasFamily(oldKey, label, familyKey, vi) {
  const d = propDefFor(PROPS[familyKey], vi);
  PROPS[oldKey] = Object.assign(Object.create(d), { key: oldKey, label });
  return PROPS[oldKey];
}

/**
 * The definition as one particular prop wears it.
 *
 * Everything downstream — the artwork, the height, the cached silhouette that
 * js/shading.js throws a shadow from — reads this rather than the family, so a
 * broken barrel gets its own shadow instead of borrowing the upright one's.
 * The distinct `key` is what keeps them out of each other's cache entry.
 */
function propDefFor(def, vi) {
  if (!def || !def.variants) return def;
  const i = Math.max(0, Math.min(def.variants.length - 1, vi | 0));
  const v = def.variants[i];
  if (!v.def) {
    v.def = Object.assign(Object.create(def), v.over, {
      key: def.key + '#' + i,
      variants: null
    });
  }
  return v.def;
}

/** Rotation for a newly placed prop: snapped to quarter turns for built objects. */
function propRotation(def, rng) {
  if (def.rand === false) return 0;
  return def.snap ? rng.int(0, 3) * (Math.PI / 2) : rng.range(0, Math.PI * 2);
}

/** A repeatable source of variation, handed to every draw function. */
function seededFn(seed) { return (i) => hash2(i, seed, 7331); }

/* ================= Furniture ================= */

const TABLE_WOODS = [
  { key: 'oak', label: 'Oak' },
  { key: 'pine', label: 'Pine' },
  { key: 'ebony', label: 'Ebony' }
];
const TABLE_FORMS = [
  { key: 'round', label: 'Round', over: { size: 1.4 } },
  { key: 'long', label: 'Long', over: { size: 2 } },
  { key: 'square', label: 'Square', over: { size: 1.1 } }
];

defFamily('table', 'Table', 'furniture', {
  size: 1.4, h: 0.5,
  axes: { wood: TABLE_WOODS, form: TABLE_FORMS }
});

aliasFamily('table_round', 'Round Table', 'table', 0);
aliasFamily('table_long', 'Long Table', 'table', 1);

const SEAT_FORMS = [
  { key: 'chair', label: 'Chair', over: { size: 0.7, h: 0.75 } },
  { key: 'stool', label: 'Stool', over: { size: 0.5, h: 0.35 } },
  { key: 'bench', label: 'Bench', over: { size: 1.6, h: 0.4 } }
];

defFamily('seat', 'Seating', 'furniture', {
  size: 0.7, h: 0.75,
  axes: { wood: TABLE_WOODS, form: SEAT_FORMS }
});

aliasFamily('chair', 'Chair', 'seat', 0);
aliasFamily('stool', 'Stool', 'seat', 1);
aliasFamily('bench', 'Bench', 'seat', 2);

defProp('bed', 'Bed', 'furniture', { size: 2, h: 0.45 });

defProp('bookshelf', 'Bookshelf', 'furniture', { size: 1.6, h: 1.2 });

defProp('desk', 'Desk', 'furniture', { size: 1.5, h: 0.55 });

defProp('bar_counter', 'Bar Counter', 'furniture', { size: 3, h: 0.8 });

defProp('throne', 'Throne', 'furniture', { size: 1.2, h: 0.9 });

defProp('rug', 'Rug', 'furniture', { size: 2.4, under: true });

defProp('fireplace', 'Fireplace', 'structure', { size: 2, h: 1.4, light: { range: 5, color: '#ff9d4c', intensity: 0.9 } });

/* ================= Containers & dungeon dressing ================= */

const BARREL_WOODS = [
  { key: 'oak', label: 'Oak' },
  { key: 'pine', label: 'Pine' },
  { key: 'ebony', label: 'Ebony' }
];
const BARREL_FORMS = [
  { key: 'shut', label: 'Sealed' },
  { key: 'open', label: 'Open' },
  { key: 'side', label: 'On its side', over: { h: 0.45, size: 1 } },
  { key: 'broken', label: 'Broken', over: { h: 0.3 } }
];

defFamily('barrel', 'Barrel', 'dressing', {
  size: 0.85, h: 0.7,
  axes: { wood: BARREL_WOODS, form: BARREL_FORMS }
});

defProp('keg', 'Keg', 'dressing', { size: 0.9, h: 0.5 });

const CRATE_WOODS = [
  { key: 'pine', label: 'Pine' },
  { key: 'oak', label: 'Oak' },
  { key: 'bound', label: 'Iron-bound' }
];
const CRATE_FORMS = [
  { key: 'shut', label: 'Nailed shut' },
  { key: 'open', label: 'Open' },
  { key: 'tipped', label: 'Tipped over', over: { h: 0.45 } },
  { key: 'broken', label: 'Broken', over: { h: 0.35 } }
];

defFamily('crate', 'Crate', 'dressing', {
  size: 0.9, h: 0.6,
  axes: { wood: CRATE_WOODS, form: CRATE_FORMS }
});

defProp('chest', 'Chest', 'dressing', { size: 1, h: 0.5 });

defProp('sack', 'Sack', 'dressing', { size: 0.6, h: 0.45 });

defProp('pot', 'Clay Pot', 'dressing', { size: 0.55, h: 0.4 });

defProp('bones', 'Bones', 'dressing', { size: 0.8, h: 0.12 });

defProp('skull', 'Skull', 'dressing', { size: 0.5, h: 0.18 });

defProp('rubble_pile', 'Rubble Pile', 'dressing', { size: 1, h: 0.35 });

defProp('pillar', 'Pillar', 'structure', { size: 1, h: 2.4, blocks: true });

defProp('pillar_broken', 'Broken Pillar', 'structure', { size: 0.9, h: 0.9 });

defProp('statue', 'Statue', 'structure', { size: 1, h: 1.7, blocks: true });

defProp('altar', 'Altar', 'structure', { size: 1.6, h: 0.8 });

defProp('sarcophagus', 'Sarcophagus', 'structure', { size: 2, h: 0.7 });

defProp('coffin', 'Coffin', 'structure', { size: 1.8, h: 0.45 });

defProp('gravestone', 'Gravestone', 'structure', { size: 0.8, h: 0.7 });

defProp('anvil', 'Anvil', 'dressing', { size: 0.9, h: 0.5 });

defProp('weapon_rack', 'Weapon Rack', 'dressing', { size: 1.3, h: 1.1 });

defProp('cauldron', 'Cauldron', 'dressing', { size: 0.9, h: 0.6 });

defProp('cart', 'Cart', 'dressing', { size: 2, h: 0.7 });

defProp('ladder', 'Ladder', 'structure', { size: 1.6, h: 0.15 });

defProp('stairs_up', 'Stairs', 'structure', { size: 2, h: 0.3 });

defProp('well', 'Well', 'structure', { size: 1.5, h: 0.8, blocks: true });

defProp('fountain', 'Fountain', 'structure', { size: 2, h: 0.7, blocks: true });

defProp('cage', 'Cage', 'structure', { size: 1.3, h: 1.7 });

defProp('banner', 'Banner', 'structure', { size: 1, h: 0.1 });

defProp('spiderweb', 'Spider Web', 'dressing', { size: 1.4, under: true });

/* ================= Lights ================= */

defProp('brazier', 'Brazier', 'light', { size: 0.9, h: 0.8, light: { range: 4.5, color: '#ff9d4c', intensity: 1 } });

defProp('campfire', 'Campfire', 'light', { size: 1, h: 0.3, light: { range: 5, color: '#ff8f3c', intensity: 1 } });

defProp('torch', 'Wall Torch', 'light', { size: 0.5, h: 0.35, light: { range: 4, color: '#ff9d4c', intensity: 0.85 } });

defProp('lantern', 'Lantern', 'light', { size: 0.5, h: 0.3, light: { range: 3.5, color: '#ffd08a', intensity: 0.8 } });

defProp('candles', 'Candles', 'light', { size: 0.4, h: 0.2, light: { range: 2, color: '#ffe0a0', intensity: 0.5 } });

defProp('crystal', 'Glowing Crystal', 'light', { size: 0.8, h: 0.5, light: { range: 4, color: '#7fd8ff', intensity: 0.8 } });

/* ================= Nature ================= */

defProp('tree_oak', 'Oak Tree', 'nature', { size: 2.2, h: 3.2, blocks: true });

defProp('tree_pine', 'Pine Tree', 'nature', { size: 1.8, h: 3.6, blocks: true });

defProp('tree_dead', 'Dead Tree', 'nature', { size: 1.8, h: 2.6, blocks: true });

defProp('palm', 'Palm Tree', 'nature', { size: 1.8, h: 3, blocks: true });

defProp('bush', 'Bush', 'nature', { size: 1, h: 0.6 });

defProp('flowers', 'Flowers', 'nature', { size: 0.7, under: true });

defProp('rock', 'Boulder', 'nature', { size: 1.1, h: 0.8, blocks: true });

defProp('rock_small', 'Small Rocks', 'nature', { size: 0.7, h: 0.25 });

defProp('stalagmite', 'Stalagmite', 'nature', { size: 0.9, h: 1.4, blocks: true });

defProp('mushroom', 'Mushrooms', 'nature', { size: 0.6, h: 0.2 });

defProp('mushroom_glow', 'Glowing Mushrooms', 'light', { size: 0.7, h: 0.3, light: { range: 2.5, color: '#7fffd4', intensity: 0.5 } });

defProp('reeds', 'Reeds', 'nature', { size: 0.8, h: 0.6 });

defProp('lilypad', 'Lily Pads', 'nature', { size: 0.9, under: true });

defProp('log', 'Fallen Log', 'nature', { size: 1.6, h: 0.4 });

defProp('stump', 'Tree Stump', 'nature', { size: 0.8, h: 0.3 });

defProp('cactus', 'Cactus', 'nature', { size: 1, h: 1.3, blocks: true });

defProp('ice_shard', 'Ice Shard', 'nature', { size: 1, h: 1.2, blocks: true });

defProp('boat', 'Rowboat', 'nature', { size: 2.4, h: 0.5 });

defProp('mast', 'Mast', 'structure', { size: 1.2, h: 3.2, blocks: true });

defProp('anchor', 'Anchor', 'dressing', { size: 0.9, h: 0.3 });

defProp('crates_stack', 'Crate Stack', 'dressing', { size: 1.4, h: 1.1 });

defProp('market_stall', 'Market Stall', 'structure', { size: 2.2, h: 1.7 });

defProp('tent', 'Tent', 'structure', { size: 2.2, h: 1.5, blocks: true });

/* Markers that never rotate */
defProp('marker_a', 'Marker A', 'marker', { size: 0.8, h: 0, rand: false });
defProp('marker_num', 'Numbered Point', 'marker', { size: 0.8, h: 0, rand: false });

const PROP_CATEGORIES = ['furniture', 'dressing', 'structure', 'light', 'nature', 'marker'];
