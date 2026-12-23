/* Is every script valid JavaScript, and does the page load all of them? */
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { ROOT, read, pageScripts } = require('./load-engine.js');

const onDisk = fs.readdirSync(path.join(ROOT, 'js')).filter(f => f.endsWith('.js')).map(f => 'js/' + f);

test('index.html loads exactly the files in js/', () => {
  assert.deepEqual(pageScripts().sort(), onDisk.sort());
});

for (const file of onDisk) {
  test(`${file} has no syntax errors`, () => {
    new vm.Script(read(file), { filename: file });   // parses without running
  });
}
