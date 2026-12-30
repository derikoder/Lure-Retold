// World layer for the dungeon (rooms 1-4): items + inventory, the Use/Give/Talk/Tell verbs, conversations, delayed scripts and the puzzle state
// (sack, bottle + tap, serf -> Ratpouch, prisoner, bricks). Logic follows ScummVM's Hotspot::do* handlers and Script:: methods; data comes from the original scripts
// exported by tools/export_web.py (room.json) and tools/export_talk.py (talk.json).
let TALK = null, FREED_IMG = null;
const INV = [];                                               // item hotspot ids carried by Diermot (HotspotData::roomNumber == PLAYER_ID)
let selItem = null, groats = 0, talkOpen = false, ratT = 0, brT = 0, lkT = 0;
const BRICKS = { open: false };
const NAMES = { 1000: '', 1001: 'Ratpouch', 1002: 'Skorl', 1041: 'Serf', 1042: 'Prisoner' };
let HSALL = {};
const hsAny = id => { for (const R of Object.values(ROOMS)) if (R.H[id]) return R.H[id]; if (NPCS[id]) return NPCS[id]; const a = HSALL[id]; if (a) { if (!a.__live) { a.__live = true; a.hflags = a.hflags || 0; a.rect = null; } return a; } return null; };   // loaded rooms first, then the global table (items/objects that no loaded room holds)
const charRoom = id => id === 1000 ? PLAYER.roomNo : id === 1001 ? (RAT ? RAT.roomNo : 5) : id === 1002 ? SKORL.roomNo : (typeof NPCS !== 'undefined' && NPCS[id]) ? NPCS[id].roomNo : (id >= 0x408 && hsAny(id) ? (hsAny(id).owner ? hsAny(id).owner : roomOfHs(id)) : 0);
function roomOfHs(id) { for (const R of Object.values(ROOMS)) if (R.H[id]) return R.n; return 0; }
function anyString(id) { for (const R of Object.values(ROOMS)) { const t = R.room.strings[id]; if (t !== undefined) return t; } return (TALK && TALK.strings[id]) ?? (WORLD && WORLD.strings[id]); }
function findScript(id, scene) {
  const k = String(id);
  if (scene && scene.scripts && scene.scripts[k]) return scene.scripts[k];
  if (room.scripts[k]) return room.scripts[k];
  for (const R of Object.values(ROOMS)) if (R.room.scripts[k]) return R.room.scripts[k];
  if (TALK && TALK.scripts[k]) return TALK.scripts[k];
  if (WORLD && WORLD.scripts[k]) return WORLD.scripts[k];
  console.warn('script not exported:', id); return [{ a: +id, op: 'END' }];
}

// ---------------- startup ----------------
async function worldInit() {
  try { HSALL = await (await fetch('assets/hotspots.json', { cache: 'no-store' })).json(); } catch (e) { HSALL = {}; }
  try { TALK = await (await fetch('assets/talk.json', { cache: 'no-store' })).json(); } catch (e) { TALK = { headers: {}, give: [], records: {}, strings: {}, scripts: {} }; }
  { const R35 = ROOMS[35]; }
  const R4 = ROOMS[4];
  if (R4 && R4.H[0x3e9]) {
    RAT = R4.H[0x3e9]; actor(RAT); RAT.active = false; RAT.roomNo = 0; RAT.walk = RAT.walk || PLAYER.walk;
    for (const n of [1, 2, 3]) if (ROOMS[n]) { ROOMS[n].H[0x3e9] = RAT; ROOMS[n].imgs[0x3e9] = R4.imgs[0x3e9]; ROOMS[n].room.hotspots.push(RAT); }
    const sf = R4.H[0x411]; if (sf && sf.freed_sprite) FREED_IMG = await pick('sprite_0411_freed', sf.freed_sprite, R4.A, '', R4.mod);
  }
  for (const R of Object.values(ROOMS)) for (const h of R.room.hotspots) { if (h.hflags === undefined) h.hflags = 0; }
  await loadSelena();
  if (typeof npcInit === 'function') await npcInit();
  const inv = $('inv'); if (inv) renderInv();
}

// ---------------- hit testing (Room::checkRoomHotspots: characters / animated objects / non-visual / items, each range in turn) ----------------
const HIT_RANGES = [[0x408, 0x270f], [0x3e8, 0x407], [0x7530, 0xffff], [0x2710, 0x752f]];
const selectable = h => { const f = h.hflags || 0; return !(!(f & 0x80) && (f & 0x40)) && !(f & 0x20) && !h.owner; };
const HIT_RECT = { 10008: [61, 99, 102, 165] };                                             // Taidgh's door: its picture is the light falling across the floor; the doorway itself is what can be tapped
const hitRect = h => HIT_RECT[h.id] || h.rect;
function hitHotspot(x, y, pad = false, low = false) {                                              // exact areas first; only if nothing is there are small objects given a more forgiving area
  let best = null, rank = 9;
  for (const h of room.hotspots) {
    if (!h.name || h.owner || !selectable(h) || !!h.low !== low) continue;                 // `low`: a large thing with smaller ones on it (the rack): only where nothing else is meant
    let r = hitRect(h);
    if (h.isActor) { if ((h !== RAT && !h.talkable) || !h.active || h.roomNo !== ROOM) continue; r = [h.px - 16, h.py - 48, h.px + 16, h.py]; }
    if (!r || (h.active === false && h.id !== 1051) || (h.sprite && !h.isActor && !h.active && h.id !== 1051)) continue;          // (the cell window's sprite only shows during lightning, but the window itself can always be looked at)
    if (pad && !h.isActor && (r[2] - r[0] < 26 || r[3] - r[1] < 18)) { const px = Math.max(0, (26 - (r[2] - r[0])) / 2), py = Math.max(0, (18 - (r[3] - r[1])) / 2); r = [r[0] - px, r[1] - py, r[2] + px, r[3] + py]; }
    if (x < r[0] || x > r[2] || y < r[1] || y > r[3]) continue;
    const k = HIT_RANGES.findIndex(([a, b]) => h.id >= a && h.id <= b);
    if (k < rank) { rank = k; best = h; }
  }
  return best || (low ? null : pad ? hitHotspot(x, y, false, true) : hitHotspot(x, y, true));
}
async function walkToHotspot(p, h) {
  if (h.talkable) holdNpc(h, 20000);
  if (h.walk_to) { await walkTo(p, h.walk_to[0], h.walk_to[1] - 8); return; }
  if ((h.id >= 0x2710 && h.id <= 0x752f) || h === RAT || (h.verbs || []).some(v => v === 'Talk to' || v === 'Give')) {   // items and characters: the player walks up to them first (actionPrecheck)
    const r = h.isActor ? [h.px - 16, h.py - 48, h.px + 16, h.py] : h.rect; if (r) { let tx = (r[0] + r[2]) / 2, ty = Math.min(r[3] + 4, 176); for (let k = 0; k < 4 && room.exits.some(q => q.new_room && feetInExit(q, tx, ty)); k++) tx += tx > 160 ? -24 : 24;      // don't walk up to him through an exit rectangle (that would leave the room)
      await walkTo(p, tx, ty); } }
}

// ---------------- messages (Hotspot::showMessage) ----------------
// offering a present: %2 is the person, %1 the thing in hand (or, with no person named in the line, the thing it is about)
function fillMsg(s, h) {
  if (!/%[12]/.test(s)) return s;
  const it = (s.includes('%2') && hsAny(fields[2])) || h, nm = (it && it.name) || 'thing';
  return s.replace('%2', (h && h.name) || 'friend').replace('%1', / of /.test(nm) ? nm : nm.toLowerCase());          // (the Eye of Gethryn keeps its capitals)
}
function parseMsg(t, h) {
  if (!t) return null; let m;
  if (/^text \d+: /.test(t)) { let s = clean(t); if (s.includes('%2')) { const it = hsAny(fields[2]); return s.replace('%2', (h && h.name) || 'friend').replace('%1', ((it && it.name) || 'thing').toLowerCase()); } return s.replace('%1', ((h && h.name) || 'thing').toLowerCase()); }
  if ((m = /^conversation 0x([0-9a-f]+)$/.exec(t))) { const id = parseInt(m[1], 16); return id ? fillMsg(str(id), h) : null; }
  if (/puzzled/.test(t)) return '(puzzled)';
  if (/exclamation/.test(t)) return '(!)';
  return null;
}
function showMsg(id, speaker = 1000, h = null) {
  const tbl = speaker === 1000 ? room.results : (room.speaker_msgs && room.speaker_msgs[speaker]);
  const t = parseMsg(tbl && tbl[id], h); if (t) say_(t, /^conversation/.test(tbl[id]) ? nameOf(speaker) : NAMES[speaker], undefined, h, { speaker: speaker === 1000 ? PLAYER : hsAny(speaker) });          // something said aloud carries the speaker's name; a remark about an object does not
}
const nameOf = id => NAMES[id] || (hsAny(id) && hsAny(id).name) || '';
const speechMs = t => Math.max(1800, 60 * (t || '').length);

