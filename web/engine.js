// Lure room viewer/engine (room 1). Logical space 320x192; every image can be replaced by a hi-res one via mods/room<N>/manifest.json.
const START_ROOM = +(new URLSearchParams(location.search).get('room') || 1);
let ROOM = START_ROOM, A = `assets/room${ROOM}/`, M = `mods/room${ROOM}/`;       // current room number and its asset / mod folders
const LW = 320, LH = 192, TICK = 80;                  // original game frame delay: 80ms
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const $ = id => document.getElementById(id);
let room, mod = {}, imgs = {}, S = 3, hover = null, verb = 'LOOK', H = {};
const ROOMS = {}, DOOR = { closed: true }, JOINS = {};               // loaded rooms (kept so state persists between visits); the cell door is shared by rooms 1 and 2
let PLAYER, SKORL, R1, RAT = null;                                   // Diermot and the Skorl are global actors; R1 = room 1's data (their sprites, the Skorl's schedule and scripts)
const fields = { 1: 1000, 4: 0, 5: 0, 9: 1, 10: 0, 82: 0 };   // CHARACTER_HOTSPOT_ID, SEQUENCE_RESULT, GENERAL, CELL_DOOR_STATE (startup script 0x23fc sets 1 = bolted), TORCH_HIDE, AREA_FLAG
fields[197] = 0;                                                    // our own: 1 once Ultar has sent him to the gargoyles
const VERBS = [['LOOK', 'Look'], ['GET', 'Get'], ['PUSH', 'Push'], ['PULL', 'Pull'], ['OPEN', 'Open'], ['CLOSE', 'Close'], ['LOCK', 'Lock'], ['UNLOCK', 'Unlock'], ['USE', 'Use'], ['GIVE', 'Give'], ['DRINK', 'Drink'], ['TALK_TO', 'Talk to'], ['BRIBE', 'Bribe'], ['OPERATE', 'Operate'], ['TELL', 'Tell'], ['LOOK_THROUGH', 'Look through']];
const loadImg = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = src; });
async function pick(name, rel, a = A, mm = M, md = mod) {
  const m = md.files && md.files[name];
  if (m) { const i = await loadImg(mm + m); if (i) return { img: i, mod: true, box: (md.boxes || {})[name], cover: name === 'fg' && md.cover }; }          // box: where a repainted sprite lies if it is larger than the original [dx, dy, w, h]
  return { img: await loadImg(a + rel), mod: false, box: undefined };
}
let SPEED = Math.max(0.25, Math.min(8, +(new URLSearchParams(location.search).get('speed') || (!window.__mobile && localStorage.lureSpeed) || 1)));          // test speed: walking, talking, NPCs and timers run this many times faster
const sleep = ms => new Promise(r => setTimeout(r, ms / SPEED));
// All text is shown in boxes over the picture (bottom of the screen); click a box to dismiss it. #msg keeps the latest text (hidden) for the test drivers.
const msgBox = (() => {
  const st = document.createElement('style');
  st.textContent = '#msgbox{position:absolute;left:8px;right:8px;bottom:8px;display:flex;flex-direction:column;gap:5px;align-items:center;pointer-events:none;z-index:40} #msgbox .tb{pointer-events:auto;cursor:pointer;max-width:92%;width:max-content;background:rgba(0,0,0,.8);border:1px solid #8a6a2a;border-radius:6px;color:#eee;padding:5px 12px;font-size:16.5px;line-height:1.28;text-align:center} #msgbox .tb b{color:#e8c070} .tb.sp b{color:#e8c070} .tb.sp{position:absolute;transform:translate(-50%,-100%);max-width:72%;font-size:15.5px;z-index:41;width:max-content;background:rgba(0,0,0,.8);border:1px solid #8a6a2a;border-radius:6px;color:#eee;padding:4px 8px;line-height:1.25;text-align:center;cursor:pointer} #hoverLabel{position:fixed;left:0;top:0;pointer-events:none;z-index:70;white-space:nowrap;background:rgba(0,0,0,.7);color:#e8c070;font-weight:600;padding:2px 10px;border-radius:5px;font-size:16px} #hoverLabel:empty{display:none} #bar #msg,#bar #status{display:none}';
  document.head.appendChild(st);
  const box = document.createElement('div'); box.id = 'msgbox'; cv.parentNode.appendChild(box);
  const hl = $('status'); hl.id = 'hoverLabel'; document.body.appendChild(hl);                        // the hover text (e.g. "Look Torch") floats at the top of the screen
  return box;
})();
const VISITED = {};                                                // rooms whose description has been shown (it is shown only the first time you walk in)
const MAPPED = {};                                                 // places whose names stay on the map (map.js): every room he has stood in, also by the room chooser
function describeRoom() { if (VISITED[ROOM]) return; VISITED[ROOM] = 1; say_((mod && mod.desc) || room.desc, undefined, 'desc'); }   // a newly painted room may bring its own description
// Speech from a character appears in a box above that character's head (and follows him); narration and descriptions stay in the stack at the bottom.
const SPEECH = [];
const viewRoom = () => remote ? remote.n : ROOM, viewHotspots = () => remote ? remote.room.hotspots : room.hotspots;       // the room being looked at (a remote view shows another room)
function speakerActor(who) {
  if (!who) return null;
  const cands = (typeof actors === 'function' ? actors() : []).filter(a => a.name === who && a.active !== false && a.roomNo === viewRoom());
  if (!cands.length) { const h = viewHotspots().find(q => q.name === who && !q.isActor && q.active && q.rect); return h || null; }
  return cands.sort((p, q) => Math.abs(p.px - PLAYER.px) - Math.abs(q.px - PLAYER.px))[0];
}
function anchorOf(h) {                                                                        // the on-screen thing a message is about (a character or an object in this room), else null
  if (!h) return null;
  if (h.isActor) return h.active !== false && h.roomNo === ROOM ? h : null;
  if (!room.hotspots.includes(h) || h.active === false) return null;
  return h.rect || (h.w ? [h.x, h.y, h.x + h.w, h.y + h.h] : null) ? h : null;
}
function updateSpeech() {
  const placed = [];                                                                         // boxes already placed this frame: later ones are moved up so none overlap
  for (let k = SPEECH.length - 1; k >= 0; k--) if (!SPEECH[k].el.isConnected) SPEECH.splice(k, 1);
  for (let k = 0; k < SPEECH.length; k++) {
    const s = SPEECH[k], b = s.el;
    const a = s.actor, here = a.isActor ? a.roomNo === viewRoom() && a.active !== false : viewHotspots().includes(a); b.style.display = here ? '' : 'none'; if (!here) continue;
    const rc = a.isActor ? null : (a.rect || [a.x, a.y, a.x + a.w, a.y + a.h]);
    const x = a.isActor ? a.px : (rc[0] + rc[2]) / 2, top = a.isActor ? a.py - (a.h || 48) : Math.min(rc[1], a.ry ?? rc[1]);
    const cw = cv.clientWidth, chh = cv.clientHeight, w = b.offsetWidth, hh = b.offsetHeight;
    let sx = cv.offsetLeft + x * cw / LW, sy = cv.offsetTop + top * chh / LH - 4;
    sx = Math.max(cv.offsetLeft + w / 2 + 4, Math.min(cv.offsetLeft + cw - w / 2 - 4, sx)); sy = Math.max(cv.offsetTop + hh + 4, sy);
    for (let guard = 0; guard < 8; guard++) {                                                // overlap with an earlier box: lift this one above it (or below if there is no room above)
      const hit = placed.find(p => sx - w / 2 < p.r && sx + w / 2 > p.l && sy - hh < p.b && sy > p.t); if (!hit) break;
      sy = hit.t - 4; if (sy - hh < cv.offsetTop + 2) { sy = hit.b + 4 + hh; if (sy > cv.offsetTop + chh - 2) break; }
    }
    placed.push({ l: sx - w / 2, r: sx + w / 2, t: sy - hh, b: sy });
    b.style.left = sx + 'px'; b.style.top = sy + 'px';
  }
}
let boxSeq = 0;
const MAX_BOXES = 2;                                                                    // never more than two text boxes at once (small screens)
const say_ = (t, who, kind, near, opts) => {
  if (killed) return;                                                              // nobody speaks over the killing scene
  $('msg').textContent = (who ? who + ': ' : '') + t; if (!t) return;
  if (kind === 'desc') for (const b of [...msgBox.children]) if (b.dataset.kind === 'desc') b.remove();          // one room description at a time
  for (const b of [...msgBox.children]) if (b.dataset.t === t) b.remove();
  const own = opts && opts.speaker, actor = !kind ? ((own && own.isActor && own.active !== false && own.roomNo === viewRoom() ? own : null) || speakerActor(who) || (remote ? null : anchorOf(near))) : null;                       // a speaker's box goes above his head; text about an object goes beside the object
  const b = document.createElement('div'); b.className = 'tb'; b.dataset.t = t; if (kind) b.dataset.kind = kind;
  if (!who && near) b.dataset.about = '1';                                                           // text about an object: cleared by the next click elsewhere
  if (who) { const w = document.createElement('b'); w.textContent = who + ': '; b.appendChild(w); }                      // the speaker's name always leads the line
  b.appendChild(document.createTextNode(t)); b.onclick = ev => { ev.stopPropagation(); b.remove(); }; b.onmousedown = b.onmousemove = ev => ev.stopPropagation();
  if (actor) {
    for (let k = SPEECH.length - 1; k >= 0; k--) if (SPEECH[k].actor === actor) { SPEECH[k].el.remove(); SPEECH.splice(k, 1); }            // one line per speaker at a time
    b.classList.add('sp'); cv.parentNode.appendChild(b); SPEECH.push({ el: b, actor }); updateSpeech();
    if (actor.isActor) { if (opts && opts.persist) actor.talkBox = b; else { actor.talkBox = null; actor.talkUntil = performance.now() + Math.min(6000, 1500 + t.length * 45); } }          // (a conversation line holds him until it is dismissed; other speech for a reading time)
  } else { msgBox.appendChild(b); while (msgBox.children.length > 4) msgBox.firstChild.remove(); }
  b.dataset.seq = ++boxSeq;
  const all = [...document.querySelectorAll('.tb')].sort((p, q) => p.dataset.seq - q.dataset.seq); while (all.length > MAX_BOXES) all.shift().remove();      // the oldest give way
  if (!(opts && opts.persist)) setTimeout(() => b.remove(), 8000 + t.length * 60);                  // fades away on its own after a reading time, or click it
};
document.addEventListener('click', ev => { if (ev.target.closest && ev.target.closest('.tb')) return; for (const b of document.querySelectorAll('.tb[data-kind="desc"], .tb[data-about]')) b.remove(); }, true);       // any click elsewhere clears the room / object descriptions
let vmRoomObj = null;
const str = id => ((vmRoomObj || room).strings[id] ?? (typeof anyString === 'function' ? anyString(id) : null) ?? `[string ${id}]`);


// ---------------- art ----------------
// web/mods/room<N>/manifest.json can replace any picture of a room (bg, fg, layer2 and sprite_<id> sheets); a picture without a replacement stays the original (pick).
// Graphics styles: besides the original pictures there are a repainted set, "hand-drawn" (web/handdrawn/): a folder with an index.json
// (the rooms it has) and room<N>/manifest.json in the mods format: same frame and positions, a whole number of times the pixel density (tools/paint_*.py). The set chosen
// in Settings goes on top of mods/; a room or picture the set does not have shows the original.
const ART_SETS = { original: null, drawn: 'handdrawn' }, ART_LABEL = { original: 'original', drawn: 'updated' }, ART_ROOMS = {}, ART_PEOPLE = {};
let ART = (() => { if (window.__mobile) return 'drawn'; try { const v = localStorage.lureArt; return v in ART_SETS ? v : !v && localStorage.lureUpdatedArt === '0' ? 'original' : 'drawn'; } catch (e) { return 'drawn'; } })();
async function loadArtIndex() { for (const [k, dir] of Object.entries(ART_SETS)) { ART_ROOMS[k] = []; if (dir) try { const j = await (await fetch(dir + '/index.json', { cache: 'no-store' })).json(); ART_ROOMS[k] = j.rooms || []; ART_PEOPLE[k] = j.people || []; } catch (e) {} } }
async function artManifest(n) {                                         // mods/ manifest, with the chosen set's pictures on top; file names become full paths
  let base = {}, upd = {}; const dir = ART_SETS[ART];
  try { base = await (await fetch(`mods/room${n}/manifest.json`, { cache: 'no-store' })).json(); } catch (e) { base = {}; }
  if (dir && (ART_ROOMS[ART] || []).includes(n)) try { upd = await (await fetch(`${dir}/room${n}/manifest.json`, { cache: 'no-store' })).json(); } catch (e) { upd = {}; }
  const md = { ...base, files: {} };
  for (const [k, f] of Object.entries(base.files || {})) md.files[k] = `mods/room${n}/${f}`;
  for (const [k, f] of Object.entries(upd.files || {})) md.files[k] = `${dir}/room${n}/${f}`;
  if (upd.scale && Object.keys(upd.files || {}).length) md.scale = Math.max(base.scale || 1, upd.scale);
  if (upd.boxes) md.boxes = upd.boxes; if (upd.desc) md.desc = upd.desc; if (upd.cover) md.cover = upd.cover;
  md.fx = {}; for (const k of ['glow', 'flash']) if (upd[k]) md.fx[k] = await loadImg(`${dir}/room${n}/${upd[k]}`); md.fx.shadows = !!upd.shadows; md.fx.light = upd.light || null; md.fx.lamps = upd.lamps || [1039];          // stage effects of a repainted room
  return md;
}
async function reloadArt() {                                            // switch the pictures of every loaded room in place (same objects, so nothing that points at them goes stale)
  if (typeof SEL !== 'undefined' && SEL) SEL.img = (await personPic('selena', 'assets/selena/selena.png')).img;
  for (const R of Object.values(ROOMS)) {
    const md = await artManifest(R.n); R.mod = md; const a = R.A, r = R.room;
    for (const l of R.layers.concat(R.overlay)) Object.assign(l, await pick(l.name, l.name + '.png', a, '', md));
    for (const h of r.hotspots) {
      if (!R.own.has(h.id)) continue;                                                           // Ratpouch, Goewin, Diermot ... linked into this room keep the pictures of the room they came from
      if (h.sprite && R.imgs[h.id]) {
        const p = await pick('sprite_' + h.id.toString(16).padStart(4, '0'), h.sprite, a, '', md);
        if (h.id === 0x3e8 && typeof SEL !== 'undefined' && SEL && SEL.on && DIERMOT) { DIERMOT.img = p.img; R.imgs[h.id].img = SEL.img; R.imgs[h.id].mod = p.mod; }        // Diermot is wearing Selena's shape just now: swap the picture he changes back to
        else Object.assign(R.imgs[h.id], p);
      }
      if (h.id === 0x411 && h.freed_sprite && FREED_IMG) Object.assign(FREED_IMG, await pick('sprite_0411_freed', h.freed_sprite, a, '', md));      // Ratpouch getting up from the rack
      if (h.alt_sprite && h.altImg) Object.assign(h.altImg, await pick('sprite_' + h.id.toString(16).padStart(4, '0') + '_alt', h.alt_sprite, a, '', md));
    }
  }
  if (typeof NPC_LIST !== 'undefined') for (const n of NPC_LIST) if (n.sprPath && n.imgObj) Object.assign(n.imgObj, await personPic(n.id, n.sprPath));      // the townsfolk and Goewin
  mod = ROOMS[ROOM].mod; applyScale(); if (typeof winMask !== 'undefined') winMask = null;      // (the lightning's window mask is cut from the room 1 picture)
}
async function setArt(name) { ART = name in ART_SETS ? name : 'original'; try { localStorage.lureArt = ART; } catch (e) {} await reloadArt(); }
function layoutStage() {                                                 // widescreen device: the picture (5:3) as large as fits the visible screen, centred both ways
  const st = $('stage'); if (!st) return;
  if (!window.__mobile) { st.style.width = st.style.height = ''; return; }
  const vv = window.visualViewport, W = Math.round(vv ? vv.width : innerWidth), Hh = Math.round(vv ? vv.height : innerHeight);
  const h = Math.min(Hh, Math.floor(W * 0.6)), w = Math.round(h * 5 / 3);
  st.style.height = h + 'px'; st.style.width = w + 'px'; updateCvh();
}
window.addEventListener('resize', layoutStage); window.addEventListener('orientationchange', () => setTimeout(layoutStage, 200)); if (window.visualViewport) visualViewport.addEventListener('resize', layoutStage);
function updateCvh() { document.documentElement.style.setProperty('--cvh', cv.getBoundingClientRect().height + 'px'); }
window.addEventListener('resize', updateCvh); window.addEventListener('orientationchange', () => setTimeout(updateCvh, 200));
function applyScale() {
  S = Math.max(imgs.bg.mod ? Math.round(imgs.bg.img.width / LW) : 3, mod.scale || 1, ...Object.values(ROOMS).map(x => x.mod.scale || 1));
  cv.width = LW * S; cv.height = LH * S; layoutStage();
}

