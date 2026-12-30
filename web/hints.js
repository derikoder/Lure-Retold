// Hint system: works out where you are in the game from the game state (items, story fields, rooms) and says what to do next.
// Click "Hint" once for a nudge, again (within 30 s) for the explicit step. Milestones that can't be read from the state any more (an item you gave away) are remembered in HINT.had.
const HINT = { had: {}, lastAt: 0, lastRule: null, level: 0 };
const ROOM_NAMES = { 1: 'the cell', 2: 'the outer cell', 3: 'the guard room', 4: 'the torture room', 7: 'the sewer outlet', 8: 'the alley', 9: 'Castle Gate', 10: 'Apothecary Lane', 12: 'Magpie Courtyard', 17: 'West Street', 18: 'Smithy Street', 19: 'the Market Place', 28: 'the Forge', 29: 'the Severed Arms', 30: "Taidgh's house", 31: 'the Town Hall', 32: 'the Magpie Tavern', 34: 'the Apothecary Workshop', 35: 'the Village Shop' };
const hasItem = n => INV.some(id => HSALL[id] && HSALL[id].name === n);
const had = k => !!HINT.had[k];
function hintTrack() {                                                             // called about once a second
  try {
    const H = HINT.had; for (const id of INV) { const n = HSALL[id] && HSALL[id].name; if (n) H[n] = true; }
    if (ROOMS[1] && ROOMS[1].H[0x418] && ROOMS[1].H[0x418].active) H.fire = true;
    if (PLAYER && PLAYER.roomNo !== 1) H.out = true;
    if (PLAYER && PLAYER.roomNo >= 5 && PLAYER.roomNo !== 40) { for (const k of ['fire', 'out', 'locked', 'Knife', 'Bottle', 'filled', 'rat', 'town']) H[k] = true; }   // being in Turnvale means the escape is behind you (wherever the game was started or loaded)
    if (PLAYER && PLAYER.roomNo >= 3) { H.fire = H.out = H.locked = true; }
    if (fields[9] === 1 && PLAYER.roomNo === 2) H.locked = true;
    if (fields[18]) H.filled = true;
    if (typeof RAT !== 'undefined' && RAT && (RAT.active || RAT.roomNo)) H.rat = true;
    if (fields[82] === 1) H.town = true;
    if (NPCS[1005] && NPCS[1005].name !== 'Stranger') H.mallin = true;
    if (typeof SEL !== 'undefined' && SEL && SEL.on) H.selena = true;
    if (PLAYER && [38, 39, 40].includes(PLAYER.roomNo)) H.caveIn = true;
    if (H['Eye of Gethryn'] && PLAYER && ![5, 6, 38, 39, 40, 41].includes(PLAYER.roomNo)) H.caveOut = true;
    if (PLAYER && PLAYER.roomNo >= 42 && PLAYER.roomNo <= 49) H.castle = true;
    if (typeof fields !== 'undefined' && fields[66] === 1 && PLAYER && PLAYER.roomNo === 49) H.end = true;
  } catch (e) { /* state not ready */ }
}
// each rule: room (where it happens), done() (true = this step is finished), nudge (where/what), full (exactly what to do)
const HINT_RULES = [
  { room: 1, done: () => had('fire'), nudge: 'Look around the cell. Something on the wall could cause a distraction.', full: 'Get (or Pull) the Torch from the wall. It falls onto the straw and sets it alight.' },
  { room: 1, done: () => had('out'), nudge: 'The fire will bring the Skorl in. Be ready to slip out past him.', full: 'Wait until the Skorl has come into the cell to deal with the fire, then walk out through the door into the outer cell. Do not let him catch you.' },
  { room: 2, done: () => had('locked') || had('Knife'), nudge: 'Shut the Skorl in before he comes after you.', full: 'In the outer cell use Close, then Lock, on the cell door.' },
  { room: 3, done: () => had('Knife') && had('Bottle'), nudge: 'The next room has things worth taking.', full: 'Go through the right-hand exit to the guard room and Get the Knife and the Bottle.' },
  { room: 3, done: () => had('filled') || had('rat'), nudge: 'Your bottle has nothing in it. There is a barrel of something strong here.', full: 'Use the Bottle on the barrel\'s Tap to fill it with liquor.' },
  { room: 4, done: () => had('rat'), nudge: 'Someone in the torture room needs freeing.', full: 'Go on to the torture room, Talk to the Serf, then Use the Knife on the leather cord that holds him. He becomes Ratpouch.' },
  { room: 2, done: () => had('filled') && !hasItem('Bottle') || BRICKS.open || had('town'), nudge: 'The prisoner in the outer cell looks thirsty.', full: 'Give the filled Bottle to the Prisoner in the outer cell.' },
  { room: 2, done: () => BRICKS.open || had('town'), nudge: 'There is a wall of bricks that Diermot cannot move alone.', full: 'Click Ratpouch with the Tell verb and choose the command to push the bricks.' },
  { room: 2, done: () => had('town'), nudge: 'The wall has opened.', full: 'Walk through the hole in the right-hand wall of the outer cell.' },
  { room: 18, done: () => had('mallin'), nudge: 'Find the people of Turnvale. Strangers will tell you their names if you talk to them.', full: 'Go to Smithy Street (the way ahead from the alley) and Talk to Mallin, who wanders about. Be patient until he turns up.' },
  { room: 28, done: () => had('Tinderbox'), nudge: 'The blacksmith may know something about your escape.', full: 'Go to the Forge, Talk to Luthern about the escape and Wulf, then Get the Tinderbox.' },
  { room: 35, done: () => had('Gem') || had('Flask'), nudge: 'The shopkeeper deals in curios and might trade.', full: 'Give the Metal Bar to the man in the Village Shop and ask him about it. He gives you a Gem.' },
  { room: 32, done: () => had('Flask'), nudge: 'The tavern keeper likes pretty things.', full: 'In the Magpie Tavern Give the Gem to Nellie and ask about the flask and the gem.' },
  { room: 32, done: () => (fields[19] || 0) >= 3, nudge: 'Someone in the tavern might know about the woman held captive.', full: 'Bribe Morkus in the Magpie Tavern, then Talk to him again about Goewin.' },
  { room: 28, done: () => (fields[19] || 0) >= 4, nudge: 'The Flask belongs to someone.', full: 'Take the Flask to Luthern at the Forge: Give it to him, then ask about the news and the arrest.' },
  { room: 12, done: () => hasItem('Lockpick') || had('Lockpick') || fields[24] === 1, nudge: 'Someone in the courtyard likes poetry. Someone in the inn knows Taidgh.', full: 'Talk to Grub in Magpie Courtyard about the goat and poetry (twice), and to Edwina at the Severed Arms about Taidgh, to get a Lockpick.' },
  { room: 19, done: () => fields[24] === 1, nudge: 'A locked door in the market square needs opening, and Ratpouch is good at that.', full: 'In the Market Place Give the Lockpick to Ratpouch, then Tell him to pick the lock of the door.' },
  { room: 30, done: () => fields[27] === 1, nudge: "Taidgh's house holds something you can use.", full: "Open the door and go in. Look at the Diary and the Apparatus, then Use the Tinderbox on the Oil Burner." },
  { room: 30, done: () => had('selena') || had('town') && had('Potion'), nudge: 'The apparatus is working. The Flask is for filling.', full: 'Use the Flask on the Tap of the apparatus, then go to the Market Place and Drink from the Flask.' },
  { room: 31, done: () => NPCS[1007] && NPCS[1007].roomNo === 34, nudge: 'Selena can talk to people Diermot cannot.', full: 'As Selena go to the Town Hall and Talk to the official about releasing Goewin.' },
  { room: 34, done: () => hasItem('Book') || had('Book'), nudge: 'Goewin is at work in the apothecary and needs helping, then Mallin has something for you.', full: 'Talk to Goewin in the Apothecary Workshop, then return to Smithy Street and ask Mallin ("yes, certainly") to get the Book.' },
  { room: 36, done: () => had('Statue') || hasItem('Statue'), nudge: 'The monks want their stolen Book back.', full: "Take the Book to Brother Toby in the Monk's Lodge (Blackfriars Row) and Give it to him. Talk to him again for what he knows about the gate." },
  { room: 34, done: () => (fields[19] || 0) >= 14, nudge: 'Goewin the apothecary can make something for the Dragon.', full: 'Talk to Goewin in the Apothecary Workshop and ask for an infusion of the three herbs you were told about.' },
  { room: 28, done: () => had('Cowbane'), nudge: 'She is out of one herb. Someone at the forge knows where it grows.', full: 'Look at the forge (Smithy Street area): get the Cowbane that grows outside, after Catriona or the story leads you to it.' },
  { room: 34, done: () => had('Potion'), nudge: 'Take the herb back to Goewin.', full: 'Give the Cowbane to Goewin and wait; talk to her until the Potion is ready.' },
  { room: 29, done: () => (fields[19] || 0) >= 15, nudge: 'Someone in the inn knows the gargoyles.', full: 'Talk to Ultar at the Severed Arms (twice) to learn the gargoyles\' names.' },
  { room: 15, done: () => (fields[19] || 0) >= 16, nudge: 'The Weregate is guarded.', full: 'Talk to the gargoyle at the Weregate.' },
  { room: 34, done: () => (fields[19] || 0) >= 17, nudge: 'Only a woman can pass the gargoyles.', full: 'Ask Goewin to help open the Weregate; she will meet you there.' },
  { room: 15, done: () => (fields[19] || 0) >= 19, nudge: 'Meet Goewin at the Weregate.', full: 'Talk to Goewin at the Weregate (before she gives up) to open the gate.' },
  { room: 38, done: () => had('caveIn'), nudge: 'The caves beyond the gate are a puzzle of skull doors.', full: 'Pull the right skull in the Entrance Cave and go on; use Tell on Goewin to work the skulls you cannot reach.' },
  { room: 41, done: () => had('Eye of Gethryn'), nudge: 'The Dragon is at the end of the caves.', full: 'Use the Potion on the Dragon, then talk to it to get the Eye of Gethryn.' },
  { room: 15, done: () => had('Eye of Gethryn') && had('caveOut'), nudge: 'Time to leave the caves.', full: 'Work the skulls back to the Entrance Cave and leave by the Weregate.' },
  { room: 35, done: () => (fields[19] || 0) >= 24, nudge: 'Mallin warned about a suspicious Skorl.', full: 'Watch the Village Shop window from the Market Place until the Skorl goes in and talks to Ewan.' },
  { room: 35, done: () => had('castle'), nudge: 'Ewan has a plan to get you into the castle.', full: 'Talk to Ewan in the shop and agree to take his place in the barrel.' },
  { room: 45, done: () => (fields[19] || 0) >= 5 && had('castle'), nudge: 'The boy Minnow can help.', full: 'In the Dining Hall tell Minnow you have come for Selena, and to tell the Skorl there is someone in the cellar.' },
  { room: 43, done: () => had('Tongs') && had('Fat'), nudge: 'The kitchen has things you need.', full: 'In the Kitchen look at the carcass, then take the Fat and the Tongs.' },
  { room: 42, done: () => fields[64] === 1 || fields[63] === 2, nudge: 'Get the gatekeeper drunk.', full: 'Look at the cask in the Cellar, Use the Tongs on the bung, then hide behind the right-hand pillar until the Skorl has drunk himself to sleep.' },
  { room: 48, done: () => fields[66] === 1, nudge: 'The Gate Room has a lever and a winch.', full: 'Use the Fat on the lever, Tell Minnow to pull it, and Operate the winch while he holds it.' },
  { room: 46, done: () => had('end'), nudge: 'The drawbridge is down.', full: 'Climb the stairs to the balcony of the Dining Hall, take the passage up and walk across the drawbridge.' },
];
function hintNext() {                                                              // the first step after the furthest one already done: progress only moves forward
  let hi = -1; HINT_RULES.forEach((r, i) => { try { if (r.done()) hi = i; } catch (e) {} });
  return HINT_RULES[hi + 1] || (hi < HINT_RULES.length - 1 ? null : null);
}
function hint() {
  hintTrack();
  const r = hintNext(), now = performance.now();
  if (!r) { say_('Hint: you have finished everything this hint system knows about. Keep exploring: the monks (take them the Book), Goewin\'s infusion, then the gargoyles and the Weregate.'); return; }
  HINT.level = (r === HINT.lastRule && now - HINT.lastAt < 30000) ? Math.min(HINT.level + 1, 1) : 0;
  HINT.lastRule = r; HINT.lastAt = now;
  const where = ROOM !== r.room && ROOM_NAMES[r.room] ? ` (Head for ${ROOM_NAMES[r.room]}.)` : '';
  say_('Hint: ' + (HINT.level ? r.full : r.nudge + ' Click Hint again for more.') + where);
}
setInterval(hintTrack, 1000);                                                    // the Hint button itself lives in the Settings menu (engine.js)

function gamePercent() {                                                           // how far through the walkthrough: the furthest hint step already done, as a percentage
  hintTrack(); let hi = -1; HINT_RULES.forEach((r, i) => { try { if (r.done()) hi = i; } catch (e) {} });
  return Math.min(100, Math.round((hi + 1) / HINT_RULES.length * 100));
}