// ---------------- inventory ----------------
function renderInv() {
  const el = $('inv'); if (!el) return; el.textContent = '';
  const sw = $('satchelWrap'); if (sw) sw.style.display = INV.length || groats > 0 ? '' : 'none';                // the satchel only shows once Diermot carries something (or has groats)
  for (const id of INV) {
    const h = hsAny(id), b = document.createElement('button'); b.textContent = h.name; b.title = 'select, then pick Use or Give and click a target';
    if (selItem === id) b.style.outline = '2px solid #e8c070';
    b.onclick = ev => {
      if (!window.__noVerbMenu) { itemMenu(h, id, ev); return; }                                    // carried item: Look / Use / Give / Drink pop-up at the pointer
      if (verb === 'LOOK') { examineItem(h); return; }
      if (verb === 'DRINK') { doVerb(h, 'DRINK'); return; }                                         // Look + a carried item: its description / EXAMINE action
      selItem = selItem === id ? null : id; if (selItem && verb !== 'USE' && verb !== 'GIVE') setVerb('USE'); renderInv(); };
    el.appendChild(b);
  }
  if (groats > 0) { const g = document.createElement('div'); g.textContent = `Groats: ${groats}`; g.style.cssText = 'color:#e8c070;padding:3px 4px 0;font-size:15.5px'; el.appendChild(g); }
}
function itemMenu(h, id, ev) {
  const sel = (v, text) => () => { selItem = id; setVerb(v); renderInv(); say_(text); };
  const e = [['Look', () => examineItem(h)], ['Use', sel('USE', `Use the ${h.name.toLowerCase()} on what? Click an object.`)], ['Give', sel('GIVE', `Give the ${h.name.toLowerCase()} to whom? Click a person.`)]];
  if (h.actions && h.actions.DRINK) e.push(['Drink', () => doVerb(h, 'DRINK')]);
  if (selItem === id) e.push(['Deselect', () => { selItem = null; setVerb('LOOK'); renderInv(); }]);
  popMenu(h.name, e, ev);
}
function examineItem(h) {
  const a = (h.actions || {}).EXAMINE || (h.actions || {}).LOOK_AT; let r = 0; fields[1] = 1000; fields[3] = h.id;
  if (a && a.msg) { say_(clean(a.msg).replace('%1', h.name.toLowerCase()), undefined, undefined, true); return; }
  if (a && a.script) r = runScript(a.script);
  if (!a || r === 0) say_(h.desc2 || h.desc || h.name, undefined, undefined, true);
}
function takeItem(h) { h.owner = 1000; h.hflags = (h.hflags || 0) | 0x80; INV.push(h.id); if (h.sprite) h.active = false; h.desc2 = ''; renderInv(); }
function giveItem(id, toId) { const h = hsAny(id); dropItem(id); if (h) h.owner = toId; }     // the item now belongs to that character (Hotspot::doGive: roomNumber = character)
function dropItem(id) { const i = INV.indexOf(id); if (i >= 0) INV.splice(i, 1); if (selItem === id) selItem = null; renderInv(); }



// ---------------- nothing to say ----------------
// Some characters have no conversation at some stages of the story (Ratpouch and Mallin at talk stages 6, 9, 21 and 22, for one). The original game then does nothing at all, which looks like a
// broken click; here the character answers with a short line in his own voice (not from the original). Anyone not listed gets the generic line.
const NO_TALK = {
  1001: "Dunno what to say, sir. You're the clever one!",
  1002: "Hur! Don't talk to me, prisoner.",
  1003: "Not now, lad. I've work waiting.",
  1004: "Oh, I couldn't stop to chat just now, dearie.",
  1005: "Look, I've said all I can for now. Let me think it over.",
  1006: "Hm. Not at the moment.",
  1007: "I've nothing more to tell you for now, sir.",
  1008: "Forgive me, my son. I must return to my prayers.",
  1009: "Out of my way, 'uman!",
  1010: "Er... I don't know what to say, sir.",
  1011: "Grr. Keep moving.",
  1063: "Don't bother me, 'uman.",
};
function noTalk(h) { say_((h.id === 1001 && fields[28] ? 'Is that really you in there, sir?' : NO_TALK[h.id]) || "I've nothing to say to you just now.", h.name === 'Stranger' ? '' : h.name, undefined, h); }

// ---------------- refusing gifts ----------------
// An item can only be handed over where the game itself wants it: the character's GIVE script has to recognise that item (Bottle to the Prisoner, Metal Bar to Ewan, Gem to Nellie, Flask to Luthern,
// Book to Toby, Cowbane to Goewin ...). Ratpouch's script takes anything that is not otherwise handled - that is how the Lockpick reaches him - so for him only the Lockpick is allowed.
// Everything else is politely refused, in that person's own words, and stays with Diermot (nothing needed to finish the game can be given away by accident).
const GIVE_EXTRA = { 1001: [10011] };
const giveScanCache = {};
function giveAccepts(h) {                                                                         // item ids the character's GIVE script compares USE_HOTSPOT_ID with
  const a = (h.actions || {}).GIVE; if (!a || !a.script) return new Set();
  if (giveScanCache[a.script]) return giveScanCache[a.script];
  const ops = findScript(a.script), s = new Set();
  for (let i = 0; i + 2 < ops.length; i++) if (ops[i].op === 'GET_FIELD' && ops[i].name === 'USE_HOTSPOT_ID' && ops[i + 1].op === 'PUSH' && (ops[i + 2].op === 'EQ' || ops[i + 2].op === 'NE')) s.add(ops[i + 1].p);
  if (ops.length > 1) giveScanCache[a.script] = s;
  return s;
}
const giveAllowed = (h, itemId) => (GIVE_EXTRA[h.id] ? GIVE_EXTRA[h.id].includes(itemId) : giveAccepts(h).has(itemId));
const GIFT_NO = {
  1001: "Nah, guv'nor! I'd only drop it down a drain. You hang on to it, I'll only get it dirty.",
  1002: "Hur! Put that away, prisoner, 'fore I stuff it down yer throat.",
  1009: "A present for a Skorl? I take what I want, 'uman. I don't need it handed over.",
  1011: "Heh heh. Prisoner givin' me things? Get away from me, scum.",
  1063: "Don't want yer rubbish. Move along 'fore I get cross.",
  1003: "Keep it, lad. I've enough iron and tools of me own without taking other men's things.",
  1004: "Oh no, dearie, I couldn't. I've nothing to give you back, and I'd not want to be in anyone's debt.",
  1005: "What's your game, eh? Nobody gives something for nothing. I'm not taking that.",
  1006: "Thank you, but no. A man in my position cannot be seen to accept gifts.",
  1007: "That is kind of you, sir, but you will need it on your journey. Keep it safe.",
  1008: "No, no, my son. It would not be fitting for me to take it. Keep it by you.",
  1010: "Er... I'm only a lad, sir. They'd say I'd nicked it! Best you keep it.",
  1042: "I... can't use that. Too weak to even hold it. Please... only water.",
  1055: "I've no need of that, friend. Take it elsewhere.",
  1056: "Cheers, but I'm no beggar. Keep your trinkets.",
  1057: "A gift? In this town? I'll not touch it. Who knows where it's been.",
  1058: "Gifts from strangers? I think not. Be on your way.",
  1065: "Oh, how sweet! But no, I couldn't, really. You'd best keep it.",
  1067: "I'm not buying and I'm not taking. Off with you.",
  1078: "I trade, I do not accept charity. If you've something to sell, name your price.",
  1090: "Hmph. Not for me. Take it somewhere else.",
};
function declineGift(h, speak = true) { if (speak) say_(GIFT_NO[h.id] || 'No thank you.', h.name, undefined, h); }

// ---------------- verbs (Hotspot::doGet/doUse/doGive/doTalkTo/doLookAction/doOperate) ----------------
function doVerb(h, v) {
  if (busy || talkOpen) return;
  const acts = h.actions || {}, nm = (h.name || '').toLowerCase();
  fields[1] = 1000; fields[3] = h.id;
  if (typeof ENTER_ONLY_DOORS !== 'undefined' && ENTER_ONLY_DOORS.has(h.id) && ['OPEN', 'CLOSE', 'LOCK', 'UNLOCK'].includes(v)) { say_('There is no way to work this door by hand.', undefined, undefined, h); return; }
  if (h.door !== undefined && (v === 'OPEN' || v === 'CLOSE')) return h.dj ? doJoinDoor(v, h) : doDoor(v, h);
  const actMsg = a => say_(clean(a.msg).replace('%1', nm), undefined, undefined, h);
  const after = r => { if (pendingRemote) { pendingRemote = 0; const n = fields[7]; fields[7] = 0; if (n) enterRemote(n); return !!n; } return false; };
  switch (v) {
    case 'LOOK': {
      const a = acts.LOOK_AT || acts.EXAMINE; let r = 0;
      if (a && a.msg) { actMsg(a); return; }
      if (a) r = runScript(a.script);
      if (r === 0 || !a) say_(h.desc2 || h.desc || h.name, undefined, undefined, h);                 // doLookAction: a non-zero script result means the script handled it
      return; }
    case 'GET': {
      const a = acts.GET;
      if (!a && !(h.verbs || []).includes('Get')) { showMsg(17, 1000, h); return; }
      if (a) { if (a.msg) { actMsg(a); return; } const r = runScript(a.script); if (r === 1) return; if (r !== 0) { showMsg(r, 1000, h); return; } }
      takeItem(h); return; }
    case 'USE': {
      if (selItem === null) { say_('Select an item you are carrying first, then click what to use it on.'); return; }
      const it = hsAny(selItem); fields[2] = selItem;
      const a = acts.USE;
      if (!a) { showMsg(17, 1000, h); return; }
      if (a.msg) { actMsg(a); return; }
      const r = runScript(a.script); if (r !== 0) showMsg(r, 1000, h);
      return; }
    case 'GIVE': {
      if (selItem === null) { say_('Select an item you are carrying first, then click who to give it to.'); return; }
      fields[2] = selItem;
      if (!giveAllowed(h, selItem)) { declineGift(h); return; }                 // not something this person is meant to receive: refused in his own words, the item stays
      if (!(h.id === 0x412 && selItem === 0x2710)) showMsg(7, 1000, h);        // "Here you are" - except when giving the bottle to the prisoner
      const a = acts.GIVE; if (!a) return;
      if (a.msg) { actMsg(a); return; }
      const r = runScript(a.script);
      if (r === 999) { const id = TALK.give[fields[6]]; if (id) startTalk(h.id, id); }
      else if (r === 0) { giveItem(selItem, h.id); }
      else if (r > 1) declineGift(h);                                              // the script's generic "no thanks" becomes his own refusal
      return; }
    case 'TALK_TO': {
      fields[3] = fields[2] = h.id;
      const a = acts.TALK_TO;
      if (a && a.msg) { actMsg(a); return; }
      if (a) { const r = runScript(a.script); if (r !== 0) return; }
      const stranger = (h.nameId ?? h.name_id) === 378;                                     // Hotspot::getTalkId: an unnamed stranger always starts with the first-meeting conversation (talk index 0)
      const rec = TALK && TALK.headers[h.id] && TALK.headers[h.id][stranger ? 0 : (fields[19] || 0) + 1];
      if (rec) startTalk(h.id, rec); else noTalk(h);                                      // (the original says nothing at a talk stage where a character has no conversation; here he answers with a short line)
      return; }
    case 'BRIBE': {                                                                       // Hotspot::doBribe: the character's BRIBE script spends the groats; then the usual remark
      fields[3] = fields[2] = h.id;
      const a = acts.BRIBE; if (a && a.script) { const r = runScript(a.script); if (r !== 0) return; }
      if (groats < 1) { say_('You have no money to offer.'); return; }
      showMsg((fields[19] || 0) === 6 ? 0x30 : 0x29, 1000, h);
      return; }
    case 'DRINK': {                                                                        // Hotspot::doDrink: only carried items
      if (!h.owner) { showMsg(15, 1000, h); return; }
      fields[3] = fields[2] = h.id; const a = acts.DRINK;
      if (!a) { showMsg(22, 1000, h); return; }
      if (a.msg) { actMsg(a); return; }
      const r = runScript(a.script);
      if (r === 0) { dropItem(h.id); h.owner = 0; } else if (r !== 1) showMsg(r, 1000, h);                // 0 = drunk up and gone
      return; }
    case 'TELL': { if (h === RAT) tellMenu(); else if (h.id === 1010 && h.isActor && h.roomNo === ROOM && ROOM >= 42) tellMenu(h); else if (h.id === 1007 && h.isActor && h.active && h.roomNo === ROOM) { if (goewinTellable()) goewinTell(); else tellMenu(h); } else showMsg(17, 1000, h); return; }
    default: {                                                                // Push / Pull / Open / Close / Lock / Unlock / Operate / Look through
      const a = acts[v];
      if (!a) { showMsg(17, 1000, h); return; }
      if (a.msg) { actMsg(a); return; }
      const r = runScript(a.script);
      if (after(r)) return;
      if (r > 1) showMsg(r, 1000, h);
    }
  }
}