// ---------------- setup ----------------
const signedExits = r => { for (const e of Object.values(r.exit_walk || {})) for (const i of [0, 1]) if (e[i] > 32767) e[i] -= 65536; };          // ways out beyond the left edge were stored as 65533 for -3: characters made for the far right instead
async function loadRoom(n) {                      // load (once) a room's data, images and mod manifest; hotspot runtime state lives on the hotspot objects
  if (ROOMS[n]) return ROOMS[n];
  const a = `assets/room${n}/`, mm = `mods/room${n}/`;
  const r = await (await fetch(a + 'room.json', { cache: 'no-store' })).json(); skipBeastRoom(r, n); fixRoomGrid(r, n); signedExits(r);
  const md = await artManifest(n);                                                              // mods/ pictures (file names are full paths, so pick gets an empty base)
  const R = { n, room: r, mod: md, A: a, M: mm, imgs: {}, H: {}, own: new Set(r.hotspots.map(h => h.id)) };          // own: the hotspots whose pictures are this room's (characters linked in from other rooms are not)
  R.layers = [];
  for (const ln of r.layer_files.slice(0, r.num_layers)) R.layers.push({ name: ln, ...(await pick(ln, ln + '.png', a, '', md)) });      // the layer after numLayers is the remote-view overlay (Room::setRoomNumber showOverlay) - not part of the normal view
  R.overlay = [];                                    // layer(s) after numLayers: the remote-view overlay (e.g. the crack frame)
  for (const ln of r.layer_files.slice(r.num_layers)) R.overlay.push({ name: ln, ...(await pick(ln, ln + '.png', a, '', md)) });
  R.imgs.bg = R.layers[0]; R.imgs.fg = R.layers[1] || { img: null, mod: false };
  for (const h of r.hotspots) { R.H[h.id] = h; if (h.sprite) R.imgs[h.id] = await pick('sprite_' + h.id.toString(16).padStart(4, '0'), h.sprite, a, '', md); }
  for (const h of r.hotspots) if (h.alt_sprite) h.altImg = await pick('sprite_' + h.id.toString(16).padStart(4, '0') + '_alt', h.alt_sprite, a, '', md);
  for (const h of r.hotspots) if (h.sprite) Object.assign(h, { active: false, frame: 0, ctr: 0, pc: 0, rx: h.x, ry: h.y });
  ROOMS[n] = R;
  if (typeof linkNpcs === 'function') linkNpcs(R);
  if (n === 1) { PLAYER = R.H[0x3e8]; SKORL = R.H[0x3ea]; R1 = R; actor(PLAYER); actor(SKORL); PLAYER.roomNo = 1; SKORL.roomNo = 1; }
  else if (R1) { R.H[0x3e8] = PLAYER; R.H[0x3ea] = SKORL; R.imgs[0x3e8] = R1.imgs[0x3e8]; R.imgs[0x3ea] = R1.imgs[0x3ea]; r.hotspots.push(PLAYER, SKORL); }
  for (const h of r.hotspots) if (h.id === 0x2711) h.door = 3; else if (h.id === 0x2712) h.door = 4;       // exit-join doors: closed frame (open = 0)
  initRoomState(R);
  return R;
}
function initRoomState(R) {                       // hotspots active when the room is first loaded (res.cpp loadOffset: 2 = script-activated only, 3/4 = standard load)
  const sH = H, sRoom = room; H = R.H; room = R.room;     // activate() works on the global current room, so point it at R while initialising
  try {
    if (R.n === 1) { for (const id of [0x40f, 0x41a]) activate(id); }                    // torch flickers, ceiling drip loops from the start
    else for (const h of R.room.hotspots) if (h.sprite && !h.isActor && h.layer !== 0 && h.load_off !== undefined && !((R.n === 4 || R.n === 5) && (h.id === 0x41d || h.id === 0x3e9)) && !(R.n === 42 && (h.id === 0x438 || h.id === 0x439)) && !(R.n === 49 && h.id >= 1092 && h.id <= 1094)) activate(h.id);          // room 49: no beast on the drawbridge (the fight scenes are left out)   // room 4: the rat (0x41d) only runs when triggered
    if (R.n === 18 && R.H[10034]) R.H[10034].layer = 2;                                       // the cowbane grows in front of the flowerbed's foreground: it is not hidden behind it
    if (R.n === 28 && R.H[0x41f]) R.H[0x41f].slow = 4;                                       // the rocking chair rocks at a quarter of the original speed
    if (R.n === 2 && R.H[0x2714]) R.H[0x2714].frame = 3;                                  // the bricks that wall up the passage on the right: frame 3 = solid wall (frame 0 = the hole, opened later in the game)
    for (const h of R.room.hotspots) if (h.door !== undefined) { h.active = true; h.frame = doorShut(h) ? h.door : 0; }
  } finally { H = sH; room = sRoom; }
}
function setCurrent(n) {
  if (typeof ambienceSet === 'function') ambienceSet(n);                                   // background ambience of the new room
  for (const b of document.querySelectorAll('.tb')) b.remove(); SPEECH.length = 0;                       // text from the room we are leaving goes away
  const hl = $('hoverLabel'); if (hl) hl.textContent = ''; hover = null;                       // the pointer label belongs to the room we are leaving
  const R = ROOMS[n]; ROOM = n; MAPPED[n] = 1; fields[0] = n; room = R.room; mod = R.mod; imgs = R.imgs; H = R.H; A = R.A; M = R.M;
  applyScale();
  $('info').textContent = `room ${ROOM} · canvas ${cv.width}x${cv.height} · bg ${imgs.bg.mod ? 'MOD ' + imgs.bg.img.width + 'x' + imgs.bg.img.height : 'original'}`
    + ` · ${Object.values(imgs).filter(v => v && v.mod).length} overridden layers`;
}
async function init() {
  if (typeof runIntro === 'function') await runIntro();                    // the introduction (intro.js); a click on its title screen also unlocks audio
  try { origAudio = await (await fetch('assets/audio/render.json')).json(); } catch (e) { origAudio = {}; }
  try { amigaAudio = await (await fetch('assets/amiga/audio.json')).json(); } catch (e) { amigaAudio = {}; }
  $('asrc').value = AUDIO_SRC; $('asrc').onchange = () => { const u = new URL(location.href); u.searchParams.set('audio', $('asrc').value); location.href = u; };
  await loadArtIndex();
  await loadRoom(1);                               // Diermot, the Skorl and the shared door live in room 1's data
  if (START_ROOM !== 1) await loadRoom(START_ROOM);
  for (const n of [2, 3, 4]) try { await loadRoom(n); } catch (e) {}                // the Skorl's patrol crosses rooms 2, 3 and 4
  if (typeof worldInit === 'function') await worldInit();
  setCurrent(START_ROOM);
  PLAYER.active = true; PLAYER.px = 160; PLAYER.py = 162; PLAYER.frame = 33; PLAYER.roomNo = START_ROOM;
  if (START_ROOM !== 1) [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[START_ROOM], 160, 162);
  let pick1 = null; try { pick1 = sessionStorage.lureLoadId || null; sessionStorage.removeItem('lureLoadId'); } catch (e) {}                 // a save was chosen: this fresh page is for it
  if (!pick1) describeRoom();
  const vb = $('verbs'); vb.style.display = 'none';                                  // the verb buttons stay in the page (the test drivers click them) but are not shown: verbs come from the pop-up menus
  for (const [k, l] of VERBS) { const b = document.createElement('button'); b.textContent = l; b.dataset.v = k; b.onclick = () => setVerb(k); vb.appendChild(b); }
  satchelMenu(); if (typeof renderInv === 'function') renderInv();
  const menu = settingsMenu(vb);                                                  // Settings: Hint, Save, Load, Speed
  for (const [t, f] of [['Hint', 'hint'], ['Save', 'saveGame'], ['Load', 'openLoadMenu']]) { const b = document.createElement('button'); b.textContent = t; if (t === 'Hint') b.id = 'hintBtn'; if (t === 'Save') b.id = 'saveBtn'; b.onclick = () => { menu.close(); if (window[f]) eval(f + '()'); }; menu.panel.appendChild(b); }
  { const b = document.createElement('button'); b.textContent = 'Restart game';          // no browser confirm() (blocked in some browsers and on touch devices): a button in the middle of the screen asks instead
    b.onclick = () => {
      menu.close(); if ($('restartAsk')) return;
      const ask = document.createElement('div'); ask.id = 'restartAsk';
      ask.style.cssText = 'position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:60;max-width:80%;text-align:center;padding:.7em 1.2em;background:rgba(20,10,0,.92);color:#f0d080;border:2px solid #c9a24a;border-radius:8px;font-size:clamp(14px,3.4vmin,22px)';
      ask.textContent = 'Are you sure you want to restart?';
      const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:1.2em;justify-content:center;margin-top:.6em';
      const mk = (sym, col, f) => { const k = document.createElement('button'); k.textContent = sym; k.style.cssText = `font-size:1.6em;line-height:1;width:2.2em;height:1.6em;border-radius:6px;border:2px solid ${col};background:rgba(0,0,0,.5);color:${col};cursor:pointer;padding:0`; k.onclick = f; return k; };
      const gone = () => { clearTimeout(t); document.removeEventListener('pointerdown', away, true); ask.remove(); };
      const away = ev => { if (!ask.contains(ev.target)) gone(); }, t = setTimeout(gone, 8000);
      row.append(mk('\u2714', '#6fcf6f', () => { gone(); if (typeof playIntroNext === 'function') playIntroNext(); else location.href = location.pathname; }), mk('\u2716', '#e06060', gone));
      ask.appendChild(row); cv.parentNode.appendChild(ask); setTimeout(() => document.addEventListener('pointerdown', away, true), 0);
    };
    menu.panel.appendChild(b); }
  { const b = document.createElement('button'); b.id = 'artBtn'; const label = () => { b.textContent = `Graphics: ${ART_LABEL[ART]}`; }; label();        // each press: original <-> updated; rooms a set has not painted yet show the original
    b.onclick = async () => { const names = Object.keys(ART_SETS); b.disabled = true; await setArt(names[(names.indexOf(ART) + 1) % names.length]); b.disabled = false; label(); }; menu.panel.appendChild(b); }
  { const b = document.createElement('button'); b.id = 'spd'; b.textContent = `Speed x${SPEED}`; b.onclick = () => setSpeed(SPEED === 1 ? 2 : SPEED === 2 ? 4 : 1); menu.panel.appendChild(b); }
  startSkorl(); setVerb('LOOK'); setupAudio();
  if (!((pick1 || new URLSearchParams(location.search).get('load')) && await loadGame(+pick1 || null, true))) enterRoomSounds();              // (after startSkorl: loading calls off the cell Skorl's opening patrol)
  window.__tickIv = setInterval(tick, TICK / SPEED); requestAnimationFrame(draw);
}
function satchelMenu() {                                                          // top-right of the screen: a faint satchel that holds everything Diermot carries; hidden while he has nothing
  const st = document.createElement('style');
  st.textContent = '#satchelWrap{position:absolute;right:0;top:0;z-index:60;min-width:120px;min-height:42px;text-align:right} #satchelIcon{display:inline-block;margin:4px 8px 0 0;font-size:33px;line-height:1;opacity:.4;text-shadow:0 0 3px #000;transition:opacity .15s} #satchelWrap.open #satchelIcon{opacity:0} @media (hover:hover){#satchelWrap:hover #satchelIcon{opacity:0}} #satchelPanel{display:none;box-sizing:border-box;flex-direction:column;align-items:stretch;gap:4px;max-height:calc(var(--cvh,100vh) - 8px);overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;background:rgba(20,20,20,.92);border:1px solid #666;border-radius:0 0 0 6px;padding:6px;position:absolute;right:0;top:0;text-align:left} #satchelWrap.open #satchelPanel{display:flex} @media (hover:hover){#satchelWrap:hover #satchelPanel{display:flex}} #satchelPanel #inv{display:flex;flex-direction:column;align-items:stretch;gap:4px;padding:0;font-size:15.5px} #satchelPanel #inv button{text-align:left;flex:none;white-space:nowrap}';
  document.head.appendChild(st);
  const wrap = document.createElement('div'); wrap.id = 'satchelWrap'; wrap.style.display = 'none';
  const icon = document.createElement('div'); icon.id = 'satchelIcon'; icon.textContent = '👜'; icon.title = 'What Diermot is carrying';
  const panel = document.createElement('div'); panel.id = 'satchelPanel';
  const inv = $('inv'); if (inv) { inv.style.cssText = ''; panel.appendChild(inv); }
  wrap.append(icon, panel); cv.parentNode.appendChild(wrap);
  // Touch screens have no hover: the first tap on the satchel only opens the item list (the list is not under the finger until then); a tap elsewhere, or on an item, closes it again
  wrap.addEventListener('click', ev => { if (!wrap.classList.contains('open')) { ev.stopPropagation(); wrap.classList.add('open'); } });
  panel.addEventListener('click', () => setTimeout(() => wrap.classList.remove('open'), 0));
  document.addEventListener('pointerdown', ev => { if (!wrap.contains(ev.target)) wrap.classList.remove('open'); }, true);
}
function settingsMenu(vb) {                                                        // top-left corner of the screen; invisible until the mouse is over it
  const st = document.createElement('style');
  st.textContent = '#settingsWrap{position:absolute;left:0;top:0;z-index:60;width:44px;min-height:42px} #settingsWrap.open{width:200px} @media (hover:hover){#settingsWrap:hover{width:200px}} #settingsCog{position:absolute;left:8px;top:4px;font-size:33px;line-height:1;color:#fff;opacity:.35;pointer-events:none;text-shadow:0 0 3px #000;transition:opacity .15s} #settingsWrap.open #settingsCog{opacity:0} @media (hover:hover){#settingsWrap:hover #settingsCog{opacity:0}} #settingsTitle{height:26px;overflow:hidden;white-space:nowrap;opacity:0;transition:opacity .15s} #settingsWrap.open #settingsTitle{opacity:1} @media (hover:hover){#settingsWrap:hover #settingsTitle{opacity:1}} #settingsPanel{display:none;box-sizing:border-box;flex-direction:column;gap:4px;max-height:calc(var(--cvh,100vh) - 34px);overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;background:rgba(20,20,20,.92);border:1px solid #666;border-radius:0 0 6px 0;padding:6px} #settingsWrap.open #settingsPanel{display:flex} @media (hover:hover){#settingsWrap:hover #settingsPanel{display:flex}} #settingsPanel button{text-align:left;flex:none} @media (pointer:coarse){#settingsPanel button,#satchelPanel #inv button{padding:9px 10px;font-size:17px}}';
  document.head.appendChild(st);
  const wrap = document.createElement('div'); wrap.id = 'settingsWrap';
  const title = document.createElement('div'); title.id = 'settingsTitle'; title.textContent = '⚙ Settings'; title.style.cssText = 'color:#e8c070;font-size:16px;line-height:18px;padding:4px 8px;background:rgba(20,20,20,.92);box-sizing:border-box';
  const panel = document.createElement('div'); panel.id = 'settingsPanel';
  const cog = document.createElement('div'); cog.id = 'settingsCog'; cog.textContent = '⚙'; cog.title = 'Settings';                  // a faint cog marks where the menu is
  wrap.append(cog, title, panel); cv.parentNode.appendChild(wrap);
  // Touch screens have no hover: a tap on the cog opens the menu, a tap anywhere outside closes it
  wrap.addEventListener('click', () => wrap.classList.add('open'));
  document.addEventListener('pointerdown', ev => { if (!wrap.contains(ev.target)) wrap.classList.remove('open'); }, true);
  return { panel, close: () => {} };
}
function setSpeed(n) { SPEED = n; try { localStorage.lureSpeed = n; } catch (e) {} clearInterval(window.__tickIv); window.__tickIv = setInterval(tick, TICK / SPEED); const b = $('spd'); if (b) b.textContent = `Speed x${SPEED}`; }
function setVerb(v) { verb = v; for (const b of $('verbs').children) b.style.outline = b.dataset.v === v ? '2px solid #e8c070' : ''; }

