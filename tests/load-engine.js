/* Loads the map engine outside a browser, so tests can call it directly.

   The app's files are plain <script> tags that share one global scope, not
   modules, so `require` cannot load them. Node's `vm` module gives us an empty
   global scope to run them in, which is what a browser page does for them. */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.join(__dirname, '..');

/* The files that make and export maps. The rest of js/ draws or wires up the
   page, and needs a real browser. */
const ENGINE = new Set([
  'js/core.js', 'js/shading.js', 'js/vector.js', 'js/props.js', 'js/props-fantasy.js',
  'js/rooms.js', 'js/generate.js', 'js/layers.js', 'js/labels.js', 'js/exporters.js'
]);

function read(file) {
  return fs.readFileSync(path.join(ROOT, file), 'utf8');
}

/** Every script index.html loads, in the order it loads them. */
function pageScripts() {
  return [...read('index.html').matchAll(/<script src="([^"]+)"/g)].map(m => m[1]);
}

function loadEngine() {
  const context = vm.createContext({ console });
  for (const file of pageScripts().filter(f => ENGINE.has(f)))
    vm.runInContext(read(file), context, { filename: file });
  // top-level `const` and `class` are visible to later scripts but are not
  // properties of the global object, so they have to be handed out by name
  return vm.runInContext('({ GENERATORS, GameMap, generateMap, toUVTT, toFoundryScene })', context);
}

module.exports = { ROOT, read, pageScripts, loadEngine };