function doJoinDoor(v, h) {                                                                    // Hotspot::doOpen / doClose for the town's doors
  const st = JOINS[h.dj].state, a = (h.actions || {})[v];
  if (v === 'OPEN') {
    if (!st.closed) { showMsg(4, 1000, h); return; }                                            // already open
    const r = a && a.script ? runScript(a.script) : 0;
    if (r > 1) { showMsg(r, 1000, h); return; }                                                 // e.g. 6 = locked
    if (r === 0) { st.closed = false; dsfx('doorOpen'); setVerb('LOOK'); }                        // opened: back to the pointer verb so the way-through arrow shows
  } else {
    if (st.closed) return;
    if (a && a.script) runScript(a.script);
    st.closed = true; dsfx('doorClose');
  }
}

// ---------------- extra script methods ----------------
function execWorld(name, a, b, c) {
  switch (name) {
    case 'SET_BLOCKING_HOTSPOT_SCRIPT': {                                                     // (character, script index): the character plays a scripted animation (pulling a lever, cranking the winch) and cannot act meanwhile
      if (a === 1000) { PLAYER.path = []; busy = true; setTimeout(() => { busy = false; }, 1800 / SPEED); }                // (the animation frames themselves are not shown: Diermot just stands busy for a moment)
      return true; }
    case 'MOVE_CHAR_TO_PLAYER': { const n = NPCS[a]; if (a === 1010 && (PLAYER.roomNo === 47 || PLAYER.roomNo === 49)) return true;          // Minnow does not come out onto the drawbridge
      if (n && n.active && n.roomNo !== PLAYER.roomNo) { const R = PR(PLAYER.roomNo); const [x, y] = snapToFloor(R, Math.max(40, Math.min(280, PLAYER.px + (PLAYER.px > 160 ? -50 : 50))), PLAYER.py); n.roomNo = PLAYER.roomNo; n.px = x; n.py = y; n.path = []; } return true; }
    case 'CHARACTER_CHANGE_ROOM': {                                                           // only the player is moved this way: Diermot in the barrel, carried up to the castle (script 10513); the barrel sequence plays first (ROOM_EXIT_ANIMATION 2)
      if (fields[1] === 1000) { const n = c & 0x3fff; setTimeout(() => runBarrel(n, b, 160), 30); }
      return true; }
    case 'ADD_DELAYED_SCRIPT': { const sc = room; setTimeout(() => { try { runScript(String(a), sc); } catch (e) { console.warn(e); } }, b * 1000 / SPEED); return true; }   // (script, seconds, canClear)
    case 'SET_TALKING': say_(str(c), nameOf(a), undefined, undefined, { speaker: hsAny(a) }); return true;                               // (speaker, listener, string id)
    case 'ENABLE_HOTSPOT': { const h = hsAny(a); if (h) h.hflags = ((h.hflags || 0) & 0xdf) | 0x80; return true; }
    case 'DISABLE_HOTSPOT': { const h = hsAny(a); if (h) h.hflags = (h.hflags || 0) | 0x20; return true; }
    case 'SET_HOTSPOT_DESC': { const h = hsAny(a); if (h) { h.desc = str(b); h.desc2 = ''; } return true; }
    case 'SET_ACTION_CTR': { const h = hsAny(a); if (h) { h.actionCtr = b; if (a === 1041 && b === 3) freeSerf(); } return true; }
    case 'CUT_SACK': { const s = hsAny(0x40d); if (s) { s.ry = 130; } return true; }          // the cut sack drops into view (start y 138 = logical 130)
    case 'GET_GROATS': fields[5] = groats; return true;                                        // how much money Diermot has (the innkeepers give no credit)
    case 'CHECK_HAS_BOOK': fields[4] = INV.includes(0x2723) ? 1 : 0; return true;             // is Diermot carrying the monks' book?
    case 'BARMAN_SERVE': barmanServe(); return true;
    case 'INCREASE_GROATS': groats += b; renderInv(); return true;
    case 'DECREASE_GROATS': groats = Math.max(0, groats - b); renderInv(); return true;
    case 'PUSH_BRICKS': pushBricks(); return true;
    case 'GIVE_PLAYER_ITEM': { const h = hsAny(a); if (h && !h.owner) takeItem(h); return true; }                      // Script::givePlayerItem: the item moves into Diermot's inventory
    case 'SET_HOTSPOT_NAME': { const h = hsAny(a); if (h) { h.name = str(b); h.nameId = b; } return true; }
    case 'SET_HOTSPOT_SCRIPT': {                                                                  // (hotspot, script index): re-point a hotspot's animation (town rooms; the dungeon rooms load theirs from the data)
      if (ROOM < 5) return false;
      if (a === 1079 && !ROOMS[45]) { loadRoom(45).then(() => execWorld(name, a, b, c)); return true; }          // the gatekeeper can only get up once his room is loaded (Diermot may never have been up there)
      const h = hsAny(a), ops = WORLD && WORLD.hs_scripts && WORLD.hs_scripts[b]; if (!h || !ops) return true;
      h.anim_ops = ops; h.pc = 0; h.ctr = 0; h.keepActive = !(a === 1079 || a === 1081); h.active = true; if (a === 1079) h.bg = true;
      if (a === 1079) h.onUnload = () => spawnCastleSkorl(h);                                      // the gatekeeper gets up from his table and goes off to see about the noise
      if (a === 1059) h.onUnload = () => { fields[27] = 1; };                                     // teaAnimHandler: when the distillation is done field 27 = 1
      return true; }
    case 'START_OIL_BURNER': { const h = hsAny(0x424); if (h) { h.rx = 152; h.frame = 1; h.active = true; } return true; }
    case 'FREE_GOEWIN': {                                                                    // Script::freeGoewin: the captive becomes a free character who goes about her schedule (set 7: the apothecary)
      const g = NPCS[1007], cap = ROOMS[31] && ROOMS[31].room.hotspots.find(h => h.id === 1007 && !h.isActor); if (!g) return true;
      if (cap) cap.active = false; g.roomNo = 31; g.active = true; g.px = 161; g.py = 140; g.path = []; g.frame = g.dirFrame = g.start_frames.down; startNpc(g, 7, 0); return true; }
    case 'OPEN_DOOR': case 'CLOSE_DOOR': { const st = joinState(a); if (st) st.closed = name === 'CLOSE_DOOR'; return true; }          // Script::doorOpen / doorClose: the exit join's blocked flag
    case 'JAIL_CLOSE': { const st = joinState(0x2719); if (st) st.closed = true; return true; }                // townHallClose
    case 'MAKE_GOEWIN_FOLLOW': { const g = NPCS[1007]; if (g) { g.run = (g.run || 0) + 1; g.follow = true; g.active = true; g.path = []; } return true; }   // Goewin joins Diermot (her cave schedule is not implemented: she simply follows)
    case 'FIX_GOEWIN': { const g = NPCS[1007]; if (g) { g.follow = false; startNpc(g, 7, 0); } return true; }
    case 'MAKE_GOEWIN_WORK': { const g = NPCS[1007]; if (g) { g.run = (g.run || 0) + 1; g.follow = false; g.path = []; if (g.roomNo === 34) walkTo(g, 179, 130); } return true; }      // goewinShopAnimHandler: she stays at her workbench in the apothecary until the story moves her on
    case 'SET_HOTSPOT_FLAG_MASK': fields[199] = a; return true;                                  // which era's rooms and objects Tell's lists show (header flags 1 cell, 2 town, 4 caves, 8 castle)
    case 'NORMAL_GOEWIN': case 'CLEAR_SEQUENCE_DELAY_LIST': case 'RESET_PATHFINDER': case 'DECREMENT_INVENTORY_ITEMS': return true;
    case 'ENABLE_GARGOYLE_TALK': fields[197] = 1; return true;                                    // Script::enableGargoylesTalk: from Ultar's advice on, the two gargoyles can be talked to (verbsFor)
    case 'TRANSFORM_PLAYER': transformPlayer(); return true;
    case 'PLAY_MUSIC': case 'KILL_SOUND': return true;
    case 'DISPLAY_MESSAGE_2': showMsg(a, b, hsAny(b)); return true;                           // (message id, speaker)
    case 'IS_CHARACTER_IN_ROOM': fields[5] = charRoom(a) === b ? 1 : 0; return true;
    case 'PAUSE_RATPOUCH': return true;
  }
  return false;
}

