/* Battlemap Forge — will this map play well?
 *
 * A map can be handsome and still be a bad fight: one door, one corridor, no
 * cover, a room nobody can get into. None of that shows in the picture. These
 * are the questions map designers say they ask before calling one finished,
 * answered by looking at the squares.
 *
 * It reports and never changes anything. Some of what it finds is the point of
 * the map — a last stand wants one door — so each note says what follows from
 * it and leaves the choice alone.
 */
'use strict';

/** Every finding: { level: 'warn' | 'note' | 'good', text, at: [x, y] | null }. */
function checkMap(map, opts) {
  const o = Object.assign({ exportPpg: 70 }, opts || {});
  const W = map.w, H = map.h, out = [];
  const say = (level, text, at) => out.push({ level, text, at: at || null });
  const sq = (n) => n + (n === 1 ? ' square' : ' squares');

  /* Walkable squares, joined through open edges and any kind of door. */
  const walk = (i) => isWalkable(map.cells[i]);
  const comp = new Int32Array(W * H).fill(-1), areas = [];
  const step = (x, y, cb) => {
    if (x + 1 < W) cb(x + 1, y, map.getV(x + 1, y));
    if (x > 0) cb(x - 1, y, map.getV(x, y));
    if (y + 1 < H) cb(x, y + 1, map.getH(x, y + 1));
    if (y > 0) cb(x, y - 1, map.getH(x, y));
  };
  for (let i = 0; i < W * H; i++) {
    if (comp[i] >= 0 || !walk(i)) continue;
    const id = areas.length, stack = [i];
    let n = 0, dry = 0;
    comp[i] = id;
    while (stack.length) {
      const c = stack.pop();
      n++;
      if (map.cells[c] !== T.WATER) dry++;
      step(c % W, (c / W) | 0, (nx, ny, e) => {
        const j = ny * W + nx;
        if (e === EDGE.WALL || comp[j] >= 0 || !walk(j)) return;
        comp[j] = id; stack.push(j);
      });
    }
    areas.push({ id, n, dry, x: i % W, y: (i / W) | 0 });
  }
  if (!areas.length) {
    say('warn', 'There is no floor to stand on yet.');
    return out;
  }
  areas.sort((a, b) => b.n - a.n);
  const main = areas[0];

  /* 1. Somewhere you cannot get to. Slivers of one or two squares are what
        rock and rubble leave behind, and open water round a hull is not a
        place anyone was meant to reach, so neither counts. */
  const cut = areas.slice(1).filter(a => a.dry >= 4);
  if (cut.length) {
    const n = cut.reduce((s, a) => s + a.dry, 0);
    say('warn', (cut.length === 1 ? 'One area' : cut.length + ' areas') + ' (' + sq(n) +
      ') cannot be reached on foot. Cut a door, or bridge the gap.', [cut[0].x + 0.5, cut[0].y + 0.5]);
  } else say('good', 'Every part of the floor can be reached.');

  /* 2. How many ways round. Rooms are nodes and doors are links, so loops =
        links − rooms + 1. No loop means one front line and no flanking. Where
        one space holds most of the floor — a street with houses off it — the
        way round is through the open, so the question does not arise. */
  const rooms = new Int32Array(W * H).fill(-1);
  const doorCell = new Set(map.doors.map(d => d.y * W + d.x));
  let roomN = 0;
  const roomSize = [];
  for (let i = 0; i < W * H; i++) {
    if (rooms[i] >= 0 || comp[i] !== main.id || doorCell.has(i)) continue;
    const id = roomN++, stack = [i];
    let n = 0;
    rooms[i] = id;
    while (stack.length) {
      const c = stack.pop();
      n++;
      step(c % W, (c / W) | 0, (nx, ny, e) => {
        const j = ny * W + nx;
        if (e !== EDGE.NONE || rooms[j] >= 0 || comp[j] !== main.id || doorCell.has(j)) return;
        rooms[j] = id; stack.push(j);
      });
    }
    roomSize.push(n);
  }
  const links = [];                  // [roomA, roomB, x, y]
  for (const d of map.doors) {
    const near = new Set();
    step(d.x, d.y, (nx, ny, e) => { const r = rooms[ny * W + nx]; if (e !== EDGE.WALL && r >= 0) near.add(r); });
    const l = Array.from(near);
    for (let k = 1; k < l.length; k++) links.push([l[0], l[k], d.x + 0.5, d.y + 0.5]);
  }
  for (const p of edgePortals(map)) {
    const horiz = p.y0 === p.y1;
    const a = horiz ? [p.x0, p.y0 - 1] : [p.x0 - 1, p.y0], b = [p.x0, p.y0];
    if (!map.inBounds(a[0], a[1]) || !map.inBounds(b[0], b[1])) continue;
    const ra = rooms[a[1] * W + a[0]], rb = rooms[b[1] * W + b[0]];
    if (ra >= 0 && rb >= 0 && ra !== rb) links.push([ra, rb, p.cx, p.cy]);
  }
  if (roomN >= 4 && links.length && Math.max(...roomSize) < main.n * 0.5) {
    const loops = links.length - roomN + 1;
    if (loops <= 0) {
      const busiest = links.reduce((best, l) =>
        Math.min(roomSize[l[0]], roomSize[l[1]]) > Math.min(roomSize[best[0]], roomSize[best[1]]) ? l : best);
      say('warn', 'There is only one way between any two rooms, so nobody can flank or fall back another way. ' +
        'One more door usually fixes it.', [busiest[2], busiest[3]]);
    } else say('good', loops === 1 ? 'There is a loop, so there is more than one way round.'
      : 'There are ' + loops + ' loops, so there is more than one way round.');
  }

  /* 3. Room to fight: the largest clear square block, by the usual sweep. */
  const solid = new Uint8Array(W * H);
  const standing = map.props.filter(p => objVisible(map, p) && propStands(p));
  for (const p of standing) {
    const x = Math.floor(p.x), y = Math.floor(p.y);
    if (map.inBounds(x, y)) solid[y * W + x] = 1;
  }
  const side = new Uint8Array(W * H);
  let big = 0, bx = 0, by = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x;
    if (comp[i] !== main.id || solid[i]) continue;
    let s = 1;
    if (x && y && map.getV(x, y) === EDGE.NONE && map.getH(x, y) === EDGE.NONE &&
        map.getV(x, y - 1) === EDGE.NONE && map.getH(x - 1, y) === EDGE.NONE)
      s = Math.min(side[i - 1], side[i - W], side[i - W - 1]) + 1;
    side[i] = s;
    if (s > big) { big = s; bx = x; by = y; }
  }
  const mid = [bx + 1 - big / 2, by + 1 - big / 2];
  if (big < 4) say('warn', 'The biggest clear space is ' + big + ' × ' + big +
    '. A party of four and their enemies will be queuing; clear some furniture or open a room up.', mid);
  else say('good', 'The biggest clear space is ' + big + ' × ' + big + ' squares (' + big * 5 + ' ft).', mid);

  /* 4. Cover, where the space is open enough to need it. */
  if (big >= 9) {
    const x0 = bx - big - 1, y0 = by - big - 1;
    const near = standing.filter(p => p.x > x0 && p.x < bx + 3 && p.y > y0 && p.y < by + 3).length;
    if (near < 4) say('warn', 'That open space has almost nothing to hide behind, so ranged attackers own it. ' +
      'A few boulders, pillars or crates would give everyone choices.', mid);
  }

  /* 5. Doors you cannot get through. */
  const jammed = doorwayCentres(map).filter(d => standing.some(p => propInDoorway(p, d)));
  if (jammed.length) say('warn', (jammed.length === 1 ? 'A doorway is' : jammed.length + ' doorways are') +
    ' blocked by furniture.', jammed[0]);

  /* 6. Rooms with no light. Only worth saying when some rooms do have it. */
  if (map.lights.length) {
    const dark = findRooms(map).filter(r => r.enclosed && r.area >= 9).filter(r => {
      const set = new Set(r.cells);
      return !map.lights.some(L => {
        const x = Math.floor(L.x), y = Math.floor(L.y);
        return set.has(y * W + x);
      });
    });
    if (dark.length) say('note', (dark.length === 1 ? 'One room has' : dark.length + ' rooms have') +
      ' no light source. Fine if you meant it; with dynamic lighting they will be black.',
      [dark[0].cx, dark[0].cy]);
  }

  /* 7. The export. */
  if (Math.max(W, H) * o.exportPpg > 8192)
    say('warn', 'At ' + o.exportPpg + ' px per square this map is too large to export. Choose a smaller grid size.');
  return out;
}