// ---------------- animation scripts (hotspot 'script 2' bytecode from the exe) ----------------
function activate(id) {
  const h = H[id]; h.active = true; h.ctr = 0; h.rx = h.x; h.ry = h.y; h.frame = 0;
  if (h.anim_ops) h.pc = 0;
}
function deactivate(id) { H[id].active = false; }
function runAnim(h, sc) {          // one tick of ScummVM standardAnimHandler / HotspotScript::execute
  if (!h.anim_ops) { return; }
  if (h.ctr > 0) { h.ctr--; return; }
  if (h.slow && (h.slowT = (h.slowT || 0) + 1) % h.slow) return;
  const ops = h.anim_ops;
  for (let guard = 0; guard < 64; guard++) {
    const o = ops[h.pc]; if (!o) return;
    h.pc++;
    switch (o.op) {
      case 'FRAME': h.frame = Math.min(o.args[0], h.frames - 1); return;
      case 'FRAME_CTR': h.ctr = o.args[0]; return;
      case 'POSITION': h.rx = o.args[0] - 128; h.ry = o.args[1] - 128 - 8; break;
      case 'CHANGE_POS': h.rx += o.args[0]; h.ry += o.args[1]; break;
      case 'JUMP': h.pc = ops.findIndex(x => x.a === (o.args[0] & 0xffff)); break;
      case 'PLAY_SOUND': if (!o.args[1] || o.args[1] === (remote ? remote.n : ROOM)) sfxId(o.args[0], sc || mainScene()); break;      // HotspotScript: only audible when the script's room is the room you're in
      case 'UNLOAD': if (!h.keepActive) h.active = false; if (h.onUnload) h.onUnload(); return;
      case 'DIMENSIONS': h.vw = o.args[0] * 16; h.vh = o.args[1]; break;                 // frame size of the freed serf's sheet (width in 16 px units)
      default: break;            // ANIMATION / ACTIONS / STOP_SOUND: not needed
    }
  }
}
function tick() {
  if (remote) for (const h of remote.room.hotspots) { if (h.sprite && h.active && h.anim_ops && !h.isActor) runAnim(h, curScene()); }   // the world keeps running while you look through the crack
  else { const sf = ROOMS[4] && ROOMS[4].H[0x411]; if (sf && sf.active && sf.anim_ops) runAnim(sf, roomScene(4)); }                         // the serf is an active hotspot even when you aren't watching (room 1's entry script activates him)
  for (const h of room.hotspots) if (h.sprite && h.active && h.anim_ops && !h.isActor) runAnim(h, mainScene());
  for (const R of Object.values(ROOMS)) if (R.room !== room) for (const h of R.room.hotspots) if (h.bg && h.sprite && h.active && h.anim_ops && !h.isActor) runAnim(h, roomScene(R.n));
  for (const id of Object.keys(HSALL)) { const h = HSALL[id]; if (h.__live && h.bg && h.sprite && h.active && h.anim_ops && !h.isActor && !Object.values(ROOMS).some(R => R.H[id] === h)) runAnim(h, mainScene()); }          // (the same for one whose room has not been loaded yet)      // a script-started animation (the gatekeeper getting up) carries on in a room you have left
  for (const R of Object.values(ROOMS)) for (const h of R.room.hotspots) if (h.door !== undefined) {       // exit-join door frames move together: closed frame <-> 0, one frame per tick
    const target = doorShut(h) ? h.door : 0; if (h.frame !== target) h.frame += Math.sign(target - h.frame);
  }
  for (const a of actors()) stepActor(a);
  if (typeof worldTick === 'function') worldTick();
  catchCheck(); checkExit();
}

// ---------------- actors (Diermot, Skorl): walking over the original 40x24 path grid ----------------
const actors = () => { const l = RAT ? [PLAYER, SKORL, RAT] : [PLAYER, SKORL]; return typeof NPC_LIST !== 'undefined' && NPC_LIST.length ? l.concat(NPC_LIST) : l; };
function actor(a) { a.isActor = true; a.path = []; a.wi = 0; a.px = a.x + a.w / 2; a.py = a.y + a.h; a.dirFrame = 33; a.onArrive = null; }
const doorClosed = () => DOOR.closed;
const joinState = id => (id === 10001 || id === 10002) ? DOOR : (JOINS[id] ? JOINS[id].state : null);
const doorShut = h => { const st = h.dj ? JOINS[h.dj].state : DOOR; return st.closed; };     // exit-join doors open and close together with their partner (resource 0x3f0a)
// a door's cells are blocked exactly while it is closed, whatever the static grid says (exit-join doors call Hotspot::setOccupied when they move)
function blockedIn(R, cx, cy) {
  if (cx < 0 || cy < 0 || cx > 39 || cy > 23) return true;
  if (R.n === 2 && cy >= 14 && cx * 8 + 4 > 165 + (cy * 8 - 51) * 1.638 && typeof BRICKS !== 'undefined' && !BRICKS.open) return true;          // room 2: the floor behind the loose stones belongs to the opening; until the wall opens it is solid
  // gaps in the original grids through which a tap on the wall let him climb it
  if (R.n === 5 && cy < 15 && (cx < 21 || cx > 25 || cy < 11)) return true;                 // red cave: only the opening to the dragon's cave leads up
  if (R.n === 15 && cy < 13) return true;                                                     // above the opening of the Weregate
  if (R.n === 15 && cy === 15 && (cx === 19 || cx === 20)) return R.room.hotspots.some(h => h.id === 10014 && doorShut(h));      // the Weregate fills its whole opening
  if (R.n === 22 && cx === 18 && cy < 16) return true;                                        // beside the archway
  if (R.n === 44 && cx > 34) return true;                                                     // the wall right of the stairs
  for (const h of R.room.hotspots) if (h.door !== undefined && h.sprite) {                  // Hotspot::setOccupied: a closed door fills one row of cells - its feet line - and an open one clears them
    const xp = h.x >> 3, yp = (h.y + (h.hcopy ?? h.h) - 4) >> 3, wv = Math.max((h.wcopy ?? h.w) >> 3, 1);
    if (cy === yp && cx >= xp && cx < xp + wv) return doorShut(h);
  }
  return R.room.pathgrid[cy][cx] === '1';
}
const blocked = (cx, cy, R = ROOMS[ROOM]) => blockedIn(R, cx, cy);
const DIAG_ROOMS = new Set([44]);                       // the castle's staircases are chains of purely diagonal cells: moving diagonally between two open cells is allowed there even when a corner is blocked
function findPath(fx, fy, tx, ty, R = ROOMS[ROOM], avoidExits = false) {
  const s = [Math.floor(fx / 8), Math.floor((fy - 1) / 8)], g = [Math.floor(tx / 8), Math.floor((ty - 1) / 8)];
  const exitOf = (cx, cy) => R.room.exits.find(q => q.new_room && feetInExit(q, cx * 8 + 4, cy * 8 + 7));
  const startExit = exitOf(s[0], s[1]);
  const goalExit = avoidExits ? R.room.exits.find(e => e.new_room && feetInExit(e, g[0] * 8 + 4, g[1] * 8 + 7)) : null;      // walking to an exit: its rectangle is passable even where the grid is blocked (e.g. the doorway at the front of room 30)
  const blocked = (cx, cy, RR) => (blockedIn(RR, cx, cy) && !(goalExit && cx >= 0 && cx < 40 && cy >= 0 && cy < 24 && feetInExit(goalExit, cx * 8 + 4, cy * 8 + 7))) || (avoidExits && RR.n === 1 && doorwayBlocked(cx * 8 + 4, cy * 8 + 7));
  const key = (x, y) => y * 40 + x, prev = new Map([[key(...s), null]]), q = [s];
  const N = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]];
  let goal = s, best = 1e9;
  for (let i = 0; i < q.length; i++) {
    const [x, y] = q[i], d = Math.hypot(x - g[0], y - g[1]); if (d < best) { best = d; goal = [x, y]; }
    for (const [dx, dy] of N) { const nx = x + dx, ny = y + dy;
      if (blocked(nx, ny, R) || (avoidExits && (() => { const q = exitOf(nx, ny); return q && q !== goalExit && q !== startExit; })()) || prev.has(key(nx, ny)) || (dx && dy && !DIAG_ROOMS.has(R.n) && (blocked(x + dx, y, R) || blocked(x, y + dy, R)))) continue;
      prev.set(key(nx, ny), [x, y]); q.push([nx, ny]); }
  }
  const out = []; for (let c = goal; c; c = prev.get(key(...c))) out.push([c[0] * 8 + 4, c[1] * 8 + 7]);
  return out.reverse().slice(1);
}
function walkTo(a, x, y) {
  if (a === PLAYER && room.exits.some(q => q.new_room && feetInExit(q, x, y) && feetInExit(q, a.px, a.py))) PLAYER.fresh = false;       // clicking the exit he is standing in: live again (walking to another exit first has to leave this one)
  return new Promise(res => { a.path = findPath(a.px, a.py, x, y, ROOMS[a.roomNo] || PR(a.roomNo), a === PLAYER); a.wi = 0; a.onArrive = res; if (!a.path.length) arrive(a); });
}
function arrive(a) { a.frame = a.dirFrame; const cb = a.onArrive; a.onArrive = null; if (cb) cb(); }
function stepActor(a) {
  if (!a.active || !a.path.length) return;
  if (a.talkUntil > performance.now() || (a.talkBox && a.talkBox.isConnected)) return;                 // someone who is speaking stands still while his words are on screen
  const [wx, wy] = a.path[0], dx = wx - a.px, dy = wy - a.py;
  if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) { a.path.shift(); if (!a.path.length) arrive(a); return; }
  const horiz = Math.abs(dx) >= Math.abs(dy), dir = horiz ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up');
  const wl = a.walk && a.walk[dir]; if (wl) { const m = wl[a.wi++ % 8]; a.frame = m[0]; } a.dirFrame = a.start_frames[dir];
  const k = Math.min(1, (horiz ? 4 : 2) / Math.max(Math.abs(horiz ? dx : dy), 0.001));
  if (a === PLAYER && a.roomNo === 1 && doorwayBlocked(a.px + dx * k, a.py + dy * k) && !doorwayBlocked(a.px, a.py)) { a.path = []; noteGuard(); arrive(a); return; }       // a walk planned before the Skorl got there stops at the doorway
  a.px += dx * k; a.py += dy * k;
}