// ---------------- conversations (HotspotTickHandlers::talkAnimHandler) ----------------
const TALK_MAGIC = 0x424, RESPONSE_MAGIC = 0x1092;
const runTalkScript = id => runScript(String(id), room, 1000);
function pickLine(lines) {
  return new Promise(res => {
    const box = $('talk'); box.textContent = ''; box.style.display = 'block';
    const done = v => { box.style.display = 'none'; res(v); };
    for (const e of lines) { const b = document.createElement('button'); b.textContent = anyString(e[1] & 0x3fff) || '…'; b.onclick = () => done(e); box.appendChild(b); }
    const leave = document.createElement('button'); leave.textContent = '(walk away)'; leave.style.opacity = .6; leave.onclick = () => done(null); box.appendChild(leave);
  });
}
let tapWait = false;
function tapToContinue() {                                                              // conversations advance one box at a time, on a tap
  return new Promise(res => {
    tapWait = true;
    const h = ev => { document.removeEventListener('click', h, true); tapWait = false; if (ev && ev.target === cv) ev.stopPropagation(); res(); };          // the tap that turns the page is not also a tap on the picture
    setTimeout(() => document.addEventListener('click', h, true), 150);
  });
}
// Taidgh's diary (script 3582): six pages, one at a time, on a tap. The script asks for strings 394-399, one too high: page one is 393 and 399 is somebody else's line.
let diaryQ = null;
async function diaryPage(id) {
  if (diaryQ) { diaryQ.push(id); return; }
  diaryQ = [id]; talkOpen = true; PLAYER.path = [];
  try { while (diaryQ.length) { clearBoxes(); say_(str(diaryQ.shift()), undefined, undefined, undefined, { persist: true }); await tapToContinue(); } }
  finally { diaryQ = null; talkOpen = false; tapWait = false; clearBoxes(); }
}
const clearBoxes = () => { for (const b of document.querySelectorAll('.tb')) b.remove(); SPEECH.length = 0; };
let aleServed = false;
async function startTalk(charId, recId) {
  const rec = TALK.records[String(recId)]; if (!rec) return;
  talkOpen = true; aleServed = false; PLAYER.path = []; const npcT = NPCS[charId];
  try {
    if (npcT) holdNpc(npcT, 600000);
    let start = 0; const used = new Set();                                                 // every question is asked once per conversation; when none are left the conversation ends (talk again later to repeat them)
    for (let guard = 0; guard < 60; guard++) {
      if (aleServed) { aleServed = false; used.clear(); }                                  // he has bought his drink: now the innkeeper will answer what he would not before
      const sel = []; let showSel = false, hid = false;
      for (let i = start; i < rec.entries.length; i++) {                                     // TALK_START: which lines can the player say now?
        const e = rec.entries[i]; if ((e[1] >> 14) === 3) continue;
        if (used.has(e)) { hid = true; if (e[0] & 0x8000) break; continue; }                 // (a line already said still ends its group: the next group belongs to a later part of the talk)
        const pre = e[0] & 0x3fff; if (pre === 0 || runTalkScript(pre) !== 0) { sel.push(e); showSel = showSel || (e[1] & 0x3fff) !== TALK_MAGIC; }
        if (e[0] & 0x8000) break;
      }
      if (!sel.length) break;
      const chosen = (showSel && (sel.length > 1 || (hid && BARMEN[charId]))) ? await pickLine(sel) : sel[0];
      if (!chosen) { showMsg(13, charId, hsAny(charId)); break; }                         // walked away: the character looks puzzled
      used.add(chosen); const q = chosen[1] & 0x3fff; chosen[1] |= 0x4000;
      if (q !== TALK_MAGIC) { const t = anyString(q) || ''; clearBoxes(); say_(t, PLAYER.name || 'Diermot', undefined, undefined, { persist: true }); await tapToContinue(); }
      let rn = chosen[2]; if (rn & 0x8000) rn = runTalkScript(rn & 0x7fff);
      let resp, tries = 0;
      do { resp = rec.responses[rn]; if (!resp || !resp[0]) break; rn = runTalkScript(resp[0]); } while (rn !== RESPONSE_MAGIC && ++tries < 20);
      if (!resp) break;
      let d = resp[1]; if (d & 0x8000) d = runTalkScript(d & 0x7fff);
      if (d !== TALK_MAGIC && d) { const t = anyString(d) || ''; clearBoxes(); say_(t, nameOf(charId), undefined, undefined, { persist: true }); await tapToContinue(); }
      let res = resp[2], keep;
      if (res === 0xffff) keep = false; else if (!(res & 0x8000)) keep = true; else { res = runTalkScript(res & 0x7fff); keep = res !== 0xffff; }
      if (!keep) break;
      start = res;
    }
  } finally { talkOpen = false; tapWait = false; clearBoxes(); $('talk').style.display = 'none'; if (npcT) holdNpc(npcT, 1500); }
}

// ---------------- the serf, Ratpouch and the bricks ----------------
function freeSerf() {                                                                            // leather cord cut: RACK_SERF_SCRIPT_ID_2 plays, then Ratpouch takes his place
  const sf = ROOMS[4].H[0x411]; if (!sf || sf.freed) return;
  sf.freed = true; sf.active = true; sf.keepActive = true; sf.anim_ops = sf.rack_ops2; sf.pc = 0; sf.ctr = 0; sf.frame = 3; sf.vw = 48; sf.vh = 25;
  sf.onUnload = () => { sf.active = false; sf.anim_ops = null; sf.keepActive = false; spawnRatpouch(); };
}
function spawnRatpouch() {
  RAT.roomNo = 4; RAT.active = true; RAT.px = RAT.x + RAT.w / 2; RAT.py = RAT.y + RAT.h; RAT.path = []; RAT.frame = RAT.dirFrame = RAT.start_frames.down; RAT.cmd = false;
  if (ROOM === 4 || (remote && remote.n === 4)) say_(str(156), 'Ratpouch');                       // converse(PLAYER, 0x9C): "Thank you, my lord! ..."
  else setTimeout(() => say_(str(156), 'Ratpouch'), 0);
}
const CAVE_ROOMS_ALL = new Set([5, 6, 38, 39, 40, 41]);
const caveDoorSig = () => [10026, 10028, 10030].map(k => JOINS[k] && JOINS[k].state.closed ? 1 : 0).join('');
// Where Ratpouch waits while Diermot is indoors: [room, x, y] near the door. The first five are the original's (ScummVM engines/lure res_struct.cpp roomTranslations: 30 -> 19, 28 -> 18, 34 -> 10,
// 35 -> 19, 36 -> 20); the Town Hall (31 -> 14) was added: he follows Selena to the door. He goes into both inns, and anywhere he is sent with Tell.
const RAT_WAITS = { 30: [19, 212, 150], 28: [18, 190, 128], 34: [10, 172, 154], 35: [19, 66, 146], 36: [20, 160, 136], 31: [14, 166, 140] };
function followTick(a) {
  if (a.id === 1007 && !a.cave && CAVE_ROOMS_ALL.has(a.roomNo)) a.cave = true;                          // (an older save with her inside the caves)
  if (a.errand) return;                                                                               // sent off with Tell: he stays where he was sent
  if (a.stayFor !== undefined) { if (a.stayFor === PLAYER.roomNo && a.staySig === caveDoorSig()) return; a.stayFor = undefined; }       // ...and keeps waiting there until Diermot moves on to another room (or a cave door changes, which lets her come to him)
  if (a === RAT && CAVE_ROOMS_ALL.has(PLAYER.roomNo)) { a.hopAt = 0; return; }                          // Ratpouch is too frightened to go into the caves: he waits outside
  if (PLAYER.roomNo >= 42 && PLAYER.roomNo <= 52) return;                                                 // Diermot is alone in the castle
  if (a.id === 1007 && a.cave && !cavesDone() && CAVE_ROOMS_ALL.has(a.roomNo) && !CAVE_ROOMS_ALL.has(PLAYER.roomNo)) { a.hopAt = 0; return; }       // once she is in the caves she stays there until they are finished, even if Diermot steps outside
  if (a.id === 1007 && a.cave && a.roomNo !== PLAYER.roomNo && !routeOpen(a.roomNo, PLAYER.roomNo)) { a.hopAt = 0; return; }       // Goewin only follows through doors that are open
                                                                        // FOLLOWER tick proc (simplified): stay near the player, and turn up in the player's room a moment after he changes room
  if (a === RAT && a.roomNo === 8 && PLAYER.roomNo === 7) { a.hopAt = 0; return; }                // Ratpouch went ahead and waits in the alley (room 8) until Diermot comes to him
  if (a === RAT && RAT_WAITS[PLAYER.roomNo] && a.roomNo !== PLAYER.roomNo) {                              // a place he does not follow into: he comes as far as the door and waits there
    const [wr, wx, wy] = RAT_WAITS[PLAYER.roomNo];
    if (a.roomNo === wr) { a.hopAt = 0; return; }
    if (!a.hopAt) a.hopAt = performance.now() + 1800;
    else if (performance.now() > a.hopAt) { const R = PR(wr) || ROOMS[wr]; if (!R) return; a.hopAt = 0; const [x, y] = snapToFloor(R, wx, wy); a.roomNo = wr; a.px = x; a.py = y; a.path = []; }
    return;
  }
  if (a.roomNo !== PLAYER.roomNo) {
    if (!a.hopAt) a.hopAt = performance.now() + 1800;
    else if (performance.now() > a.hopAt) { a.hopAt = 0; const side = PLAYER.px > 60 ? -28 : 28; const [x, y] = snapToFloor(PR(PLAYER.roomNo) || ROOMS[PLAYER.roomNo], Math.max(20, Math.min(300, PLAYER.px + side)), PLAYER.py); a.roomNo = PLAYER.roomNo; a.px = Math.max(16, Math.min(304, x)); a.py = y; a.path = []; }
  } else if (!a.path.length && Math.hypot(a.px - PLAYER.px, (a.py - PLAYER.py) * 1.6) > 56) {
    const tx = Math.max(20, Math.min(300, PLAYER.px + (a.px < PLAYER.px ? -30 : 30))); a.path = findPath(a.px, a.py, tx, PLAYER.py, ROOMS[a.roomNo] || PR(a.roomNo)); a.wi = 0; a.onArrive = null;
  }
}
let bumpAt = 0;
function skorlBump() {                                                       // walking into a Skorl gets a growl ("Watch it, 'uman")
  const now = performance.now(); if (now - bumpAt < 4000 || caught || busy || !PLAYER.active) return;
  if (PLAYER.roomNo <= 4) return;                                          // the dungeon Skorl does not say it
  const walkers = [NPCS[1009], NPCS[1011]].filter(a => a && a.active && a.roomNo === PLAYER.roomNo && intersects(a, PLAYER));
  const still = room.hotspots.filter(h => h.name === 'Skorl' && !h.isActor && h.active && h.rect && PLAYER.px > h.rect[0] - 6 && PLAYER.px < h.rect[2] + 6 && Math.abs(PLAYER.py - h.rect[3]) < 14);
  if (walkers.length || still.length) { bumpAt = now; say_(fields[28] ? anyString(3255) || 'Pardon!' : "Watch it, 'uman!", 'Skorl'); }          // (the original's own words for Selena, string 3255: he takes Diermot for her)
}
const cavesDone = () => (fields[19] || 0) >= 22;                                           // talk stage 22: the Eye of Gethryn has been handed over (script 10405), the caves are finished
function goewinHomeCheck() {                                                      // once she is back out of the caves she goes back to work in her shop
  const g = NPCS[1007]; if (!g || !g.cave) return;
  if (CAVE_ROOMS_ALL.has(g.roomNo)) { g.wasIn = true; return; }
  if (!g.wasIn || !g.active || !cavesDone()) return;                                     // (she goes back to her shop only after the caves are done)
  g.cave = false; g.wasIn = false; g.follow = false; g.path = []; g.run = (g.run || 0) + 1; startNpc(g, 7, 0);
  if (g.roomNo === PLAYER.roomNo) say_("That's enough adventure for me! I must get back to the shop.", 'Goewin');
}

