/* Battlemap Forge — fantasy prop library.
   Grand statuary, arcane apparatus, hanging lights, ornate floor coverings and
   vehicles. Same contract as props.js: this says what each one is, and the model
   of the same name in tools/blender says what it looks like. */
'use strict';

/* ================= GRAND — statuary and architecture ================= */

defProp('statue_angel', 'Angel Statue', 'grand', { size: 1.5, h: 2.3, blocks: true, snap: true });

defProp('statue_dragon', 'Dragon Statue', 'grand', { size: 2, h: 2, blocks: true, snap: true });

defProp('statue_warrior', 'Warrior Statue', 'grand', { size: 1.3, h: 1.9, blocks: true, snap: true });

defProp('statue_bust', 'Bust on Plinth', 'grand', { size: 0.9, h: 1.3, snap: true });

defProp('gargoyle', 'Gargoyle', 'grand', { size: 1, h: 1.2, blocks: true, snap: true });

defProp('obelisk', 'Obelisk', 'grand', { size: 1.2, h: 3, blocks: true, snap: true });

defProp('column_ornate', 'Fluted Column', 'grand', { size: 1.15, h: 2.7, blocks: true, snap: true });

defProp('fountain_grand', 'Grand Fountain', 'grand', { size: 2.8, h: 1, blocks: true, snap: true });

defProp('throne_grand', 'Grand Throne', 'grand', { size: 1.7, h: 1.3, snap: true });

defProp('dais', 'Raised Dais', 'grand', { size: 3.4, under: true, snap: true });

defProp('altar_grand', 'High Altar', 'grand', { size: 2.2, h: 0.95, snap: true });

defProp('menhir', 'Standing Stone', 'grand', { size: 1.1, h: 2.1, blocks: true });

defProp('great_bell', 'Great Bell', 'grand', { size: 1.4, h: 1.5, blocks: true, snap: true });

defProp('tapestry', 'Tapestry', 'grand', { size: 1.6, under: true, snap: true });

/* ================= ARCANE ================= */

defProp('magic_circle', 'Magic Circle', 'arcane',
  { size: 3, under: true, snap: true, light: { range: 3, color: '#7fd8ff', intensity: 0.45 } });

defProp('summoning_circle', 'Summoning Circle', 'arcane',
  { size: 2.8, under: true, snap: true, light: { range: 2.5, color: '#ff5a4a', intensity: 0.4 } });

defProp('scrying_pool', 'Scrying Pool', 'arcane',
  { size: 2.2, under: true, snap: true, light: { range: 2.5, color: '#7fd8ff', intensity: 0.4 } });

defProp('portal_arch', 'Portal Arch', 'arcane',
  { size: 2, h: 2.4, blocks: true, snap: true, light: { range: 4, color: '#a06fe8', intensity: 0.7 } });

defProp('crystal_ball', 'Crystal Ball', 'arcane',
  { size: 0.8, h: 0.35, light: { range: 2.5, color: '#7fd8ff', intensity: 0.5 } });

defProp('orrery', 'Orrery', 'arcane', { size: 1.7, h: 0.9, snap: true });

defProp('lectern', 'Lectern', 'arcane', { size: 0.9, h: 0.9, snap: true });

defProp('alchemy_bench', 'Alchemy Bench', 'arcane', { size: 2.2, h: 0.7, snap: true });

defProp('rune_stone', 'Rune Stone', 'arcane',
  { size: 0.9, h: 0.7, blocks: true, light: { range: 2, color: '#7fd8ff', intensity: 0.4 } });

defProp('arcane_pylon', 'Arcane Pylon', 'arcane',
  { size: 1.1, h: 1.8, blocks: true, snap: true, light: { range: 4.5, color: '#a06fe8', intensity: 0.8 } });

defProp('mirror_tall', 'Standing Mirror', 'arcane', { size: 0.9, h: 1.5, snap: true });

defProp('spell_tome', 'Open Tome', 'arcane',
  { size: 0.7, h: 0.15, light: { range: 1.6, color: '#7fd8ff', intensity: 0.3 } });

/* ================= LIGHT — hanging and ornate ================= */