// ---------------- verbs + script VM (bytecode from resource 0x3f0c) ----------------
let vmScene = null;
let dryRun = false;
function probeScript(id) {                                                       // run a script without side effects (no EXEC, fields restored) to read its result: e.g. does OPEN answer "locked"?
  const keep = { ...fields }, was = dryRun; dryRun = true;
  try { return runScript(id); } catch (e) { return 0; } finally { dryRun = was; for (const k of Object.keys(fields)) delete fields[k]; Object.assign(fields, keep); }
}
function runScript(id, scene, asChar) {
  const prevChar = fields[1], prevVm = vmRoomObj; if (asChar) fields[1] = asChar; vmRoomObj = scene || null;
  try { return runScript_(id, scene); } finally { fields[1] = prevChar; vmRoomObj = prevVm; }
}
function runScript_(id, scene) {
  const ops = findScript(id, scene), at = new Map(ops.map((o, i) => [o.a, i])), st = [], ret = []; fields[4] = 0;
  for (let i = 0; i < ops.length; i++) {
    const o = ops[i], pop = () => st.pop() ?? 0;
    switch (o.op) {
      case 'PUSH': st.push(o.p); break;
      case 'GET_FIELD': st.push(fields[o.p] ?? (o.p >= 49 && o.p <= 54 ? 1 : 0)); break;                // fields 49-54 (the cave skulls: 1 = can be pulled) start at 1
      case 'SET_FIELD': fields[o.p] = pop(); break;
      case 'ADD': st.push((pop() + pop()) & 0xffff); break;
      case 'SUB': { const b = pop(), a = pop(); st.push((a - b) & 0xffff); break; }
      case 'MUL': st.push((pop() * pop()) & 0xffff); break;
      case 'DIV': { const b = pop(), a = pop(); st.push(b ? Math.floor(a / b) : 0); break; }
      case 'LT': { const b = pop(), a = pop(); st.push(a < b ? 1 : 0); break; }
      case 'GT': { const b = pop(), a = pop(); st.push(a > b ? 1 : 0); break; }
      case 'LTE': { const b = pop(), a = pop(); st.push(a <= b ? 1 : 0); break; }
      case 'GTE': { const b = pop(), a = pop(); st.push(a >= b ? 1 : 0); break; }
      case 'AND': st.push(pop() & pop()); break;
      case 'OR': st.push(pop() | pop()); break;
      case 'LAND': { const b = pop(), a = pop(); st.push(a !== 0 && b !== 0 ? 1 : 0); break; }
      case 'LOR': { const b = pop(), a = pop(); st.push(a !== 0 || b !== 0 ? 1 : 0); break; }
      case 'ABORT': case 'ABORT2': case 'ABORT3': return fields[4];
      case 'EQ': st.push(pop() === pop() ? 1 : 0); break;
      case 'NE': st.push(pop() !== pop() ? 1 : 0); break;
      case 'JZ': if (pop() === 0) i = at.get(o.p) - 1; break;
      case 'JMP': i = at.get(o.p) - 1; break;
      case 'CALL': ret.push(i); i = at.get(o.p) - 1; break;                          // subroutine (S_OPCODE_SUBROUTINE); END returns to the caller
      case 'END': if (ret.length) { i = ret.pop(); break; } return fields[4];
      case 'EXEC': { const a = pop(), b = pop(), c = pop(); if (!dryRun) exec(o.name, a, b, c); break; }
      default: console.warn('unhandled op', o);
    }
  }
  return fields[4];
}
function exec(name, a, b, c) {   // a = top of stack (first arg), b = next, c = third
  switch (name) {
    case 'ADD_SOUND': case 'ADD_SOUND2': sfxId(a, vmScene || mainScene()); if (a === 14) keysUntil = performance.now() + keysDuration(); break;
    case 'CHECK_SOUND': fields[5] = (a === 21 && performance.now() < keysUntil) ? 1 : 0; break;              // method 66: is sound desc 21 (keys) still playing?
    case 'CHECK_DROPPED_DESC': fields[4] = (charRoom(a) === b) ? 1 : 0; break;               // checkRoomNumber(hotspot, room): is Diermot in that room?
    case 'KILL_PLAYER': {                                                                          // the Weregate closed with Goewin inside and Diermot outside (script 10143): the end of the game
      caught = true; skRun++; PLAYER.path = []; PLAYER.onArrive = null; stopLoops();
      setTimeout(() => deathChoice(anyString(2501), 5), 3000);
      break; }
    case 'SETUP_PIG_FIGHT': break;                                                                  // the fight itself is started by fight.js when the room is entered
    case 'DEACTIVATE_HOTSPOT_SET': break;
    case 'SET_ACTION_SUPPORT_DATA': if (a === 1007 && b === 7 && typeof goewinCave === 'function') goewinCave(); else if (a === 1002 && skorlJump) skorlJump(b); else if (typeof NPCS !== 'undefined' && NPCS[a] && WORLD) { const id = WORLD.char_offsets[b]; if (id !== undefined) startNpc(NPCS[a], id >> 10, id & 0x3ff); } break;                      // switch the Skorl to another schedule (charOffsets[index])
    case 'START_SPEAKING': say_(str(c), a === 1002 ? 'Skorl' : undefined); break;                       // room entry: ambience (desc 19) / distant fire (room 4, desc 21)
    case 'DISPLAY_DIALOG': if (a >= 394 && a <= 399 && typeof diaryPage === 'function') diaryPage(a - 1); else say_(str(a)); break;
    case 'SET_CHAR_SPEAKING_TO_ITSELF': if (typeof NPCS !== 'undefined' && NPCS[a]) { if (NPCS[a].roomNo === PLAYER.roomNo && !remote) say_(anyString(b) ?? str(b), NPCS[a].name, undefined, undefined, { speaker: NPCS[a] }); }          // townspeople muttering to themselves: only heard in their own room
    else if (a !== 1002 || skorlHeard()) say_(str(b), a === 1002 ? 'Skorl' : typeof nameOf === 'function' ? nameOf(a) : undefined); if (a === 1002) skorlPause = 40 * TICK; break;   // converse(NOONE, msg, srcStandStill): he stands still for CONVERSE_COUNTDOWN_SIZE (40) ticks
    case 'DEACTIVATE_HOTSPOT': { const t = hsAny(a); if (t) { t.active = false; if (typeof NPCS !== 'undefined' && NPCS[a]) { NPCS[a].run = (NPCS[a].run || 0) + 1; NPCS[a].path = []; NPCS[a].roomNo = 0; } if (t.owner && typeof dropItem === 'function') dropItem(a); } break; }          // an item deactivated while carried is used up
    case 'SET_HOTSPOT_SCRIPT': if (typeof execWorld === 'function') execWorld(name, a, b, c); break;                                           // entry script re-points the fire's anim script; we load it from the hotspot data already
    case 'ACTIVATE_HOTSPOT': if (a === 1010) {                                                  // the cellar's entry script, the first time Diermot comes in: Minnow sets out from the passage only now (Resources::activateHotspot)
        const m = typeof NPCS !== 'undefined' && NPCS[1010]; if (m) { m.roomNo = m.room; m.active = true; m.px = m.x + m.w / 2; m.py = m.y + m.h; m.path = []; m.onArrive = null; m.hold = 0; startNpc(m, m.sched >> 10, m.sched & 0x3ff); } break; }
      if (a === 1041 || a === 1048) break; /* serf / fire: already handled by the scene setup */ if (a === 1038) { H[0x40e].onUnload = torchLanded; activate(0x40e); break; }
      { const t = typeof hsAny === 'function' ? hsAny(a) : null; if (t && t.sprite && !t.isActor) { t.active = true; t.ctr = 0; t.rx = t.x; t.ry = t.y; t.frame = 0; t.pc = 0; } }          // a hotspot that waits for a script to start it (the cellar Skorl, the wine stream)
      break;   // falling torch
    case 'CHECK_CELL_DOOR': case 'CHECK_CELL_DOOR2': if (!DOOR.closed && fields[10] !== 0) sfxId(21); break;    // Script::checkCellDoor: door open + burning cell -> sound 0x15 (the distant fire)
    case 'IS_SKORL_IN_CELL': fields[5] = (SKORL.active && SKORL.roomNo === 1) ? 0 : 1; break;     // Script::isSkorlInCell: GENERAL = 0 while he is in the cell
    case 'IS_DOOR_BLOCKED': fields[5] = doorClosed() ? 1 : 0; break;        // Script::getDoorBlocked -> GENERAL = join.blocked
    case 'REMOTE_ROOM_VIEW_SETUP': pendingRemote = -1; break;      // the script may still change NEW_ROOM_NUMBER (the grille script turns 4 into 1)     // game.cpp then switches rooms (NEW_ROOM_NUMBER) with the player frozen
    default: if (typeof execWorld === 'function' && execWorld(name, a, b, c)) break; console.log('VM: unimplemented method', name, a, b);
  }
}
const clean = t => t.replace(/^text \d+: (['"])(.*)\1$/s, (m, q, x) => x.replace(/\\'/g, "'").replace(/\\"/g, '"'));
const msgText = id => clean(room.results[id] || '');
const dsfx = n => sfx(n, roomScene(1));                                  // door/Skorl sounds belong to the game, not the room you stand in
function openDoor(by) { if (!doorClosed()) return; dsfx('doorOpen'); dsfx('doorSqueak'); DOOR.closed = false; }
function closeDoor() { DOOR.closed = true; dsfx('doorSqueak'); setTimeout(() => dsfx('doorClose'), 3 * TICK); }   // DOS roomExitAnimHandler: the close sound plays on reaching the closed frame (3 ticks later)
function doorBlockedBySomeone(self, h) { const [x0, , x1, y1] = h.rect; return actors().some(a => a !== self && a.active && a.roomNo === ROOM && Math.abs(a.px - (x0 + x1) / 2) < 18 && Math.abs(a.py - y1) < 20); }   // Hotspot::doorCloseCheck skips the one closing
function doDoor(v, h) {              // Hotspot::doOpen / doClose for the cell door (exit join 0x2711/0x2712)
  const act = h.actions && h.actions[v];
  if (v === 'OPEN') {
    if (!doorClosed()) { say_(msgText(4)); return; }                         // already open
    const r = runScript(act.script);                                          // state==1 -> locked (result 6)
    if (r > 1) { say_(msgText(r)); return; }
    if (r === 0) openDoor();
  } else if (v === 'CLOSE') {
    if (doorClosed()) return;
    if (doorBlockedBySomeone(PLAYER, h)) { say_(msgText(2)); return; }               // jammed: someone in the way
    closeDoor();
  }
}
// falling torch lands on the straw (HotspotTickHandlers::droppingTorchAnimHandler): fire starts, rat flees, Skorl comes to investigate
function torchLanded() {
  sfx('fire'); activate(0x418);
  activate(0x41c);                                 // the Skorl notices only at his next doorway check (script 0x1d0b)
}

// ---------------- the Skorl: NPC schedule interpreter (hotspot 0x3ea; schedule sets 22/8/10 from resource 0x3f06) ----------------
// Timings measured from ScummVM running the original data (tools notes/formats.md): keys at +4.2s, door open +12.8s, in doorway ~2.4s, patrol cycle ~45.6s.
let filmOn = false, cine = null, busy = false, caught = false, killed = false, pendingRemote = 0, remote = null, skRun = 0, keysUntil = 0;
const TICKS = n => n * TICK;
const keysDuration = () => { const a = sfxEls['m1:keys']; return a && isFinite(a.duration) ? a.duration * 1000 : 5500; };   // MIDI 21 is 5.5 s long
const SK = () => SKORL;
const DOORWAY = [93, 160];                              // feet position of the Skorl standing in the open doorway (measured: top-left (77,120))
const WALK_SPECIAL = { 999: DOORWAY };                  // characterWalkingCheck special ids (999 = doorway standing spot)
const sk_sleep = async (ms, my) => { await sleep(ms); return skRun === my; };
async function skorlWalk(x, y, my) { const a = SK(); await walkTo(a, x, y); return skRun === my; }
function intersects(a, b) { return Math.abs(a.px - b.px) <= 36 && Math.abs(a.py - b.py) < 12; }   // Support::charactersIntersecting (widthCopy 32 + 4, yCorrection 8)
const skorlHeard = () => PLAYER.roomNo === SK().roomNo || (remote && remote.n === SK().roomNo);      // only audible in the room he is in, or when watching that room (the grille / the crack)
function skorlSpeak(id) { if (skorlHeard()) say_(str(id), 'Skorl'); }
function charOffsetEntry(idx) { const id = R1.room.skorl.char_offsets[idx]; return { set: id >> 10, i: id & 0x3ff }; }
function startSkorl() {
  if (fields[82] === 1) return;                          // Diermot is out in the town: the cell Skorl's patrol is over                                 // (re)start the schedule from the beginning (game start: set 22, instruction 0)
  const my = ++skRun; SK().active = false; SK().path = []; SK().onArrive = null; fields[11] = 0;
  sleep(4100).then(() => { if (skRun === my) skorlLoop(my, 22, 0); });      // he starts in room 3 and needs ~4.1 s to reach room 2 (measured)
}
async function skorlLoop(my, setNo, i) {
  const sets = R1.room.skorl.sets, A = SK();
  let jump = null;                                      // set by SET_ACTION_SUPPORT_DATA (script) to switch schedule
  skorlJump = (idx) => { jump = charOffsetEntry(idx); };
  while (skRun === my) {
    const step = sets[setNo][i]; if (!step) return;
    const [act, p] = step; i++;
    switch (act) {
      case 'SET_ROOM_AND_OFFSET':
        if (p[0] === 1) await skorlEnter(my);
        else {
          if (A.active && A.roomNo === 1 && p[0] === 2) { if (!await skorlLeaveCell(my)) return; }                         // walks to the door; a bolted door keeps him in
          else if (A.active && p[0] === 2) await sk_sleep(600, my);
          A.active = false; A.path = [];
        }
        break;
      case 'EXEC_SCRIPT': skorlPause = 0; runScript(String(p[0]), R1.room, 1002); if (skorlPause) { const t = skorlPause; skorlPause = 0; if (!await sk_sleep(t, my)) return; } break;
      case 'RESET_PAUSED_LIST': if (!await sk_sleep(1600, my)) return; break;                          // CHARMODE_HESITATE: IDLE_COUNTDOWN_SIZE+1 = 16 ticks (+ handler overhead; measured ~1.6 s in the original)
      case 'SUPPORT_OFFSET_COND': {                                                                  // run script; nonzero result -> jump to entry p[1] (local)
        const r = runScript(String(p[0]), R1.room, 1002); if (r !== 0) i = p[1]; break; }
      case 'WALKING_CHECK': {
        const id = p[0]; let tx, ty;
        if (WALK_SPECIAL[id]) [tx, ty] = WALK_SPECIAL[id];
        else if (id === 0x3e8) {
          if (PLAYER.roomNo !== A.roomNo) {                                                          // Diermot slipped out: the Skorl heads for the door (bolted -> he is locked in) and hunts him
            if (A.active && A.roomNo === 1) { if (!await skorlLeaveCell(my)) return; await huntPlayer(my); } return;
          }
          tx = PLAYER.px; ty = PLAYER.py; }
        else { const h = R1.H[id]; const w = h && h.walk_to; if (!w) break; tx = w[0]; ty = w[1] - 8; }
        if (A.active && !await skorlWalk(tx, ty, my)) return; break; }
      case 'SET_RAND_DEST': {
        const b = R1.room.walk_bounds; let x, y;
        for (let t = 0; t < 20; t++) { x = b.x[0] + Math.random() * (b.x[1] - b.x[0]); y = b.y[0] - 8 + Math.random() * (b.y[1] - b.y[0]); if (!blocked(Math.floor(x / 8), Math.floor((y - 1) / 8), R1)) break; }
        if (A.active && !await skorlWalk(x, y, my)) return; break; }
      case 'START_TALKING': skorlSpeak(p[0]); break;
      case 'CLOSE': skorlCloseDoor(); break;
      case 'SET_SUPPORT_OFFSET': { const t = p[0]; if (t >> 10) { setNo = String(t >> 10); i = t & 0x3ff; } else i = t; break; }
      default: console.log('skorl: unhandled', act, p);
    }
    if (jump) { setNo = String(jump.set); i = jump.i; jump = null; }
    // offstage patrol (set 22, instructions 14-22: random dest, rooms 4/3, rack...): measured ~31.8 s between the bolt sound and the next keys
    if (act === 'EXEC_SCRIPT' && setNo === 22 && i === 14) {
      const t0 = performance.now(), pad = async ms => {                                // waits out the rest of the offstage patrol, but the moment Diermot is outside the cell (door unbolted) he goes after him
        while (performance.now() - t0 < ms && !outsideCell()) if (!await sk_sleep(300, my)) return false;
        return skRun === my; };
      if (outsideCell()) { await huntPlayer(my); return; }                               // step 1 (just out of the cell): Diermot isn't in room 1 -> hunt him
      if (!await roomLeg(my, 2, [85, 160], 'rand', [200, 160], 600)) return;              // set 22 steps 10-15: out of the cell into room 2, random destination
      if (outsideCell()) { await huntPlayer(my); return; }
      if (!await pad(12600)) return; if (outsideCell()) { await huntPlayer(my); return; }                                                     // he reaches the torture room ~12.6 s after the bolt
      if (!await rackEpisode(my)) return;
      if (outsideCell()) { await huntPlayer(my); return; }
      if (!await roomLeg(my, 3, [290, 159], 'rand', [65, 159], 0)) return;               // steps 19-21: room 3, random destination, then on towards room 2
      if (outsideCell()) { await huntPlayer(my); return; }
      if (!await pad(31800)) return; if (outsideCell()) { await huntPlayer(my); return; } i = 22;
    }
  }
}
// Leaving the cell: he walks to the doorway; a closed door is opened by him unless the player bolted it from outside (then he is locked in and paces about until it is unbolted)
const LOCKED_IN = [140, 151, 155];                         // three of the original Skorl lines: the game has no dedicated locked-in speech
let lockedLine = 0;
async function skorlLeaveCell(my) {
  const A = SK();
  if (!await graceWait(my)) return false;
  if (!await skorlWalk(DOORWAY[0], DOORWAY[1], my)) return false;
  if (doorClosed() && fields[9] === 1) {
    while (doorClosed() && fields[9] === 1) {
      const b = R1.room.walk_bounds; let x, y; for (let t = 0; t < 20; t++) { x = b.x[0] + 10 + Math.random() * (b.x[1] - b.x[0] - 10); y = b.y[0] - 8 + Math.random() * (b.y[1] - b.y[0]); if (!blocked(Math.floor(x / 8), Math.floor((y - 1) / 8), R1)) break; }
      if (!await sk_sleep(1500, my)) return false;
      skorlSpeak(LOCKED_IN[lockedLine++ % LOCKED_IN.length]);                                                                      // locked in: he rants (heard in the cell or through the grille only)
      if (!await skorlWalk(x, y, my)) return false;
      if (!await skorlWalk(DOORWAY[0], DOORWAY[1], my)) return false;
    }
  }
  if (doorClosed()) { fields[9] = 0; openDoor(); if (!await sk_sleep(900, my)) return false; }
  return await sk_sleep(600, my);
}
// The player is outside the cell when the Skorl comes out (script 0x1d58 -> schedule 9: MOVE_CHAR_TO_PLAYER + WALKING_CHECK to Diermot): he turns hostile and hunts him through the rooms
const ROOM_LINKS = { 1: [2], 2: [1, 3], 3: [2, 4], 4: [3] };
const nextRoomToward = (from, to) => { const q = [[from, null]], seen = new Set([from]); for (let i = 0; i < q.length; i++) { const [r, first] = q[i]; if (r === to) return first; for (const n of ROOM_LINKS[r]) if (!seen.has(n)) { seen.add(n); q.push([n, first ?? n]); } } return null; };
function placeAtEntry(n, fromRoom) {
  const A = SK(), R = ROOMS[n], ew = R.room.exit_walk && R.room.exit_walk[String(fromRoom)];
  const [x, y] = snapToFloor(R, ...(ew ? [ew[0] + 16, ew[1] + 40] : [160, 150]));
  A.roomNo = n; A.active = true; A.px = x; A.py = y; A.path = []; A.frame = A.dirFrame = A.start_frames.down;
}
async function huntPlayer(my) {
  const A = SK(); if (!await graceWait(my)) return; fields[11] = 1;
  if (A.active && A.roomNo === 1 && !await skorlLeaveCell(my)) return;                  // he is in the cell: a bolted door keeps him in (pacing) until it is unbolted
  if (!A.active || A.roomNo === 1) placeAtEntry(2, 1);
  while (skRun === my && !caught) {
    if (PLAYER.roomNo !== A.roomNo) {
      const nx = nextRoomToward(A.roomNo, PLAYER.roomNo); if (nx === null) { await sleep(500); continue; }
      if ((A.roomNo === 1 || nx === 1) && doorClosed()) {                    // the cell door: he opens it unless it is bolted
        if (fields[9] === 1) { if (!await sk_sleep(1000, my)) return; continue; }
        fields[9] = 0; openDoor();
      }
      const from = A.roomNo; A.active = false; if (!await sk_sleep(2500, my)) return; placeAtEntry(nx, from); continue;     // walking to the next room takes him a few seconds
    }
    A.path = findPath(A.px, A.py, PLAYER.px, PLAYER.py, ROOMS[A.roomNo]); A.wi = 0; A.onArrive = null;
    if (!await sk_sleep(300, my)) return;
  }
}
const outsideCell = () => PLAYER.roomNo !== 1;
// A game loaded with the cell door shut and bolted: the Skorl is still locked inside, pacing and ranting, until the door is unbolted (then he hunts as usual)
function restoreLockedSkorl() {
  if (ROOM === 1) { startSkorl(); return; }              // saved in the cell: it is Diermot who is locked in; the Skorl begins his ordinary rounds again
  if (fields[82] === 1 || !(DOOR.closed && fields[9] === 1)) return;
  const A = SK(), my = skRun, [x, y] = snapToFloor(R1, 140, 158);
  A.roomNo = 1; A.active = true; A.px = x; A.py = y; A.path = []; A.onArrive = null; A.frame = A.dirFrame = A.start_frames.down;
  huntPlayer(my);
}
let leftCellAt = -1e9; const GRACE_MS = 12000;                  // time after Diermot leaves room 1 before the Skorl comes out (enough to walk to the door, close it and lock it)
async function graceWait(my) {                         // Diermot gets extra time after leaving the cell to close and lock the door before the Skorl follows
  const left = () => GRACE_MS - (performance.now() - leftCellAt) * SPEED;
  while (outsideCell() && left() > 0 && skRun === my) await sleep(Math.min(300, left()));
  return skRun === my;
}
async function roomLeg(my, n, start, via, end, delay) {   // the Skorl crosses room n (visible if the player is there): enters at start, wanders to a random spot, leaves towards end
  const R = ROOMS[n], A = SK(); if (!R) return true;
  if (delay && !await sk_sleep(delay, my)) return false;
  A.roomNo = n; A.active = true; A.px = start[0]; A.py = start[1]; A.path = []; A.frame = A.dirFrame = A.start_frames[start[0] < end[0] ? 'right' : 'left'];
  if (via === 'rand') {
    const b = R.room.walk_bounds; let x, y;
    for (let t = 0; t < 20; t++) { x = b.x[0] + Math.random() * (b.x[1] - b.x[0]); y = b.y[0] - 8 + Math.random() * (b.y[1] - b.y[0]); if (!blocked(Math.floor(x / 8), Math.floor((y - 1) / 8), R)) break; }
    await walkTo(A, x, y); if (skRun !== my) return false;
    if (!await sk_sleep(1200, my)) return false;
  }
  await walkTo(A, end[0], end[1]); if (skRun !== my) return false;
  A.active = false; A.roomNo = 0; A.path = []; return true;
}
const speak4 = (id, who) => { if (remote && remote.n === 4) say_(ROOMS[4].room.strings[id] ?? '', who); };       // speech is only heard while you watch room 4
async function rackEpisode(my) {            // schedule 22 steps 16-17: SET_ROOM_AND_OFFSET(4) + OPERATE 0x410. Timings from the ScummVM log: arrives +3.2 s, serf script ~7 s, leaves ~3.5 s later
  const R4 = ROOMS[4]; if (!R4) return true;
  const A = SK(), serf = R4.H[0x411];
  if (!serf.active || serf.freed) return true;                                           // the serf has been freed: nobody left on the rack to operate
  A.roomNo = 4; A.active = true; A.px = 209; A.py = 148; A.frame = 33; A.dirFrame = A.start_frames.left; A.path = [];          // he comes through the door in the back wall (hidden by the crack frame) and walks down onto the floor
  // route through the gap below the bench's right end (cells 16-18 of row 19) so, seen through the crack, he walks in across the floor from the bottom of the opening instead of appearing at the side wall
  await walkTo(A, 150, 166); if (skRun !== my) return false;
  await walkTo(A, 140, 158); if (skRun !== my) return false;
  await walkTo(A, 125, 152); if (skRun !== my) return false;                              // the rack's left end (original top-left (109,112))
  A.frame = A.dirFrame;
  fields[16] = 1;                                                                           // rack OPERATE script 0x70a: field 16 = 1, serf's action counter = 1 -> RACK_SERF_SCRIPT_ID_1
  serf.anim_ops = serf.rack_ops1; serf.pc = 0; serf.ctr = 0; serf.keepActive = true; serf.onUnload = () => { serf.anim_ops = null; serf.frame = 0; };
  speak4(151, 'Skorl'); setTimeout(() => speak4(150, 'Serf'), 2200);                         // START_SPEAKING(1002 -> serf, 151) then SET_TALKING(serf, 150)
  if (!await sk_sleep(6500, my)) return false;
  await walkTo(A, 140, 158); if (skRun !== my) return false;                              // leaves by the way he came, down through the gap and off along the floor (the frame's lower edge hides him)
  await walkTo(A, 150, 166); if (skRun !== my) return false;
  await walkTo(A, 209, 148); if (skRun !== my) return false;                              // back out through the door
  A.active = false; A.roomNo = 0; A.path = []; return true;
}
let skorlJump = null, skorlPause = 0;
async function skorlEnter(my) {                         // door opens (script 0x286 as Skorl: unbolt + open), then he steps into the doorway
  const A = SK();
  if (!await sk_sleep(2500, my)) return;                // walking to the door in room 2
  fields[9] = 0; if (doorClosed()) { dsfx('doorOpen'); dsfx('doorSqueak'); DOOR.closed = false; }
  if (!await sk_sleep(900, my)) return;
  A.active = true; A.roomNo = 1; A.px = DOORWAY[0] - 8; A.py = DOORWAY[1]; A.frame = 32; A.dirFrame = 32; A.path = [];
  await walkTo(A, DOORWAY[0], DOORWAY[1]);
}
function skorlCloseDoor() {                             // CLOSE 0x2712 as Skorl -> script 0x2b7: CELL_DOOR_STATE=1; door close sound
  fields[9] = 1; if (!doorClosed()) { DOOR.closed = true; dsfx('doorSqueak'); setTimeout(() => dsfx('doorClose'), 3 * TICK); }
}
function catchCheck() {                                 // jailorAnimHandler: hostile (field 11) Skorl overlapping Diermot -> GS_CAUGHT
  const sk = SK(), p = PLAYER;
  if (!fields[11] || !sk.active || caught || cine || sk.roomNo !== p.roomNo) return;
  if (intersects(sk, p)) { caught = true; skRun++; sk.path = []; p.path = []; p.onArrive = null; playCatch(); }
}
// The catch cinematic (AnimationSequence 0x4061, palette 0x4060): 25 full-screen images, 100 ms each, sound 41 at frame 12.
// Mods: manifest.catch = {"frames": "catch/frame_%03d.png"} (any resolution, same framing) replaces the originals.
async function playCatch() {
  killed = true; closeVerbMenu(); clearBoxes(); $('talk').style.display = 'none'; { const hl = $('hoverLabel'); if (hl) hl.textContent = ''; }
  stopLoops(); const n = 25, pat = mod.catch && mod.catch.frames;
  const imgsC = [];
  for (let i = 0; i < n; i++) { const m = pat ? await loadImg(M + pat.replace('%03d', String(i).padStart(3, '0'))) : null; imgsC.push(m ? { img: m, mod: true } : { img: await loadImg(`assets/catch/frame_${String(i).padStart(3, '0')}.png`), mod: false }); }
  for (let i = 0; i < n; i++) { cine = imgsC[i]; if (i === 12) sfx('catch', mainScene()); await sleep(100); }
  deathChoice('The Skorl has killed Diermot.', 3);
}
// The end of the game: Restart or Load, as the original's Restart/Restore dialog. With nothing saved there is nothing to choose, so the game starts again by itself (as the original does).
function deathChoice(text, secs) {
  if ($('deathAsk')) return;
  const again = () => { if (window.__noReload) return; skipIntroNext(); location.reload(); }, saves = savesList().length;
  const ask = document.createElement('div'); ask.id = 'deathAsk'; const t = document.createElement('div'); t.textContent = saves ? text : `${text} The game restarts in ${secs} seconds...`; ask.appendChild(t);
  if (saves) {
    const row = document.createElement('div'); row.className = 'row';
    for (const [label, f] of [['Restart', again], ['Load a saved game', () => openLoadMenu()]]) { const b = document.createElement('button'); b.textContent = label; b.onclick = f; row.appendChild(b); }
    ask.appendChild(row);
  } else setTimeout(again, secs * 1000);
  if (!cine) { ask.style.top = '4%'; ask.style.bottom = 'auto'; }                       // the Weregate ending: its closing words are at the bottom of the picture
  cv.parentNode.appendChild(ask);
}

// startup script 0x23fc -> ADD_DELAYED_SCRIPT 0x2ac7 (20 s): dungeon area (AREA_FLAG 0) plays a random sound desc 44..50, then reschedules itself in 60..200 s
const mainScene = () => roomScene(ROOM);
function randomNoise() {
  if (!ROOMS[1]) { noiseTimer = setTimeout(randomNoise, 5000); return; }                  // still on the title / intro: no room is loaded yet
  if (fields[82] === 0) { const d = 44 + Math.floor(Math.random() * 7); sfx('random' + d, roomScene(1)); }
  noiseTimer = setTimeout(randomNoise, (60 + Math.random() * 140) * 1000);
}
let noiseTimer = setTimeout(randomNoise, 21000);                       // 20 s delay counted in 80 ms frames that really take ~82.5 ms (measured in ScummVM: first noise at +21.0 s)
window.__noise = () => { clearTimeout(noiseTimer); randomNoise(); };
function enterRoomSounds() {                      // Room::setRoomNumber: run the room's entry script (ADD_SOUND2 19 -> ambience)
  const sc = curScene(), e = sc.room.entry; vmScene = sc; if (e) runScript(String(parseInt(e, 16)), sc.room); vmScene = null;
}

// ---------------- remote room view (look through the crack): another room is shown with the player frozen; click to return ----------------
async function enterRemote(n) {
  const R = await loadRoom(n);
  const sc = { n, room: R.room, mod: R.mod, H: R.H, layers: [...R.layers, ...R.overlay], imgs: R.imgs };
  savedLoops = stopLoops(); remote = sc; hover = null; { const hl = $('hoverLabel'); if (hl) hl.textContent = ''; } enterRoomSounds();
  if (n === 4) runScript('1478', R.room, 1000);                                  // script 0x5c6 as Diermot: the first time you watch, the serf pleads (string 152)
}
let savedLoops = [];
function exitRemote() { stopLoops(); remote = null; restoreLoops(savedLoops.filter(id => id[0] === 'm')); enterRoomSounds(); }
// ---------------- layered rendering (Room::update): bg + all foreground layers baked into one base image; sprites drawn layer 3, then layer 1 by feet y, then layer 2;
// each sprite is re-covered by a foreground layer only in columns where that layer has content at the sprite's feet row (Room::addLayers / addCell) ----------------
function cellOf(rm, name, cx, cy) { const rows = rm.layer_occ && rm.layer_occ[name]; return rows && cy >= 0 && cy < 24 && cx >= 0 && cx < 40 ? rows[cy][cx] : '0'; }
function addLayers(rm, layers, x, y, w, hgt) {
  const cell = (l, cx, cy) => { const c = l.cover; return c && cx < c[0] && cy >= c[1] && cy <= c[2] ? '1' : cellOf(rm, l.name, cx, cy); };          // `cover` in a painted room's manifest: [columns, first row, last row] at the left edge that always hide people (the original leaves a strip there open)
  const fgs = layers.slice(1); if (!fgs.length) return;
  const xs = Math.floor(x / 8), xe = Math.floor((x + w) / 8), ys = Math.floor(y / 8), ye = Math.floor((y + hgt - 1) / 8);
  if (ye < 0 || xs + (xe - xs) < 0) return;
  for (let cx = Math.max(0, xs); cx <= xe && cx < 40; cx++) {
    let li = 0; while (li < fgs.length && cell(fgs[li], cx, ye) === '0') li++;           // first foreground layer occupying the feet-row cell ('2' = extension counts)
    if (li === fgs.length) continue;
    for (let cy = ye, n = 0; n < ye - ys + 1 && cy >= 0; cy--, n++) {
      let l = li; while (l < fgs.length && cell(fgs[l], cx, cy) !== '1') l++;             // addCell: first layer (from li up) with real pixels in this cell
      if (l === fgs.length || !fgs[l].img) continue;
      const k = fgs[l].img.width / LW; ctx.imageSmoothingEnabled = !!fgs[l].mod;
      ctx.drawImage(fgs[l].img, cx * 8 * k, cy * 8 * k, 8 * k, 8 * k, cx * 8 * S, cy * 8 * S, 8 * S, 8 * S);
    }
  }
}
// Stage effects of a repainted room: `glow` = torchlight added on top, flickering (stronger while the straw burns); shadows = a soft shadow under everyone's feet
function roomFx(rm) { const R = Object.values(ROOMS).find(q => q.room === rm); return (R && R.mod && R.mod.fx) || {}; }
function drawGlow(rm, fx) {
  if (!fx.glow) return; const on = id => { const h = rm.hotspots.find(q => q.id === id); return h && h.active; }, t = performance.now() / 1000, burn = on(1048);
  const lamp = fx.lamps.some(on), a = (burn ? .95 : lamp ? .55 : 0) + (burn ? .30 : .20) * (Math.sin(t * 9.1) * .4 + Math.sin(t * 15.7 + 1) * .3 + Math.sin(t * 4.3 + 2) * .3); if (!burn && !lamp) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.max(0, Math.min(1, a)); ctx.imageSmoothingEnabled = true; ctx.drawImage(fx.glow, 0, 0, cv.width, cv.height); ctx.restore();
}
// Painted rooms: a figure takes its light from the room's torches and fires (manifest `light`: ambient + [x, y, radius, strength]) - darker in the corners, brighter and warmer on the side that faces a flame.
let litCv = null;
function litFigure(img, sx, sy, sw, sh, light, cx, cy, w) {
  if (!litCv) litCv = document.createElement('canvas'); if (litCv.width !== sw || litCv.height !== sh) { litCv.width = sw; litCv.height = sh; }
  const x = litCv.getContext('2d'); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, sw, sh); x.drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh); x.globalCompositeOperation = 'source-atop';
  const at = px => { let e = light.ambient, warm = 0; for (const [lx, ly, r, k] of light.lights) { const dx = lx - cx, d = Math.hypot(dx, ly - cy), q = k / (1 + (d / r) ** 2 * 2.2), side = Math.max(-1, Math.min(1, dx / (w * .8))) * (px * 2 - 1); e += q * (1 + .45 * side); warm += q * Math.max(0, .35 + .65 * side) / (1 + (d / 40) ** 2); } return [Math.min(1, e), Math.min(.22, warm * .22)]; };
  const g = x.createLinearGradient(0, 0, sw, 0), h = x.createLinearGradient(0, 0, sw, 0); for (const px of [.15, .5, .85]) { const [e, m] = at(px); g.addColorStop(px, `rgba(9,6,8,${(1 - e).toFixed(3)})`); h.addColorStop(px, `rgba(255,132,40,${m.toFixed(3)})`); }
  x.fillStyle = h; x.fillRect(0, 0, sw, sh); x.fillStyle = g; x.fillRect(0, 0, sw, sh); return litCv;
}
function footShadow(x, y) {
  ctx.save(); ctx.translate(x * S, y * S); ctx.scale(1, .27); const r = 13 * S, g = ctx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, 'rgba(6,4,12,.62)'); g.addColorStop(.55, 'rgba(6,4,12,.34)'); g.addColorStop(1, 'rgba(6,4,12,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.restore();
}
function renderScene(rm, layers, sprImgs, include, pos) {          // pos(h) -> [x, y] top-left in logical px
  ctx.clearRect(0, 0, cv.width, cv.height);
  for (const l of layers) if (l && l.img) { ctx.imageSmoothingEnabled = !!l.mod; ctx.drawImage(l.img, 0, 0, cv.width, cv.height); }     // blockMerge: foreground layers are part of the base image
  const fx = roomFx(rm), all = rm.hotspots.filter(h => h.sprite && h.active && include(h));
  const hc = h => h.hcopy ?? h.h;                                  // heightCopy: the sprite's reference height for depth sorting and layer occlusion (wall torches 47, the serf 30, ...)
  const bottom = h => { const [, y] = pos(h); return y + hc(h); };
  const order = [...all.filter(h => h.layer === 3 || h.layer === undefined && !h.isActor), ...all.filter(h => (h.layer === 1 || h.isActor) && h.layer !== 3).sort((a, b) => bottom(a) - bottom(b)), ...all.filter(h => h.layer === 2)];
  for (const h of [...new Set(order)]) {
    const p = sprImgs[h.id]; if (!p || !p.img) continue;
    const fw = p.img.width / h.frames, f = Math.min(h.frame, h.frames - 1), [x, y] = pos(h);
    if (fx.shadows && h.isActor) footShadow(x + h.w / 2 - 1, y + h.h - 1.5);
    ctx.imageSmoothingEnabled = !!p.mod;
    if (h.freed && h.frame >= 3 && typeof FREED_IMG !== 'undefined' && FREED_IMG && h.vw) { const k = FREED_IMG.img.width / 240; ctx.imageSmoothingEnabled = !!FREED_IMG.mod; ctx.drawImage(FREED_IMG.img, (h.frame - 3) * 48 * k, 0, h.vw * k, h.vh * k, x * S, y * S, h.vw * S, h.vh * S); }   // freed serf: frames 3-7 have their own sizes
    else if (h.useAlt && h.altImg) { const k = h.altImg.img.width / (32 * h.alt_frames); ctx.imageSmoothingEnabled = !!h.altImg.mod; ctx.drawImage(h.altImg.img, h.frame * 32 * k, 0, 32 * k, h.altImg.img.height, x * S, y * S, 32 * S, h.h * S); }      // Ewan's wider alternate routine
    else if (h.isActor && p.mod && fx.light) ctx.drawImage(litFigure(p.img, f * fw, 0, fw, p.img.height, fx.light, x + h.w / 2, y + h.h * .4, h.w), 0, 0, fw, p.img.height, x * S, y * S, h.w * S, h.h * S);
    else { const [bx, by, bw, bh] = p.box || [0, 0, h.w, h.h]; ctx.drawImage(p.img, f * fw, 0, fw, p.img.height, (x + bx) * S, (y + by) * S, bw * S, bh * S); }
    if (h.layer !== 2 && !window.__noAdd) addLayers(rm, layers, x, y, h.w, hc(h));
  }
  drawGlow(rm, fx);
}
function drawRemote() {
  const sc = remote;
  renderScene(sc.room, sc.layers, sc.imgs, h => !h.isActor || h.roomNo === sc.n, h => h.isActor ? [h.px - h.w / 2, h.py - h.h] : [h.rx, h.ry]);
  const ov = sc.layers[sc.layers.length - 1];                                  // the crack frame is the topmost layer: redraw it so nothing (the Skorl on the floor beyond the window) shows outside the opening
  if (ov && ov.img && sc.layers.length > sc.room.num_layers) { ctx.imageSmoothingEnabled = !!ov.mod; ctx.drawImage(ov.img, 0, 0, cv.width, cv.height); }
}

// Arrival spots: the exit records place Diermot at a spot that, in rooms 2-4, lies below the painted floor (in the black band under the picture, in a part of the path grid
// that isn't connected to the floor). Snap him to the nearest cell of the walkable floor: the cells reachable from the room's exit walk-to points.
function snapToFloor(R, px, py) {
  const seeds = Object.values(R.room.exit_walk || {}).map(e => [e[0] + 16, e[1] + 40]).map(([x, y]) => [Math.floor(x / 8), Math.floor((y - 1) / 8)]).filter(([x, y]) => !blockedIn(R, x, y));
  if (R.n === 45 || R.n === 46) for (const ex of R.room.exits || []) if (ex.new_room) {                       // an exit's own spot counts as walkable too: a room with two levels (balcony and floor) has an exit on each
    const cx = Math.max(0, Math.min(39, Math.floor(((ex.x[0] + ex.x[1]) / 2) / 8))), cy = Math.max(0, Math.min(23, Math.floor((((ex.y[0] + ex.y[1]) / 2) - 8) / 8)));
    if (!blockedIn(R, cx, cy)) seeds.push([cx, cy]);
  }
  const wb = R.room.walk_bounds;                                                 // the walk bounds' centre is on the floor too (rooms whose exit walk-to points lie on a separate patch)
  if (wb) { const c = [Math.floor((wb.x[0] + wb.x[1]) / 16), Math.floor((((wb.y[0] + wb.y[1]) >> 1) - 9) / 8)]; if (!blockedIn(R, c[0], c[1])) seeds.push(c); }
  if (!seeds.length) return [px, py];
  const seen = new Set(seeds.map(([x, y]) => y * 40 + x)), q = seeds.slice();
  const steps = DIAG_ROOMS.has(R.n) ? [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]] : [[1, 0], [-1, 0], [0, 1], [0, -1]];           // (the castle's diagonal staircases join the balcony and the floor)
  for (let i = 0; i < q.length; i++) { const [x, y] = q[i]; for (const [dx, dy] of steps) { const nx = x + dx, ny = y + dy, k = ny * 40 + nx; if (nx >= 0 && nx < 40 && ny >= 0 && ny < 24 && !seen.has(k) && !blockedIn(R, nx, ny)) { seen.add(k); q.push([nx, ny]); } } }
  if (seen.has(Math.floor((py - 1) / 8) * 40 + Math.floor(px / 8))) return [px, py];            // already standing on the floor: keep the original arrival spot
  let best = null, bd = 1e9;
  for (const [x, y] of q) { const cx = x * 8 + 4, cy = y * 8 + 7, d = Math.hypot(cx - px, (cy - py) * 1.5); if (d < bd) { bd = d; best = [cx, cy]; } }
  return best || [px, py];
}
// ---------------- leaving a room: exits (RoomExitResource), room change with fade ----------------
const feetInExit = (e, x, y) => {                       // standing at the screen edge counts as being inside an exit rectangle that lies beyond that edge (the character's centre can pass the 320 px grid)
  let xx = x, yy = y + 4;
  if (e.x[0] >= 312 && x >= 308) xx = e.x[0]; else if (e.x[1] <= 8 && x <= 12) xx = e.x[1] - 1;
  if (e.y[0] >= 192 && y >= 184) yy = e.y[0];
  return xx >= e.x[0] && xx < e.x[1] && yy >= e.y[0] && yy < e.y[1]; };     // Support::checkRoomChange: point = (centre x, feet y - yCorrection/2) in screen rows = logical feet y + 8 - 4