// ---------------- Ratpouch chatting while he tags along ----------------
// The original's follower tick (followerAnimHandler) picks a random action from a per-room table now and then (exported to world.json as random_actions; each entry is a schedule set).
// In the Severed Arms and the Magpie Tavern some of those sets have Ratpouch strike up a conversation with a regular: he walks over, says his piece and the other person answers.
// "Once" entries (marked in field 198) happen a single time per game. The sets that only wander about or peer through grilles are left to the follow code.
const CHAT_BIT = set => set - 43;
let chatNext = 0, chatBusy = false, chatStart = 0;
function chatDest(id) {
  const h = (ROOMS[ROOM] && ROOMS[ROOM].H[id]) || NPCS[id];
  return h && h.active !== false && !((h.hflags || 0) & 0x20) && (!h.isActor || h.roomNo === ROOM) ? h : null;
}
async function followerChatter() {
  if (chatBusy && performance.now() - chatStart > 60000 / SPEED) { chatBusy = false; if (RAT) RAT.cmd = false; }       // (a chat cut off by loading a game or changing room must not block the next one)
  if (chatBusy || !RAT || !RAT.active || RAT.cmd || RAT.errand || RAT.roomNo !== ROOM || RAT.stayFor !== undefined || remote || busy || talkOpen || tellOpen || cine || caught) return;
  const now = performance.now(); if (now < chatNext) return;
  chatNext = now + (10000 + Math.random() * 15000) / SPEED;
  const list = WORLD.random_actions && WORLD.random_actions[ROOM]; if (!list) return;
  const [sid, once] = list[Math.floor(Math.random() * list.length)], set = sid >> 10, ops = WORLD.sets[String(set)] || [];
  const talks = ops.filter(o => o[0] === 'TALK_NPC_TO_NPC'); if (!talks.length) return;
  const bit = 1 << CHAT_BIT(set); if (once && ((fields[198] || 0) & bit)) return;
  if (!chatDest(talks[0][1][0])) return;                                                                 // he is not there (Hotspot::actionPrecheck: not in the room, nothing happens)
  if (once) fields[198] = (fields[198] || 0) | bit;
  chatBusy = true; chatStart = performance.now(); RAT.cmd = true; RAT.path = [];
  const ok = () => RAT.active && RAT.roomNo === ROOM && PLAYER.roomNo === ROOM && !talkOpen && !tellOpen && !caught;
  try {
    for (const [, p] of talks) {
      const dest = chatDest(p[0]); if (!dest || !ok()) break;
      const R = ROOMS[ROOM], w = (WORLD.rooms[ROOM].hs_walk || {})[String(p[0])], r = dest.rect;
      const tx = w ? w[0] : dest.isActor ? dest.px : (r[0] + r[2]) / 2, ty = w ? w[1] : dest.isActor ? dest.py : Math.min(r[3] + 34, 170);
      const [sx, sy] = snapToFloor(R, Math.max(20, Math.min(300, tx + (RAT.px < tx ? -22 : 22))), ty); await Promise.race([walkTo(RAT, sx, sy - 8), sleep(9000)]); if (!ok()) break;
      if (p[1]) { say_(str(p[1]), 'Ratpouch'); await sleep(2600); if (!ok()) break; }
      if (p[3]) { say_(str(p[3]), npcName(p[0]), undefined, dest, { speaker: dest }); await sleep(2400); }
    }
  } finally { RAT.cmd = false; chatBusy = false; chatNext = performance.now() + (12000 + Math.random() * 15000) / SPEED; }
}
function worldTick() {
  barmanTick(); skorlBump(); goewinHomeCheck(); followerChatter();
  { const g = NPCS[1011]; if (g && g.active && !caught && !busy && g.roomNo === PLAYER.roomNo && PLAYER.active && !hiddenFromSkorl() && intersects(g, PLAYER)) { caught = true; g.path = []; PLAYER.path = []; PLAYER.onArrive = null; playCatch(); } }          // the castle Skorl catches Diermot like the cell Skorl does
  if (RAT && ++lkT % 25 === 0) linkRat();
  if (++ratT % 6 === 0) { if (RAT && RAT.active && !RAT.cmd) followTick(RAT); const g = NPCS[1007]; if (g && g.active && g.follow) followTick(g); }       // companions walk after Diermot
  const pr = ROOMS[2] && ROOMS[2].H[0x412];                                                       // the prisoner flinches now and then (prisonerAnimHandler) but never leaves the wall
  if (pr && pr.anim_ops) { pr.keepActive = true; if (pr.pc >= pr.anim_ops.length) { if (!pr.again) pr.again = performance.now() + 3000 + Math.random() * 7000; else if (performance.now() > pr.again && !fields[15]) { pr.pc = 0; pr.again = 0; } } }
  const b = ROOMS[2] && ROOMS[2].H[0x2714];
  if (BRICKS.open && b && b.frame > 0 && ++brT % 3 === 0) b.frame--;                           // the wall opens: frame 3 (solid) -> 0 (hole)
}
function pushBricks() {                                                                        // Script::ratpouchPushBricks: the exit is open and Ratpouch goes through it
  BRICKS.open = true; if (ROOM === 2) { const a = cutSound('bricks', .4); if (a) a.play().catch(() => {}); else dsfx('doorOpen'); }      // the Amiga's effect 14, as the wall starts to move
  if (RAT && RAT.active) {
    RAT.cmd = true; RAT.path = [[280, 132], [312, 128]]; RAT.wi = 0;
    RAT.onArrive = () => { RAT.active = false; RAT.cmd = false; RAT.roomNo = 8; say_('The wall swings open and Ratpouch slips into the passage beyond. Follow him.'); };
  }
}
let tellOpen = false;
cv.addEventListener('click', () => { if (tellOpen) { $('talk').style.display = 'none'; tellOpen = false; } }, true);      // clicking the picture dismisses the Tell menu
async function ratCommand(c, A = RAT) {
  const { h, v, item } = c;
  if (!A.active || A.roomNo !== ROOM) return;
  const isRat = A === RAT;
  if (isRat) RAT.cmd = true; else holdNpc(A, 60000);
  const w = h.walk_to || [(h.rect[0] + h.rect[2]) / 2, h.rect[3] + 8];
  await walkTo(A, w[0], w[1] - 8);
  if (isRat && v === 'PUSH' && BRICKS.open) { RAT.cmd = false; return; }
  fields[2] = item ? item.id : 0;
  const a = h.actions[v]; if (a && a.script) { const r = runScript(a.script, room, A.id); if (r > 1) showMsg(r, A.id, h); }   // the hotspot's own action, run as that character (CHARACTER_HOTSPOT_ID 1001 / 1010)
  if (isRat) { if (!BRICKS.open || !RAT.cmd) RAT.cmd = false; } else holdNpc(A, 4000);
}

