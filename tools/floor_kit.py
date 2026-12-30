"""The paved floors of rooms 42-46. The joints are traced from the original (lines between points, in game pixels, then each point is shifted a little to where the original is darkest); each slab takes its
colour from the same slab in the original. Thin straight joints and square corners, as there."""
from castle_kit import *
def z6(y0, txt):
    """lines written as 'x,y x,y ...; ...' in the pixels of a six-fold enlargement that starts at height y0"""
    return [[(float(a) / 6, y0 + float(b) / 6) for a, b in (q.split(',') for q in l.split())] for l in txt.replace('\n', ';').split(';') if l.strip()]
def rows(ys, x0, x1, vp, w, seed, clear=0.):
    """paving where the original is too dark to trace: level joints at the heights ys, cross joints running to the point vp, staggered; w = slab width at the last height. x0, x1: numbers or functions of the height"""
    r = np.random.default_rng(seed); out = []; f = lambda v, y: v(y) if callable(v) else v
    for a, b in zip(ys, ys[1:]):
        out.append([(f(x0, a), a), (f(x1, a), a)]); k = w * (b - vp[1]) / (ys[-1] - vp[1]); x = f(x0, b) + r.uniform(.45 if clear else .2, 1) * k
        while x < f(x1, b): t = (a - vp[1]) / (b - vp[1]); u = vp[0] + (x - vp[0]) * t; out += [[(u, a), (x, b)]] if not clear or (x < f(x1, b) - clear and f(x0, a) + clear < u < f(x1, a) - clear) else []; x += k * r.uniform(.7, 1.35)
    out.append([(f(x0, ys[-1]), ys[-1]), (f(x1, ys[-1]), ys[-1])]); return out
def lattice(vp1, s1, p1, vp2, s2, p2, box):
    """two families of parallel joints crossing: each family runs to a point on the horizon, equal steps on the ground"""
    x0, y0, x1, y1 = box; out = []
    for (vx, vy), s, p in ((vp1, s1, p1), (vp2, s2, p2)):
        for k in range(-80, 81): t = (k + p) * s; q = [(vx + t * (y - vy), y) for y in np.linspace(y0, y1, 9)]; out += [[a, b] for a, b in zip(q, q[1:]) if max(a[0], b[0]) > x0 and min(a[0], b[0]) < x1]
    return out
def cross(a, b, c, d):
    """where the line a-b meets the piece c-d: (how far along a-b, how far along c-d)"""
    u, v, w = b - a, d - c, c - a; k = u[0] * v[1] - u[1] * v[0]
    return None if abs(k) < 1e-6 else ((w[0] * v[1] - w[1] * v[0]) / k, (w[0] * u[1] - w[1] * u[0]) / k)
