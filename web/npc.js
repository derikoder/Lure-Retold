// Generic NPC engine for the town: every walking character (chars.json) runs its schedule set (world.json, resource 0x3f06) in the background, like the Skorl loop
// but for any character and any room. Rooms the player is not in are simulated on the exported path grids (ROOMINFO), so characters really walk about the town.
let WORLD = null;
const NPCS = {}, NPC_LIST = [];
const PRCACHE = {};
const CAVE_DOORS = new Set([10026, 10027, 10028, 10029, 10030, 10031]);         // the three skull-operated doors of the cave (38 | 39 | 40 | 5)
const PR = n => { if (ROOMS[n]) return ROOMS[n]; if (!WORLD || !WORLD.rooms[n]) return null; return PRCACHE[n] || (PRCACHE[n] = { n, room: WORLD.rooms[n] }); };      // a room's pathing data even when it is not loaded
const roomsAdj = n => (WORLD.rooms[n] ? WORLD.rooms[n].exits.filter(e => e.new_room).map(e => e.new_room).concat(n === 38 ? [15] : []) : []);     // (the cave's way back to the Weregate is a scripted exit)
function roomRoute(from, to) {                                                                  // BFS over the exit graph
  const q = [[from, []]], seen = new Set([from]);
  for (let i = 0; i < q.length; i++) { const [r, path] = q[i]; if (r === to) return path; for (const nx of roomsAdj(r)) if (!seen.has(nx)) { seen.add(nx); q.push([nx, [...path, nx]]); } }
  return null;
}
async function personPic(id, path) {                                      // a townsperson's sheet: from the chosen graphics set (people/<id>.png, listed in its index.json) or the original
  const dir = ART_SETS[ART], i = dir && (ART_PEOPLE[ART] || []).includes(id) ? await loadImg(`${dir}/people/${id}.png`) : null;
  return i ? { img: i, mod: true } : { img: await loadImg(path), mod: false };
}
async function npcInit() {
  try { WORLD = await (await fetch('assets/world.json', { cache: 'no-store' })).json(); } catch (e) { return; }
  for (const k of ['5', '41']) if (WORLD.rooms[k]) skipBeastRoom(WORLD.rooms[k], +k);                    // characters route around the skipped beast room too
  for (const r of Object.values(WORLD.rooms)) signedExits(r);
  for (const j of WORLD.joins) {                                                                 // every exit-join door exists from the start (a door in a room that is not loaded yet can already be opened/closed by scripts or by Goewin)
    if ([j.h1, j.h2].some(x => x === 10001 || x === 10002 || x === 10004) || JOINS[j.h1]) continue;
    const st = { closed: !!j.blocked }; JOINS[j.h1] = { state: st, frame: j.f1 }; if (j.h2) JOINS[j.h2] = { state: st, frame: j.f2 };
  }
  let chars = {}; try { chars = await (await fetch('assets/chars.json', { cache: 'no-store' })).json(); } catch (e) { return; }
  for (const [id, c] of Object.entries(chars)) {
    if (+id === 1001 || +id === 1002 || !c.walk || !c.walk.down) continue;                               // Ratpouch / the cell Skorl have their own code
    const n = { ...c, isActor: true, talkable: true, active: true, hflags: c.hflags || 0, roomNo: c.room, frame: 0, ctr: 0, pc: 0 };
    n.sprite = c.sprite; actor(n); n.roomNo = c.room; n.dirFrame = n.frame = c.start_frames.down; n.sprPath = `assets/room${c.room}/${c.sprite}`;
    n.imgObj = await personPic(+id, n.sprPath);
    if (+id === 1011) { n.active = false; n.roomNo = 0; n.dormant = true; n.name = 'Skorl'; }                   // the castle's gatekeeper Skorl is not in the world until Minnow's master gets up (spawnCastleSkorl)
    NPCS[+id] = n; NPC_LIST.push(n); n.sched = c.sched;
  }
  try {                                                                                        // Goewin: the walking sheet takes over once she is freed (FREE_GOEWIN)
    const gj = await (await fetch('assets/goewin/goewin.json', { cache: 'no-store' })).json(), cap = (HSALL[1007] || {});
    const g = { id: 1007, name: 'Goewin', desc: cap.desc, desc2: '', verbs: ['Give', 'Talk to', 'Bribe', 'Ask'], actions: cap.actions || {}, hflags: 0, isActor: true, talkable: true, active: false, roomNo: 0, w: 32, h: 48, x: 161, y: 94, hcopy: 48, frames: gj.frames, start_frames: gj.start_frames, walk: gj.walk, sprite: 'sprites/goewin.png', frame: 0, ctr: 0, pc: 0, ycorr: 8 };
    actor(g); g.roomNo = 0; g.dirFrame = g.frame = gj.start_frames.down; g.sprPath = 'assets/goewin/goewin.png'; g.imgObj = await personPic(1007, g.sprPath); NPCS[1007] = g; NPC_LIST.push(g);
  } catch (e) { console.warn('goewin', e); }
  for (const R of Object.values(ROOMS)) linkNpcs(R);
  for (const n of NPC_LIST) if (n.sched && !n.dormant) startNpc(n, n.sched >> 10, n.sched & 0x3ff);
}
function linkDoors(R) {                                                                         // exit-join doors of every room except the cell door / bricks (own code): shared open/closed state per join
  for (const h of R.room.hotspots) {
    if (!h.sprite || h.id === 10001 || h.id === 10002 || h.id === 10004) continue;
    const j = WORLD.joins.find(q => q.h1 === h.id || q.h2 === h.id); if (!j) continue;
    if (!JOINS[j.h1]) { const st = { closed: !!j.blocked }; JOINS[j.h1] = { state: st, frame: j.f1 }; if (j.h2) JOINS[j.h2] = { state: st, frame: j.f2 }; }
    JOINS[h.id].partnerRoom = (HSALL[h.id === j.h1 ? j.h2 : j.h1] || {}).room;
    h.dj = h.id; h.door = JOINS[h.id].frame; h.active = true; h.frame = JOINS[h.id].state.closed ? h.door : 0;
  }
}
function linkNpcs(R) {
  for (const h of R.room.hotspots) { const a = HSALL[h.id]; if (a && a !== h && a.__live && !h.isActor) for (const k of ['hflags', 'owner', 'active', 'name', 'nameId', 'desc', 'desc2', 'actionCtr']) if (a[k] !== undefined) h[k] = a[k]; }     // things changed while this room was not loaded (e.g. the cowbane enabled by a conversation elsewhere) apply when it loads
  if (WORLD) linkDoors(R);                                                                         // characters are drawn/hit in whatever room they are in: no per-room copies
  if (!WORLD) return;
  R.room.hotspots = R.room.hotspots.filter(h => !NPCS[h.id] || (h.id === 1007 && !h.isActor));      // (Goewin's captive sprite stays until she is freed)
  for (const n of NPC_LIST) { R.H[n.id] = n; R.imgs[n.id] = n.imgObj; R.room.hotspots.push(n); }
}
function holdNpc(n, ms) { if (!n || !NPCS[n.id]) return; n.hold = performance.now() + ms; n.path = []; if (n.onArrive) arrive(n); }     // someone is talking to / approaching this character: he stops where he is
function startNpc(n, setNo, i) { n.run = (n.run || 0) + 1; npcLoop(n, n.run, setNo, i); }

