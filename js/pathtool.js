/* Battlemap Forge — the Path tool.
 *
 * Roads, rivers, hedges, cave tunnels and odd-shaped buildings are all the same
 * gesture: click out a line, let the tool round it off, decide what gets laid
 * along it. Painting one with a square brush gives you a staircase and a sore
 * wrist, which is why every serious map maker has settled on points instead.
 *
 * The line stays a draft until it is finished: any point can be dragged, the
 * last one can be taken back, and the squares it will change are shown before
 * they change. After it lands, Adjust lifts it off again with its points intact.
 */
'use strict';

const PATH_GRAB = 9;            // px within which a click takes hold of a point
const PATH_STEP = 0.2;          // sampling distance along the line, in squares

const pathTool = {
  pts: [],          // [{x, y}] in grid units
  closed: false,
  drag: null,       // index of the point under the cursor's hold
  moved: false,
  cells: null,      // cached preview, dropped whenever the draft changes
  last: null        // {pts, closed, map} of the last path laid, for Adjust
};

/* ---------------- geometry: no DOM below this line until the UI section ---------------- */

/** The drawn line through the points: straight runs, or a Catmull-Rom curve,
    which is the one that passes through every point you actually clicked. */
function pathSamples(pts, closed, smooth) {
  const n = pts.length;
  if (n < 2) return pts.map(p => ({ x: p.x, y: p.y }));
  const at = (i) => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  const out = [];
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2);
    const steps = Math.max(1, Math.ceil(Math.hypot(c.x - b.x, c.y - b.y) / PATH_STEP));
    for (let k = 0; k < steps; k++) {
      const t = k / steps, t2 = t * t, t3 = t2 * t;
      if (!smooth) { out.push({ x: lerp(b.x, c.x, t), y: lerp(b.y, c.y, t) }); continue; }
      const f = (p0, p1, p2, p3) => 0.5 * (2 * p1 + (p2 - p0) * t +
        (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3);
      out.push({ x: f(a.x, b.x, c.x, d.x), y: f(a.y, b.y, c.y, d.y) });
    }
  }
  const end = closed ? pts[0] : pts[n - 1];
  out.push({ x: end.x, y: end.y });
  return out;
}

function pointInPoly(x, y, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) inside = !inside;
  }
  return inside;
}

/** Every square a path covers, as a Set of cell indices.
    o: { width, ragged (0-1), closed, fill, smooth, seed } */
function pathCells(map, pts, o) {
  const line = pathSamples(pts, o.closed, o.smooth);
  const out = new Set();
  const put = (x, y) => { if (map.inBounds(x, y)) out.add(y * map.w + x); };

  if (o.closed && o.fill) {
    for (let y = 0; y < map.h; y++) for (let x = 0; x < map.w; x++)
      if (pointInPoly(x + 0.5, y + 0.5, line)) put(x, y);
    return out;
  }

  const half = Math.max(0.5, o.width / 2);
  // roughness eats into the edge and bulges out of it, but never far enough to
  // cut the path in two
  const rough = (o.ragged || 0) * Math.min(half, 1.6);
  const reach = Math.ceil(half + rough);
  let px = null, py = null;
  for (const p of line) {
    const cx = Math.floor(p.x), cy = Math.floor(p.y);
    for (let y = cy - reach; y <= cy + reach; y++) for (let x = cx - reach; x <= cx + reach; x++) {
      const d = Math.hypot(x + 0.5 - p.x, y + 0.5 - p.y);
      const edge = half + (rough ? (fbm(x * 0.45, y * 0.45, o.seed || 0, 2) - 0.5) * 2 * rough : 0);
      if (d < edge) put(x, y);
    }
    // The line itself is always covered, and never by squares that touch only
    // at a corner — a trail you cannot walk along is not a trail.
    if (o.width >= 1) {
      put(cx, cy);
      if (px !== null && px !== cx && py !== cy) put(px, cy);
      px = cx; py = cy;
    }
  }
  return out;
}

