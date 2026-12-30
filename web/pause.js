// Pausing the game while the settings or satchel menu is in use (or a dialog such as the restart question or the load list is open).
// The game runs on timers (setTimeout/setInterval, the NPC loops' sleeps), performance.now deadlines and audio, so the pause sits underneath all of them:
// timers keep their remaining time and are re-armed on resume, performance.now() stops counting, playing sounds are paused and the loop audio context is suspended.
// Loaded before every other script so that all of them see the wrapped functions.
(() => {
  const rST = window.setTimeout.bind(window), rCT = window.clearTimeout.bind(window), rNow = performance.now.bind(performance);
  let paused = false, pausedAt = 0, offset = 0, nextId = 1e6; const T = new Map();
  const arm = e => { e.start = rNow(); e.h = rST(() => fire(e), Math.max(0, e.remaining)); };
  function fire(e) { e.h = 0; if (e.every !== undefined) { e.remaining = e.every; arm(e); } else T.delete(e.id); e.fn.apply(window, e.args); }
  const add = (fn, ms, args, every) => { const e = { id: nextId++, fn, args, remaining: Math.max(+ms || 0, every !== undefined ? 4 : 0), every: every !== undefined ? Math.max(+ms || 0, 4) : undefined, h: 0 }; T.set(e.id, e); if (!paused) arm(e); return e.id; };
  const clear = id => { const e = T.get(id); if (e) { if (e.h) rCT(e.h); T.delete(id); } };
  window.setTimeout = (fn, ms, ...args) => add(fn, ms, args);
  window.setInterval = (fn, ms, ...args) => add(fn, ms, args, ms);
  window.clearTimeout = clear; window.clearInterval = clear;
  performance.now = () => (paused ? pausedAt : rNow()) - offset;
  // sounds
  const rPlay = HTMLMediaElement.prototype.play, rPause = HTMLMediaElement.prototype.pause, live = new Set();
  HTMLMediaElement.prototype.play = function () { live.add(this); this.__held = false; if (!this.__pz) { this.__pz = 1; this.addEventListener('ended', () => live.delete(this)); } return rPlay.apply(this, arguments); };
  HTMLMediaElement.prototype.pause = function () { this.__held = false; return rPause.apply(this, arguments); };
  function pause() {
    if (paused) return; paused = true; pausedAt = rNow();
    for (const e of T.values()) if (e.h) { rCT(e.h); e.remaining -= pausedAt - e.start; e.h = 0; }
    for (const a of live) if (!a.paused && !a.ended) { rPause.call(a); a.__held = true; }
    try { if (typeof loopCtx !== 'undefined' && loopCtx && loopCtx.state === 'running') loopCtx.suspend(); } catch (e) {}
    document.documentElement.classList.add('gamePaused');
  }
  function resume() {
    if (!paused) return; offset += rNow() - pausedAt; paused = false;
    for (const e of [...T.values()]) arm(e);
    for (const a of live) if (a.__held) { a.__held = false; rPlay.call(a).catch(() => {}); }
    try { if (typeof loopCtx !== 'undefined' && loopCtx && loopCtx.state === 'suspended') loopCtx.resume(); } catch (e) {}
    document.documentElement.classList.remove('gamePaused');
  }
  window.gamePause = pause; window.gameResume = resume; window.gameIsPaused = () => paused;
  // the menus: a press inside the settings or satchel corner pauses; the game carries on when the pointer leaves it (mouse) or a press lands elsewhere (touch)
  const MENU = '#settingsWrap, #satchelWrap', DIALOGS = '#restartAsk, #loadMenu, #mapView';
  let armed = false, over = false;
  const inMenu = t => !!(t && t.closest && t.closest(MENU));
  document.addEventListener('pointerover', e => { over = inMenu(e.target); }, true);
  document.addEventListener('pointerdown', e => { over = inMenu(e.target); armed = over; }, true);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') armed = false; }, true);
  window.__pz = () => ({ armed, over, paused });
  const poll = () => { const want = (armed && over) || !!document.querySelector(DIALOGS); if (want) pause(); else { armed = false; resume(); } };
  rST(function again() { poll(); rST(again, 120); }, 0);                                       // the real timer: the poll itself must keep running while paused
})();
