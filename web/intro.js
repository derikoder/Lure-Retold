// The introduction before the game, played like a video: one soundtrack with the four tunes in their places (tools/render_intro_soundtrack.py), and the picture shown at any moment is
// looked up from the soundtrack's own position, so sound and pictures cannot drift apart. It cannot be clicked through; "Skip Intro" (or Esc) leaves it. See notes/intro.md.
// The first screen is the title with Play / Skip buttons: browsers only allow audio after a click, and it lets a returning player jump straight into the game.
const INTRO_DIR = 'assets/intro/';
const INTRO_FRAMES = { 0x40: 77, 0x42: 101, 0x44: 243, 0x24: 1, 0x46: 124, 0x48: 6 };
// ---- TIMING. Each row: [second of the soundtrack, what happens]. Pictures are [scene, frame].
//   show: appears at once    in: fades in    run: [scene, first frame, last frame, seconds per frame]    out: starts to fade to black
// The tunes themselves are placed in tools/render_intro_soundtrack.py; the comments show where they start.
const INTRO_FILM = {
  amiga: [                                                          // measured frame by frame in a recording of the Amiga game
    [0.62, { show: [0x40, 0] }],                                    // 0.00 Sound 1   "The Kingdom was at peace"
    [20.78, { out: 1 }], [21.50, { run: [0x40, 1, 75, .121] }],     //                the messenger
    [30.58, { out: 1 }], [31.26, { show: [0x40, 76] }],             //                "The King and his companions"
    [39.62, { out: 1 }], [40.22, { run: [0x42, 0, 99, .14] }],      // 39.60 Sound 2  the cliff
    [54.18, { out: 1 }], [54.86, { show: [0x42, 100] }],            //                the uprising in the town
    [69.30, { out: 1 }], [69.90, { run: [0x44, 0, 242, .1] }],      // 69.28 Sound 3  the moonlit ruins
    [94.30, { out: 1 }], [94.98, { show: [0x24, 0] }],              //                "As dawn's cold fingers"
    [120.82, { out: 1 }], [121.42, { run: [0x46, 0, 123, .12] }],   // 120.80 Sound 4 the armies
    [137.50, { out: 1 }], [138.10, { show: [0x48, 0] }], [139.10, { out: 1 }], [139.70, { show: [0x48, 1] }], [140.70, { out: 1 }], [141.30, { show: [0x48, 2] }],          // the battle
    [142.30, { out: 1 }], [142.90, { show: [0x48, 3] }], [143.86, { out: 1 }], [144.46, { show: [0x48, 4] }], [145.46, { out: 1 }], [146.06, { show: [0x48, 5] }],
    [147.06, { out: 1 }], [147.66, { show: [0x22] }],               // 157.81 silence the final text
    [159.58, { out: 1 }], [160.20, { end: 1 }],
  ],
  adlib: [                                                          // the DOS program's times (Lure.exe 0xa4bc)
    [0, { in: [0x40, 0] }], [17.16, { run: [0x40, 0, 76, .14] }],   // 0.00 track 1; the last frame is the next text page
    [36.60, { run: [0x42, 0, 100, .14] }],                          // 32.60 track 2
    [81.20, { run: [0x44, 0, 242, .08] }],                          // 81.20 track 3
    [100.64, { show: [0x24, 0] }],                                  // 116.80 track 4
    [132.76, { run: [0x46, 0, 123, .14] }], [150.12, { out: 1 }], [152.10, { show: [0x48, 0] }], [153.78, { out: 1 }], [155.64, { show: [0x48, 1] }], [157.28, { out: 1 }], [159.11, { show: [0x48, 2] }],
    [160.85, { out: 1 }], [162.68, { show: [0x48, 3] }], [164.48, { out: 1 }], [166.31, { show: [0x48, 4] }], [168.07, { out: 1 }], [169.90, { show: [0x48, 5] }],
    [171.68, { out: 1 }], [173.51, { in: [0x22] }], [208.40, { out: 1 }], [210.23, { end: 1 }],
  ],
  logos: [                                                          // before the soundtrack: three companies and the title, 3 s each between fades
    [0, { in: [0x18] }], [4.83, { out: 1 }], [6.66, { in: [0x1a] }], [11.49, { out: 1 }], [13.32, { in: [0x1e] }], [18.15, { out: 1 }], [19.98, { in: [0x1c] }], [24.81, { out: 1 }], [26.64, { end: 1 }],
  ],
};
// Fades as on the machines: DOS 64 steps of two screen refreshes (1.83 s, in and out), Amiga 15 steps of 1/25 s (0.6 s, out only)
const INTRO_FADES = { dos: { steps: 64, step: 2 / 70, size: 4 }, amiga: { steps: 15, step: 1 / 25, size: 17 } };
function introWanted() {
  const q = new URLSearchParams(location.search);
  if (q.get('intro') === 'auto') return true;                                              // Restart game
  if (window.__noIntro || q.has('nointro') || q.get('load') || q.get('room')) return false;
  try { if (sessionStorage.lureSkipIntro) { sessionStorage.removeItem('lureSkipIntro'); return false; } } catch (e) {}
  return true;
}
function playIntroNext() { location.href = location.pathname + '?intro=auto'; }          // Restart game: the introduction starts at once, without the title screen's buttons
function skipIntroNext() { try { sessionStorage.lureSkipIntro = '1'; } catch (e) {} }          // a restart or a reload after death goes straight to the game
async function runIntro(show) {                                       // show: from the room chooser, over the game (no title screen, nothing reloaded)
  if (!show && !introWanted()) return;
  let ended = false, sound = null;
  const ov = document.createElement('div'); ov.id = 'intro';
  ov.style.cssText = 'position:fixed;inset:0;z-index:300;background:#000;display:flex;align-items:center;justify-content:center;user-select:none;-webkit-user-select:none;touch-action:manipulation';
  const c = document.createElement('canvas'); c.width = 320; c.height = 200; c.style.cssText = 'width:min(100vw,160vh);height:auto;display:block';
  const ctx = c.getContext('2d'); ov.appendChild(c); document.body.appendChild(ov);
  const btnCss = 'font:inherit;font-size:clamp(14px,3.2vmin,22px);padding:.5em 1.2em;margin:0 .5em;border-radius:6px;border:1px solid #c9a24a;background:rgba(20,10,0,.8);color:#f0d080;cursor:pointer';
  const skip = document.createElement('button'); skip.id = 'introSkip'; skip.textContent = show ? 'Stop ■' : 'Skip Intro ▶▶'; skip.style.cssText = btnCss + ';position:absolute;right:10px;bottom:10px;margin:0;opacity:.55;font-size:clamp(12px,2.4vmin,16px)';
  skip.onclick = e => { e.stopPropagation(); finish(); };
  const img = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = INTRO_DIR + src; });
  const cache = {};
  const frames = id => cache[id] || (cache[id] = Promise.all(Array.from({ length: INTRO_FRAMES[id] }, (_, i) => img(`a${id.toString(16)}/${String(i).padStart(3, '0')}.png`))));
  const still = id => cache['s' + id] || (cache['s' + id] = img(`still_${id.toString(16)}.png`));
  const amiga = (new URLSearchParams(location.search).get('audio') || 'amiga') === 'amiga';                  // same choice as the sound setting: the Amiga tunes or the DOS AdLib tracks
  const stills = new Set([0x18, 0x1a, 0x1e, 0x1c, 0x22]);
  const load = async film => { const ids = new Set(film.flatMap(([, d]) => { const p = d.show || d.in || d.run; return p ? [p[0]] : []; })), got = {}; await Promise.all([...ids].map(async id => { got[id] = stills.has(id) ? [await still(id)] : await frames(id); })); return got; };
  // What a film shows at second t: a picture and a fade level
  const lookup = (film, t) => {
    let k = -1; while (k + 1 < film.length && film[k + 1][0] <= t) k++;
    if (k < 0) return { k, pic: null };
    const [at, d] = film[k], p = d.show || d.in;
    if (d.run) { const [id, a, b, sec] = d.run; return { k, pic: [id, Math.min(b, a + Math.floor((t - at) / sec + 1e-6))] }; }
    if (d.out) return { k, pic: lookup(film.slice(0, k), at).pic, out: t - at };
    return { k, pic: p ? [p[0], p[1] || 0] : null, in: d.in ? t - at : undefined };
  };
  const pic = document.createElement('canvas'); pic.width = 320; pic.height = 200; const px = pic.getContext('2d', { willReadFrequently: true });
  let shown = '';
  const paint = (s, got, F) => {
    const lv = s.out !== undefined ? -Math.min(F.steps, Math.floor(s.out / F.step) + 1) : s.in !== undefined ? Math.min(F.steps, Math.floor(s.in / F.step) + 1) : F.steps, im = s.pic && got[s.pic[0]][s.pic[1]], key = (s.pic || []) + '/' + lv;
    if (key === shown) return; shown = key;
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 320, 200); if (!im || lv === -F.steps) return;
    if (lv === F.steps) { ctx.drawImage(im, 0, 0, 320, 200); return; }
    px.drawImage(im, 0, 0, 320, 200); const d = px.getImageData(0, 0, 320, 200), v = d.data, q = Math.abs(lv) * F.size;
    for (let i = 0; i < v.length; i++) if (i % 4 !== 3) v[i] = lv < 0 ? v[i] - q : Math.min(v[i], q);          // every colour sinks, or climbs, one step at a time
    ctx.putImageData(d, 0, 0);
  };
  const playFilm = (film, got, F, clock) => new Promise(res => {
    let last = -1;
    const tick = () => {
      if (ended) return res();
      const t = clock(), s = lookup(film, t); if (s.k !== last) { last = s.k; logCue(`film ${t.toFixed(3)} (row ${film[Math.max(0, s.k)][0]}) ${JSON.stringify(film[Math.max(0, s.k)][1])}`); }
      dbg.t = t; if (s.k >= 0 && film[s.k][1].end) return res(); paint(s, got, F); requestAnimationFrame(tick);
    };
    tick();
  });
  const finish = () => { logCue('skipped to the game'); ended = true; if (sound) sound.pause(); };
  // ?introdebug=1: a clock on screen (and console lines) showing scene, frame and which music track started when, to line the cues up
  const DBG = new URLSearchParams(location.search).has('introdebug'), t0 = performance.now(), dbg = { t: 0 };
  const logCue = what => { if (DBG) console.log(`[intro] ${((performance.now() - t0) / 1000).toFixed(2)}s  ${what}`); };
  if (DBG) { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:8px;top:8px;color:#0f0;font:12px monospace;background:rgba(0,0,0,.6);padding:3px 6px;pointer-events:none'; ov.appendChild(d);
    const iv = setInterval(() => { if (!d.isConnected) return clearInterval(iv); d.textContent = `film ${dbg.t.toFixed(2)} s`; }, 100); }
  const onKey = e => { if (e.key === 'Escape') finish(); };
  document.addEventListener('keydown', onKey);
  ov.addEventListener('contextmenu', e => e.preventDefault());
  const clean = () => { logCue('intro ends'); document.removeEventListener('keydown', onKey); if (sound) sound.pause(); ov.remove(); };
  // title screen with the two choices (not after Restart game: the intro starts straight away)
  const auto = show || new URLSearchParams(location.search).get('intro') === 'auto';
  if (auto && !show) try { history.replaceState(null, '', location.pathname); sessionStorage.removeItem('lureSkipIntro'); } catch (e) {}
  if (!auto) { const im = await img('title_retold.png') || await still(0x1c); c.width = 400; c.height = 250; ctx.drawImage(im, 0, 0, 400, 250); }      // our own title (tools/paint_title.py)
  const gate = document.createElement('div'); gate.id = 'introTitle'; gate.style.cssText = 'position:absolute;left:0;right:0;top:calc(50vh + min(62.5vw,100vh)*.270);transform:translateY(-50%);text-align:center;white-space:nowrap';
  const foot = !auto && window.__mobile ? await img('title_notice.png') : null;            // phones: the copyright lines and our notice smaller and sharper, over those in the picture
  if (foot) { foot.style.cssText = 'position:absolute;left:50%;transform:translateX(-50%);width:min(100vw,160vh);height:calc(min(62.5vw,100vh)*.176);bottom:calc(50vh - min(62.5vw,100vh)*.5);box-shadow:0 -3px 0 #000'; ov.appendChild(foot); }
  const ver = document.createElement('div'); ver.id = 'introVersion'; ver.textContent = 'v' + GAME_VERSION;          // the version (version.js), small, in the picture's top right corner
  ver.style.cssText = 'position:absolute;right:calc(50% - min(50vw,80vh) + 12px);top:calc(50% - min(31.25vw,50vh) + 8px);font-size:clamp(11px,2.2vmin,15px);line-height:1;color:#c9a24a;opacity:.75;pointer-events:none';
  if (!auto) ov.appendChild(ver);
  const go = document.createElement('button'); go.textContent = 'Play the introduction'; go.style.cssText = btnCss;
  const sk = document.createElement('button'); sk.textContent = 'Skip Intro'; sk.style.cssText = btnCss;
  gate.append(go, sk); if (!auto) ov.appendChild(gate);
  const choice = auto ? 'play' : await new Promise(res => { go.onclick = e => { e.stopPropagation(); res('play'); }; sk.onclick = e => { e.stopPropagation(); res('skip'); }; });
  gate.remove(); ver.remove(); if (foot) foot.remove();
  if (choice === 'skip') { clean(); return; }
  c.width = 320; c.height = 200; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 320, 200); ov.appendChild(skip);
  const film = INTRO_FILM[amiga ? 'amiga' : 'adlib'], url = INTRO_DIR + `soundtrack_${amiga ? 'amiga' : 'adlib'}.ogg`;
  const ready = Promise.all([load(film), introSound(url)]);                                 // everything is loaded during the logos, so nothing can stall once the film runs
  const t0logo = performance.now(); await playFilm(INTRO_FILM.logos, await load(INTRO_FILM.logos), INTRO_FADES.dos, () => (performance.now() - t0logo) / 1000 - .1);
  const [got, snd] = await ready;
  if (!ended) {
    sound = snd; let from = performance.now(), live = false;                                // the film's clock is the soundtrack's position; a running clock stands in only while the browser refuses to play sound
    const start = async at => { try { if (at) sound.currentTime = at; await sound.play(); live = true; } catch (e) { live = false; } };
    await start(0); from = performance.now(); logCue(live ? 'soundtrack started' : 'sound refused: click to hear it');
    const clock = () => live ? sound.currentTime : (performance.now() - from) / 1000;
    const wake = () => { if (!live && !ended) start(clock()); }; ov.addEventListener('click', wake);
    await playFilm(film, got, amiga ? INTRO_FADES.amiga : INTRO_FADES.dos, clock);
  }
  clean();
}
async function introSound(url) {                                                            // the whole file in memory, ready to play
  if (MUSIC_VIA_WEBAUDIO) { const m = newMusic(url); m.volume = .8; await musicBuffer(url).catch(() => {}); return m; }
  const a = new Audio(); a.preload = 'auto'; a.volume = .8; try { a.src = URL.createObjectURL(await (await fetch(url)).blob()); await new Promise(r => { a.oncanplaythrough = a.onerror = r; setTimeout(r, 5000); }); } catch (e) {} return a;
}