/** Evenly spaced spots along the line, each with the direction it runs. */
function pathStations(pts, closed, smooth, gap) {
  const line = pathSamples(pts, closed, smooth);
  let total = 0;
  for (let i = 1; i < line.length; i++) total += Math.hypot(line[i].x - line[i - 1].x, line[i].y - line[i - 1].y);
  if (!total) return [];
  // stretched to fit, so a fence ends on a post rather than on a remainder
  const n = Math.max(1, Math.round(total / gap));
  const step = total / n, count = closed ? n : n + 1;
  const out = [];
  let run = 0, i = 1;
  for (let k = 0; k < count; k++) {
    const want = Math.min(k * step, total - 1e-6);
    while (i < line.length - 1) {
      const d = Math.hypot(line[i].x - line[i - 1].x, line[i].y - line[i - 1].y);
      if (run + d >= want) break;
      run += d; i++;
    }
    const a = line[i - 1], b = line[i];
    const d = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    const t = clamp((want - run) / d, 0, 1);
    out.push({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), rot: Math.atan2(b.y - a.y, b.x - a.x) });
  }
  return out;
}

/** Partition the outline of a set of squares. Doors already there survive, and
    a side that backs onto solid rock is skipped because the rock is the wall. */
function wallCellOutline(map, cells) {
  const has = (x, y) => map.inBounds(x, y) && cells.has(y * map.w + x);
  let n = 0;
  const side = (x, y, dir, ox, oy) => {
    if (has(ox, oy)) { map.setEdge(x, y, dir, EDGE.NONE); return; }
    if (map.inBounds(ox, oy) && isWallTile(map.get(ox, oy))) return;
    if (isEdgeDoor(map.getEdge(x, y, dir))) return;
    map.setEdge(x, y, dir, EDGE.WALL); n++;
  };
  for (const i of cells) {
    const x = i % map.w, y = (i / map.w) | 0;
    side(x, y, 'h', x, y - 1); side(x, y + 1, 'h', x, y + 1);
    side(x, y, 'v', x - 1, y); side(x + 1, y, 'v', x + 1, y);
  }
  return n;
}

/* ---------------- the draft ---------------- */

function pathOpts() {
  return {
    lay: $('pathLay').value,
    width: num('pathWidth'),
    ragged: num('pathRagged'),
    smooth: $('pathSmooth').checked,
    fill: $('pathFill').checked,
    walls: $('pathWalls').checked,
    closed: pathTool.closed,
    seed: hashString(String(state.map.seed)) & 0xffff
  };
}

function pathChanged() { pathTool.cells = null; syncPathUI(); paint(); }

function clearPath() {
  pathTool.pts = []; pathTool.closed = false; pathTool.drag = null; pathTool.cells = null;
  if (state.map) { syncPathUI(); paint(); }
}

function pathPointAt(sx, sy) {
  const s = state.workPpg * state.view.zoom;
  for (let i = pathTool.pts.length - 1; i >= 0; i--) {
    const p = pathTool.pts[i];
    if (Math.hypot(p.x * s + state.view.x - sx, p.y * s + state.view.y - sy) <= PATH_GRAB) return i;
  }
  return -1;
}

/** Handles a press with the Path tool. Right-click finishes, as it does in the
    tools people are coming from. */
function pathDown(ev, cell) {
  const pt = pathTool;
  if (ev.button === 2) { if (pt.pts.length) finishPath(); return; }
  const sp = screenPos(ev);
  const hit = pathPointAt(sp.sx, sp.sy);
  pt.moved = false;
  if (hit >= 0) pt.drag = hit;
  else {
    pt.pts.push({ x: cell.fx, y: cell.fy });
    // hold on to it, so press-drag-release places a point exactly
    pt.drag = pt.pts.length - 1;
    pt.moved = true;
  }
  pt.startX = sp.sx; pt.startY = sp.sy;
  state.drag = { mode: 'path-point' };
  pathChanged();
}

function pathMove(ev, cell) {
  const pt = pathTool, sp = screenPos(ev);
  if (pt.drag == null) return;
  if (!pt.moved && Math.hypot(sp.sx - pt.startX, sp.sy - pt.startY) < 4) return;
  pt.moved = true;
  pt.pts[pt.drag].x = cell.fx; pt.pts[pt.drag].y = cell.fy;
  pathChanged();
}