// the opened passage in room 2 (exit hotspot 10004, exit script 0x555): the exit zone (engine.js) runs the chute below
// The cutscenes run on one clock (seconds from the first picture), so pictures and sounds cannot drift apart. The times are measured in a recording of the Amiga game: notes/amiga.md, "Cutscenes".
const seqFrames = (dir, n) => Promise.all(Array.from({ length: n }, async (_, i) => ({ img: await loadImg(`assets/${dir}/frame_${String(i).padStart(3, '0')}.png`), mod: false })));
const BLACK = { img: Object.assign(document.createElement('canvas'), { width: 320, height: 200 }), mod: false }; BLACK.img.getContext('2d').fillRect(0, 0, 320, 200);
const cutClock = () => { const t0 = performance.now(); return () => (performance.now() - t0) / 1000 * SPEED; };
const cutUntil = async (clock, t) => { while (!(CUT && CUT.stop) && clock() < t) await sleep(Math.max(8, Math.min(100, (t - clock()) * 1000))); };
function cutSound(name, vol, loop) { if (AUDIO_SRC !== 'amiga') return null; const a = new Audio(`assets/amiga/${name}.ogg`); a.volume = vol; a.loop = !!loop; a.preload = 'auto'; return filmSound(a); }
const cutPlay = a => { if (a && !(CUT && CUT.stop)) a.play().catch(() => {}); };
// show frames f from second `at`, `each` seconds apiece; cues = [[second, function], ...] fire on the way
async function cutRun(clock, f, at, each, cues = []) {
  for (let i = 0; i < f.length && !(CUT && CUT.stop); i++) { const t = at + i * each; while (cues.length && cues[0][0] <= t) { const c = cues.shift(); await cutUntil(clock, c[0]); c[1](); } await cutUntil(clock, t); cine = f[i]; }
  await cutUntil(clock, at + f.length * each);
}
const cutQuiet = () => { if (typeof ambienceStop === 'function') ambienceStop(); for (const x of Object.values(sfxEls)) if (!x.paused) x.pause(); };      // the room's drips, fires and squeaks fall silent; the next room starts its own
async function cutFade(sec) { if (CUT && CUT.stop) return; cv.style.transition = `opacity ${sec / SPEED}s linear`; cv.style.opacity = 0; await sleep(sec * 1000); cine = BLACK; cv.style.transition = 'none'; cv.style.opacity = 1; }
// The films themselves, without any effect on the story: the game plays them at their moments, and the room chooser (rooms.js) can show them on their own.
async function chuteFilm() {
  const fall = cutSound('chuteFall', .4), [c1, c2, c3] = await Promise.all([seqFrames('chute1', 25), seqFrames('chute2', 12), seqFrames('chute3', 6)]);      // the Amiga's own falling sound (its sequence 96, tools/amiga_sfx.py): 8.16 s
  await cutFade(.3); const t = cutClock();
  await cutRun(t, c1, 0, .1152, [[.12, () => cutPlay(fall)]]);
  await cutRun(t, [...c2, ...c2, ...c2, ...c2], 2.88, .1408);      // the fall goes round four times
  await cutRun(t, c3, 9.64, .12); await cutFade(.3);
  await cutUntil(t, 13);                                              // dark and silent; he hits the floor in room 7 (its own animation, sound 36)
}
async function endFilm() {
  const amiga = AUDIO_SRC === 'amiga', laugh = cutSound('endLaugh', .3), echo = cutSound('endEcho', .28), tune = amiga ? filmSound(newMusic('assets/amiga/music/sound05.ogg')) : null; if (tune) { tune.volume = .8; tune.loop = true; }
  const [room_, [page1], [page2]] = await Promise.all([seqFrames('endgame1', 139), seqFrames('endgame2', 1), seqFrames('endgame3', 1)]);
  await cutFade(.6); const t = cutClock();
  await cutRun(t, room_, 0, .0852, [[.2, () => cutPlay(laugh)], [8.91, () => cutPlay(echo)]]); await cutFade(.45);                      // her laugh, and its echo as she goes
  await cutUntil(t, 12.52); cine = page1; await cutUntil(t, 12.68); cutPlay(tune);                              // Amiga sound 5, under the closing words
  await cutUntil(t, 43); cine = page2; await cutUntil(t, 73.5);                                                                          // the PC program leaves the first page up for 30.5 s
}
async function barrelFilm() {
  const music = filmSound(newMusic(AUDIO_SRC === 'amiga' ? 'assets/amiga/music/sound06.ogg' : 'assets/barrel/music.ogg')); music.volume = 0.8;      // the Amiga tune (its sound 6) or the DOS AdLib render (track 59)
  const f = await seqFrames('barrel', 177); await cutFade(.6); cutPlay(music); const t = cutClock();
  await cutRun(t, f, 1.04, .1379); cine = BLACK; await cutUntil(t, 25.6); music.pause();                                                 // the tune begins a second before the picture and ends with it
}
async function catchFilm() {
  await loadRoom(1); const f = await seqFrames('catch', 25), t = cutClock();
  await cutRun(t, f, 0, .1, [[1.2, () => { if (!CUT || !CUT.stop) sfx('catch', roomScene(1)); }]]); await cutUntil(t, 3.5);
}
const FILMS = { intro: ['Introduction', () => runIntro(true)], catch: ['Caught by the Skorl', catchFilm], chute: ['Down the chute', chuteFilm], barrel: ['The barrel ride', barrelFilm], end: ['The ending', endFilm] };
let CUT = null;                                                       // set while a film is shown from the chooser: { stop, sounds }
async function showFilm(id) {
  if (CUT || busy || caught || talkOpen || !FILMS[id]) return false;
  if (remote) exitRemote();
  busy = true; const my = CUT = { stop: false, sounds: [] }, loops = stopLoops(), said = msgBox.textContent; cutQuiet(); msgBox.textContent = ''; hover = null; $('hoverLabel').textContent = '';
  const b = document.createElement('button'); b.id = 'filmStop'; b.textContent = 'Stop ■'; b.style.cssText = 'position:absolute;right:10px;bottom:10px;z-index:62;opacity:.7;border:1px solid #c9a24a;background:rgba(20,10,0,.8);color:#f0d080;border-radius:6px;padding:.4em 1em';
  b.onclick = e => { e.stopPropagation(); stopFilm(); }; const esc = e => { if (e.key === 'Escape') stopFilm(); }; document.addEventListener('keydown', esc);
  if (id === 'intro') cine = BLACK; else cv.parentNode.appendChild(b);                 // (the introduction has its own Skip button)
  my.done = (async () => {
    try { await FILMS[id][1](); } finally {
      for (const a of my.sounds) a.pause(); for (const a of Object.values(sfxEls)) if (!a.loop && !a.paused) a.pause();
      document.removeEventListener('keydown', esc); b.remove(); CUT = null; cine = null; cv.style.opacity = 1; msgBox.textContent = said; restoreLoops(loops); if (typeof ambienceSet === 'function') ambienceSet(ROOM); busy = false;
    }
  })();
  await my.done; return true;
}
async function stopFilm() { const c = CUT; if (!c) return; c.stop = true; const i = document.getElementById('introSkip'); if (i) i.click(); await c.done; }
const filmSound = a => { if (CUT && a) CUT.sounds.push(a); return a; };
async function runChute() {                                           // Game::displayChuteAnimation: three full-screen sequences, then the new room (AREA_FLAG = 1: the town)
  if (busy) return; busy = true; skRun++; SKORL.active = false; SKORL.path = [];     // the Skorl's patrol is over once Diermot is in the town (room 7's entry script removes him)
  const sv = stopLoops(); cutQuiet();
  say_('Diermot slips through the opening and falls down a long chute...');
  await chuteFilm();
  fields[82] = 1; PLAYER.active = false;                              // Diermot stays hidden (and the last chute frame stays up) until room 7 is ready: no glimpse of him back in room 2
  await loadRoom(7); setCurrent(7); linkRat();
  PLAYER.roomNo = 7; PLAYER.active = false; PLAYER.path = []; [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[7], 149, 140);
  PLAYER.dirFrame = PLAYER.start_frames.down; PLAYER.frame = PLAYER.dirFrame; fields[76] = 0;
  if (RAT) { RAT.cmd = false; RAT.roomNo = 8; RAT.active = true; const R8 = await loadRoom(8); linkRat(); [RAT.px, RAT.py] = snapToFloor(R8, 133, 128); RAT.path = []; }   // Ratpouch went ahead (exit script 0x555 as Ratpouch: room 8)
  enterRoomSounds(); hover = null; cine = null;
  const fall = ROOMS[7].H[0x416];                                    // room 7's own animation (hotspot 0x416: Diermot tumbling onto the floor and getting up, with sound 36): the playable Diermot only appears once it has finished
  if (fall && fall.anim_ops) {
    fall.active = true; fall.pc = 0; fall.ctr = 0; fall.keepActive = false;
    for (let k = 0; k < 150 && fall.active; k++) await sleep(60);
    fall.active = false;
    PLAYER.px = fall.rx + 16; PLAYER.py = fall.ry + 48 + 4;                          // where he ends up standing
    [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[7], PLAYER.px, PLAYER.py);
  }
  PLAYER.active = true; await sleep(300);
  describeRoom(); busy = false;
}
function spawnCastleSkorl(h) {                                        // 1011: the walking gatekeeper (schedule set 26: down to the cellar, then after Diermot)
  const n = NPCS[1011]; if (!n) return;
  const R = PR(45); const [x, y] = R ? snapToFloor(R, h.x + 16, h.y + 36) : [h.x + 16, h.y + 36];
  n.run = (n.run || 0) + 1; n.roomNo = 45; n.active = true; n.dormant = false; n.px = x; n.py = y; n.path = []; n.frame = n.dirFrame = n.start_frames.down; startNpc(n, 26, 0);
}
async function runEndgame() {                                          // ENDGAME_SEQUENCE: Selena's chamber (139 frames), then the two epilogue pages
  if (busy) return; busy = true; skRun++; stopLoops(); cutQuiet(); PLAYER.active = false; PLAYER.path = [];
  msgBox.textContent = ''; await endFilm();
  say_('The End. Thank you for playing! (the game starts again in 10 seconds)');
  if (!window.__noReload) setTimeout(() => { try { localStorage.removeItem('lureSave'); } catch (e) {} location.href = location.pathname; }, 10000);
}
async function runBarrel(n, x, y) {                                   // Game::displayBarrelAnimation: the trip to the castle, then the new room
  if (busy) return; busy = true; skRun++; stopLoops(); cutQuiet(); PLAYER.active = false; PLAYER.path = [];
  say_('Diermot hides in the barrel and is carried up to the castle...');
  await barrelFilm();
  fields[76] = 0; await loadRoom(n); setCurrent(n);
  PLAYER.roomNo = n; [PLAYER.px, PLAYER.py] = snapToFloor(ROOMS[n], x, y); PLAYER.dirFrame = PLAYER.start_frames.down; PLAYER.frame = PLAYER.dirFrame; PLAYER.active = true; PLAYER.fresh = true; PLAYER.py = Math.floor((PLAYER.py - 1) / 8) * 8 + 7;
  cine = null; enterRoomSounds(); hover = null; describeRoom(); busy = false;
}
function linkRat() {                                                  // make Ratpouch drawable/hittable in every loaded room
  if (!RAT) return; for (const R of Object.values(ROOMS)) if (!R.H[0x3e9]) { R.H[0x3e9] = RAT; R.imgs[0x3e9] = ROOMS[4].imgs[0x3e9]; R.room.hotspots.push(RAT); }
}

