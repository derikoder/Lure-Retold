// Tell, after the original (ScummVM engines/lure: Game::GetTellActions, PopupMenu::ShowItems, Hotspot::doTell and the doGoto / doReturn / doGet / doUse / doGive / doAsk / doDrink handlers).
// "Tell <character> to <command> and then <command> ... Finish", up to 8 commands. Each command is picked in steps, as in the original:
//   1. the verb, from the fixed list (mask 0x6A07FD, alphabetical): Ask Close Drink Get Give Go to Lock Open Operate Pull Push Return Unlock Use
//   2. its object: rooms for Go to; for Use / Drink / Give the things that can be picked up; for the others whatever supports that verb
//   3. Ask <person> for <item>, Give <item> to <person>, Use <item> on <thing>: a second pick
//   4. "and then" (next command) or "Finish". The back entry steps back one stage (the original uses the right mouse button).
// What is listed follows ShowItems: only rooms visited and things the pointer has been over ("found"), nothing excluded from menus, objects tied to a room only when the character will be in that room
// (the rooms already chosen with Go to count), nothing from another era (header flags against the mask set by script op SET_HOTSPOT_FLAG_MASK), and each name once. Data: tools/export_tell.py.
let TELLDATA = null;
const TELL_BIT = { ASK: 18, CLOSE: 7, DRINK: 20, GET: 1, GIVE: 11, GO_TO: 22, LOCK: 8, OPEN: 6, OPERATE: 5, PULL: 4, PUSH: 3, RETURN: 23, UNLOCK: 9, USE: 10 };       // action numbers: bit n-1 of a mask
const TELL_VERBS = [['ASK', 'Ask'], ['CLOSE', 'Close'], ['DRINK', 'Drink'], ['GET', 'Get'], ['GIVE', 'Give'], ['GO_TO', 'Go to'], ['LOCK', 'Lock'], ['OPEN', 'Open'], ['OPERATE', 'Operate'], ['PULL', 'Pull'], ['PUSH', 'Push'], ['RETURN', 'Return'], ['UNLOCK', 'Unlock'], ['USE', 'Use']];
const TELL_JOIN = { ASK: 'for', GIVE: 'to', USE: 'on' };
const TELL_NOT = { 1007: ['ASK', 'DRINK', 'GET', 'GIVE', 'OPERATE', 'UNLOCK', 'USE'] };                 // verbs a character cannot be told to do: Goewin only goes places and works doors and skulls (Close, Go to, Lock, Open, Pull, Push, Return)
const TELL_CAVES = { 38: 'Entrance Cave', 39: 'Green Cave', 40: 'Blue Cave' };
const TELL_MAX = 8;
async function tellLoad() { if (!TELLDATA) { try { TELLDATA = await (await fetch('assets/tell.json')).json(); } catch (e) { TELLDATA = { rooms: {}, hs: {} }; } } }
const tellRoomName = n => TELL_CAVES[n] || roomTitle(n);
const tellHsRoom = (id, L) => (L && L.owner) ? L.owner : (L && L.isActor && L.roomNo) ? L.roomNo : ((TELLDATA.hs[id] || {}).room);                // a carried item's "room" is its carrier
function tellList(ctx, head) {                                                                         // PopupMenu::ShowItems
  const bit = 1 << (TELL_BIT[ctx] - 1), mask = fields[199] || ((TELLDATA.rooms[ROOM] || {}).hdr) || 1, hdrOk = h => h === 15 || (h & mask), out = [], names = new Set();
  for (const [k, r] of Object.entries(TELLDATA.rooms)) {
    const n = +k;
    if (!hdrOk(r.hdr) || (r.flags & 0x20) || !(VISITED[n] || (r.flags & 0x80)) || !(r.mask & bit)) continue;
    out.push({ room: n, label: tellRoomName(n) });
  }
  for (const [k, T] of Object.entries(TELLDATA.hs)) {
    const id = +k; if (!hdrOk(T.hdr) || !(T.mask & bit)) continue;
    const L = hsAny(id), f = L && L.hflags !== undefined ? L.hflags : T.flags;
    if ((f & 0x20) || !(f & 0x80)) continue;                                                           // excluded from menus, or not found yet
    if ((f & 0x10) && tellHsRoom(id, L) !== head) continue;                                           // tied to a room the character will not be in
    if (T.name_id === 0x17A || T.name_id === 0x147 || names.has(T.name_id)) continue;                 // anonymous strangers, and a name already listed
    const name = L && L.name; if (!name) continue;
    names.add(T.name_id); out.push({ id, label: name });
  }
  return out;
}
// The cave skulls need not be pointed at: once Diermot has been in a cave he has seen its skulls, and Goewin can be told to work them (also in games saved before)
function seeSkulls(n) { if (VISITED[n] || MAPPED[n]) for (const h of ROOMS[n].room.hotspots) if (/skull/i.test(h.name || '')) h.hflags = (h.hflags || 0) | 0x80; }
function tellMenu(actor = RAT) { tellBuilder(actor); }
async function tellBuilder(actor) {
  if (tellOpen && $('talk').style.display === 'block' && $('talk').children.length) return; tellOpen = true;                 // (a stale flag from a dismissed menu must not block the next Tell)
  const box = $('talk'); box.textContent = ''; box.style.display = 'block'; box.style.maxHeight = '88%'; box.style.overflowY = 'auto';
  await tellLoad();
  const caves = actor.id === 1007 && (actor.cave || CAVE_ROOMS_ALL.has(actor.roomNo)); if (caves) { actor.cave = true; for (const n of [38, 39, 40]) { if (!ROOMS[n]) await loadRoom(n); seeSkulls(n); } }
  const close = () => { box.style.display = 'none'; box.style.maxHeight = ''; box.style.overflowY = ''; tellOpen = false; };
  const cmds = [], rooms = [actor.roomNo];                                                              // rooms[0] = where the character will be after the Go to commands so far
  const sentence = (upto, extra) => `Tell ${actor.name} to ` + (cmds.slice(0, upto).map(c => c.text).join(' and then ') + (extra ? (upto ? ' and then ' : '') + extra : '') || '...');
  const ask = (head, entries, cancel) => new Promise(res => {                                          // one pop-up: resolves with an entry, 'back' or (first step) 'cancel'
    box.textContent = ''; const h = document.createElement('div'); h.style.cssText = 'color:#e8c070;padding:2px 4px 6px'; h.textContent = head; box.appendChild(h);
    for (const e of entries) { const b = document.createElement('button'); b.textContent = e.label; b.onclick = () => res(e); box.appendChild(b); }
    if (!entries.length) { const t = document.createElement('div'); t.textContent = '(nothing)'; t.style.cssText = 'color:#999;padding:0 4px 4px'; box.appendChild(t); }
    const k = document.createElement('button'); k.textContent = cancel ? '(never mind)' : '↩ back'; k.style.opacity = .65; k.onclick = () => res(cancel ? 'cancel' : 'back'); box.appendChild(k);
  });
  let n = 0, st = 0, cur = null;
  const bad = r => r === 'back' || r === 'cancel';
  while (true) {
    if (!tellOpen) return;
    if (st === 0) {                                                                                      // the verb
      const r = await ask(sentence(n) + (n ? ' and then ...' : ''), TELL_VERBS.filter(([a]) => !(TELL_NOT[actor.id] || []).includes(a)).map(([a, l]) => ({ a, label: l })), n === 0);
      if (!tellOpen) return;
      if (r === 'cancel') { close(); return; }
      if (r === 'back') { n--; st = 3; cur = cmds[n]; continue; }                                         // back to "and then / finish" of the command before
      cur = { a: r.a, p1: null, p2: null, text: r.label, t0: r.label }; cmds[n] = cur; st = 1; continue;
    }
    if (st === 1) {                                                                                      // the object (or, for Go to, the room)
      if (cur.a === 'RETURN') { st = 3; continue; }
      const ctx = (cur.a === 'USE' || cur.a === 'DRINK' || cur.a === 'GIVE') ? 'GET' : cur.a;
      const r = await ask(sentence(n, cur.text + ' ...'), tellList(ctx, rooms[0]));
      if (!tellOpen) return;
      if (bad(r)) { cmds.pop(); st = 0; continue; }
      cur.p1 = r; cur.text = cur.t1 = `${cur.t0} ${r.label}`; if (r.room !== undefined) rooms.unshift(r.room);
      st = TELL_JOIN[cur.a] ? 2 : 3; continue;
    }
    if (st === 2) {                                                                                      // for / to / on ...
      const word = TELL_JOIN[cur.a];
      let list = tellList('GET', rooms[0]);
      if (cur.a === 'GIVE') list = tellPeople(rooms[0], actor);        // (the original's second list is things that can be picked up, which never holds a person: here the people who can be given things)
      if (cur.a === 'ASK') list = tellList('GET', rooms[0]);
      const r = await ask(sentence(n, `${cur.t1} ${word} ...`), list);
      if (!tellOpen) return;
      if (bad(r)) { st = 1; cur.text = cur.t0; continue; }
      cur.p2 = r; cur.text = `${cur.t1} ${word} ${r.label}`; st = 3; continue;
    }
    if (st === 3) {                                                                                      // and then / Finish
      if (n === TELL_MAX - 1) { n++; break; }
      const r = await ask(sentence(n + 1), [{ k: 'more', label: 'and then' }, { k: 'fin', label: 'Finish' }]);
      if (!tellOpen) return;
      if (r === 'back') {                                                                                // to the end of the command just finished
        st = cur.a === 'RETURN' ? 0 : TELL_JOIN[cur.a] ? 2 : 1;
        if (cur.a === 'GO_TO') rooms.shift();
        if (st === 0) cmds.pop(); else cur.text = st === 2 ? cur.t1 : cur.t0;
        continue;
      }
      if (r.k === 'more') { n++; st = 0; continue; }
      n++; break;
    }
  }
  close();
  if (!cmds.length) return;
  if (caves) tellCaves(actor, cmds); else tellRun(actor, cmds);
}
function tellCaves(actor, cmds) {                                                                     // Goewin in the caves: her own executor (goewin.js) works the skulls and the cave doors
  const out = []; let bad = false;
  for (const c of cmds) {
    if (c.a === 'GO_TO') out.push({ go: c.p1.room, text: c.text });
    else if (c.a === 'RETURN') out.push({ go: 38, text: c.text });
    else if ((c.a === 'PULL' || c.a === 'PUSH') && c.p1.id) out.push({ room: (TELLDATA.hs[c.p1.id] || {}).room, id: c.p1.id, verb: c.a, text: c.text });
    else bad = true;
  }
  if (bad) gsay("I can't do that in here, sir.");
  if (out.length) goewinRun(out);
}
function tellPeople(head, actor) {                                                                    // who can be given something: the people (found, not excluded) who are in the room the character will be in
  const out = [], mask = fields[199] || ((TELLDATA.rooms[ROOM] || {}).hdr) || 1;
  for (const [k, T] of Object.entries(TELLDATA.hs)) {
    const id = +k; if (id >= 0x408 || !(T.mask & (1 << (TELL_BIT.GIVE - 1))) || id === actor.id || T.name_id === 0x17A) continue;
    const L = hsAny(id); if (!L || !L.name || !L.isActor || !L.active || L.roomNo !== head) continue;
    if (!(T.hdr === 15 || (T.hdr & mask))) continue;
    const f = L.hflags || 0; if ((f & 0x20) || !(f & 0x80)) continue;
    out.push({ id, label: L.name });
  }
  return out;
}
const tellRoomOf = id => tellHsRoom(id, hsAny(id));
async function tellRun(actor, cmds) {                                                                  // carry out the sentence: Hotspot::doTell queues each command for the character
  actor.errand = true; actor.cmd = true; if (actor !== RAT) actor.hold = 0;
  const home = actor.roomNo;                                                                           // "Return" goes back to where he was told
  const resume = NPCS[actor.id] && actor.curSet ? [actor.curSet, actor.curI || 0] : null;                // an NPC picks his schedule up again afterwards
  if (actor.roomNo === ROOM) say_(str(125), nameOf(actor.id));                                         // TELL script: SET_TALKING string 125
  try {
    for (const c of cmds) { if (!actor.active) break; await tellStep(actor, c, home); await sleep(400); }
  } finally { actor.errand = false; actor.cmd = false; if (actor === RAT) { actor.stayFor = PLAYER.roomNo; actor.staySig = caveDoorSig(); } if (resume) startNpc(actor, resume[0], resume[1]); else if (actor !== RAT) holdNpc(actor, 1500); }
}
async function tellStep(A, c, home) {
  const here = A.roomNo === ROOM, V = c.a;
  const speak = t => { if (here) say_(t, nameOf(A.id)); };
  if (V === 'GO_TO' || V === 'RETURN') {
    A.run = (A.run || 0) + 1; A.path = [];
    if (!await npcGoRoom(A, V === 'RETURN' ? home : c.p1.room, A.run)) speak("I can't get there, sir.");
    return;
  }
  const first = c.p1 && c.p1.id ? hsAny(c.p1.id) : null, second = c.p2 && c.p2.id ? hsAny(c.p2.id) : null;
  const target = (V === 'USE' || V === 'GIVE') ? second : first, item = (V === 'USE' || V === 'GIVE' || V === 'DRINK') ? first : (V === 'ASK' ? second : null);
  if (!target || (V !== 'DRINK' && tellRoomOf(target.id) !== A.roomNo)) { speak("I can't see that here, sir."); return; }         // Hotspot::actionPrecheck: not in the same room, so nothing happens
  if ((V === 'USE' || V === 'GIVE' || V === 'DRINK') && item.owner !== A.id) { speak("I haven't got that, sir."); return; }            // doUse / doGive / doDrink: the item must be in his own inventory
  const R = ROOMS[A.roomNo], h = R && R.H[target.id];
  if (V === 'DRINK') {
    const a = (item.actions || {}).DRINK; if (!a) { speak("I can't drink that."); return; }
    const r = a.script ? runScript(String(a.script), roomScene(A.roomNo), A.id) : 1;
    if (r === 0) { item.owner = 0; if (item.sprite) item.active = false; }
    return;
  }
  const walkToIt = async () => { if (!here) { await sleep(1200); return; } const w = (h && (h.walk_to || (h.rect && [(h.rect[0] + h.rect[2]) / 2, h.rect[3] + 8]))) || (target.isActor ? [target.px - 24 * Math.sign(target.px - A.px || 1), target.py + 8] : null); if (w) await walkTo(A, w[0], w[1] - 8); };
  if (V === 'GET') {
    if (!(TELLDATA.hs[target.id].mask & 1)) { speak("I can't take that, sir."); return; }
    await walkToIt(); const a = (h && h.actions || target.actions || {}).GET; fields[2] = 0;
    const r = a && a.script ? runScript(String(a.script), roomScene(A.roomNo), A.id) : 0;
    if (r === 0) { target.owner = A.id; if (target.sprite) target.active = false; target.desc2 = ''; }                                // moved into his inventory (doGet)
    else if (r > 1) speak("I can't take that, sir.");
    return;
  }
  if (V === 'GIVE') {
    await walkToIt(); fields[2] = item.id; if (!giveAllowed(target, item.id)) { declineGift(target, here); return; }
    const a = (target.actions || {}).GIVE; if (!a || !a.script) { declineGift(target, here); return; }
    const r = runScript(String(a.script), roomScene(A.roomNo), A.id);
    if (r === 0) giveItem(item.id, target.id); else if (r === 999 && here && TALK && TALK.give && TALK.give[fields[6]]) startTalk(target.id, TALK.give[fields[6]]); else if (r > 1) declineGift(target, here);       // he hands it over (it now belongs to that character)
    return;
  }
  if (V === 'ASK') {
    await walkToIt(); fields[2] = item.id; const a = (target.actions || {}).ASK; if (!a || !a.script) return;
    const r = runScript(String(a.script), roomScene(A.roomNo), A.id);
    if (r === 0) { item.owner = A.id; if (item.sprite) item.active = false; if (here) say_(str(32), nameOf(target.id)); }          // doAsk: the character hands the item over
    return;
  }
  if (!h) { speak("I can't do that, sir."); return; }                                                  // Close / Lock / Open / Operate / Pull / Push / Unlock / Use on an object: its own action script, run as him
  if (V === 'USE' && !(h.actions || {}).USE) { speak("I can't do that, sir."); return; }
  if (here) await ratCommand({ h, v: V, item: V === 'USE' ? item : null }, A);
  else { await sleep(1200); fields[2] = V === 'USE' ? item.id : 0; const a = (h.actions || {})[V]; if (a && a.script) runScript(String(a.script), roomScene(A.roomNo), A.id); }
}
