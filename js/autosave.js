/* Battlemap Forge — never losing a map.
 *
 * Forging used to be the most dangerous button in the program: one stray G and
 * an evening's work was gone, undo history included. Closing the tab did the
 * same. So the map is written to browser storage a moment after every change
 * and picked up again on the next visit, forging can be undone, and a restore
 * point is kept whenever something is about to replace a map you had edited.
 *
 * It all stays in this browser. Save project is still how a map gets to another
 * machine, or survives clearing the browser's data.
 */
'use strict';

const AUTOSAVE_KEY = 'battlemapforge.autosave.v1';
const POINTS_KEY = 'battlemapforge.restorepoints.v1';
const POINTS_MAX = 8;
const AUTOSAVE_WAIT = 1200;

const autosave = { timer: 0, on: false, failed: false, edits: 0 };

/** Everything needed to put the map back. Custom props and rooms have storage
    of their own and can be megabytes, so they are left out of this copy. */
function autosaveData() {
  const d = projectData();
  delete d.customProps; delete d.customRooms;
  d.savedAt = Date.now();
  d.traced = !!state.bg.img;
  d.edits = autosave.edits;
  return d;
}

function writeAutosave() {
  clearTimeout(autosave.timer); autosave.timer = 0;
  if (!autosave.on || !state.map) return;
  try {
    localStorage.setItem(AUTOSAVE_KEY, JSON.stringify(autosaveData()));
    autosave.failed = false;
  } catch (e) {
    // said once: a warning on every stroke would be worse than the problem
    if (!autosave.failed) toast('This browser would not store an autosave. Use Save project to keep this map.', 6000);
    autosave.failed = true;
  }
  syncSaveNote();
}

function autosaveSoon() {
  if (!autosave.on) return;
  clearTimeout(autosave.timer);
  autosave.timer = setTimeout(writeAutosave, AUTOSAVE_WAIT);
}

function syncSaveNote() {
  $('saveNote').textContent = autosave.failed
    ? 'Autosave is not working in this browser. Use Save project.'
    : 'Autosaved in this browser. Save project makes a file you can move or back up.';
}

/** Reopen the map from last time. Returns false if there is none. */
function restoreAutosave() {
  let raw = null;
  try { raw = localStorage.getItem(AUTOSAVE_KEY); } catch (e) { return false; }
  if (!raw) return false;
  try {
    const d = JSON.parse(raw);
    openProjectData(d);
    toast(d.traced
      ? 'Picked up where you left off. Load your traced image again to see it under the walls.'
      : 'Picked up where you left off.', d.traced ? 6000 : 2600);
    return true;
  } catch (e) {
    console.error(e);
    return false;
  }
}

/* ---------------- restore points ---------------- */

function readPoints() {
  try { return JSON.parse(localStorage.getItem(POINTS_KEY) || '[]') || []; } catch (e) { return []; }
}

/** Storage is small and shared with the autosave, so when it will not fit the
    oldest points go until it does. */
function writePoints(list) {
  for (let keep = list.slice(0, POINTS_MAX); keep.length; keep = keep.slice(0, -1)) {
    try { localStorage.setItem(POINTS_KEY, JSON.stringify(keep)); return true; } catch (e) { }
  }
  try { localStorage.removeItem(POINTS_KEY); } catch (e) { }
  return !list.length;
}

function pointThumb() {
  if (!state.cache) return '';
  const k = 96 / Math.max(state.cache.width, state.cache.height);
  const cv = makeCanvas(Math.max(1, Math.round(state.cache.width * k)), Math.max(1, Math.round(state.cache.height * k)));
  cv.getContext('2d').drawImage(state.cache, 0, 0, cv.width, cv.height);
  try { return cv.toDataURL('image/jpeg', 0.7); } catch (e) { return ''; }
}

function addRestorePoint(why) {
  if (!state.map) return false;
  const list = readPoints();
  list.unshift({
    id: Date.now().toString(36) + Math.random().toString(36).slice(2, 5),
    at: Date.now(), name: state.map.name, why, thumb: pointThumb(), data: autosaveData()
  });
  const ok = writePoints(list) && readPoints()[0].id === list[0].id;
  buildPointList();
  return ok;
}

/** Called just before something replaces the map outright. A map nobody has
    touched can be forged again from its seed, so it is not worth a slot. */
function guardMap(why) {
  const worth = autosave.edits > 0;
  if (worth) addRestorePoint(why);
  autosave.edits = 0;
  return worth;
}

function openRestorePoint(id) {
  const p = readPoints().find(q => q.id === id);
  if (!p) return;
  guardMap('Before going back');
  try {
    openProjectData(p.data);
    toast('Back to “' + p.name + '”.');
  } catch (e) { toast('That restore point could not be opened: ' + e.message, 4500); }
}

function pointAge(t) {
  const m = Math.round((Date.now() - t) / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return m + ' min ago';
  if (m < 60 * 24) return Math.round(m / 60) + ' h ago';
  return new Date(t).toLocaleDateString();
}

function buildPointList() {
  const box = $('pointList');
  box.innerHTML = '';
  for (const p of readPoints()) {
    const row = document.createElement('div');
    row.className = 'pointrow';
    const open = document.createElement('button');
    open.type = 'button'; open.className = 'pointopen';
    open.setAttribute('aria-label', 'Go back to ' + p.name + ', ' + p.why + ', ' + pointAge(p.at));
    if (p.thumb && p.thumb.indexOf('data:image/') === 0) {
      const im = document.createElement('img');
      im.src = p.thumb; im.alt = '';
      open.appendChild(im);
    }
    const t = document.createElement('span'), n = document.createElement('b'), s = document.createElement('i');
    n.textContent = p.name; s.textContent = p.why + ' · ' + pointAge(p.at);
    t.appendChild(n); t.appendChild(s); open.appendChild(t);
    open.addEventListener('click', () => openRestorePoint(p.id));
    const del = document.createElement('button');
    del.type = 'button'; del.className = 'sm iconbtn';
    del.title = 'Forget this restore point';
    del.setAttribute('aria-label', 'Forget the restore point ' + p.name);
    del.innerHTML = iconSvg('x');
    del.addEventListener('click', () => { writePoints(readPoints().filter(q => q.id !== p.id)); buildPointList(); });
    row.appendChild(open); row.appendChild(del);
    box.appendChild(row);
  }
}

function setupAutosave() {
  $('pointAdd').addEventListener('click', () => {
    if (addRestorePoint('Kept by you')) toast('Restore point kept.');
    else toast('There is no room in browser storage for another one. Use Save project instead.', 5000);
  });
  // appearance, weather and grid settings travel with the map and never go
  // through undo, so the panels are listened to directly
  document.addEventListener('change', autosaveSoon);
  window.addEventListener('pagehide', () => { if (autosave.timer) writeAutosave(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && autosave.timer) writeAutosave(); });
  buildPointList();
  syncSaveNote();
}