// ---------------- Selena (the potion): HotspotTickHandlers::sparkleAnimHandler ----------------
let SEL = null, DIERMOT = null;
async function loadSelena() {
  try { const j = await (await fetch('assets/selena/selena.json', { cache: 'no-store' })).json(); SEL = { ...j, img: (await personPic('selena', 'assets/selena/selena.png')).img, sparkImg: await loadImg('assets/selena/sparkle.png'), on: false }; } catch (e) { SEL = null; }
}
function transformPlayer() {                                                                    // TRANSFORM_PLAYER: a 48x68 sparkle plays over Diermot; at its 6th tick he becomes Selena (or Diermot again)
  if (!SEL) return;
  const spark = { id: 0x425, name: '', sprite: 'sparkle', frames: SEL.sparkle.frames, w: 48, h: 68, layer: 2, hcopy: 200, active: true, frame: 0, rx: PLAYER.px - 30, ry: PLAYER.py - 58, hflags: 0x20 };
  const R = ROOMS[PLAYER.roomNo]; R.imgs[0x425] = { img: SEL.sparkImg, mod: false }; R.room.hotspots.push(spark);
  let t = 0; const iv = setInterval(() => {
    spark.rx = PLAYER.px - 30; spark.ry = PLAYER.py - 58; spark.frame = Math.min(t, SEL.sparkle.frames - 1);
    if (++t === 6) {
      const o = ROOMS[1].imgs[0x3e8]; DIERMOT = DIERMOT || { img: o.img, walk: PLAYER.walk, sf: PLAYER.start_frames };
      if (fields[28] || fields[11] === 2) { fields[28] = 0; SEL.on = false; o.img = DIERMOT.img; PLAYER.walk = DIERMOT.walk; PLAYER.start_frames = DIERMOT.sf; }
      else { fields[28] = 1; SEL.on = true; o.img = SEL.img; PLAYER.walk = SEL.walk; PLAYER.start_frames = SEL.start_frames; }
      PLAYER.frame = PLAYER.dirFrame = PLAYER.start_frames.down;
    }
    if (t > SEL.sparkle.frames + 1) { clearInterval(iv); R.room.hotspots.splice(R.room.hotspots.indexOf(spark), 1); }
  }, 80);
}
function onRoomEntered(n) {                                                                     // Game::playerChangeRoom: outside rooms 31/14 the disguise wears off after a couple of room changes (once field 74 is set)
  if (n === 5 && ROOMS[5] && ROOMS[5].H[0x3e9] && ROOMS[5].H[0x3e9] !== RAT) ROOMS[5].H[0x3e9].active = false;                  // the original room-5 Ratpouch sprite is only where he stood before the dungeon: not visible in the cave
  if (n === 15 && RAT && RAT.active && CAVE_ROOMS_ALL.has(RAT.roomNo)) { const R = PR(15); const [x, y] = R ? snapToFloor(R, 125, 152) : [125, 152]; RAT.roomNo = 15; RAT.px = x; RAT.py = y; RAT.path = []; }          // (an older save with him inside the caves)
  const looking = typeof VISITING !== 'undefined' && VISITING;                                          // a jump with the room chooser (rooms.js) leaves the story alone
  if (n === 38 && RAT && RAT.active && !looking) {                                                                   // Ratpouch will not go into the cave: he waits at the Weregate, wherever he had got to
    if (RAT.roomNo !== 15) { const R = PR(15); const [x, y] = R ? snapToFloor(R, 125, 152) : [125, 152]; RAT.roomNo = 15; RAT.px = x; RAT.py = y; RAT.path = []; RAT.cmd = false; }
    if (!fields[94]) { fields[94] = 1; setTimeout(() => say_("I ain't goin' in there, my lord! I'll wait out 'ere.", 'Ratpouch'), 900); }
  }
  if (n === 49) for (const id of [1092, 1093, 1094]) { const h = hsAny(id); if (h) h.active = false; }                  // no beast on the drawbridge (older saves may still have it switched on)
  if (n !== 31 && n !== 14 && fields[74] && !looking) { let v = fields[29] || 0; if (v) { v--; fields[29] = v; if (!v) setTimeout(() => { try { runScript('3255'); } catch (e) { console.warn(e); } }, 2000); } }
}