defProp('chandelier', 'Chandelier', 'light',
  { size: 1.7, h: 2.6, floats: true, light: { range: 6, color: '#ffd08a', intensity: 1 } });

defProp('chandelier_grand', 'Grand Chandelier', 'light',
  { size: 2.6, h: 2.8, floats: true, light: { range: 8, color: '#ffd8a0', intensity: 1 } });

defProp('candelabra', 'Candelabra', 'light',
  { size: 0.9, h: 0.9, light: { range: 3.5, color: '#ffe0a0', intensity: 0.7 } });

defProp('wall_sconce', 'Wall Sconce', 'light',
  { size: 0.55, h: 0.35, snap: true, light: { range: 3, color: '#ff9d4c', intensity: 0.6 } });

defProp('hanging_lantern', 'Hanging Lantern', 'light',
  { size: 0.8, h: 2.2, floats: true, light: { range: 4, color: '#ffcf8a', intensity: 0.75 } });

defProp('brazier_grand', 'Grand Brazier', 'light',
  { size: 1.3, h: 1, snap: true, light: { range: 6.5, color: '#ff9d4c', intensity: 1 } });

defProp('fire_pit', 'Fire Pit', 'light',
  { size: 2, h: 0.35, light: { range: 7, color: '#ff8f3c', intensity: 1 } });

defProp('will_o_wisp', 'Wisp', 'light',
  { size: 0.5, h: 1.2, floats: true, light: { range: 3, color: '#8fffd0', intensity: 0.55 } });

/* ================= FURNITURE — rugs and grand pieces ================= */

defProp('rug_ornate', 'Ornate Rug', 'furniture', { size: 3.4, under: true, snap: true });

defProp('rug_round', 'Round Rug', 'furniture', { size: 2.6, under: true, snap: true });

defProp('rug_runner', 'Runner', 'furniture', { size: 4, under: true, snap: true });

defProp('mosaic_floor', 'Floor Mosaic', 'furniture', { size: 3, under: true, snap: true });

defProp('banquet_table', 'Banquet Table', 'furniture', { size: 4.2, h: 0.5, snap: true });

defProp('four_poster_bed', 'Four-Poster Bed', 'furniture', { size: 2.8, h: 1.6, snap: true });

defProp('pipe_organ', 'Pipe Organ', 'furniture', { size: 3, h: 2.4, snap: true });

defProp('harp', 'Harp', 'furniture', { size: 1.2, h: 1.1, snap: true });

defProp('wardrobe', 'Wardrobe', 'furniture', { size: 1.4, h: 1.6, snap: true });

defProp('grand_clock', 'Longcase Clock', 'furniture', { size: 0.9, h: 1.6, snap: true });

defProp('display_case', 'Display Case', 'furniture', { size: 1.5, h: 0.9, snap: true });

defProp('bookshelf_grand', 'Library Stack', 'furniture', { size: 2.6, h: 1.6, snap: true });

defProp('treasure_pile', 'Treasure Hoard', 'dressing', { size: 1.6, h: 0.35 });

/* ================= VEHICLES ================= */

defProp('skyship', 'Skyship', 'vehicle', { size: 12, h: 1.2, blocks: true });

defProp('sky_skiff', 'Sky Skiff', 'vehicle', { size: 5, h: 0.8, blocks: true });

defProp('ships_wheel', 'Ship’s Wheel', 'vehicle', { size: 0.9, h: 0.8, snap: true });

defProp('ballista', 'Ballista', 'vehicle', { size: 1.8, h: 0.7, snap: true });

defProp('catapult', 'Catapult', 'vehicle', { size: 2.4, h: 1, snap: true });

defProp('wagon_covered', 'Covered Wagon', 'vehicle', { size: 3, h: 1.4, snap: true });

defProp('gangplank', 'Gangplank', 'vehicle', { size: 2.6, h: 0.1, snap: true });

/* categories added by this file */
for (const c of ['grand', 'arcane', 'vehicle']) {
  if (PROP_CATEGORIES.indexOf(c) === -1) PROP_CATEGORIES.push(c);
}
