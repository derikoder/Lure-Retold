// The town map (Settings > Map): the picture of the town with the names of its places (the room chooser's own names, ROOM_TITLES in world.js) and a marker where Diermot is.
// The menu item is greyed out until he has got out of the dungeon (rooms 1-4). A name appears only when he has been to that place (MAPPED in engine.js, kept in the saves), and then it stays; the sewer outlet is always known, the only way out of the dungeon leads there. While it is open the game is paused (pause.js knows #mapView). Picture: assets/map/town.png, made by out/map/build_map.py.
(function () {
  const W = 356, HGT = 200, DUNGEON = new Set([1, 2, 3, 4]);
  // street, what can be entered from it, the spot on the map, the middle of the name's first line, where its pointer line starts
  const PLACES = [
    [13, [], 145, 102, 116, 88, 119, 93], [14, [31], 119, 124, 78, 99, 84, 110], [15, [], 58, 152, 28, 109, 32, 114], [10, [34], 213, 135, 262, 117, 250, 128], [9, [], 277, 145, 323, 153, 293, 150], [7, [], 281, 179, 320, 183, 289, 181],
    [20, [36], 194, 162, 252, 157, 222, 157], [12, [32], 202, 171, 222, 183, 211, 177], [19, [35, 30], 144, 163, 157, 176, 150, 171], [17, [29], 86, 167, 34, 163, 54, 163], [18, [28], 88, 190, 30, 184, 53, 184]];
  // where the marker stands, room by room
  const AT = { 7: [281, 180], 8: [283, 163], 9: [277, 147], 10: [213, 137], 34: [214, 131], 11: [222, 158], 27: [221, 150], 12: [201, 173], 32: [206, 170], 13: [145, 104], 14: [119, 126], 31: [106, 118], 15: [58, 153], 5: [28, 141], 6: [28, 141], 38: [44, 144], 39: [34, 140], 40: [24, 138], 41: [12, 140],
    17: [86, 169], 29: [79, 164], 18: [90, 191], 28: [82, 185], 19: [144, 165], 35: [137, 161], 30: [160, 158], 20: [194, 164], 36: [203, 154], 21: [68, 171], 22: [61, 180], 23: [69, 190], 24: [105, 192], 25: [121, 190], 42: [200, 90], 43: [200, 90], 44: [200, 90], 45: [200, 90], 46: [200, 90], 47: [200, 90], 48: [200, 90], 49: [200, 90] };
  const outside = () => typeof ROOM !== 'undefined' && (!DUNGEON.has(ROOM) || Object.keys(VISITED).some(n => !DUNGEON.has(+n)));
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const put = (e, x, y) => { e.style.left = x / W * 100 + '%'; e.style.top = y / HGT * 100 + '%'; return e; };
  const st = el('style'); st.textContent = `#mapView{position:fixed;inset:0;z-index:100;background:#000;display:flex;align-items:center;justify-content:center;cursor:pointer;user-select:none;-webkit-user-select:none}
#mapPic{position:relative;width:min(100vw,178vh);width:min(100vw,178dvh);aspect-ratio:356/200;font-size:calc(min(100vw,178vh)/100);font-family:var(--book)}
#mapPic>img{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated} #mapPic svg{position:absolute;inset:0;width:100%;height:100%}
.mapName{position:absolute;transform:translate(-50%,-.6em);text-align:center;white-space:nowrap;color:#f6d784;font-size:2.05em;line-height:1.12;font-weight:bold;text-shadow:0 0 .12em #000,0 0 .2em #000,0 0 .3em #000,0 0 .45em #000,.06em .06em .05em #000}
.mapName span{display:block;font-size:.82em;font-weight:normal;font-style:italic;color:#eee0bd}
#mapHere{position:absolute;width:5.2em;height:6.6em;margin:-6.6em 0 0 -2.6em;filter:drop-shadow(0 0 .3em #000);animation:mapBob 1.6s ease-in-out infinite}
#mapHere i{position:absolute;left:50%;bottom:0;margin-left:-.8em;border:.8em solid transparent;border-top:1.7em solid #d8412f;border-bottom:0} #mapHere b{position:absolute;inset:0 0 auto 0;height:5.2em;box-sizing:border-box;border:.42em solid #d8412f;border-radius:50%;background:#1c140c url(assets/map/diermot.png) center/cover;image-rendering:pixelated}
@keyframes mapBob{50%{transform:translateY(-.7em)}}
#mapFoot{position:absolute;left:0;right:0;top:.3em;text-align:center;font-size:2.3em;color:#f6d784;text-shadow:0 0 .2em #000,0 0 .4em #000} #mapClose{position:absolute;right:.5em;top:.35em;font-size:max(3em,22px);line-height:1;padding:.2em .35em;color:#f0d080;background:none;border:0;cursor:pointer;opacity:.8}`;
  st.textContent += '\n#settingsPanel #mapBtn:disabled{opacity:.7;color:#9a9a9a;cursor:default}';
  document.head.appendChild(st);
  function close() { const o = document.getElementById('mapView'); if (o) o.remove(); }
  function open() {
    close(); if (!outside()) return;
    const o = el('div'), pic = el('div'), im = el('img'); o.id = 'mapView'; pic.id = 'mapPic'; im.src = 'assets/map/town.png'; im.alt = 'Map of the town'; im.draggable = false; pic.append(im);
    const been = n => n === 7 || !!MAPPED[n], known = PLACES.map(([n, inside, ...q]) => [n, inside.filter(been), ...q]).filter(p => been(p[0]) || p[1].length);
    const lines = known.map(([, , x, y, , , x0, y0]) => `<line x1="${x0}" y1="${y0}" x2="${x}" y2="${y}"/>`).join('');
    pic.insertAdjacentHTML('beforeend', `<svg viewBox="0 0 ${W} ${HGT}"><g stroke="#000" stroke-width="1.5" opacity=".6">${lines}</g><g stroke="#f6d784" stroke-width=".55">${lines}</g>${known.map(p => `<circle cx="${p[2]}" cy="${p[3]}" r="1.7" fill="#f6d784" stroke="#000" stroke-width=".7"/>`).join('')}</svg>`);
    for (const [n, inside, , , lx, ly] of known) { const d = put(el('div', 'mapName', been(n) ? ROOM_TITLES[n] : '\u00a0'), lx, ly); for (const k of inside) d.append(el('span', '', ROOM_TITLES[k])); pic.append(d); }
    if (AT[ROOM]) { const h = put(el('div'), ...AT[ROOM]); h.id = 'mapHere'; h.append(el('i'), el('b')); pic.append(h); }
    const f = el('div', '', `Diermot is here: ${roomTitle(ROOM)}`); f.id = 'mapFoot'; const x = el('button', '', '✕'); x.id = 'mapClose'; x.title = 'Close the map'; x.setAttribute('aria-label', 'Close the map'); pic.append(f, x);
    o.append(pic); o.addEventListener('click', e => { e.stopPropagation(); close(); }); document.body.appendChild(o);
  }
  window.openMap = open; window.closeMap = close;
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  (function build() {
    const panel = document.getElementById('settingsPanel'), before = panel && [...panel.children].find(b => b.textContent === 'Restart game');
    if (!before || typeof ROOM_TITLES === 'undefined') { setTimeout(build, 300); return; }
    const b = el('button', '', 'Map'); b.id = 'mapBtn'; b.onclick = e => { e.stopPropagation(); document.getElementById('settingsWrap').classList.remove('open'); open(); }; panel.insertBefore(b, before);
    const sync = () => { const on = outside(); b.disabled = !on; b.title = on ? '' : 'The map can be used once Diermot is out of the dungeon'; }; sync(); setInterval(sync, 300); const w = document.getElementById('settingsWrap'); for (const t of ['pointerenter', 'pointerdown', 'click']) w.addEventListener(t, sync, true);
  })();
})();
