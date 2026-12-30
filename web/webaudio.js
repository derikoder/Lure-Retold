// Music through the Web Audio API instead of an <audio> element. Android's WebView plays long, looping music from an <audio> element unreliably (the app serves the files from inside the APK),
// so inside the app (user agent "LureApp") the intro and barrel music are decoded and played as buffers, the way the game's looping ambience already is. `?webaudio=1` forces this on a desktop browser.
// It shares the game's audio context (loopCtx, engine.js), so pausing the game (pause.js) pauses it too. The same small interface as an Audio element: play(), pause(), volume, loop, paused.
const MUSIC_VIA_WEBAUDIO = /LureApp/.test(navigator.userAgent) || new URLSearchParams(location.search).get('webaudio') === '1';
const musicCache = new Map();                                                 // url -> Promise<AudioBuffer>; at most two kept (the tune playing and the next one)
function musicCtx() { loopCtx = loopCtx || new (window.AudioContext || window.webkitAudioContext)(); return loopCtx; }
function musicBuffer(url) {
  if (!musicCache.has(url)) {
    while (musicCache.size >= 2) musicCache.delete(musicCache.keys().next().value);
    musicCache.set(url, fetch(url).then(r => { if (!r.ok) throw new Error('music ' + r.status); return r.arrayBuffer(); }).then(b => musicCtx().decodeAudioData(b)));
    musicCache.get(url).catch(() => musicCache.delete(url));
  }
  return musicCache.get(url);
}
class BufMusic {
  constructor(url) { this.url = url; this.loop = false; this.paused = true; this._vol = 1; this.node = null; this.gain = null; this.run = 0; this._at = 0; this._t0 = 0; }
  // the second being heard now (the sound leaves the speaker `outputLatency` after the context's clock); set it before play() to start from there
  get currentTime() { const c = musicCtx(); return this.node ? Math.max(this._at, this._at + c.currentTime - this._t0 - (c.outputLatency || 0)) : this._at; }
  set currentTime(v) { this._at = v; }
  get volume() { return this._vol; }
  set volume(v) { this._vol = v; if (this.gain) this.gain.gain.value = v; }
  async play() {
    const my = ++this.run, ctx = musicCtx();
    if (ctx.state === 'suspended') { try { await ctx.resume(); } catch (e) {} if (ctx.state === 'suspended') throw new Error('audio locked'); }
    this.paused = false;
    let buf; try { buf = await musicBuffer(this.url); } catch (e) { this.paused = true; throw e; }
    if (this.paused || my !== this.run) return;                                // stopped while it was loading
    this.gain = ctx.createGain(); this.gain.gain.value = this._vol; this.gain.connect(ctx.destination);
    this.node = ctx.createBufferSource(); this.node.buffer = buf; this.node.loop = this.loop; this.node.connect(this.gain); this._t0 = this.gain.context.currentTime; this.node.start(0, this._at);
  }
  pause() { this.paused = true; this.run++; if (this.node) { try { this.node.stop(); } catch (e) {} try { this.node.disconnect(); } catch (e) {} this.node = null; } }
}
const newMusic = url => MUSIC_VIA_WEBAUDIO ? new BufMusic(url) : new Audio(url);
const preloadMusic = url => { if (MUSIC_VIA_WEBAUDIO) musicBuffer(url).catch(() => {}); };