const exitAt = (x, y) => room.exits.find(e => e.new_room && x >= e.x[0] && x < e.x[1] && y >= e.y[0] - 8 && y < e.y[1]);   // pointer hit-test on the exit rectangle (logical y)
const exitTarget = e => [clampX((e.x[0] + e.x[1]) / 2), clampY((e.y[0] + e.y[1]) / 2 - 4)];                              // a feet position that is inside the rectangle
const exitIsDoor = e => (ROOM === 1 && e.new_room === 2) || (ROOM === 2 && e.new_room === 1);
const exitDoor = e => { if (exitIsDoor(e)) return DOOR; const d = room.hotspots.find(h => h.dj && JOINS[h.dj] && JOINS[h.dj].partnerRoom === e.new_room); if (d) return JOINS[d.dj].state; const x = (room.exit_hotspots || []).find(q => q.dest === e.new_room && q.hotspot && JOINS[q.hotspot]); return x ? JOINS[x.hotspot].state : null; };   // the door (if any) that closes this exit
// Room 1's door: the Skorl stands in the doorway for a few seconds on each look-in, and when the straw is burning (the torch has been pulled down and he has not come yet: TORCH_HIDE = 1) he has to come in
// first. Diermot cannot slip out past him either way; once the Skorl has stepped into the cell he can try to dodge round him and out.
function skorlGuardsDoor() {
  const A = SK(), inDoorway = A.active && A.roomNo === 1 && Math.abs(A.px - DOORWAY[0]) < 30 && Math.abs(A.py - DOORWAY[1]) < 16;
  return inDoorway || fields[10] === 1;
}
const exitOpen = e => { const d = exitDoor(e); if (d && d.closed) return false; return !(ROOM === 1 && exitIsDoor(e) && skorlGuardsDoor()); };
const doorwayBlocked = (x, y) => ROOM === 1 && skorlGuardsDoor() && Math.abs(x - DOORWAY[0]) <= 22 && Math.abs(y - DOORWAY[1]) <= 14;       // the doorway itself is impassable for Diermot while the Skorl is in it (or is yet to come)
let guardNote = 0;
function noteGuard() { if (performance.now() - guardNote < 4000) return; guardNote = performance.now(); say_(SK().active && SK().roomNo === 1 ? 'The Skorl is blocking the doorway!' : 'You cannot get out yet - the Skorl is coming.'); }
// The beast fight is left out, so room 6 (where it happens) is skipped: the red cave (5) leads straight to the dragon's cave (41) and back.
function fixRoomGrid(r, n) {
  if (n === 3 && r.pathgrid) r.pathgrid = r.pathgrid.map((row, y) => y >= 8 && y <= 17 ? '1'.repeat(6) + row.slice(6) : row);      // the data leaves a walkable pocket up the wall beside the left door (under the swords): the arch is entered only at its foot
  if (n === 47 && r.pathgrid) {                                                           // the drawbridge is up: only the doorway ledge on the right can be stood on
    r.pathgrid = r.pathgrid.map((row, y) => y >= 22 && y <= 23 ? '1'.repeat(35) + '0'.repeat(5) : '1'.repeat(40));
    r.walk_bounds = { x: [284, 319], y: [176, 191] };
  }                                                            // room 49's path grid in the data is scrambled (open sky, a checkerboard on the cliff): only the bridge deck is walkable
  if (n !== 49 || !r.pathgrid) return;
  r.pathgrid = r.pathgrid.map((row, y) => y >= 22 && y <= 23 ? '0'.repeat(40) : '1'.repeat(40));
  r.walk_bounds = { x: [8, 312], y: [176, 191] };
  r.exits.push({ x: [304, 326], y: [176, 202], sequence_off: '0xffff', new_room: 46, direction: 0, new_xy: [145 - 21, 62 + 8] });                // the tower door on the right leads back to the dining hall's stairs
  (r.exit_hotspots = r.exit_hotspots || []).push({ hotspot: 0, x: [298, 322], y: [87, 202], cursor: 14, dest: 46 });
  r.exit_walk = Object.assign(r.exit_walk || {}, { 46: [300, 176, 0] });
}
function skipBeastRoom(r, n) {
  const map = n === 5 ? { from: 6, to: 41, xy: [262, 147], dir: 0 } : n === 41 ? { from: 6, to: 5, xy: [178, 132], dir: 64 } : null; if (!map) return;
  for (const x of r.exits || []) if (x.new_room === map.from) { x.new_room = map.to; x.new_xy = map.xy; x.direction = map.dir; }
  for (const q of r.exit_hotspots || []) if (q.dest === map.from) q.dest = map.to;
  if (r.exit_walk && r.exit_walk[String(map.from)]) { r.exit_walk[String(map.to)] = r.exit_walk[String(map.from)]; delete r.exit_walk[String(map.from)]; }
}
const roomExists = async n => { if (ROOMS[n]) return true; try { return (await fetch(`assets/room${n}/room.json`, { method: 'HEAD' })).ok; } catch (e) { return false; } };
const savedRoomLoops = {};
let exitNote = 0;
function checkExit() {                                                       // Game: the player reaching an exit rectangle changes room
  if (busy || caught || cine || remote || !PLAYER.active || PLAYER.roomNo !== ROOM) return;
  const inAny = room.exits.some(e => (e.new_room || scriptExit(e)) && feetInExit(e, PLAYER.px, PLAYER.py));
  if (PLAYER.fresh) { if (!inAny) PLAYER.fresh = false; else return; }               // just arrived inside an exit rectangle (screen-edge exits): walk out of it first, don't bounce straight back
  for (const e of room.exits) if (e.new_room && exitOpen(e) ) {
    if (feetInExit(e, PLAYER.px, PLAYER.py)) { changeRoom(e.new_room, e.new_xy, e.direction); return; }
  }
  for (const e of room.exits) { const se = scriptExit(e); if (se && feetInExit(e, PLAYER.px, PLAYER.py) && (!se.ok || se.ok())) { triggerExit(e); return; } }
  if (ROOM === 2 && typeof BRICKS !== 'undefined' && BRICKS.open) for (const e of room.exits) if (!e.new_room && e.sequence_off === '0x555' && feetInExit(e, PLAYER.px, PLAYER.py)) { triggerExit(e); return; }
}
async function changeRoom(n, xy, dir) {
  if (busy) return;
  PLAYER.path = []; PLAYER.onArrive = null; PLAYER.frame = PLAYER.dirFrame ?? PLAYER.frame;         // stop walking the moment the exit is reached
  if (!await roomExists(n)) {                                                // rooms we haven't exported yet
    if (performance.now() - exitNote > 4000) { exitNote = performance.now(); say_(`(the way leads to room ${n}, which isn't implemented yet)`); }
    arrive(PLAYER); return;
  }
  if (ROOM === 1 && n !== 1) leftCellAt = performance.now();                    // starts the 5 s grace period before the Skorl comes out after you
  busy = true;
  try {
  cv.style.transition = 'opacity .15s'; cv.style.opacity = 0; await sleep(160);
  savedRoomLoops[ROOM] = stopLoops();                                         // Room::setRoomNumber -> Sound.removeSounds()
  await loadRoom(n); setCurrent(n);
  PLAYER.roomNo = n; PLAYER.active = true; PLAYER.px = ((xy[0] & ~7) | 5) + 16; PLAYER.py = (((xy[1] - 48) & ~7) + 48) - 8;
  if (n !== 1) [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[n], PLAYER.px, PLAYER.py);   // top-left = ((x & ~7) | 5, (y-48) & ~7); feet = +32/2 across, +48 down, -8 menubar
  PLAYER.dirFrame = PLAYER.start_frames[dir === 16 ? 'right' : 'down']; PLAYER.frame = PLAYER.dirFrame;     // exit 'direction' 16 = turned towards the right, 64 = facing the viewer (guess from the two exits)
  restoreLoops((savedRoomLoops[n] || []).filter(id => id[0] === 'm')); enterRoomSounds(); hover = null;
  if (typeof onRoomEntered === 'function') onRoomEntered(n);
  PLAYER.py = Math.floor((PLAYER.py - 1) / 8) * 8 + 7;                        // stand on a cell centre, so the exit test and the path agree about where he is
  { const wb = ROOMS[n].room.walk_bounds;                                       // the arrival spot can sit in a pocket of the grid that only reaches the floor through an exit rectangle (room 28: the doorway at the back): then start on the floor below it
    if (wb && n !== 1 && n !== 45 && n !== 46) { const p = findPath(PLAYER.px, PLAYER.py, (wb.x[0] + wb.x[1]) / 2, wb.y[1] - 8, ROOMS[n], true), end = p.length ? p[p.length - 1] : [PLAYER.px, PLAYER.py];
      if (end[1] < wb.y[0] - 8) { [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[n], Math.max(wb.x[0], Math.min(wb.x[1], PLAYER.px)), wb.y[0]); PLAYER.py = Math.floor((PLAYER.py - 1) / 8) * 8 + 7; } } }
  PLAYER.fresh = true;
  describeRoom();
  } catch (err) { console.error('changeRoom failed', err); }
  finally { cv.style.opacity = 1; await sleep(180); busy = false; }                // never leave the game locked if something in the new room throws
}