def joined(lines, reach=70., box=(-6, 100, 326, 197)):
    """no joint may stop in the middle of a slab: cut all lines where they meet, then carry every loose end on to the next joint, or, if that is far, take it back to the last one"""
    E = [(np.array(a, float), np.array(b, float)) for a, b in (q for l in lines for q in zip(l, l[1:])) if np.hypot(a[0] - b[0], a[1] - b[1]) > .3]; key = lambda p: (round(p[0] * 4), round(p[1] * 4))
    def split(E):
        out = {}
        for i, (a, b) in enumerate(E):
            t = [0., 1.]; l = np.hypot(*(b - a)); e = .30 / l
            for j, (c, d) in enumerate(E):
                if i == j or max(c[0], d[0]) < min(a[0], b[0]) - .5 or min(c[0], d[0]) > max(a[0], b[0]) + .5 or max(c[1], d[1]) < min(a[1], b[1]) - .5 or min(c[1], d[1]) > max(a[1], b[1]) + .5: continue
                r = cross(a, b, c, d); f = .30 / np.hypot(*(d - c))
                if r and -e < r[0] < 1 + e and -f < r[1] < 1 + f: t.append(min(max(r[0], 0), 1))
            t = sorted(t); P = [a + (b - a) * q for q in t]
            for p, q in zip(P, P[1:]):
                if key(p) != key(q): out.setdefault(tuple(sorted((key(p), key(q)))), (p, q))
        return list(out.values())
    edge = lambda p: not (box[0] + 1 < p[0] < box[2] - 1 and box[1] + 1 < p[1] < box[3] - 1)
    def loose(E):
        n = {}
        for p, q in E:
            for r in (p, q): n[key(r)] = n.get(key(r), 0) + 1
        return [(i, e) for i, s in enumerate(E) for e in (0, 1) if n[key(s[e])] == 1 and not edge(s[e])]
    E = split(E)
    for _ in range(3):                                                                # the bit that pokes out past a joint goes
        k = {i for i, e in loose(E) if np.hypot(*(E[i][0] - E[i][1])) < 3.2}
        E = [s for i, s in enumerate(E) if i not in k]
    for _ in range(4):
        add = []
        for i, e in loose(E):
            p, q = E[i][e], E[i][1 - e]; u = (p - q) / np.hypot(*(p - q)); far = p + u * reach; best = None
            for j, (c, d) in enumerate(E):
                if j == i: continue
                r = cross(p, far, c, d)
                if r and .002 < r[0] <= 1 and -.02 <= r[1] <= 1.02 and (best is None or r[0] < best): best = r[0]
            if best: add.append((p, p + (far - p) * best))
        if not add: break
        E = split(E + add)
    for _ in range(60):
        k = {i for i, _ in loose(E)}
        if not k: break
        E = [s for i, s in enumerate(E) if i not in k]
    return [[tuple(a), tuple(b)] for a, b in E]
def single(lines, gap, near=2.2):
    """level joints closer together than `gap` become one; a joint running beside a longer one is left out"""
    E = [[np.array(a, float), np.array(b, float)] for l in lines for a, b in zip(l, l[1:])]; flat = [s for s in E if abs(s[0][1] - s[1][1]) < .6]; ln = lambda s: np.hypot(*(s[1] - s[0]))
    for _ in range(3):
        for s in sorted(flat, key=ln):
            for t in sorted(flat, key=ln, reverse=True):
                if t is s or ln(t) < ln(s): continue
                g = max(min(s[0][0], s[1][0]) - max(t[0][0], t[1][0]), min(t[0][0], t[1][0]) - max(s[0][0], s[1][0])); d = abs(s[0][1] - t[0][1])
                if 0 < d < gap and g < 10: s[0][1] = s[1][1] = t[0][1]; break
    keep = []
    for s in sorted(E, key=ln, reverse=True):
        def by(t):
            v = t[1] - t[0]; l2 = v @ v
            if abs(v @ (s[1] - s[0])) / np.sqrt(l2) / (ln(s) + 1e-6) < .95: return False
            return all(np.hypot(*(p - t[0] - np.clip((p - t[0]) @ v / l2, 0, 1) * v)) < near for p in (s[0], (s[0] + s[1]) / 2, s[1]))
        if ln(s) > .3 and not any(by(t) for t in keep): keep.append(s)
    return [[tuple(a), tuple(b)] for a, b in keep]
