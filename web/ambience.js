// Background ambience for the rooms after the dungeon (Turnvale, the caves, the castle). A best guess: the original plays MIDI/sample ambience per room from native sound tables
// that are not decoded, so each room gets a few layers picked from the Amiga samples by what the room is (birds and dogs in the streets, the anvil near the forge, drips in caves...).
// Layer: { f: [sample files], loop: true (steady loop) | gap: [min, max] seconds between random one-shots, vol, rate: random pitch spread }
const AMB_DIR = 'assets/amiga/all/';
const AS = { finch: '8128_finch1b.ogg', robin: '8129_robin1b2.ogg', dog1: '816d_dog1.ogg', dog2: '816e_dog2.ogg', drip: '411b_drip1.ogg', water: '816f_water1b.ogg', anvil: '8124_rolanvil1b.ogg', bell: '812a_rolbell1b.ogg',
  glass: '8126_glassdown1b.ogg', pour: '411e_pourliq1b.ogg', laugh: '8130_laugh7.5.ogg', flaff: 'c139_femalaff.ogg', fekko: 'c13a_femeko10.ogg', dragon: '8131_dragonbreath1b.ogg', snore: '8132_snore1b.ogg',
  aarg: '812e_aarg7a.ogg', pig: '812d_pigarg7.5.ogg', chain: 'c137_drawbridge1.ogg', hoist: 'c138_hoistankor1b.ogg', fire: '../fire.ogg', swish: '812b_swish2b.ogg' };
const STREET = [{ f: [AS.finch, AS.robin], gap: [5, 14], vol: .22, rate: .08 }, { f: [AS.dog1, AS.dog2], gap: [25, 60], vol: .16, rate: .1 }];
const AMBIENCE = {
  7: [{ f: [AS.water], loop: true, vol: .35 }, { f: [AS.drip], gap: [4, 9], vol: .25, rate: .1 }],                                  // the sewer outlet
  8: STREET, 11: STREET, 13: STREET, 14: STREET, 15: STREET, 17: STREET, 19: STREET, 21: STREET, 22: STREET, 23: STREET, 24: STREET, 25: STREET, 27: STREET,
  9: [...STREET, { f: [AS.chain], gap: [18, 40], vol: .12 }],                                                                      // castle gate: the odd clank of chains
  10: STREET,
  12: [...STREET, { f: [AS.laugh, AS.flaff], gap: [30, 60], vol: .1 }],                                                              // magpie courtyard: a laugh from the tavern
  18: [...STREET, { f: [AS.anvil], gap: [2.5, 5], vol: .32 }],                                                                      // smithy street: the smith at work
  20: [...STREET, { f: [AS.bell], gap: [25, 50], vol: .28 }],                                                                       // blackfriars row: the monastery bell
  28: [{ f: [AS.fire], loop: true, vol: .3 }, { f: [AS.anvil], gap: [3, 7], vol: .38 }],                                             // the forge
  29: [{ f: [AS.fire], loop: true, vol: .15 }, { f: [AS.pour, AS.glass], gap: [10, 22], vol: .2 }, { f: [AS.laugh], gap: [35, 70], vol: .1 }],   // the severed arms
  30: [{ f: [AS.drip], gap: [9, 20], vol: .12 }],
  31: [{ f: [AS.finch], gap: [18, 40], vol: .08 }],
  32: [{ f: [AS.fire], loop: true, vol: .15 }, { f: [AS.pour, AS.glass], gap: [8, 18], vol: .22 }, { f: [AS.laugh, AS.flaff, AS.fekko], gap: [18, 40], vol: .15 }],   // the magpie tavern
  34: [{ f: [AS.drip, AS.pour], gap: [6, 14], vol: .15 }],                                                                           // apothecary workshop
  36: [{ f: [AS.bell], gap: [35, 70], vol: .12 }, { f: [AS.finch], gap: [10, 25], vol: .1 }],                                        // monk's lodge
  38: [{ f: [AS.drip], gap: [3, 8], vol: .3, rate: .15 }], 39: [{ f: [AS.drip], gap: [3, 8], vol: .3, rate: .15 }], 40: [{ f: [AS.drip], gap: [3, 8], vol: .3, rate: .15 }],
  5: [{ f: [AS.drip], gap: [3, 8], vol: .28, rate: .15 }],
  41: [{ f: [AS.dragon], gap: [2.5, 4.5], vol: .4 }, { f: [AS.drip], gap: [6, 12], vol: .2 }],                                       // the dragon's cave: slow breathing
  42: [{ f: [AS.drip], gap: [4, 9], vol: .22, rate: .1 }],                                                                          // wine cellar
  43: [{ f: [AS.fire], loop: true, vol: .3 }],                                                                                      // kitchen range
  44: [{ f: [AS.drip], gap: [8, 16], vol: .12 }],
  45: [{ f: [AS.snore], gap: [1.5, 3], vol: .28, rate: .15 }, { f: [AS.aarg, AS.pig], gap: [12, 28], vol: .18 }],                    // dining hall: sleeping Skorl
  46: [{ f: [AS.snore], gap: [1.2, 2.6], vol: .32, rate: .15 }, { f: [AS.aarg, AS.pig], gap: [10, 24], vol: .2 }],
  47: [{ f: [AS.chain], gap: [8, 16], vol: .14 }], 49: [{ f: [AS.chain], gap: [8, 16], vol: .14 }],                                  // the drawbridge chains
  48: [{ f: [AS.hoist, AS.chain], gap: [5, 11], vol: .3 }],                                                                          // gate room: the winch mechanism
};
let ambNow = null, ambGen = 0;
const ambPending = new Set();
function ambienceStop() {
  ambGen++;
  if (ambNow) { for (const t of ambNow.timers) clearTimeout(t); for (const l of ambNow.loops) { try { l.pause(); } catch (e) {} } }
  ambNow = null;
}
function ambienceSet(n) {
  ambienceStop();
  if (typeof AUDIO_SRC !== 'undefined' && AUDIO_SRC !== 'amiga') return;                  // the DOS (AdLib) setting has no samples
  const layers = AMBIENCE[n]; if (!layers) return;
  const gen = ambGen, st = { timers: [], loops: [] }; ambNow = st;
  const rnd = (a, b) => a + Math.random() * (b - a);
  for (const L of layers) {
    if (L.loop) {
      const el = new LoopEl(AMB_DIR + L.f[0]); el.volume = L.vol; st.loops.push(el);
      el.play().catch(() => ambPending.add(() => { if (gen === ambGen) el.play().catch(() => {}); }));
    } else {
      const fire = () => {
        if (gen !== ambGen) return;
        const a = new Audio(AMB_DIR + L.f[Math.floor(Math.random() * L.f.length)]); a.volume = Math.min(1, L.vol * rnd(.75, 1.15)); a.playbackRate = 1 + (L.rate ? rnd(-L.rate, L.rate) : 0);
        a.play().catch(() => {});
        st.timers.push(setTimeout(fire, rnd(L.gap[0], L.gap[1]) * 1000));
      };
      st.timers.push(setTimeout(fire, rnd(.5, L.gap[1]) * 1000));
    }
  }
}
window.addEventListener('click', () => { for (const f of [...ambPending]) { ambPending.delete(f); f(); } }, true);               // loops wait for the first click (browsers block audio until then)
