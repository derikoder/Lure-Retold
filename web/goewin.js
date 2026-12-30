// Goewin in the cave: Tell commands ("go to the entrance cave and then pull the left skull ...") and following Diermot through the skull-operated doors.
// Her cave schedule (set 13) only wanders about; in the game you steer her with Tell. Here Tell opens a sentence builder: pick commands one after another, then "Go!".
const CAVE_NAMES = { 38: 'entrance', 39: 'green', 40: 'blue', 5: 'red', 6: 'tunnel', 41: "dragon's" };
const CAVE_ROOMS = [38, 39, 40, 5];
const goewinTellable = () => { const g = NPCS[1007]; return !!(g && (g.cave || CAVE_ROOMS_ALL.has(g.roomNo)) && g.active && (CAVE_NAMES[g.roomNo] || g.roomNo === PLAYER.roomNo)); };
function routeOpen(from, to) {                                                       // can a character walk from one room to another right now (no closed door on the way)?
  if (from === to) return true;
  const route = roomRoute(from, to); if (!route) return false;
  let r = from;
  for (const nx of route) {
    const xh = ((WORLD.rooms[r] || {}).exit_hotspots || []).find(q => q.dest === nx && q.hotspot && JOINS[q.hotspot]);
    if (xh && JOINS[xh.hotspot].state.closed) return false;
    r = nx;
  }
  return true;
}
async function goewinCave() {                                                         // script 10040 (the gate opens): Goewin goes into the cave and follows Diermot from now on
  const g = NPCS[1007]; g.run = (g.run || 0) + 1; g.cave = true; g.follow = false; g.path = []; g.active = true;
  await npcGoRoom(g, 38, g.run); g.follow = true;
}
const gsay = t => say_(t, 'Goewin');                                                      // heard wherever he is: the answer to an order
async function goewinSkull(g, c, my) {                                                // walk to a skull and pull/push it: the room's own action script, run as Goewin
  const R = ROOMS[c.room]; const h = R && R.H[c.id]; const a = h && h.actions && h.actions[c.verb];
  if (!a || !a.script) return false;
  const w = (WORLD.rooms[c.room].hs_walk || {})[String(c.id)];
  if (w && !await npcWalk(g, w[0], w[1] - 8, my)) return false;
  if (g.run !== my) return false;
  const r = runScript(String(a.script), roomScene(c.room), 1007);
  if (r > 1 && g.roomNo === PLAYER.roomNo) showMsg(r, 1000, h);                       // e.g. 45: it is already in that position
  await sleep(700); return g.run === my;
}
async function goewinRun(cmds) {
  const g = NPCS[1007]; g.run = (g.run || 0) + 1; const my = g.run; g.follow = false; g.path = []; g.hold = 0;
  for (const n of [38, 39, 40, 5]) if (!ROOMS[n]) await loadRoom(n);
  let ok = true;
  if (cmds.every(c => c.go !== undefined && c.go === g.roomNo)) { gsay("I'm already here, sir."); g.follow = true; g.stayFor = PLAYER.roomNo; g.staySig = caveDoorSig(); return; }
  for (const c of cmds) {
    if (g.run !== my) return;
    if (c.go !== undefined) { ok = await npcGoRoom(g, c.go, my); if (g.run !== my) return; if (!ok) { gsay("I can't get through - the way is shut."); break; } }
    else { if (g.roomNo !== c.room) { gsay("I'm not in the right cave for that."); ok = false; break; } ok = await goewinSkull(g, c, my); if (!ok) break; }
  }
  if (g.run === my) { g.follow = true; g.hold = 0; g.stayFor = PLAYER.roomNo; g.staySig = caveDoorSig(); }                                   // finished (or stuck): she goes back to keeping close to Diermot
}
async function goewinTell() { tellBuilder(NPCS[1007]); }                    // the cave commands use the same sentence builder as Ratpouch's (world.js)