// ---------------- lightning through the cell window (Amiga version; thunder = thunder3, no DOS equivalent, timing approximated) ----------------
const WIN = [157, 72, 168, 89], BARS = [160, 163, 166];                      // three vertical iron bars across the opening (logical x)                                                // the small barred window in the back wall (logical px); only its dark opening glows
let lightning = null, winMask = null, nextBolt = performance.now() + 15000 + Math.random() * 25000;
function lightAlpha(t) { return t < 0 ? 0 : t < 90 ? 1 : t < 170 ? 0.1 : t < 290 ? 0.85 : Math.max(0, 0.85 * (1 - (t - 290) / 450)); }   // flicker: flash, dip, second flash, fade
function drawLightning() {
  const now = performance.now();
  if (!lightning && ROOM === 1 && !busy && now > nextBolt) {
    lightning = { t0: now };
    setTimeout(() => { if (ROOM === 1) { const a = new Audio('assets/amiga/thunder.ogg'); a.volume = 0.8; a.play().catch(() => {}); } }, 700 + Math.random() * 900);   // thunder follows the flash
  }
  if (!lightning) return;
  const t = now - lightning.t0, al = lightAlpha(t);
  if (t > 800) { lightning = null; nextBolt = now + 25000 + Math.random() * 45000; return; }
  if (ROOM !== 1) return;
  const flash = roomFx(room).flash; if (flash) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = al; ctx.drawImage(flash, 0, 0, cv.width, cv.height); ctx.restore(); return; }          // a repainted room: the whole cell lit through the window
  if (!winMask || winMask.w !== cv.width) {
    const c = document.createElement('canvas'); c.width = cv.width; c.height = cv.height; const x = c.getContext('2d'); x.drawImage(imgs.bg.img, 0, 0, c.width, c.height);
    const [x0, y0, x1, y1] = WIN.map(v => Math.round(v * S)), d = x.getImageData(x0, y0, x1 - x0, y1 - y0), o = x.createImageData(d.width, d.height);
    for (let i = 0; i < d.data.length; i += 4) if (d.data[i] + d.data[i + 1] + d.data[i + 2] < 90 && !BARS.some(b => Math.floor((i / 4 % d.width) / S) + WIN[0] === b)) { o.data[i] = 205; o.data[i + 1] = 220; o.data[i + 2] = 255; o.data[i + 3] = 255; }
    const m = document.createElement('canvas'); m.width = d.width; m.height = d.height; m.getContext('2d').putImageData(o, 0, 0); winMask = { c: m, w: cv.width, x: x0, y: y0 };
  }
  ctx.save(); ctx.globalAlpha = al; ctx.drawImage(winMask.c, winMask.x, winMask.y);
  ctx.restore();
}

