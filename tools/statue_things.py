"""The two stone guardians of the Weregate (room 15)."""
from town_kit import *
def old_guardians(o, rgb, st, gr):
    """the statues as the original paints them: its own soft greys and its own drawing, enlarged along its lines; only the grain of old stone is added"""
    from enlarge import flow
    lb = parts(grow(st, 1), 300) > 0; m = st & lb; m = m | (blur(m.astype(f32), .8) > .55); al = np.zeros((H, W), f32)
    for half in (np.arange(320)[None] < 150, np.arange(320)[None] >= 150):
        q = m & half; c, A, cov = flow(rgb, q & (np.ptp(rgb.astype(int), axis=2) < 14) & (rgb.sum(-1) > 60), .21, 1.2, .55); cov = blur(up(q.astype(f32)), .36 * Q)[c]; x, y = GX[c], GY[c]; g1, g2, g3 = tex(N1, x / 20, y / 20, 1.), tex(N3, x / 9, y / 9, 1.), tex(N4, x / 17, y / 17, 1.3); pit = sm(g3, 1.2, 2.); a = sm(cov + .03 * g1, .40, .60); l = lum_(A); lo, hi = np.percentile(rgb[..., 0][q & (np.ptp(rgb.astype(int), axis=2) < 14) & (rgb.sum(-1) > 60)] / 255., (3, 97)); L = lo * .80 + (hi - lo * .80) * np.clip((l - lo * .80) / (hi - lo * .80), 0, 1.05); L = L * (1 + .07 * g1 + .06 * g2 - .18 * pit) * (.70 + .30 * sm(cov, .45, .85)) * .92; b = np.zeros((H, W), f32); b[c] = a; dk = np.roll(np.roll(blur(b, 8.), 8, 0), 6, 1); o = (o * (1 - .50 * dk)[..., None]).astype(f32); lay(o, c, np.clip(L[..., None] * V(1.0, .995, .98), 0, 1).astype(f32), a); al = np.maximum(al, b)
    return o, al