def along(L, a, b, n=9): t = np.linspace(.06, .94, n); x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t; return L[np.clip((y * 2).astype(int), 0, 383), np.clip((x * 2).astype(int), 0, 639)].mean()
def snap(lines, src, reach=1.2):
    """shift the traced points to the original's joints"""
    lum = lum_(src); lum = np.asarray(Image.fromarray(lum.astype(f32)).resize((640, 384), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.0)) if False else Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8)).resize((640, 384), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.0)), f32) / 255; key = lambda p: (round(p[0], 2), round(p[1], 2)); V_ = {}; E = []
    for l in lines:
        for p in l: V_.setdefault(key(p), np.array(p, float))
        E += [(key(a), key(b)) for a, b in zip(l, l[1:])]
    near = {k: [e for e in E if k in e] for k in V_}; steps = [(dx, dy) for dx in (-1, -.5, 0, .5, 1) for dy in (-1, -.5, 0, .5, 1)]
    for r in (reach, reach / 2):
        for k, es in near.items():
            p0 = V_[k].copy(); best = None
            for dx, dy in steps:
                V_[k] = p0 + (dx * r, dy * r); c = sum(along(lum, V_[a], V_[b]) for a, b in es) / len(es) + .004 * np.hypot(dx, dy)
                if best is None or c < best[0]: best = (c, V_[k].copy())
            V_[k] = best[1]
    for _ in range(12):                                                               # level joints stay level
        for a, b in E:
            if abs(a[1] - b[1]) < .3: V_[a][1] = V_[b][1] = (V_[a][1] + V_[b][1]) / 2
    S_ = [[V_[a].copy(), V_[b].copy()] for a, b in E]; out = [[a.copy(), b.copy()] for a, b in S_]          # a joint that ends near another one ends ON it
    for i, sg in enumerate(S_):
        for e in (0, 1):
            p = sg[e]; best = None
            for j, (a, b) in enumerate(S_):
                if i == j: continue
                v = b - a; l2 = v @ v + 1e-6; t = np.clip((p - a) @ v / l2, 0, 1); q = a + t * v; c = np.hypot(*(p - q))
                if c < 2.4 and (best is None or c < best[0]) and abs(v @ (sg[1] - sg[0])) / np.sqrt(l2) / (np.hypot(*(sg[1] - sg[0])) + 1e-6) < .93: best = (c, q)
            if best: out[i][e] = best[1]
    return [[tuple(a), tuple(b)] for a, b in out]
