/* Forge every map type and check the promises the README makes about them. */
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { loadEngine } = require('./load-engine.js');

const { GENERATORS, GameMap, generateMap, toUVTT, toFoundryScene } = loadEngine();

const SEEDS = ['forge', 'ashvault12', 'x'];
const SIZES = [[12, 12], [30, 22], [60, 40]];
const PPG = 70;

const save = (map) => JSON.stringify(map.serialize());
const load = (text) => GameMap.deserialize(JSON.parse(text));

/** A map's own fields as plain data. Comparing these, rather than two saved
    files, catches a field that saving forgot: it would be missing from both
    files, and they would look the same. */
const fields = (map) => JSON.parse(JSON.stringify(map));

/** JSON turns NaN and Infinity into null without complaint, so look for them
    before a broken coordinate reaches somebody's VTT. */
function assertFinite(value, where) {
  if (typeof value === 'number') assert.ok(Number.isFinite(value), `${where} is ${value}`);
  else if (value && typeof value === 'object')
    for (const key of Object.keys(value)) assertFinite(value[key], `${where}.${key}`);
}

function forEachMap(type, check) {
  for (const seed of SEEDS) for (const [w, h] of SIZES) {
    const cfg = {
      type, seed, w, h, ppg: PPG,
      density: 0.5, complexity: 0.5, water: 0.3, lava: 0.2, props: 0.5
    };
    check(cfg, `${type}, seed "${seed}", ${w}x${h}`);
  }
}

test('there are map types to check', () => {
  assert.ok(Object.keys(GENERATORS).length > 0);
});

test('things added by hand survive saving and loading', () => {
  // the generators never write labels or draw extra walls, so add some here
  const map = new GameMap(12, 12, PPG);
  map.name = 'The Sunken Vault';
  map.seed = 'vault';
  map.theme = 'cave';
  map.setH(3, 3, 1);
  map.setV(4, 4, 1);
  map.addProp('barrel', 5.5, 5.5, { rot: 1.2, scale: 1.5 });
  map.extraWalls.push([1, 1, 4, 1]);
  map.labels.push({ text: 'Here be dragons', x: 6, y: 6 });
  map.placements.push({ id: 7, x: 2, y: 2 });
  map.nextPid = 8;
  assert.deepEqual(fields(load(save(map))), fields(map));
});

for (const type of Object.keys(GENERATORS)) {
  test(`${type}: the same seed forges the same map`, () => {
    forEachMap(type, (cfg, name) => {
      assert.ok(save(generateMap(cfg)) === save(generateMap(cfg)), `two different maps from ${name}`);
    });
  });

  test(`${type}: a saved map loads back unchanged`, () => {
    forEachMap(type, (cfg, name) => {
      const map = generateMap(cfg);
      assert.deepEqual(fields(load(save(map))), fields(map), `saving changed ${name}`);
    });
  });

  test(`${type}: VTT exports have the right size and real numbers`, () => {
    forEachMap(type, (cfg, name) => {
      const map = generateMap(cfg);

      const uvtt = toUVTT(map, '');
      assert.equal(uvtt.resolution.map_size.x, cfg.w, name);
      assert.equal(uvtt.resolution.map_size.y, cfg.h, name);
      assert.equal(uvtt.resolution.pixels_per_grid, PPG, name);
      assertFinite(uvtt, `Universal VTT export of ${name}`);

      const scene = toFoundryScene(map);
      assert.equal(scene.width, cfg.w * PPG, name);
      assert.equal(scene.height, cfg.h * PPG, name);
      assertFinite(scene, `Foundry export of ${name}`);
    });
  });
}