// ---------------- rendering ----------------
function draw() {
  updateSpeech();
  if (!!cine !== filmOn) document.documentElement.classList.toggle('film', filmOn = !!cine);          // a cutscene has the screen to itself: no cog, no satchel
  if (cine) { ctx.imageSmoothingEnabled = cine.mod; ctx.drawImage(cine.img, 0, 8 * (cine.img.height / 200), cine.img.width, cine.img.height * 192 / 200, 0, 0, cv.width, cv.height); requestAnimationFrame(draw); return; }
  if (remote) { drawRemote(); requestAnimationFrame(draw); return; }
  renderScene(room, ROOMS[ROOM].layers, imgs, h => !h.isActor || h.roomNo === ROOM, h => h.isActor ? [h.px - h.w / 2, h.py - h.h] : [h.rx, h.ry]);
  drawLightning(); drawSparkles(); drawExitDots(); if (window.__overlay) window.__overlay();
  if ($('dbg').checked) {
    ctx.lineWidth = 1; ctx.font = `${5 * S}px sans-serif`;
    for (const h of room.hotspots) if (h.rect) {
      const [x0, y0, x1, y1] = h.rect; ctx.strokeStyle = h === hover ? '#ff0' : '#0ff';
      ctx.strokeRect(x0 * S, y0 * S, (x1 - x0) * S, (y1 - y0) * S); ctx.fillStyle = '#0ff'; ctx.fillText(h.name || h.id.toString(16), x0 * S + 2, y0 * S + 10);
    }
    ctx.fillStyle = 'rgba(255,0,0,.25)';
    for (let y = 0; y < 24; y++) for (let x = 0; x < 40; x++) if (room.pathgrid[y][x] === '1') ctx.fillRect(x * 8 * S, y * 8 * S, 8 * S, 8 * S);
  }
  requestAnimationFrame(draw);
}

// ---------------- input ----------------
function logical(e) { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * LW, (e.clientY - r.top) / r.height * LH]; }
function hit(x, y) { return typeof hitHotspot === 'function' ? hitHotspot(x, y) : null; }
// Mouse cursors: the originals (resource 1 on Disk1: 0 arrow, 10 cross over a hotspot, 11 up / 12 down / 13 left / 14 right when the pointer is over a way out; +7 variants for door exits)
const cursorCss = {};
(async () => { try { const im = await loadImg('assets/cursors.png'); if (!im) return;
  for (let n = 0; n < im.width / 16; n++) { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'); x.imageSmoothingEnabled = false; x.drawImage(im, n * 16, 0, 16, 16, 0, 0, 32, 32);
    cursorCss[n] = `url(${c.toDataURL()}) ${n === 0 ? 0 : 15} ${n === 0 ? 0 : 15}, auto`; } } catch (e) {} })();
