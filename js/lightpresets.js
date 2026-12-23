/* Battlemap Forge — lights in the distances the rules use.
 *
 * A torch is not "reach 4". It is bright for 20 feet and dim for 20 more, and
 * the table will play it that way whatever the picture shows. So the Light tool
 * speaks in feet and in the names on the equipment list, and the bright radius
 * is kept so that a VTT gets both numbers rather than one and a guess.
 *
 * Distances are the 5e SRD's. `dim` is measured from the source, not from where
 * the bright light ends.
 */
'use strict';

const LIGHT_FT = 5;             // feet per square

const LIGHT_PRESETS = {
  torch:    { label: 'Torch',          bright: 20, dim: 40,  color: '#ff9d4c' },
  candle:   { label: 'Candle',         bright: 5,  dim: 10,  color: '#ffe0a0' },
  lamp:     { label: 'Lamp',           bright: 15, dim: 45,  color: '#ffd08a' },
  lantern:  { label: 'Hooded lantern', bright: 30, dim: 60,  color: '#ffd08a' },
  cantrip:  { label: 'Light cantrip',  bright: 20, dim: 40,  color: '#e8f0ff' },
  daylight: { label: 'Daylight spell', bright: 60, dim: 120, color: '#fff4d8' }
};

/** Bright radius in squares; older lights never recorded one. */
function lightBright(L) { return L.bright === undefined ? L.range * 0.5 : Math.min(L.bright, L.range); }

function lightFromUI() {
  const bright = num('lightBright') / LIGHT_FT;
  return {
    bright, range: Math.max(bright, num('lightDim') / LIGHT_FT),
    color: $('lightColor').value, intensity: 0.9
  };
}

/** The hand-placed light under the cursor. Lights that belong to a prop are
    the prop's business and are left alone here. */
function manualLightAt(fx, fy) {
  let best = null, bd = 0.6 * 0.6;
  for (const L of state.map.lights) {
    if (L.fromProp) continue;
    const d = (L.x - fx) ** 2 + (L.y - fy) ** 2;
    if (d < bd) { bd = d; best = L; }
  }
  return best;
}

function lightDown(cell) {
  if (!state.map.inBounds(cell.x, cell.y)) return;
  const hit = manualLightAt(cell.fx, cell.fy);
  snapshot();
  if (hit) {
    state.drag = { mode: 'light-move', L: hit, offX: hit.x - cell.fx, offY: hit.y - cell.fy, moved: false };
    return;
  }
  const L = Object.assign({ x: cell.fx, y: cell.fy, fromProp: false }, lightFromUI());
  state.map.lights.push(L);
  state.drag = { mode: 'light-move', L, offX: 0, offY: 0, moved: true };
  refresh(false);
}

function lightDrag(cell) {
  const d = state.drag;
  const x = clamp(cell.fx + d.offX, 0, state.map.w), y = clamp(cell.fy + d.offY, 0, state.map.h);
  if (!d.moved && Math.hypot(x - d.L.x, y - d.L.y) < 0.15) return;
  d.moved = true;
  d.L.x = x; d.L.y = y;
  refresh(false);
}

/** A plain click on a light already there re-dresses it as the current one. */
function lightUp(d) {
  if (d.moved) return;
  Object.assign(d.L, lightFromUI());
  refresh(false);
}

/** Both radii, drawn while the Light tool is out: solid bright, dashed dim. */
function drawLightRings(s, ox, oy) {
  const ring = (L, a) => {
    const x = ox + L.x * s, y = oy + L.y * s;
    vctx.lineWidth = 1.5;
    vctx.strokeStyle = 'rgba(255,214,120,' + a + ')';
    vctx.beginPath(); vctx.arc(x, y, lightBright(L) * s, 0, Math.PI * 2); vctx.stroke();
    vctx.setLineDash([5, 5]);
    vctx.beginPath(); vctx.arc(x, y, L.range * s, 0, Math.PI * 2); vctx.stroke();
    vctx.setLineDash([]);
    vctx.fillStyle = L.color || '#ff9d4c';
    vctx.beginPath(); vctx.arc(x, y, 4, 0, Math.PI * 2); vctx.fill();
  };
  for (const L of state.map.lights) if (!L.fromProp) ring(L, 0.4);
  if (state.hover && !state.drag && !manualLightAt(state.hover.fx, state.hover.fy))
    ring(Object.assign({ x: state.hover.fx, y: state.hover.fy }, lightFromUI()), 0.95);
}

function syncLightToolUI() {
  $('lightBrightLbl').textContent = num('lightBright') + ' ft';
  $('lightDimLbl').textContent = num('lightDim') + ' ft';
}

function setupLightTool() {
  const sel = $('lightKind');
  for (const key in LIGHT_PRESETS) {
    const p = LIGHT_PRESETS[key], o = document.createElement('option');
    o.value = key; o.textContent = p.label + ' — ' + p.bright + ' / ' + p.dim + ' ft';
    sel.appendChild(o);
  }
  const custom = document.createElement('option');
  custom.value = 'custom'; custom.textContent = 'Custom';
  sel.appendChild(custom);

  const apply = () => {
    const p = LIGHT_PRESETS[sel.value];
    if (p) { $('lightBright').value = p.bright; $('lightDim').value = p.dim; $('lightColor').value = p.color; }
    syncLightToolUI(); syncSliderLabels();
    if (state.map) paint();
  };
  sel.addEventListener('change', apply);
  for (const id of ['lightBright', 'lightDim', 'lightColor'])
    $(id).addEventListener('input', () => {
      if (id !== 'lightColor') sel.value = 'custom';
      // dim reaches at least as far as bright does, whichever one was moved
      if (id === 'lightBright' && num('lightDim') < num('lightBright')) $('lightDim').value = $('lightBright').value;
      if (id === 'lightDim' && num('lightBright') > num('lightDim')) $('lightBright').value = $('lightDim').value;
      syncLightToolUI(); syncSliderLabels(); paint();
    });

  // the same names, for a prop that carries its own flame
  const ps = $('propLightKind');
  ps.innerHTML = '<option value="">As the prop comes</option>';
  for (const key in LIGHT_PRESETS) {
    const o = document.createElement('option');
    o.value = key; o.textContent = LIGHT_PRESETS[key].label + ' — ' + LIGHT_PRESETS[key].bright + ' / ' + LIGHT_PRESETS[key].dim + ' ft';
    ps.appendChild(o);
  }
  ps.addEventListener('change', () => {
    const p = selectedProp(), k = LIGHT_PRESETS[ps.value];
    if (!p) return;
    snapshot();
    if (k) { p.lightRange = k.dim / LIGHT_FT; p.lightBright = k.bright / LIGHT_FT; p.lightColor = k.color; }
    else { delete p.lightRange; delete p.lightBright; delete p.lightColor; }
    syncLightsFromProps(state.map); syncLightUI(); refresh(false);
  });
  apply();
}

/** Which preset a prop's own light matches, for the dropdown. */
function propLightKind(p) {
  if (!p || p.lightBright === undefined) return '';
  for (const key in LIGHT_PRESETS) {
    const k = LIGHT_PRESETS[key];
    if (p.lightRange === k.dim / LIGHT_FT && p.lightBright === k.bright / LIGHT_FT && p.lightColor === k.color) return key;
  }
  return '';
}