/* ---------------- interface ---------------- */

let checkPin = null, checkPinTimer = null;

function runMapCheck() {
  if (!state.map) return;
  const list = checkMap(state.map, { exportPpg: parseInt($('exportPpg').value, 10) });
  const order = { warn: 0, note: 1, good: 2 };
  list.sort((a, b) => order[a.level] - order[b.level]);
  const box = $('checkList');
  box.innerHTML = '';
  for (const f of list) {
    const row = document.createElement(f.at ? 'button' : 'div');
    row.className = 'checkrow ' + f.level;
    if (f.at) {
      row.type = 'button';
      row.addEventListener('click', () => showCheckPin(f.at));
    }
    const word = document.createElement('b');
    word.textContent = f.level === 'warn' ? 'Worth a look' : f.level === 'note' ? 'Note' : 'Good';
    row.appendChild(word);
    row.appendChild(document.createTextNode(f.text));
    box.appendChild(row);
  }
}

/** Findings go stale the moment the map changes, so they are cleared, not left
    up to be believed. */
function staleMapCheck() {
  const box = $('checkList');
  if (box && box.firstChild) { box.innerHTML = ''; checkPin = null; }
}

function showCheckPin(at) {
  checkPin = at;
  centreOn(at[0], at[1]);
  paint();
  clearTimeout(checkPinTimer);
  checkPinTimer = setTimeout(() => { checkPin = null; paint(); }, 3500);
}

function drawCheckPin(s, ox, oy) {
  if (!checkPin) return;
  const x = ox + checkPin[0] * s, y = oy + checkPin[1] * s;
  for (const [w, c] of [[6, 'rgba(12,14,20,0.8)'], [3, '#e2ba3c']]) {
    vctx.lineWidth = w; vctx.strokeStyle = c;
    vctx.beginPath(); vctx.arc(x, y, Math.max(16, s * 0.9), 0, Math.PI * 2); vctx.stroke();
  }
}

function setupMapCheck() { $('runCheck').addEventListener('click', runMapCheck); }