let curNum = -1; const setCursor = n => { if (n !== curNum && cursorCss[n]) { curNum = n; cv.style.cursor = cursorCss[n]; } };
// ---- exits: arrow zones (Room::checkRoomExits data, resource 0x3f09) + the exit rectangles; one function decides both the cursor and the click ----
const clampX = v => Math.max(6, Math.min(314, v)), clampY = v => Math.max(10, Math.min(190, v));
function pickExit(q) {                                                       // the exit rectangle an arrow zone belongs to: same destination, else the nearest scripted exit (sequence), else the nearest one
  const all = room.exits.filter(e => e.new_room || (e.sequence_off && e.sequence_off !== '0xffff'));
  if (!all.length) return null;
  const cx = (q.x[0] + q.x[1]) / 2, cy = (q.y[0] + q.y[1]) / 2 - 8, dist = e => Math.hypot((e.x[0] + e.x[1]) / 2 - cx, (e.y[0] + e.y[1]) / 2 - 8 - cy);
  const same = all.filter(e => e.new_room && e.new_room === q.dest); if (same.length) return same.sort((m, n) => dist(m) - dist(n))[0];          // several exits to the same room: the one nearest this arrow
  const scripted = all.filter(e => !e.new_room).sort((m, n) => dist(m) - dist(n))[0];
  if (scripted && dist(scripted) < 90) return scripted;
  return all.sort((m, n) => dist(m) - dist(n))[0];
}
function dirCursor(e) { const cx = (e.x[0] + e.x[1]) / 2, cy = (e.y[0] + e.y[1]) / 2; return e.x[1] <= 40 ? 13 : e.x[0] >= 280 ? 14 : e.y[0] >= 160 ? 12 : 11; }
function exitZones() {                                                       // arrow zones in logical coordinates (rows without the menubar)
  if (room.__zones) return room.__zones;
  const Z = [];
  for (const q of room.exit_hotspots || []) { const ex = pickExit(q); if (ex) Z.push({ x0: q.x[0], x1: q.x[1], y0: q.y[0] - 8, y1: q.y[1] - 8, cursor: q.cursor, door: !!q.hotspot, hotspot: q.hotspot, exit: ex }); }
  for (const ex of room.exits) if (ex.new_room && !Z.some(z => z.exit === ex)) Z.push({ x0: ex.x[0], x1: ex.x[1], y0: ex.y[0] - 8, y1: ex.y[1] - 8, cursor: dirCursor(ex), door: false, exit: ex });      // an exit the table has no arrow for
  return room.__zones = Z;
}
const isOpenDoor = h => h && (h.dj || h.door !== undefined) && !doorShut(h);
function doorExitFor(h) {                                                    // the exit a door leads through
  if (!h.dj) return room.exits.find(ex => ex.new_room && exitIsDoor(ex));
  const pr = JOINS[h.dj].partnerRoom; return room.exits.find(ex => ex.new_room === pr) || room.exits.find(ex => ex.new_room && exitDoor(ex) === JOINS[h.dj].state) || room.exits.find(ex => !ex.new_room && scriptExit(ex));       // (the cave's Weregate door is a scripted exit)
}
// Touch screens have no pointer, so no arrows: a faint white dot marks every usable way out (room exits and open doors); tapping a dot takes the exit.
// On by default on a touch device (the Android layout); `?dots=1` shows them on a desktop browser too.
const dotsOn = () => window.__mobile || new URLSearchParams(location.search).get('dots') === '1';
const otherFloor = y => (ROOM === 45 || ROOM === 46) && (y < 100) !== (PLAYER.py < 100);          // the castle hall: the gallery and the floor below have separate ways out, and no stairs between them inside the room
function exitDots() {
  const out = [];
  for (const z of exitZones()) {
    if (z.hotspot === 10004 && !BRICKS.open) continue;                              // the walled-up passage in room 2 is not a way out yet
    if (!exitOpen(z.exit) || otherFloor((z.y0 + z.y1) / 2)) continue;
    out.push({ x: Math.max(14, Math.min(LW - 14, (z.x0 + z.x1) / 2)), y: Math.max(18, Math.min(LH - 14, (z.y0 + z.y1) / 2)), exit: z.exit, door: room.hotspots.find(q => q.id === z.hotspot && isDoorHs(q) && q.active !== false) });
  }
  for (const h of room.hotspots) {                                                    // an open door that has no arrow zone of its own
    if (!h.rect || h.active === false || !isOpenDoor(h)) continue;
    const ex = doorExitFor(h); if (!ex || !exitOpen(ex)) continue;
    const x = (h.rect[0] + h.rect[2]) / 2, y = (h.rect[1] + h.rect[3]) / 2;
    if (!out.some(d => d.exit === ex || Math.hypot(d.x - x, d.y - y) < 24)) out.push({ x, y, exit: ex, door: h });
  }
  return out;
}
function dotAt(x, y) {                                                               // the dot under a tap (a generous finger-sized target), or null
  if (!dotsOn() || busy || caught || cine || remote || !PLAYER.active) return null;
  let best = null, bd = 17; for (const d of exitDots()) { const dd = Math.hypot(d.x - x, d.y - y); if (dd < bd) { bd = dd; best = d; } } return best;
}
// A small twinkle on each thing Diermot can interact with, once every 30-60 seconds (the first one sooner), so a player can spot what a room holds.
const SPARK = {}; let sparkLast = 0, sparkClock = 0;
function sparkleTargets() {
  const out = [];
  for (const h of room.hotspots) {
    if (!h.name || h.owner || h.isActor || !h.rect || h.active === false || (h.sprite && !h.active) || !selectable(h)) continue;
    const [x0, y0, x1, y1] = hitRect(h); if (x1 - x0 < 2 || y1 - y0 < 2) continue;
    out.push({ key: ROOM + ':' + h.id, x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0 });
  }
  return out;
}
function drawSparkles() {
  const now = performance.now(); sparkClock += Math.min(100, now - (sparkLast || now)); sparkLast = now;     // our own clock: a paused or hidden page does not make them all fire at once
  if (busy || caught || !PLAYER.active) return;
  const DUR = 1200;
  for (const t of sparkleTargets()) {
    const s = SPARK[t.key] || (SPARK[t.key] = { next: sparkClock + 1500 + Math.random() * 18000, at: -1e9, dx: 0, dy: 0 });
    if (sparkClock >= s.next) { s.at = sparkClock; s.next = sparkClock + 30000 + Math.random() * 30000; s.dx = (Math.random() - .5) * Math.min(t.w, 40) * .5; s.dy = (Math.random() - .5) * Math.min(t.h, 40) * .5; }
    const p = (sparkClock - s.at) / DUR; if (p < 0 || p > 1) continue;
    const k = Math.sin(p * Math.PI), r = (1.5 + 3.5 * k) * S, x = (t.x + s.dx) * S, y = (t.y + s.dy) * S, a = ctx.globalAlpha;
    ctx.save(); ctx.translate(x, y); ctx.rotate(p * 1.2); ctx.globalAlpha = a * (0.35 + 0.65 * k);
    ctx.fillStyle = '#fffbe0'; ctx.shadowColor = '#ffe9a0'; ctx.shadowBlur = 4 * S;
    ctx.beginPath(); for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * .22 : r, an = i * Math.PI / 4; ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } ctx.closePath(); ctx.fill();
    ctx.restore();
  }
}
function drawExitDots() {
  if (!dotsOn() || busy || caught || cine || remote || !PLAYER.active) return;
  const pulse = 0.5 + 0.5 * Math.sin(performance.now() / 330);
  ctx.save();
  for (const d of exitDots()) {
    ctx.beginPath(); ctx.arc(d.x * S, d.y * S, (6 + pulse * 1.2) * S, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(255,255,255,${0.20 + 0.12 * pulse})`; ctx.fill(); ctx.lineWidth = Math.max(1, 0.8 * S); ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.stroke();
  }
  ctx.restore();
}
function arrowAt(x, y, h) {                                                  // -> { cursor, exit } when the pointer is over a usable way out, else null
  if (h && !['CLOSE', 'LOCK', 'UNLOCK', 'USE', 'GIVE'].includes(verb) && isOpenDoor(h)) {
    // an open door is a way through unless the verb in hand is one that acts on the door itself
    const ex = doorExitFor(h); if (ex) { const z = exitZones().find(q => q.exit === ex); return { exit: ex, cursor: (z ? z.cursor : 11) + 7 }; } }
  if (h && !(verb === 'LOOK' && h.isActor)) return null;                    // a highlighted hotspot wins (Room::checkCursor)
  for (const z of exitZones()) {
    if (z.hotspot === 10004 && !BRICKS.open) continue;
    if (!exitOpen(z.exit)) continue;
    if (x >= z.x0 - 1 && x <= z.x1 && y >= z.y0 - 1 && y <= z.y1) return { exit: z.exit, cursor: z.cursor + (z.door ? 7 : 0) };
  }
  return null;
}
const exitOpen38 = () => !(JOINS[10025] && JOINS[10025].state.closed);                // the Weregate door seen from inside the cave
// Exits whose rectangle runs a script instead of naming a room (RoomExitHotspot sequence_off): room -> sequence -> what happens
const SCRIPT_EXITS = {
  38: { '0xef2': { ok: exitOpen38, go: () => { const ew = ((WORLD.rooms[15] || {}).exit_walk || {})['38']; changeRoom(15, [(ew ? ew[0] + 16 : 133) - 21, (ew ? ew[1] + 40 : 152) + 8], 0); } } },        // the cave's way out through the Weregate door
  46: { '0x590': { go: () => changeRoom(fields[66] ? 49 : 47, fields[66] ? [250 - 21, 184 + 8] : [281, 192], 0) } },         // bridge up: he comes out in the doorway on the right of room 47                                                                              // up to the drawbridge (script 0x590: lowered -> room 49)
  49: { '0x1ad': { go: () => runEndgame() } },                                                                                                                       // across the lowered drawbridge: the ending (ENDGAME_SEQUENCE)
};
const scriptExit = e => !e.new_room && SCRIPT_EXITS[ROOM] && SCRIPT_EXITS[ROOM][e.sequence_off];
function triggerExit(ex) {                                                   // a rectangle was reached: change room, or run the exit's own script
  if (ex.new_room) { changeRoom(ex.new_room, ex.new_xy, ex.direction); return; }
  if (ex.sequence_off === '0x555' && BRICKS.open && ROOM === 2) { runChute(); return; }      // the opened bricks: down the chute
  const se = scriptExit(ex); if (se && (!se.ok || se.ok())) se.go();
}
function goExit(ex) {                                                        // walk to the exit; if the path stops short of the rectangle but close, step through anyway
  const [tx, ty] = exitTarget(ex);
  walkTo(PLAYER, tx, ty).then(() => {
    if (ROOM !== PLAYER.roomNo || busy || remote) return;
    const dx = Math.max(ex.x[0] - PLAYER.px, 0, PLAYER.px - ex.x[1]), dy = Math.max(ex.y[0] - 8 - PLAYER.py, 0, PLAYER.py - (ex.y[1] - 8));
    if (dx <= 28 && dy <= 28 && exitOpen(ex)) triggerExit(ex);
    else if (ROOM === 1 && exitIsDoor(ex) && !DOOR.closed && skorlGuardsDoor()) noteGuard();
  });
}
// (no hover names while looking through the grille / a window / during a cinematic)
cv.addEventListener('mousemove', e => { const [lx, ly] = logical(e); hover = remote || cine ? null : hit(lx, ly); if (hover && hover.id) hover.hflags = (hover.hflags || 0) | 0x80; { const hl = $('hoverLabel'); hl.textContent = hover ? hover.name : '';
    if (hover) { const W = document.documentElement.clientWidth, w = hl.offsetWidth, hh = hl.offsetHeight;          // just below-right of the pointer, flipped if it would leave the window
      hl.style.left = Math.max(4, Math.min(e.clientX + 14, W - w - 4)) + 'px'; hl.style.top = Math.max(4, e.clientY + 20 + hh > document.documentElement.clientHeight ? e.clientY - hh - 8 : e.clientY + 20) + 'px'; } }
  if (remote || cine) { setCursor(0); return; }
  const ar = arrowAt(lx, ly, hover); setCursor(ar ? ar.cursor : hover ? 10 : 0); });
cv.addEventListener('mouseleave', () => { setCursor(0); $('hoverLabel').textContent = ''; });
// ---------------- verb menu: click an object to get the verbs that work on it, at the point clicked, kept inside the screen ----------------
function closeVerbMenu() { const m = $('verbMenu'); if (m) m.remove(); }
function verbsFor(h) {
  const out = [['LOOK', 'Look']], seen = new Set(['LOOK']);
  const add = k => { if (seen.has(k)) return; const v = VERBS.find(q => q[0] === k); if (v) { seen.add(k); out.push(v); } };
  for (const l of h.verbs || []) { const v = VERBS.find(q => q[1] === l); if (v) add(v[0]); }
  if (h.actions && h.actions.DRINK) add('DRINK');
  if ((h.id === 0x42c || h.id === 0x42d) && fields[197]) add('TALK_TO');                    // the gargoyles at the castle gate
  if (h.id === 1007 && h.isActor && h.active && h.roomNo === ROOM) add('TELL');                           // Goewin takes orders wherever she is (the cave commands inside the caves)
  if (h.id === 1010 && h.roomNo === ROOM && ROOM >= 42) add('TELL');                       // the boy in the castle takes orders (Tell Minnow to pull the lever)
  if (h.door !== undefined && !(h.verbs || []).length) for (const k of ['OPEN', 'CLOSE']) add(k);
  return out;
}
const isDoorHs = h => h && h.door !== undefined;
function doorLocked(h) {
  if (!h.dj) return fields[9] === 1;                                              // the cell door: bolted
  const a = h.actions && h.actions.OPEN; return !!(a && a.script && probeScript(a.script) === 6);   // town doors: OPEN answers "locked"
}
const INDOORS = new Set([1, 28, 29, 30, 31, 32, 34, 35, 36]);                       // the cell, forge, inn, Taidgh's house, town hall, tavern, apothecary workshop, shop and monk's lodge: their door leads out
const walkLabel = h => INDOORS.has(ROOM) ? 'Exit' : 'Enter';                          // the menu entry that walks through an open door
const ENTER_ONLY_DOORS = new Set([10014, 10025, 10026, 10027, 10028, 10029, 10030, 10031]);        // the Weregate door and the skull doors of the caves open and shut by themselves: no hands-on Open/Close/Lock/Unlock
function doorEntries(h) {                                                       // [label, action] for a door, depending on its current state
  if (ENTER_ONLY_DOORS.has(h.id)) return isOpenDoor(h) ? [[walkLabel(h), () => { const ex = doorExitFor(h); if (ex) goExit(ex); }]] : [];
  const open = isOpenDoor(h), can = k => (h.verbs || []).includes(k) || (h.actions && h.actions[k.toUpperCase()]);
  const out = open ? [[walkLabel(h), () => { const ex = doorExitFor(h); if (ex) goExit(ex); }]] : [];                                 // Enter is only offered while the door is open
  out.push(['Look', () => doVerbAt(h, 'LOOK')]);
  out.push(open ? ['Close', () => doVerbAt(h, 'CLOSE')] : ['Open', () => doVerbAt(h, 'OPEN')]);
  if (!open && can('Lock') && can('Unlock')) out.push(doorLocked(h) ? ['Unlock', () => doVerbAt(h, 'UNLOCK')] : ['Lock', () => doVerbAt(h, 'LOCK')]);
  return out;
}
async function doVerbAt(h, k) { setVerb(k); if (busy || caught) return; await walkToHotspot(PLAYER, h); doVerb(h, k); }
function verbMenu(h, ev) {
  const entries = isDoorHs(h) ? doorEntries(h) : verbsFor(h).map(([k, label]) => [label, () => doVerbAt(h, k)]);
  if (!entries.length) { say_(anyString(137) || 'Locked.', undefined, undefined, h); return; }                            // a closed door that cannot be worked by hand: nothing to offer
  if (isDoorHs(h) && entries.length === 1 && (entries[0][0] === 'Enter' || entries[0][0] === 'Exit')) { entries[0][1](); return; }                // an open door with nothing else to do: just walk through
  popMenu(h.name || 'Object', entries, ev);
}
function popMenu(title, entries, ev) {
  closeVerbMenu();
  const m = document.createElement('div'); m.id = 'verbMenu';
  m.style.cssText = 'position:fixed;z-index:80;background:rgba(20,20,20,.95);border:1px solid #8a6a2a;border-radius:6px;padding:4px;display:flex;flex-direction:column;gap:2px;min-width:110px;max-width:calc(100vw - 8px);box-sizing:border-box;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch;box-shadow:0 2px 8px #000';          // a long list scrolls inside the screen
  const t = document.createElement('div'); t.textContent = title; t.style.cssText = 'color:#e8c070;font-weight:600;font-size:15.5px;padding:2px 8px 4px;border-bottom:1px solid #444;margin-bottom:2px;position:sticky;top:-4px;background:rgba(20,20,20,.98);z-index:1'; m.appendChild(t);
  for (const [label, act] of entries) {
    const b = document.createElement('button'); b.textContent = label; b.style.cssText = 'text-align:left;border:0;background:transparent;color:#ddd;padding:' + (matchMedia('(pointer:coarse)').matches ? '11px 12px;font-size:17px' : '3px 8px') + ';border-radius:3px;flex:none';
    b.onmouseenter = () => { b.style.background = '#3a3a3a'; }; b.onmouseleave = () => { b.style.background = 'transparent'; };
    b.onclick = async ev2 => { ev2.stopPropagation(); closeVerbMenu(); await act(); };
    m.appendChild(b);
  }
  document.body.appendChild(m);
  const W = document.documentElement.clientWidth, Hh = window.innerHeight; m.style.maxHeight = (Hh - 8) + 'px';
  const r = m.getBoundingClientRect();                                                                  // appear at the click, but never leave the window
  m.style.left = Math.max(4, Math.min(ev.clientX, W - r.width - 4)) + 'px'; m.style.top = Math.max(4, Math.min(ev.clientY, Hh - r.height - 4)) + 'px';
}
document.addEventListener('mousedown', e => { const m = $('verbMenu'); if (m && !m.contains(e.target)) closeVerbMenu(); }, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeVerbMenu(); });
cv.addEventListener('click', async e => {
  audioOn(); if (remote) { exitRemote(); return; } if (busy || caught || talkOpen) return;
  const [x, y] = logical(e), h = hit(x, y), p = PLAYER;
  const dot = dotAt(x, y); if (dot) { if (dot.door && selItem === null && !window.__noVerbMenu) verbMenu(dot.door, e); else goExit(dot.exit); return; }                  // a tap on an exit dot takes the exit
  if (isDoorHs(h) && h.active !== false && selItem === null && !window.__noVerbMenu) { verbMenu(h, e); return; }          // a door always offers its menu (Enter / Look / Open or Close / Lock or Unlock)
  const ar = arrowAt(x, y, h); if (ar) { goExit(ar.exit); return; }           // an arrow is showing: clicking it takes the exit
  if (h && (!h.sprite || h.active || h.door !== undefined || h.id === 1051)) {
    if (selItem === null && !window.__noVerbMenu) { verbMenu(h, e); return; }            // clicking an object lists what you can do with it, at the pointer
    const used = selItem !== null; await walkToHotspot(p, h); doVerb(h, verb);
    if (used && !window.__noVerbMenu) { selItem = null; setVerb('LOOK'); renderInv(); } }                // a carried item is used once: back to plain clicking
  else walkTo(p, x, y);
});
$('dbg').onchange = () => {};

// ---------------- audio: plays what the mod supplies (original MIDI needs a soundfont; see notes/mods.md) ----------------
// A "scene" is the room whose sounds/mod apply: the main room, or the remote room while looking through the crack.
// Gapless looping: <audio loop> leaves a gap at the seam (codec padding), so looping sounds are decoded and played from an AudioBufferSourceNode;
// the buffer's end is crossfaded into its start so the seam is also free of clicks. Same small interface as the Audio elements used for one-shots.
let loopCtx = null;
class LoopEl {
  constructor(url) { this.url = url; this.loop = true; this.paused = true; this._vol = 1; this.buf = null; this.node = null; }
  get volume() { return this._vol; } set volume(v) { this._vol = v; if (this.gain) this.gain.gain.value = v; }
  set currentTime(t) {}
  async _load() {
    if (this.buf) return;
    loopCtx = loopCtx || new (window.AudioContext || window.webkitAudioContext)();
    const ab = await loopCtx.decodeAudioData(await (await fetch(this.url)).arrayBuffer()), n = ab.length, f = Math.min(Math.floor(ab.sampleRate * 0.15), n >> 2);
    const out = loopCtx.createBuffer(ab.numberOfChannels, n - f, ab.sampleRate);
    for (let c = 0; c < ab.numberOfChannels; c++) {
      const i = ab.getChannelData(c), o = out.getChannelData(c);
      o.set(i.subarray(0, n - f));
      for (let k = 0; k < f; k++) { const t = (k + 0.5) / f; o[k] = i[k] * Math.sin(t * Math.PI / 2) + i[n - f + k] * Math.cos(t * Math.PI / 2); }   // equal-power crossfade of the tail into the head
    }
    this.buf = out;
  }
  async play() {
    if (!this.paused) return;
    loopCtx = loopCtx || new (window.AudioContext || window.webkitAudioContext)();
    if (loopCtx.state === 'suspended') { try { await loopCtx.resume(); } catch (e) {} if (loopCtx.state === 'suspended') throw new Error('audio locked'); }
    this.paused = false;
    try { await this._load(); } catch (e) { this.paused = true; throw e; }
    if (this.paused) return;                                          // paused again while loading
    this.gain = loopCtx.createGain(); this.gain.gain.value = this._vol; this.gain.connect(loopCtx.destination);
    this.node = loopCtx.createBufferSource(); this.node.buffer = this.buf; this.node.loop = true; this.node.connect(this.gain); this.node.start();
  }
  pause() { this.paused = true; if (this.node) { try { this.node.stop(); } catch (e) {} this.node.disconnect(); this.node = null; } }
}
let ambient; const sfxEls = {}, pendingLoops = new Set();
const roomScene = n => ({ key: 'm' + n, room: ROOMS[n].room, mod: ROOMS[n].mod, base: ROOMS[n].M });
const curScene = () => remote ? { key: 'r' + remote.n, room: remote.room, mod: remote.mod, base: `mods/room${remote.n}/` } : roomScene(ROOM);
const sceneByKey = k => k[0] === 'm' ? (ROOMS[+k.slice(1)] ? roomScene(+k.slice(1)) : null) : (remote && k === 'r' + remote.n ? curScene() : null);
function sfxId(desc, sc = curScene()) {          // descriptors are global: fall back to room 1's table for sounds another room defines (e.g. the bolt heard from the outer cell)
  for (const s of [sc, roomScene(1)]) { const n = Object.keys(s.room.sounds).find(k => s.room.sounds[k].desc === desc); if (n) { sfx(n, s); return; } }
  const am = AMIGA_DESC[desc]; if (am && AUDIO_SRC === 'amiga') { const a = new Audio('assets/amiga/all/' + am[0]); a.volume = am[1]; a.play().catch(() => {}); if (am[2]) setTimeout(() => a.pause(), am[2]); }      // descriptors without a table entry here: a guessed Amiga sample
}
// Sound descriptors the scripts use that have no MIDI render here, mapped to a likely Amiga sample: [file, volume, stop after ms]
const AMIGA_DESC = { 4: ['411e_pourliq1b.ogg', 0.7], 13: ['4121_grating1.ogg', 0.5, 1600], 36: ['../landing.ogg', 0.4] };                    // 4: liquid pouring (the tap, the sewer, Taidgh's apparatus); 13: stone grinding (the cave skulls); 36: Diermot hits the floor of the sewer outlet (certain: the Amiga's effect 20)
let amigaOverride = {}; try { amigaOverride = JSON.parse(localStorage.getItem('lure.amiga.map') || '{}'); } catch (e) {}
let origAudio = {}, amigaAudio = {};             // rendered DOS AdLib sounds (assets/audio) and Amiga samples (assets/amiga, extracted from the disk images)
const AUDIO_SRC = new URLSearchParams(location.search).get('audio') || 'amiga';       // ?audio=adlib to hear the DOS version
function sfx(name, sc = curScene()) {          // priority: modder's file > Amiga sample (if chosen) > rendered AdLib original
  const modFile = sc.mod.audio && sc.mod.audio.sfx && sc.mod.audio.sfx[name], def = sc.room.sounds[name];
  if (cine && name !== 'catch' && !(def && def.loop)) return;                    // the room behind a cutscene makes no noise
  const ov = amigaOverride[name];                                              // choices made on audition.html (localStorage) win over the built-in Amiga mapping
  const amigaFile = ov === 'none' ? null : ov ? ov.file : amigaAudio[name] ? name + '.ogg' : null;
  const useAmiga = !modFile && AUDIO_SRC === 'amiga' && amigaFile;
  if (!def || !(modFile || useAmiga || origAudio[name])) return;
  const id = sc.key + ':' + name; let a = sfxEls[id];
  if (!a) {
    const url = modFile ? sc.base + modFile : useAmiga ? `assets/amiga/${amigaFile}` : `assets/audio/${name}.ogg`;
    a = sfxEls[id] = def.loop ? new LoopEl(url) : new Audio(url);
    a.preload = 'auto'; a._baked = !modFile && !useAmiga;                  // the AdLib render has the descriptor volume baked in; Amiga samples/mod files are scaled by it
  }
  if (def.loop && !a.paused) return;                                           // ADD_SOUND2: don't restart a sound that is already active
  const vol = (a._baked ? 1 : Math.min(1, def.volume / 128)) * ((sc.mod.audio && sc.mod.audio.volumes && sc.mod.audio.volumes[name]) ?? 1);
  a.loop = def.loop; a.volume = Math.min(1, vol); a.currentTime = 0;
  a.play().catch(() => { if (def.loop) pendingLoops.add(id); });                // autoplay blocked until the first click
}
function stopLoops() {                          // Room::setRoomNumber -> Sound.removeSounds(); returns what was playing so it can be restored
  const was = [];
  for (const [id, a] of Object.entries(sfxEls)) if (a.loop && !a.paused) { a.pause(); was.push(id); }
  pendingLoops.forEach(id => was.push(id)); pendingLoops.clear(); return was;
}
function restoreLoops(ids) { for (const id of ids) { const [k, name] = id.split(':'); const sc = sceneByKey(k); if (sc && name) { if (sfxEls[id]) sfxEls[id].pause(); sfx(name, sc); } } }
function audioOn() {
  if (ambient && ambient.paused) ambient.play().then(() => $('snd').textContent = 'mute').catch(() => {});
  for (const id of [...pendingLoops]) { pendingLoops.delete(id); const a = sfxEls[id]; if (a) a.play().catch(() => pendingLoops.add(id)); }
}
function setupAudio() {
  const a = mod.audio && mod.audio.ambient;
  $('snd').style.display = a ? '' : 'none';
  if (a) { ambient = new Audio(M + a); ambient.loop = true; ambient.volume = mod.audio.volume ?? 0.7; $('snd').onclick = () => { ambient.paused ? audioOn() : (ambient.pause(), $('snd').textContent = 'enable audio'); }; }
}
init();