const npcSay = (n, id, near) => { const heard = (n.roomNo === ROOM && !remote) || (remote && remote.n === n.roomNo); if (heard && id) say_(str(id), n.name, undefined, near, { speaker: near || n }); };       // heard in the same room, or watched through a window / grille
const npcName = id => { const n = NPCS[id] || (typeof hsAny === 'function' ? hsAny(id) : null); return (n && n.name) || ''; };
async function npcWalk(n, x, y, my) {
  const R = PR(n.roomNo); if (!R) return true;
  if (!await waitHold(n, my)) return false;
  if (n.roomNo === ROOM && !remote) { await Promise.race([walkTo(n, x, y), sleep(9000)]); return n.run === my; }
  const dist = Math.hypot(x - n.px, y - n.py); await sleep(Math.min(14000, Math.max(500, dist * 22)));          // out of sight: arrive after the time the walk would take (~45 px/s)
  [n.px, n.py] = snapToFloor(R, x, y); n.path = []; return n.run === my;
}
async function npcEnterRoom(n, room, from, my) {                                               // appear at the way in from the room we came from
  const R = PR(room); n.roomNo = room; n.active = true; n.path = [];
  const ew = R && R.room.exit_walk && R.room.exit_walk[String(from)];
  const [x, y] = R ? snapToFloor(R, ...(ew ? [ew[0] + 16, ew[1] + 40] : [160, 150])) : [160, 150];
  n.px = Math.max(16, Math.min(304, x)); n.py = Math.min(y, 186); n.frame = n.dirFrame = n.start_frames.down; return n.run === my;
}
async function npcGoRoom(n, target, my) {
  if (n.roomNo === target) return true;
  const route = roomRoute(n.roomNo, target); if (!route) { n.roomNo = target; return true; }
  for (const nx of route) {
    if (!await waitHold(n, my)) return false;
    const from = n.roomNo, ew = WORLD.rooms[from] && WORLD.rooms[from].exit_walk[String(nx)];
    if (!await waitHold(n, my)) return false;
    if (ew && PR(from)) { if (!await npcWalk(n, ew[0] + 16, ew[1] + 40, my)) return false; }
    const xh = (WORLD.rooms[from].exit_hotspots || []).find(q => q.dest === nx && q.hotspot && JOINS[q.hotspot]);       // characters open the door they walk through
    if (xh && JOINS[xh.hotspot].state.closed && CAVE_DOORS.has(xh.hotspot)) return false;                            // the cave doors only open by the skulls
    if (xh && JOINS[xh.hotspot].state.closed) { JOINS[xh.hotspot].state.closed = false; if (from === ROOM && typeof dsfx === 'function') dsfx('doorOpen'); }
    if (!await waitHold(n, my)) return false;
    n.active = false; if (!await sleepRun(n, my, 900)) return false;
    if (!await npcEnterRoom(n, nx, from, my)) return false;
  }
  return true;
}
const waitHold = async (n, my) => { while (n.hold > performance.now() && n.run === my) await sleep(200); return n.run === my; };     // a character being talked to stays put at every step, not only between schedule steps
const hiddenFromSkorl = () => ROOM === 42 && PLAYER.px >= 196 && PLAYER.py <= 154;                // behind the right-hand pillar of the wine cellar the gatekeeper does not notice Diermot
const sleepRun = async (n, my, ms) => { await sleep(ms); return waitHold(n, my); };
async function npcLoop(n, my, setNo, i) {
  const sets = WORLD.sets;
  while (n.run === my) {
    n.curSet = setNo; n.curI = i;                                                              // noted before any pause, so a save made right after he is sent off keeps the errand
    while (n.hold > performance.now() && n.run === my) await sleep(200);
    if (n.run !== my) return;
    const set = sets[String(setNo)]; const step = set && set[i];
    if (!step) { i = 0; if (!await sleepRun(n, my, 800)) return; if (!set || !set.length) return; continue; }
    const [act, p] = step; i++;
    switch (act) {
      case 'SET_ROOM_AND_OFFSET': if (!await npcGoRoom(n, p[0], my)) return; break;
      case 'RESET_PAUSED_LIST': if (!await sleepRun(n, my, 1600)) return; break;
      case 'SET_RAND_DEST': {
        const R = PR(n.roomNo); if (!R) break; const b = R.room.walk_bounds; let x, y;
        for (let t = 0; t < 20; t++) { x = b.x[0] + Math.random() * (b.x[1] - b.x[0]); y = b.y[0] - 8 + Math.random() * (b.y[1] - b.y[0]); if (!blockedIn(R, Math.floor(x / 8), Math.floor((y - 1) / 8))) break; }
        if (!await npcWalk(n, x, y, my)) return; break; }
      case 'WALKING_CHECK': {
        const R = WORLD.rooms[n.roomNo], w = R && R.hs_walk[String(p[0])];
        if (p[0] === 1000) { if (n.roomNo === PLAYER.roomNo && !(n.id === 1011 && hiddenFromSkorl())) { if (!await npcWalk(n, PLAYER.px, PLAYER.py, my)) return; } else if (!await sleepRun(n, my, 1000)) return; }
        else if (w) { if (!await npcWalk(n, w[0], w[1] - 8, my)) return; } else if (!await sleepRun(n, my, 700)) return;
        break; }
      case 'OPERATE': if (!await sleepRun(n, my, 1100)) return; break;
      case 'TALK_NPC_TO_NPC': { if (n.id === 1009 && p[0] === 1078 && remote && remote.n === 35 && (fields[19] || 0) === 23) fields[19] = 24;        // the Skorl and Ewan plot in the shop and Diermot overhears them through the window: Ewan now talks about it
        const heard = n.roomNo === ROOM || (remote && remote.n === n.roomNo), dest = (ROOMS[n.roomNo] && ROOMS[n.roomNo].H[p[0]]) || NPCS[p[0]];
        if (p[1]) { npcSay(n, p[1]); if (!await sleepRun(n, my, heard ? 2600 : 600)) return; }                     // Hotspot::npcTalkNpcToNpc: he says his line (param 1) ...
        if (p[3]) { npcSay({ roomNo: n.roomNo, name: npcName(p[0]) }, p[3], dest); if (!await sleepRun(n, my, heard ? 2400 : 400)) return; }     // ... and the other character answers (param 3)
        break; }
      case 'START_TALKING': npcSay(n, p[0]); if (!await sleepRun(n, my, 1500)) return; break;
      case 'EXEC_SCRIPT': { try { runScript(String(p[0]), null, n.id); } catch (e) { console.warn('npc script', p[0], e); } break; }
      case 'SUPPORT_OFFSET_COND': { let r = 0; try { r = runScript(String(p[0]), null, n.id); } catch (e) { console.warn(e); } if (r !== 0) i = p[1]; break; }
      case 'SET_SUPPORT_OFFSET': { const t = p[0]; if (t >> 10) { setNo = t >> 10; i = t & 0x3ff; } else i = t; break; }
      case 'DISPATCH_ACTION': { const o = NPCS[p[0]]; if (o) startNpc(o, p[1] >> 10 || setNo, p[1] & 0x3ff); break; }
      case 'JUMP_ADDRESS': i = p[0] & 0x3ff; break;
      case 'CLOSE': case 'OPEN': { const j = JOINS[p[0]]; if (j) { const want = act === 'CLOSE';
          if (j.state.closed !== want) { j.state.closed = want; if (typeof dsfx === 'function' && n.roomNo === ROOM) dsfx(want ? 'doorClose' : 'doorOpen'); }
          const dh = hsAny(p[0]), da = dh && dh.actions && dh.actions[act]; if (da && da.script && act === 'CLOSE') { try { runScript(String(da.script), null, n.id); } catch (e) { console.warn('door script', e); } }       // the door's own Close script, run as this character (the Skorl closing the market door locks it again)
        } break; }
      case 'LOOK_THROUGH': case 'TALK_TO_PLAYER': break;
      default: console.log('npc: unhandled', act, p);
    }
    if (!await sleepRun(n, my, 60)) return;
  }
}
