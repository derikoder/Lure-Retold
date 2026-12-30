// Room chooser: go straight to any room, to look at it. In the bar under the picture ("room" list with arrows); on a phone, where there is no bar, in the Settings menu.
// A jump is a visit, not progress: the room is not marked as discovered (its description still greets Diermot when he really gets there), the story's flags and counters are left as they were
// (VISITING, see onRoomEntered in world.js) and the cell Skorl's patrol is called off; going back to room 1 starts it afresh.
let VISITING = false;
(function () {
  const list = () => Object.keys(ROOM_TITLES).map(Number).filter(n => n !== 6).sort((a, b) => a - b);          // (6, the beast's cave, is left out of this version)
  const ARRIVE = { 35: [204, 195] };                                                       // rooms whose middle is not floor: the game's own arrival point (from the exit that leads there)
  function onFloor() {                                                                     // still not standing on floor (the drawbridges): the nearest floor there is
    const R = ROOMS[ROOM], cx = Math.floor(PLAYER.px / 8), cy = Math.floor((PLAYER.py - 1) / 8); if (!blockedIn(R, cx, cy)) return;
    let best = null, bd = 1e9; for (let y = 0; y < 24; y++) for (let x = 1; x < 39; x++) if (!blockedIn(R, x, y)) { const d = Math.hypot(x - cx, y - cy); if (d < bd) { bd = d; best = [x, y]; } }
    if (best) { PLAYER.px = best[0] * 8 + 4; PLAYER.py = best[1] * 8 + 7; }
  }
  async function visit(n) {
    if (n === ROOM || busy || caught || VISITING || typeof PLAYER === 'undefined' || !room) return false;
    if (remote) exitRemote();
    VISITING = true; const known = VISITED[n]; VISITED[n] = 1; const story = { ...fields };
    try {
      if (fields[82] !== 1) { skRun++; const A = SK(); A.active = false; A.path = []; A.onArrive = null; }
      const wb = (await loadRoom(n)).room.walk_bounds, x = wb ? (wb.x[0] + wb.x[1]) / 2 : 160, y = wb ? (wb.y[0] + wb.y[1]) / 2 - 8 : 150;
      if (typeof linkRat === 'function') linkRat();
      msgBox.textContent = ''; await changeRoom(n, ARRIVE[n] || [x - 16, y + 8], 64); if (ROOM !== n) return false; onFloor();
      if (n === 7 && ROOMS[7].H[0x416]) ROOMS[7].H[0x416].active = false;                    // Diermot's fall out of the sewer belongs to the real arrival: on a visit he is already standing there
      for (const k of Object.keys(fields)) if (+k !== 0) { if (k in story) fields[k] = story[k]; else delete fields[k]; }                 // what the room's entry script noted down ("been here") is undone
      if (n === 1) startSkorl();
    } finally { if (!known) delete VISITED[n]; VISITING = false; }
    return ROOM === n;
  }
  window.visitRoom = visit;
  function build() {
    if (typeof ROOM_TITLES === 'undefined' || typeof PLAYER === 'undefined' || !room || !document.getElementById('settingsPanel')) { setTimeout(build, 300); return; }
    const box = document.createElement('span'), sel = document.createElement('select'), mob = document.documentElement.classList.contains('mob'); box.id = 'roomChooser'; sel.id = 'roomSel'; sel.title = 'Go to a room, or watch a cutscene';
    box.style.cssText = 'display:inline-flex;gap:4px;align-items:center' + (mob ? ';flex-wrap:wrap;width:100%' : ''); sel.style.cssText = mob ? 'order:-1;width:100%;padding:6px 4px;font-size:14px' : 'max-width:15em';
    for (const n of list()) { const o = document.createElement('option'); o.value = n; o.textContent = `${n}  ${ROOM_TITLES[n]}`; sel.appendChild(o); }
    const films = document.createElement('optgroup'); films.label = 'Cutscenes'; for (const [id, f] of Object.entries(FILMS)) { const o = document.createElement('option'); o.value = 'film:' + id; o.textContent = '▶ ' + f[0]; films.appendChild(o); } sel.appendChild(films);
    const go = async n => {
      document.getElementById('settingsWrap').classList.remove('open'); sel.blur(); document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));       // (the menu is done with: the game must not stay paused)
      if (CUT) await stopFilm();
      if (typeof n === 'string') { sel.value = n; await showFilm(n.slice(5)); if (CUT) return; } else await visit(n);
      sync(true);
    };
    const step = d => { const L = list(), i = L.indexOf(ROOM); go(L[(Math.max(i, 0) + d + L.length) % L.length]); };
    const btn = (t, tip, d) => { const b = document.createElement('button'); b.textContent = t; b.title = tip; b.setAttribute('aria-label', tip); if (mob) b.style.cssText = 'flex:1;text-align:center'; b.onclick = e => { e.stopPropagation(); step(d); }; return b; };
    sel.onchange = () => go(sel.value.startsWith('film:') ? sel.value : +sel.value); let was = null; const sync = f => { if (f || ROOM !== was) { was = ROOM; sel.value = ROOM; } }; setInterval(sync, 300); sync();
    const lab = document.createElement('label'); lab.textContent = 'room '; lab.htmlFor = 'roomSel';
    if (mob) { box.append(btn('◀', 'Previous room', -1), sel, btn('▶', 'Next room', 1)); document.getElementById('settingsPanel').appendChild(box); }
    else { box.append(lab, btn('◀', 'Previous room', -1), sel, btn('▶', 'Next room', 1)); const bar = document.getElementById('bar'); bar.insertBefore(box, bar.querySelector('label')); }
  }
  if (!document.documentElement.classList.contains('final')) build();                  // the finished game has no room chooser
})();