def slabs(o, fm, lines, src, hide=None, w=.56, joint=(.010, .007, .005), jointmap=None, least=.022, tone=(1.0, .72, .46), seed=1, gain=1.0, rough=1.0, wide=4.5, low=192):
    """paint the floor `fm` (0..1) with the slabs between the joint lines. src: the original 0..1 with people and furniture filled in; hide: original pixels not to be taken for floor"""
    im = Image.new('L', (640, 384), 0); dr = ImageDraw_(im); wx, wy = GX + .16 * tex(N1, GX / 22, GY / 22, 1.1), GY + .12 * tex(N2, GX / 22, GY / 22, 1.1); d = np.full((H, W), 12., f32)
    for (ax, ay), (bx, by) in lines:
        l = np.hypot(bx - ax, by - ay) + 1e-6; ex, ey = (bx - ax) / l, (by - ay) / l; dr.line([(2 * (ax - ex * .9), 2 * (ay - ey * .9)), (2 * (bx + ex * .9), 2 * (by + ey * .9))], fill=1); x0, x1, y0, y1 = max(min(ax, bx) - 9, 0), min(max(ax, bx) + 9, 320), max(min(ay, by) - 9, 0), min(max(ay, by) + 9, 192)
        if x1 <= x0 or y1 <= y0: continue
        c = (slice(int(y0 * Q), int(y1 * Q)), slice(int(x0 * Q), int(x1 * Q))); t = np.clip((wx[c] - ax) * ex + (wy[c] - ay) * ey, 0, l); d[c] = np.minimum(d[c], np.hypot(wx[c] - ax - t * ex, wy[c] - ay - t * ey))
    wall = np.asarray(im).copy() > 0; lab = np.zeros(wall.shape, np.int32); n = 0; f2 = fm[2::4, 2::4] > .5; free = ~wall & f2
    for y, x in zip(*np.nonzero(free)):
        if lab[y, x]: continue
        n += 1; st_ = [(y, x)]; lab[y, x] = n
        while st_:
            a, b = st_.pop()
            for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= q[0] < 384 and 0 <= q[1] < 640 and free[q] and not lab[q]: lab[q] = n; st_.append(q)
    core = lab.copy()
    for _ in range(3):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): r = np.roll(np.roll(lab, dy, 0), dx, 1); lab = np.where(lab == 0, r, lab)
    # the light lies over the floor as one: colour and brightness come from the original's floor seen from afar, never slab by slab
    lu = lum_(src); good = (lu > .035).astype(f32) * (1 if hide is None else ~hide); up_ = lambda a: np.asarray(Image.fromarray(a.astype(f32)).resize((W, H), Image.BICUBIC), f32); B = lambda a, r: blur(a.astype(f32), r); g_ = B(good, 9) + .02; tint = np.stack([up_((B(src[..., j] * good, 9) + .02 * .3 * tone[j]) / g_) for j in range(3)], -1); tint /= lum_(tint)[..., None] + 1e-3; w_ = np.ones(lu.shape) if hide is None else (~hide).astype(f32); w_[int(low):] = 0; light_ = np.maximum(up_(B(lu * w_, wide) / (B(w_, wide) + .03)), 0); base_ = (tint * light_[..., None] * 1.25).astype(f32); L = np.repeat(np.repeat(lab, 4, 0), 4, 1)
    g3, g1, g4 = tex(N3, GX / 22, GY / 14, 1.1), tex(N1, GX / 22 + hash1(L, 41) * 9, GY / 14, 1.2), tex(N3, GX / 22 + GY / 16, GY / 40 + hash1(L, 42) * 7, .8); e = np.clip((d - w) / 3.0, 0, 1) ** .75
    k = (.50 + .74 * e) * (1 + rough * (.12 * g3 + .11 * g1 + .15 * g4)) * (.90 + .20 * hash1(L, 43)); up = np.gradient(blur(np.minimum(d, 1.6), 1.5), axis=0) * Q; k = k * (1 + .22 * np.clip(up, -1, 1) * sm(1.7 - d + w, 0, .8))
    col = np.maximum(base_ * 1.12 * gain, least * V(*tone)) * k[..., None]; col = pc.kuwahara(col.astype(f32), 2); j = V(*joint) * (1 + .3 * g3)[..., None] if jointmap is None else jointmap(joint, g3); a = sm(d - w - .10 * tex(N2, GX / 22, GY / 22, .6), -.16, .22)[..., None]; col = j * (1 - a) + col * a
    f = fm[..., None]; o = np.clip(o * (1 - f) + col * f, 0, 1).astype(f32); slabs.d = d; fw = blur(fm, 9); edge = fm * (1 - sm(fw, .5, .98)); ring = sm(blur(fm, 7), .02, .30) * (1 - fm); o = o * (1 - .82 * ring - .80 * edge - .8 * np.clip(4 * fm * (1 - fm), 0, 1) * (fm < .98))[..., None]; return np.clip(o, 0, 1).astype(f32)
from PIL import ImageDraw
ImageDraw_ = ImageDraw.Draw
def filled(rgb, m):
    """the original 0..1 with the pixels m filled in from what is round them"""
    from hall_cast import grow
    w = (~grow(m, 1)).astype(f32); W_ = blur(w, 5) + 1e-3; a = rgb.astype(f32) / 255; return np.where(grow(m, 1)[..., None], np.stack([blur(a[..., j] * w, 5) / W_ for j in range(3)], -1), a).astype(f32)
def pave(o, web, n, hide, **k):
    from floor_lines import lines
    from paint_rooms import original
    import castle_kit
    src = filled(original(web, n)[1], hide); fm = k.pop('fm', None); fm = castle_kit.FLOOR if fm is None else fm; return slabs(o, fm, lines(web, n, src), src, hide=hide, **k)
def show(web, n, lines, y0, path):
    """the traced joints over the original, six times enlarged"""
    from paint_rooms import original
    a = np.clip((original(web, n)[1] / 255) ** .7 * 255, 0, 255).astype(np.uint8); im = Image.fromarray(a).crop((0, y0, 320, 192)).resize((1920, (192 - y0) * 6), 0); b = ImageDraw.Draw(im); [b.line([(x * 6, (y - y0) * 6) for x, y in l], fill=(60, 220, 255), width=2) for l in lines]; im.save(path)