function pathUp() {
  const pt = pathTool, i = pt.drag;
  pt.drag = null;
  if (i == null || pt.moved) return;
  // a plain click on the first point joins the ends; on the last one — which is
  // where the second half of a double-click lands — it finishes
  if (i === 0 && pt.pts.length >= 3) { pt.closed = true; finishPath(); }
  else if (i === pt.pts.length - 1 && pt.pts.length >= 2) finishPath();
}

function handlePathKey(k) {
  const pt = pathTool;
  if (state.tool !== 'path' || !pt.pts.length) return false;
  if (k === 'enter') { finishPath(); return true; }
  if (k === 'escape') { clearPath(); return true; }
  if (k === 'backspace' || k === 'delete') { pt.pts.pop(); pathChanged(); return true; }
  return false;
}

function finishPath() {
  const pt = pathTool, map = state.map;
  if (pt.pts.length < 2) { toast('A path needs at least two points.', 2600); return; }
  const o = pathOpts();
  const kept = { pts: pt.pts.map(p => ({ x: p.x, y: p.y })), closed: pt.closed };

  snapshot();
  let said;
  if (o.lay === 'props') {
    const n = layPropsAlong(map, o);
    said = n ? n + ' laid along the path' : 'Nothing fitted along that path';
  } else {
    const mat = o.lay === 'wall' ? T.WALL : state.mat;
    const cells = pathCells(map, pt.pts, o);
    for (const i of cells) map.cells[i] = mat;
    const area = o.closed && o.fill;
    if (area && o.walls && !isWallTile(mat)) wallCellOutline(map, cells);
    pruneOrphanEdges(map);
    said = (area ? 'Filled ' : 'Laid ') + cells.size + ' squares of ' + MATS[mat].label.toLowerCase();
  }
  // Adjust is only honest while this is still the newest thing on the undo stack
  kept.mark = state.undo[state.undo.length - 1];
  pt.last = kept;
  clearPath();
  refresh(true);
  toast(said + ' — Adjust in Tool options reopens its points.', 3600);
}

function layPropsAlong(map, o) {
  const def = PROPS[state.prop];
  if (!def) return 0;
  const vd = propDefFor(def, state.propVariant);
  const gap = Math.max(0.3, (vd.size || 1) * state.propScale * state.propWidth * num('pathGap'));
  let n = 0;
  for (const s of pathStations(pathTool.pts, o.closed, o.smooth, gap)) {
    if (propRoomLeft() <= 0) break;
    if (!map.inBounds(Math.floor(s.x), Math.floor(s.y))) continue;
    const opts = {
      rot: s.rot + state.propRot, scale: state.propScale,
      width: state.propWidth, height: state.propHeight
    };
    if (state.propSunk) opts.sunk = true;
    if (def.variants) opts.vi = state.propVariant;
    map.addProp(state.prop, s.x, s.y, opts);
    n++;
  }
  syncLightsFromProps(map);
  return n;
}

function canAdjustPath() {
  const l = pathTool.last;
  return !!l && state.undo.length > 0 && state.undo[state.undo.length - 1] === l.mark;
}

/** Take the last path back up with its points where they were. */
function adjustLastPath() {
  if (!canAdjustPath()) return;
  const l = pathTool.last;
  undo();
  pathTool.pts = l.pts; pathTool.closed = l.closed; pathTool.last = null;
  setTool('path');
  pathChanged();
}

/* ---------------- drawing the draft over the map ---------------- */