// ---------------- save / load (localStorage) ----------------
// Stores the story state: fields, inventory, per-hotspot overrides, doors, conversation progress, character positions and schedule steps.
function snapshot() {
  const hs = {}; const mark = h => { hs[h.id] = { hflags: h.hflags, owner: h.owner, active: h.active, name: h.name, nameId: h.nameId, desc: h.desc, desc2: h.desc2, rx: h.rx, ry: h.ry, frame: h.frame, freed: h.freed }; };
  for (const R of Object.values(ROOMS)) for (const h of R.room.hotspots) if (!h.isActor) mark(h);
  for (const id of Object.keys(HSALL)) if (HSALL[id].__live) mark(HSALL[id]);
  const asked = {}; for (const [k, r] of Object.entries(TALK.records)) asked[k] = r.entries.map(e => e[1]);
  const npcs = {}; for (const n of NPC_LIST) npcs[n.id] = { roomNo: n.roomNo, active: n.active, px: n.px, py: n.py, set: n.curSet, i: n.curI, follow: n.follow, cave: n.cave, name: n.name, nameId: n.nameId };
  return { v: 1, visited: Object.keys(VISITED), mapped: Object.keys(MAPPED), hints: typeof HINT !== 'undefined' ? { ...HINT.had } : {}, fields: { ...fields }, inv: [...INV], groats, hs, joins: Object.fromEntries(Object.entries(JOINS).map(([k, j]) => [k, j.state.closed])), door: DOOR.closed, bricks: BRICKS.open, sel: SEL && SEL.on, asked, npcs,
    room: ROOM, px: PLAYER.px, py: PLAYER.py, rat: RAT && { roomNo: RAT.roomNo, active: RAT.active, px: RAT.px, py: RAT.py } };
}
// ---- saves (for testing): every Save adds a new slot named after the room; Load lists them. The newest is also kept as `lureSave` for ?load=1 and the test scripts.
const ROOM_TITLES = { 1: 'The Cell', 2: 'The Outer Cell', 3: 'The Guard Room', 4: 'The Torture Room', 5: 'Red Cave', 6: 'Beast Cave', 7: 'The Sewer Outlet', 8: 'Alley', 9: 'The Castle Gate', 10: 'Apothecary Lane', 11: 'Alley', 12: 'Magpie Courtyard', 13: 'Castle Wall', 14: 'Middle Street', 15: 'Weregate', 17: 'West Street', 18: 'Smithy Street', 19: 'The Market Place', 20: 'Blackfriars Row', 21: 'Alley', 22: 'Alley', 23: 'Alley', 24: 'Alley', 25: 'Alley', 27: 'Alley', 28: 'The Forge', 29: 'The Severed Arms', 30: "Taidgh's House", 31: 'The Town Hall', 32: 'The Magpie Tavern', 34: 'The Apothecary Shop', 35: 'The Village Shop', 36: "Monk's Lodge", 38: 'Entrance Cave', 39: 'Green Cave', 40: 'Blue Cave', 41: 'Dragon Cave', 42: 'Cellar', 43: 'Kitchen', 44: 'Passage', 45: 'Dining Room', 46: 'Dining Room', 47: 'Drawbridge', 48: 'Gateroom', 49: 'Drawbridge' };
const roomTitle = n => ROOM_TITLES[n] || `Room ${n}`;
const savesList = () => { try { return JSON.parse(localStorage.lureSaves || '[]'); } catch (e) { return []; } };
function savedNote() {                                                                 // no icon: the Save button itself says so for a moment
  const b = $('saveBtn'); if (!b) return; b.textContent = 'Saved'; b.style.color = '#e8c070'; clearTimeout(b._t); b._t = setTimeout(() => { b.textContent = 'Save'; b.style.color = ''; }, 1500);
}
function saveGame() {
  if (caught) return;                                                               // Diermot is dead: nothing worth saving
  try {
    const snap = snapshot(), list = savesList(), base = roomTitle(ROOM), same = list.filter(s => s.base === base).length, name = same ? `${base} (${same + 1})` : base;
    const percent = typeof gamePercent === 'function' ? gamePercent() : 0; snap.percent = percent;
    list.push({ id: Date.now(), base, name, room: ROOM, time: new Date().toLocaleString(), percent, snap });
    localStorage.lureSaves = JSON.stringify(list); localStorage.lureSave = JSON.stringify(snap); savedNote();
  } catch (e) { say_('Could not save: ' + e); }
}
function openLoadMenu() {                                                          // a list of the saved games, newest first; click one to load it
  let o = $('loadMenu'); if (o) { o.remove(); return; }
  o = document.createElement('div'); o.id = 'loadMenu'; o.style.cssText = 'position:fixed;inset:0;z-index:100;background:rgba(0,0,0,.8);display:flex;justify-content:center;align-items:flex-start;padding:min(30px,3vh) min(30px,3vw);overflow:auto;overscroll-behavior:contain;touch-action:pan-y;-webkit-overflow-scrolling:touch';
  const card = document.createElement('div'); card.style.cssText = 'background:#1b1b1b;border:1px solid #8a6a2a;border-radius:8px;padding:10px;min-width:min(320px,100%);max-width:520px;width:100%;margin:auto'; o.appendChild(card);
  const close = () => o.remove(); o.onclick = e => { if (e.target === o) close(); };
  const draw = () => {
    card.textContent = ''; const t = document.createElement('div'); t.textContent = 'Load a saved game'; t.style.cssText = 'color:#e8c070;font-weight:600;padding:2px 4px 8px'; card.appendChild(t);
    const list = savesList().slice().reverse(); if (!list.length) { const n = document.createElement('div'); n.textContent = 'No saved games yet.'; n.style.color = '#999'; card.appendChild(n); }
    for (const s of list) {
      const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:6px;margin:3px 0';
      const b = document.createElement('button'); b.style.cssText = 'flex:1;text-align:left'; b.innerHTML = `<b style="color:#e8c070">${s.name}</b> <span style="color:#8fc;font-size:14px">${s.percent ?? 0}%</span> <span style="color:#999;font-size:14px">${s.time}</span>`; b.onclick = () => { close(); loadGame(s.id); };
      const d = document.createElement('button'); d.textContent = '✕'; d.title = 'delete this save'; d.onclick = () => {                                                       // asks first, in the same row
        const q = document.createElement('div'); q.textContent = `Delete "${s.name}"?`; q.style.cssText = 'flex:1;align-self:center;padding:0 10px;color:#e8c070';
        const yes = document.createElement('button'); yes.textContent = 'Delete'; yes.style.color = '#e06060'; yes.onclick = () => { localStorage.lureSaves = JSON.stringify(savesList().filter(x => x.id !== s.id)); draw(); };
        const no = document.createElement('button'); no.textContent = 'Keep'; no.onclick = () => row.replaceChildren(b, d);
        row.replaceChildren(q, no, yes);
      };
      row.append(b, d); card.appendChild(row);
    }
    const c = document.createElement('button'); c.textContent = 'close'; c.style.marginTop = '8px'; c.onclick = close; card.appendChild(c);
  };
  draw(); document.body.appendChild(o);
}
async function loadGame(id, here = false) {                                                    // a slot id, or (no argument) the newest save
  const list = savesList(), slot = id ? list.find(x => x.id === id) : list[list.length - 1];
  const raw = slot ? JSON.stringify(slot.snap) : localStorage.lureSave; if (!raw) { say_('No saved game.'); return false; }
  if (!here && (caught || !window.__noReload)) {                                    // always into a fresh page, so that nothing of the game being left lives on (Selena's shape, a Skorl already roused, objects moved since)
    let kept = false; try { sessionStorage.lureLoadId = slot ? slot.id : 'last'; kept = true; } catch (e) {}
    if (kept || caught) { skipIntroNext(); location.reload(); return true; }
  }
  const s = JSON.parse(raw); msgBox.textContent = ''; for (const k of Object.keys(VISITED)) delete VISITED[k]; for (const k of (s.visited || [s.room])) VISITED[k] = 1; for (const k of Object.keys(MAPPED)) delete MAPPED[k]; for (const k of [...(s.visited || []), ...(s.mapped || []), s.room]) MAPPED[k] = 1; if (typeof HINT !== 'undefined') HINT.had = { ...(s.hints || {}) }; skRun++; SKORL.active = false; SKORL.path = [];
  for (const k of Object.keys(fields)) delete fields[k]; Object.assign(fields, s.fields); if (fields[197] === undefined) fields[197] = (fields[19] || 0) >= 15 ? 1 : 0; groats = s.groats; DOOR.closed = s.door; BRICKS.open = s.bricks;
  for (const [k, r] of Object.entries(TALK.records)) if (s.asked[k]) r.entries.forEach((e, i) => { e[1] = s.asked[k][i]; });
  await loadRoom(s.room); for (const id of Object.keys(s.hs)) { const h = hsAny(+id); if (h) Object.assign(h, s.hs[id]); }
  for (const [k, c] of Object.entries(s.joins)) if (JOINS[k]) JOINS[k].state.closed = c;
  INV.length = 0; INV.push(...s.inv); selItem = null; renderInv();
  for (const n of NPC_LIST) { const st = s.npcs[n.id]; if (!st) continue; n.run = (n.run || 0) + 1; Object.assign(n, { roomNo: st.roomNo, active: st.active, px: st.px, py: st.py, follow: st.follow, cave: st.cave, name: st.name, nameId: st.nameId, path: [] }); if (st.set && !st.cave) startNpc(n, st.set, st.i); }
  if (fields[67] === 1) { const k = hsAny(1079); if (k && k.active && !(NPCS[1011] && NPCS[1011].active)) execWorld('SET_HOTSPOT_SCRIPT', 1079, 3); }          // saved while the gatekeeper was getting up from his table: he starts again
  if (RAT && s.rat) { Object.assign(RAT, s.rat, { path: [] }); RAT.cmd = false; }
  if (SEL && s.sel) { SEL.on = true; const o = ROOMS[1].imgs[0x3e8]; DIERMOT = DIERMOT || { img: o.img, walk: PLAYER.walk, sf: PLAYER.start_frames }; o.img = SEL.img; PLAYER.walk = SEL.walk; PLAYER.start_frames = SEL.start_frames; }
  const sf = ROOMS[4] && ROOMS[4].H[0x411]; if (sf && s.hs[0x411] && s.hs[0x411].freed) { sf.freed = true; sf.active = false; }
  setCurrent(s.room); PLAYER.roomNo = s.room; PLAYER.active = true; PLAYER.px = s.px; PLAYER.py = s.py; PLAYER.path = []; PLAYER.fresh = true; PLAYER.frame = PLAYER.dirFrame = PLAYER.start_frames.down;          // fresh: saved in a doorway, he stays there until he is told to go
  restoreLockedSkorl(); enterRoomSounds(); say_('Game loaded.'); return true;
}

// ---------------- the barmen: Sid (inn, room 29), Nellie (tavern, 32), Ewan (shop, 35) - HotspotTickHandlers::barmanAnimHandler ----------------
// frames 0-5 walk right, 6-11 walk left, 12 stand; they wander along the bar, polish it or wait. Ewan does two extra routines while Diermot is not in the shop (incl. when he looks in through the window).
const SEQ = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const BARMEN = {
  1056: { room: 29, min: 117, max: 201, rand: [21, 22, 23, 24, 25, 26, 25, 24, 23, 22, 23, 24, 25, 26, 25, 24, 23, 22, 21], fetch: [13, 14, 15, 16, 17, 18, 17, 18, 17, 16, 15, 19, 20], serves: true },
  1065: { room: 32, min: 117, max: 201, rand: [12, 13, 14, 15, 16, 15, 16, 15, 16, 15, 14, 13, 12], fetch: [17, 18, 19, 20, 21, 20, 21, 20, 19, 18, 22, 23], serves: true },
  1078: { room: 35, min: 94, max: 144, rand: SEQ(13, 27), fetch: SEQ(13, 27), extra1: SEQ(28, 48).concat(SEQ(28, 40).reverse().slice(0, 13)), extra2: SEQ(1, 24) },
};
function barmanServe() {                                                                     // Script::barmanServe: the innkeeper comes to Diermot, bends down behind the bar and brings up his ale
  for (const [id, c] of Object.entries(BARMEN)) {
    const h = c.serves && c.room === PLAYER.roomNo && ROOMS[c.room] && ROOMS[c.room].H[id]; if (!h) continue;
    const b = h.bar || (h.bar = { act: 12 }); aleServed = true;
    Object.assign(b, { delay: 0, mode: 'walk', then: 'serve', alt: false, tx: Math.max(c.min, Math.min(c.max, Math.round(PLAYER.px - 16))) });
  }
}
function barmanTick() {
  for (const [id, c] of Object.entries(BARMEN)) {
    const R = ROOMS[c.room], h = R && R.H[id]; if (!h || !h.sprite || !h.active) continue;
    const b = h.bar || (h.bar = { delay: 0, mode: 0, act: 12, x0: h.x, tx: h.x });
    if (b.delay > 0) { b.delay--; continue; }
    if (!b.mode) {
      const pick = 1 + Math.floor(Math.random() * 3);                                          // 1 walk around, 2 polish the bar, 3 wait
      if (pick === 1) { b.mode = 'walk'; b.tx = c.min + Math.floor(Math.random() * (c.max - c.min + 1)); }
      else if (pick === 2) {
        b.mode = 'polish'; b.li = 0; b.list = c.rand; b.alt = false;
        if (c.extra1 && PLAYER.roomNo !== c.room) { if (Math.random() < 0.5) b.list = c.extra1; else { b.list = c.extra2; b.alt = true; h.useAlt = true; h.w = 32; h.rx -= 8; } }       // seen from outside the shop: the longer routines
      } else { b.delay = 10; continue; }
    }
    if (b.mode === 'walk') {
      const dx = h.rx - b.tx;
      if (Math.abs(dx) >= 2) { if (dx > 0) { h.rx -= 2; b.act++; if (b.act >= 12 || b.act < 6) b.act = 6; } else { h.rx += 2; b.act++; if (b.act >= 6) b.act = 0; } h.frame = b.act; }
      else if (b.then) { b.then = null; b.mode = 'polish'; b.li = 0; b.list = c.fetch; b.act = 12; h.frame = 12; }
      else { b.mode = 0; b.act = 12; h.frame = 12; b.delay = 10; }
    } else if (b.mode === 'polish') {
      const f = b.list[b.li++];
      if (f !== undefined) h.frame = f;
      else { if (b.alt) { h.useAlt = false; h.w = 16; h.rx += 8; } b.mode = 0; b.act = 12; h.frame = 12; b.delay = 10; }
    }
    h.rect = [h.rx, h.ry, h.rx + h.w, h.ry + h.h];
  }
}