function drawPathDraft(s, ox, oy) {
  const pt = pathTool, map = state.map, o = pathOpts();
  if (!pt.pts.length) {
    if (state.hover && o.lay !== 'props') {
      vctx.strokeStyle = 'rgba(255,255,255,0.7)'; vctx.lineWidth = 1.5;
      vctx.beginPath();
      vctx.arc(ox + state.hover.fx * s, oy + state.hover.fy * s, Math.max(0.5, o.width / 2) * s, 0, Math.PI * 2);
      vctx.stroke();
    }
    return;
  }
  if (o.lay !== 'props' && pt.pts.length > 1) {
    if (!pt.cells) pt.cells = pathCells(map, pt.pts, o);
    const c = MATS[o.lay === 'wall' ? T.WALL : state.mat];
    vctx.fillStyle = rgba(c.c2, 0.62);
    for (const i of pt.cells) vctx.fillRect(ox + (i % map.w) * s, oy + ((i / map.w) | 0) * s, s + 0.5, s + 0.5);
  }
  // the line itself, plus a dashed guess at where the next click will take it
  const trace = (pts, closed) => {
    const line = pathSamples(pts, closed, o.smooth);
    vctx.beginPath();
    line.forEach((p, i) => i ? vctx.lineTo(ox + p.x * s, oy + p.y * s) : vctx.moveTo(ox + p.x * s, oy + p.y * s));
    vctx.stroke();
  };
  vctx.lineJoin = 'round';
  vctx.strokeStyle = 'rgba(12,14,20,0.75)'; vctx.lineWidth = 4; trace(pt.pts, pt.closed);
  vctx.strokeStyle = 'rgba(226,186,60,1)'; vctx.lineWidth = 2; trace(pt.pts, pt.closed);
  if (state.hover && pt.drag == null) {
    const l = pt.pts[pt.pts.length - 1];
    vctx.setLineDash([5, 5]);
    trace([l, { x: state.hover.fx, y: state.hover.fy }], false);
    vctx.setLineDash([]);
  }
  pt.pts.forEach((p, i) => {
    vctx.beginPath();
    vctx.arc(ox + p.x * s, oy + p.y * s, i === 0 && pt.pts.length > 2 ? 7 : 5, 0, Math.PI * 2);
    vctx.fillStyle = i === 0 ? '#e2ba3c' : '#f4f1e8';
    vctx.fill();
    vctx.strokeStyle = 'rgba(12,14,20,0.9)'; vctx.lineWidth = 1.5; vctx.stroke();
  });
}

/* ---------------- panel ---------------- */

function syncPathUI() {
  const lay = $('pathLay').value, n = pathTool.pts.length;
  $('pathWidthLbl').textContent = num('pathWidth');
  $('pathRaggedLbl').textContent = num('pathRagged').toFixed(2);
  $('pathGapLbl').textContent = num('pathGap').toFixed(1) + '×';
  $('pathTerrainBox').style.display = lay === 'props' ? 'none' : '';
  $('pathGapBox').style.display = lay === 'props' ? '' : 'none';
  $('pathMatField').style.display = lay === 'terrain' ? '' : 'none';
  $('pathWallsRow').style.display = lay === 'terrain' && $('pathFill').checked ? '' : 'none';
  $('pathMat').value = String(state.mat);
  const def = PROPS[state.prop];
  $('pathHint').textContent = n
    ? n + (n === 1 ? ' point. ' : ' points. ') + 'Drag any point to move it. Enter or double-click finishes, backspace takes one back, esc drops the lot.'
    : lay === 'props'
      ? 'Lays ' + (def ? def.label.toLowerCase() : 'the chosen prop') + ' along the line, turned to follow it. Pick another in the Props panel.'
      : 'Click out the line. Click the first point again to join the ends and make a shape.';
  $('pathFinish').disabled = n < 2;
  $('pathAdjust').disabled = !!n || !canAdjustPath();
}

function setupPathTool() {
  const sel = $('pathMat');
  for (const id of PALETTE_ORDER) {
    const op = document.createElement('option');
    op.value = String(id); op.textContent = MATS[id].label;
    sel.appendChild(op);
  }
  sel.addEventListener('change', () => { setMaterial(parseInt(sel.value, 10)); pathChanged(); });
  for (const id of ['pathLay', 'pathWidth', 'pathRagged', 'pathSmooth', 'pathFill', 'pathWalls', 'pathGap'])
    $(id).addEventListener('input', pathChanged);
  $('pathFinish').addEventListener('click', finishPath);
  $('pathAdjust').addEventListener('click', adjustLastPath);
}
