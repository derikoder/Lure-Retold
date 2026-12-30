"""Shared by the rooms out of doors (8, 9, 10, 11): walls whose every stone is traced from the original, ivy leaf by leaf, trodden earth, shapes seen black against the light."""
from castle_kit import *
from PIL import ImageDraw
import floor_kit
GREY = ((0, (.012, .012, .013)), (.25, (.165, .165, .165)), (.50, (.345, .345, .345)), (.75, (.520, .520, .520)), (1, (.780, .780, .780)))
up = lambda a: np.asarray(Image.fromarray(np.asarray(a, f32)).resize((W, H), Image.BICUBIC), f32)
def greens(rgb): a = rgb.astype(int); return (a[..., 1] > a[..., 0] * 1.18 + 5) & (a[..., 1] > a[..., 2] * 1.5 + 6)
def course(beds, joints, x0, x1, to=lambda x, y: (x, y)):
    """the stones of a coursed wall: beds = heights of the level joints, joints = for each course the x of its upright joints; `to` lays the flat wall into the picture"""
    out = []
    for (a, b), js in zip(zip(beds, beds[1:]), joints):
        xs_ = [x0] + [j for j in js if x0 + 1 < j < x1 - 1] + [x1]; out += [[to(p, a), to(q, a), to(q, b), to(p, b)] for p, q in zip(xs_, xs_[1:])]
    return out
def fill(js, x0, x1, w):
    """carry the bond of a course on to both sides where leaves or darkness hide it"""
    js = sorted(js); a = [js[0] - w * k for k in range(1, 40) if js[0] - w * k > x0]; return sorted(a) + js + [js[-1] + w * k for k in range(1, 40) if js[-1] + w * k < x1]
def show(rgb, polys, path, box, k=8):
    """the traced stones over the original"""
    x0, y0, x1, y1 = box; a = np.clip((rgb / 255) ** .7 * 255, 0, 255).astype(np.uint8); im = Image.fromarray(a).crop(box).resize(((x1 - x0) * k, (y1 - y0) * k), 0); b = ImageDraw.Draw(im); [b.line([((x - x0) * k, (y - y0) * k) for x, y in list(p) + [p[0]]], fill=(60, 220, 255), width=1) for p in polys]; im.save(path)
def grain(seed, *rs):
    """even, directionless grit: noise at the sizes rs (painting pixels), each of spread 1"""
    r_ = np.random.default_rng(seed); out = 0
    for r in rs: a = blur(r_.normal(0, 1, (H, W)).astype(f32), r); out = out + a / a.std()
    return (out / len(rs) ** .5).astype(f32)
def field(rgb, hide=None, r=3.0):
    """the light of the original's stone as one smooth picture: leaves and other things left out"""
    y = lum_(rgb.astype(f32) / 255); w = (y > .03).astype(f32) * (1 if hide is None else ~hide); return (blur(y * w, r) + .0005) / (blur(w, r) + .03)
def stones(o, polys, light, R, gap=.45, seed=1, wob=.30, soft=1.5, key=(-.55, -.8), own=.16, rough=1.0, crown=1.0, bed=.13):
    """each stone a cushion of its own traced outline: worn corners, a bright crown falling to the joint, chips and pits; joints dark but not black. light: field() of the original"""
    for k, p in enumerate(polys):
        p = np.array(p, f32); m = p.mean(0)
        if p[:, 0].max() < .5 or p[:, 0].min() > 319.5 or p[:, 1].max() < .5 or p[:, 1].min() > 191.5: continue
        c, x, y = win(p[:, 0].min() - 1.2, p[:, 1].min() - 1.2, p[:, 0].max() + 1.2, p[:, 1].max() + 1.2); i = k + seed * 97; r = lambda n, i_=i: float(hash1(np.array(i_), n)); i = r(70) * 9; wx, wy = x + wob * tex(N1, x / 22 + i * .37, y / 22, .8) + .10 * tex(N3, x / 22, y / 22 + i * .2, 1.0), y + wob * .8 * tex(N2, x / 22 + i * .37, y / 22, .8) + .10 * tex(N1, x / 22 + 3, y / 22 + i * .2, 2.0); acc = 0; hard = np.full(x.shape, 99., f32)
        for a, b in zip(p, np.roll(p, -1, 0)):
            v = b - a; l = np.hypot(*v)
            if l < .2: continue
            n = V(-v[1], v[0]) / l; n = n if n @ (m - a) > 0 else -n; q = (wx - a[0]) * n[0] + (wy - a[1]) * n[1]; hard = np.minimum(hard, (x - a[0]) * n[0] + (y - a[1]) * n[1]); acc = acc + np.exp(-np.clip(q, -6, 30) * soft)
        d = -np.log(acc) / soft - gap; s_ = min(np.ptp(p[:, 0]), np.ptp(p[:, 1])); e = np.clip(d / max(s_ * .36, .6), 0, 1) ** .7; g1, g2, g3 = tex(N1, x / 22 + i * .7, y / 22, 1.4), tex(N2, x / 22 + i * .3, y / 22, 2.6), tex(N3, x / 22, y / 22 + i * .13, 1.0); pit = sm(tex(N4, x / 22 + i, y / 22, 1.3), 1.0, 1.8)
        hgt = blur((1.2 * e + rough * (.16 * g1 + .10 * g2 + .055 * g3 - .30 * pit)).astype(f32), 1.0); gy, gx = np.gradient(hgt); sh = np.clip(1 + 2.1 * (gx * -key[0] * -1 + gy * key[1] * -1) * -1 * -1, .55, 1.5); li = light[np.clip((y - .01).astype(int), 0, 191), np.clip((x - .01).astype(int), 0, 319)]
        t = float(li[(hard > .8)].mean()) if (hard > .8).any() else float(li.mean()); u = (x - m[0] - (r(71) - .5) * s_ * .5) / max(np.ptp(p[:, 0]), 1); L = (1 - own * .5 + own * r(73)) * t * 1.18 * (mix(1, .50 + .74 * e, crown) + .06 * g1 * rough + .05 * g3 * rough - .12 * pit * rough) * sh * (1 - .20 * np.abs(u))
        jt = np.clip(bed * (.55 + 1.2 * t) * (1 + .35 * g3), 0, 1); lay(o, c, ramp(jt, R), sm(hard, -.35, .1)); lay(o, c, pc.kuwahara(ramp(L, R).astype(f32), 2), sm(d, -.12, .26))
def edges(p, x, y):
    """distance from (x, y) to each side of the outline p, positive inside"""
    p = np.array(p, f32); s_ = np.sign(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, np.roll(p, -1, 0)))); out = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        v = b - a; l = np.hypot(*v)
        if l > .15: out.append(((x - a[0]) * -v[1] + (y - a[1]) * v[0]) / l * s_)
    return out
KEY = V(-.52, -.66, .54)
def carved(o, polys, light, R, gap=.42, seed=1, wob=.22, round_=1.5, relief=1.0, rough=1.0, own=.22, dirs=None, bed=.10, key=KEY, gain=1.0, mortar=None):
    """dressed stone in real relief: every traced block stands out of the wall with a worn bevel, lit on its upper left, dark below; chisel strokes, flaked corners, pits; it throws its shadow into the joint. dirs: slope of the chisel strokes (a number, or one for each block)"""
    for k, p in enumerate(polys):
        p = np.array(p, f32); m = p.mean(0)
        if p[:, 0].max() < .5 or p[:, 0].min() > 319.5 or p[:, 1].max() < .5 or p[:, 1].min() > 191.5: continue
        c, x, y = win(p[:, 0].min() - 1.4, p[:, 1].min() - 1.4, p[:, 0].max() + 1.4, p[:, 1].max() + 1.4); r = lambda n, i_=k + seed * 97: float(hash1(np.array(i_), n)); i = r(70) * 9
        if min(x.shape) < 4: continue
        wx, wy = x + wob * tex(N1, x / 22 + i * .37, y / 22, .9), y + wob * tex(N2, x / 22 + i * .37, y / 22, .9); D = edges(p, wx, wy); hard = np.minimum.reduce(edges(p, x, y)); d = -np.log(sum(np.exp(-np.clip(q, -6, 30) * 2.2) for q in D)) / 2.2 - gap; s_ = min(np.ptp(p[:, 0]), np.ptp(p[:, 1])); rd = min(round_, s_ * .30)
        sl = 0. if dirs is None else float(np.ravel(dirs)[k % np.size(dirs)]); q0, q1 = x + sl * y * .3, y - sl * x; ch = tex(N3, q0 / 22 * .55 + i, q1 / 22 * 1.9, 1.5); ch2 = tex(N1, q0 / 22 * .7, q1 / 22 * 2.4 + i, 2.4); g1, g3 = tex(N1, x / 22 + i * .7, y / 22, 1.3), tex(N3, x / 22, y / 22 + i * .13, .8); pit = sm(tex(N4, x / 22 + i, y / 22, 1.2), .9, 1.7); flake = sm(tex(N2, x / 22 + i * 1.3, y / 22, 1.0), .5, 1.3) * np.exp(-np.maximum(d, 0) / 1.1)
        e = np.clip(d / rd, 0, 1); h = rd * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)) * .85 + rough * (.20 * g1 + .11 * ch + .07 * ch2 + .05 * g3 - .34 * pit - .55 * flake); h = blur(h.astype(f32), 1.1); gy, gx = np.gradient(h, 1. / Q); gx, gy = gx * relief, gy * relief; n = 1 / np.sqrt(1 + gx * gx + gy * gy); sh = np.clip((-gx * key[0] - gy * key[1] + key[2]) * n / key[2], 0, 2.1); sh = .30 + .70 * sh
        li = light[np.clip((y - .01).astype(int), 0, 191), np.clip((x - .01).astype(int), 0, 319)]; ins = hard > .8; t = float(li[ins].mean()) if ins.any() else float(li.mean()); L = t * gain * (1 - own * .5 + own * r(73)) * sh * (.62 + .46 * e) * (1 + rough * (.07 * g1 + .07 * ch + .05 * g3 - .16 * pit)) * (1 - .10 * (x - m[0]) / max(np.ptp(p[:, 0]), 1) * 2)
        lay(o, c, ramp(np.clip(bed * (.4 + 1.2 * t) * (1 + .4 * g3), 0, 1), R) if mortar is None else np.clip(V(*mortar) * ((.25 + 1.5 * t) * (1 + .22 * g3 + .12 * g1))[..., None], 0, 1), sm(hard, -.35, .1)); lay(o, c, pc.kuwahara(ramp(L, R).astype(f32), 1), sm(d, -.10, .20))
def plank(o, q, R, lum=.6, seed=1, chamfer=.55, grainy=1.0, across=None, wob=.05, turn=0.):
    """a sawn timber filling exactly the four corners q = start left, start right, end right, end left (seen along it): straight arrises that meet the next piece, long grain, knots, one arris lit and one dark"""
    q = np.array(q, f32); a, b = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; e = b - a; l = float(np.hypot(*e)); e = e / l; c, x, y = win(q[:, 0].min() - .5, q[:, 1].min() - .5, q[:, 0].max() + .5, q[:, 1].max() + .5); t = (x - a[0]) * e[0] + (y - a[1]) * e[1]; n = (y - a[1]) * e[0] - (x - a[0]) * e[1]; D = edges(q, x, y + 0 * x)
    side = lambda p0, p1: ((x - p0[0]) * (p1 - p0)[1] - (y - p0[1]) * (p1 - p0)[0]) / np.hypot(*(p1 - p0)); s0, s1 = np.abs(side(q[0], q[3])), np.abs(side(q[1], q[2])); w = s0 + s1; d = np.minimum.reduce(D) + wob * tex(N1, t / 22 + seed, n * .02, 1.6); kn = tex(N2, t / 30 + seed * 1.7, n / 14, .7); nn = n + .35 * kn
    g = tex(N3, nn / 5 + seed * .3, t / 160, 1.0); g1 = tex(N1, nn / 7 + seed * .3, t / 90, 1.0); g2 = tex(N1, t / 24 + seed, n / 12, .6); split = np.exp(-(tex(N2, nn / 8 + seed, t / 120, 1.0) / .05) ** 2); ch = min(chamfer, float(w.mean()) * .22); up0 = (q[0] + q[3] - q[1] - q[2]) @ V(-.55, -.8) > 0; lit, drk = (s0, s1) if up0 else (s1, s0)
    L = lum * (1 + grainy * (.13 * g + .12 * g1 + .10 * g2) - .22 * grainy * split) * (1 + .24 * np.exp(-(lit / ch) ** 2) - .42 * np.exp(-(drk / ch) ** 2)) * (1 - .16 * (lit / np.maximum(w, .1) - .5)); lay(o, c, pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1), sm(d, -.06, .10))
def bar(a, b, w0, w1=None):
    """the four corners of a timber from a to b, w0 wide at a and w1 at b"""
    a, b = V(*a), V(*b); e = (b - a) / np.hypot(*(b - a)); n = V(-e[1], e[0]) / 2; w1 = w1 or w0; return [a - n * w0, a + n * w0, b + n * w1, b - n * w1]
def ivy(rgb, gr, seed=7, size=(1.05, 1.75), near=1.15, hues=((.045, .300, .040), (.115, .310, .050)), mixd=.75, gain=1.0, ref=105, below=None):
    """leaves where the original is green, hung like shingles; returns lay(o) to draw them over the finished light"""
    R = np.random.default_rng(seed); ys_, xs_ = np.where(gr); L_ = []; cell = {}
    for i in R.permutation(len(xs_)):
        px, py = xs_[i] + R.uniform(0, 1), ys_[i] + R.uniform(0, 1); k = (int(px // 2), int(py // 2))
        if all((px - q[0]) ** 2 + (py - q[1]) ** 2 > near for a in (-1, 0, 1) for b_ in (-1, 0, 1) for q in cell.get((k[0] + a, k[1] + b_), ())): q = (px, py, rgb[ys_[i], xs_[i], 1] / ref, R.uniform(*size)); L_.append(q); cell.setdefault(k, []).append(q)
    leaf = sorted(L_, key=lambda q: -q[1]); pale = Brush(); b = Brush()
    for px, py, g, z in leaf: pale.oval(px + .5, py + .8, z, z, V(0, 0, 0))
    for i in range(0, len(leaf), 4):
        px, py = leaf[i][:2]; nr = [q for a in (-2, -1, 0, 1, 2) for c in (-2, -1, 0) for q in cell.get((int(px // 2) + a, int(py // 2) + c), ()) if 1.5 < np.hypot(q[0] - px, q[1] - py) < 5 and q[1] < py]
        if nr: q = nr[R.integers(len(nr))]; b.line([(px, py), ((px + q[0]) / 2 + R.normal(0, .4), (py + q[1]) / 2 + .4), (q[0], q[1])], .24, V(.10, .085, .045))
    lobes = [(0, 1.05), (.26, .52), (.80, .50), (.60, .02), (.86, -.46), (.32, -.44), (0, -.24)]; full = lobes + [(-u, v) for u, v in lobes[-2:0:-1]]
    for px, py, g, z in leaf:
        an = R.normal(0, .6); cd, sd = np.cos(an), np.sin(an); T = lambda u, v, k=1.0: (px + (u * cd - v * sd) * z * k, py + (u * sd + v * cd) * z * k); g = np.clip(.26 + .66 * g, .25, 1.05) * R.uniform(.62, 1.16) * gain; base = V(*(hues[0] if R.random() < mixd else hues[1])) * g
        b.poly([(u + .12, v + .22) for u, v in (T(*q, 1.10) for q in full)], base * .08); b.poly([T(*q) for q in full], base * .70); b.poly([T(-u, v) for u, v in lobes], base * 1.25); b.line([T(0, -.24), T(0, .95)], .13, base * 1.8); b.line([T(0, -.1), T(-.58, .38)], .10, base * 1.6); b.line([T(0, -.1), T(-.62, -.34)], .10, base * 1.5); b.line([T(0, -.1), T(.58, .38)], .10, base * 1.1)
    shade = np.asarray(pale.im.filter(ImageFilter.GaussianBlur(Q * .45)), f32)[..., 3:] / 255
    return lambda o, a=.72: b.onto(np.clip(o * (1 - a * shade), 0, 1).astype(f32))
def thing(o, rgb, pts, R, gain=1.0, s=.55, rough=.10, crisp=1.0, seed=1, floor_=.0):
    """a carved or painted thing kept to the original's own drawing: its pixels as smooth shapes and soft modelling, with the grain of its material; pts: its outline in screen points (or a mask 0..1 of the original's size)"""
    from paint_rooms import checker, epx
    if isinstance(pts, np.ndarray): m = up(pts.astype(f32)); m = sm(m, .30, .62); box = np.argwhere(pts > .1); y0, x0 = box.min(0) - 2; y1, x1 = box.max(0) + 3
    else:
        b = Brush(); b.poly(pts, V(1, 1, 1)); m = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .16)), f32)[..., 3] / 255; p = np.array(pts); x0, y0 = p.min(0) - 2; x1, y1 = p.max(0) + 2
    x0, y0, x1, y1 = int(max(x0, 0)), int(max(y0, 0)), int(min(x1, 320)), int(min(y1, 192)); X0, Y0, X1, Y1 = max(x0 - 4, 0), max(y0 - 4, 0), min(x1 + 4, 320), min(y1 + 4, 192); a = checker(rgb[Y0:Y1, X0:X1]); k = 1
    while k < Q: a = epx(a); k *= 2
    l = blur(lum_(a).astype(f32), s * Q); l = np.clip(l + crisp * .8 * (l - blur(l, 1.6 * Q)), 0, 1); c = (slice(Y0 * Q, Y1 * Q), slice(X0 * Q, X1 * Q)); x, y = GX[c] / 22, GY[c] / 22; g = tex(N3, x + seed, y, 1.0) + .8 * tex(N1, x, y + seed, 2.0); h = blur((l * 3 + .05 * g).astype(f32), 1.2); gy, gx = np.gradient(h); L = (l * gain + floor_) * (1 + rough * g) * np.clip(1 - 3.0 * (gx * .55 + gy * .8) * -1, .75, 1.35)
    ys_ = np.array([lum_(V(*q)) for _, q in R]); L = np.interp(L, ys_, [t for t, _ in R]); lay(o, c, pc.kuwahara(ramp(L, R).astype(f32), 2), m[c])
def black(rgb, k=1, cut=18):
    """shapes standing black in front of the picture (branches, leaves): the original's black where it is wider than a joint, with smooth edges"""
    from hall_cast import grow
    d = rgb.max(-1) < cut; e = ~grow(~d, k); d2 = grow(e, k + 1) & d; return sm(up(blur(d2.astype(f32), .7)), .38, .60)
def dark_leaves(o, rgb, regions, seed=6, size=(1.5, 3.0), cut=18):
    """branches and leaves hanging black in front of the wall: the original's black inside `regions`, its rim made of real leaves, with only a breath of light on them"""
    im = Image.new('L', (1280, 768)); d = ImageDraw.Draw(im); [d.polygon([(x * 4, y * 4) for x, y in p], fill=255) for p in regions]; reg = np.asarray(im.resize((320, 192), Image.BOX), f32) / 255 > .5; b_ = (rgb.max(-1) < cut) & reg; from hall_cast import grow
    m = sm(up(blur(b_.astype(f32), .5)), .40, .62) * sm(up(blur(reg.astype(f32), .6)), .3, .7); o = o * (1 - .97 * m)[..., None]; rim = b_ & grow(~b_ & reg, 2); deep = grow(~b_, 1); R = np.random.default_rng(seed); ys_, xs_ = np.where(rim); L_ = []; b = Brush()
    for i in R.permutation(len(xs_)):
        px, py = xs_[i] + R.uniform(0, 1), ys_[i] + R.uniform(0, 1)
        if all((px - q[0]) ** 2 + (py - q[1]) ** 2 > 2.2 for q in L_): L_.append((px, py, R.uniform(*size) * (.62 if deep[ys_[i], xs_[i]] else 1)))
    for px, py, z in L_:
        a = R.normal(np.pi / 2, .8); u, v = np.cos(a), np.sin(a); T = lambda l, w: (px + (l * u - w * v) * z, py + (l * v + w * u) * z); g = R.uniform(.5, 1.5); b.poly([T(-.7, 0), T(-.35, .34), T(.15, .40), T(.9, 0), T(.15, -.40), T(-.35, -.34)], V(.013, .016, .010) * g); b.line([T(-.6, 0), T(.8, 0)], .10, V(.036, .042, .026) * g)
    return b.onto(o).astype(f32)
def blades(o, pts, seed=5, n=3, h=(1.4, 3.6), lean=.9, hue=((.045, .260, .030), (.160, .230, .010)), hang=False, w=.17):
    """grass (or moss hanging down) rooted at the points (x, y, light)"""
    R = np.random.default_rng(seed); b = Brush(); s = 1 if hang else -1
    for px, py, g in sorted(pts, key=lambda q: q[1]):
        for _ in range(n): l = R.uniform(*h); e = R.normal(0, lean) * (.25 if hang else 1); x0 = px + R.uniform(-.7, .7); y0 = py + R.uniform(-.4, .4); c = V(*hue[0 if R.random() < .62 else 1]) * g * R.uniform(.55, 1.3); b.poly([(x0 - w, y0), (x0 + e * .4 - w * .7, y0 + s * l * .6), (x0 + e, y0 + s * l), (x0 + e * .4 + w * .8, y0 + s * l * .55), (x0 + w, y0)], c)
    return b.onto(o)
def hold(o, rgb, skip=None, r=2.6, a=.85, top=2.0, base=.0):
    """light and dark where the original has them; what `skip` marks (leaves) does not count as dark"""
    y = lum_(rgb.astype(f32) / 255); w = np.ones(y.shape, f32) if skip is None else (~skip).astype(f32); sm_ = lambda q: np.asarray(Image.fromarray(q).resize((320, 192), Image.BOX), f32); t = up(blur(y * w, r) / (blur(w, r) + .04)); h = up(blur(sm_(lum_(o)) * w, r) / (blur(w, r) + .04)); return calm(o * mix(1, np.clip((t + .004 + base) / (h + .010), 0, top), a)[..., None]).astype(f32)
def finish(s_, web, n, o, sprites=None, after=lambda o: o, light=None):
    """layers, sprites and manifest; the light is already set"""
    from paint_rooms import original, edge
    o = np.clip(after(o), 0, 1).astype(f32); y = lum_(o)[..., None]; o = (o * sm(y, .010, .034)).astype(f32); L = original(web, n)[2]; dst = f'{web}/handdrawn/room{n}'; os.makedirs(dst, exist_ok=True); bg = down(o); png(f'{dst}/bg.png', bg); man = dict(scale=K, files={'bg': 'bg.png'}, shadows=True, boxes={}, light=light or dict(ambient=.8, lights=[]))
    for k, im in L.items(): png(f'{dst}/{k}.png', np.dstack([bg, down(edge(np.asarray(im)[..., 3] > 127)[..., None])])); man['files'][k] = k + '.png'
    for k, (im, box) in (sprites or {}).items():
        png(f'{dst}/{k}.png', im); man['files'][k] = k + '.png'
        if box: man['boxes'][k] = list(box)
    json.dump(man, open(f'{dst}/manifest.json', 'w'), indent=1)
def segments(rgb, area, floor=34, join=6, small=5, pick=lambda a: lum_(a), r=.55, core=0.):
    """trace the stones of the original by its own light: every block is a bright field between darker joints. Water is let in from the brightest points of each block (a watershed); returns the labels, one number for each stone"""
    import heapq
    y0 = pick(rgb.astype(f32)); y = blur(y0, r); y[~area] = 0; lab = np.zeros(y.shape, int); par = [0]; peak = [0.]
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for i in np.argsort(-y.ravel(), kind='stable'):
        yy, xx = divmod(int(i), y.shape[1]); v = y[yy, xx]
        if v < floor or not area[yy, xx]: continue
        nb = {root(lab[yy + a, xx + b]) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= yy + a < y.shape[0] and 0 <= xx + b < y.shape[1] and lab[yy + a, xx + b]}
        if not nb: par.append(len(par)); peak.append(v); lab[yy, xx] = len(par) - 1; continue
        nb = sorted(nb, key=lambda q: -peak[q]); lab[yy, xx] = nb[0]
        for q in nb[1:]:
            if peak[q] - v < join: par[q] = nb[0]
    lab = np.array([root(i) if i else 0 for i in range(len(par))])[lab]; top_ = np.zeros(lab.max() + 1, f32); np.maximum.at(top_, lab.ravel(), y.ravel()); lab[y < core * top_[lab]] = 0; n = np.bincount(lab.ravel()); lab[np.isin(lab, np.where(n < small)[0])] = 0; return lab
def hulls(lab, shrink=.10, cut=.9):
    """the outline of each traced stone: the convex hull of its pixels, small steps smoothed away"""
    out = []
    for k in np.unique(lab[lab > 0]):
        yy, xx = np.where(lab == k); P = sorted({(x + a, y + b) for x, y in zip(xx.tolist(), yy.tolist()) for a in (0, 1) for b in (0, 1)}); h = []
        for S_ in (P, P[::-1]):
            q = []
            for p in S_:
                while len(q) > 1 and (q[-1][0] - q[-2][0]) * (p[1] - q[-2][1]) - (q[-1][1] - q[-2][1]) * (p[0] - q[-2][0]) <= 0: q.pop()
                q.append(p)
            h += q[:-1]
        h = [np.array(p, f32) for p in h]
        while len(h) > 5:
            l = [np.hypot(*(h[i] - h[i - 1])) for i in range(len(h))]; i = int(np.argmin(l))
            if l[i] > cut * 2: break
            h[i - 1] = (h[i] + h[i - 1]) / 2; h.pop(i)
        m = np.mean(h, 0); out.append([tuple(m + (p - m) * (1 - shrink)) for p in h])
    return out
def vblur(a, w, r):
    """blur straight up and down only, over the marked pixels"""
    i = np.arange(a.shape[0]); k = np.exp(-.5 * ((i[:, None] - i[None]) / r) ** 2).astype(f32); k /= r * 2.5066; return ((k @ (a * w)) / (k @ w.astype(f32) + 1e-4)).astype(f32)
def own_ramp(rgb, mask, n=6, k=1.42):
    """the scale of one material, dark to light, in the original's own colours"""
    c = rgb[mask].astype(f32) / 255; l = lum_(c); q = np.quantile(l, np.linspace(0, 1, n + 1)); out = [(0., (.010, .009, .007))]
    for a, b in zip(q, q[1:]):
        s = (l >= a) & (l <= b); m = c[s].mean(0); t = float(lum_(m)) * k
        if t > out[-1][0] + .03: out.append((t, tuple(m)))
    t, m = out[-1]; out.append((max(1., t + .1), tuple(np.minimum(np.array(m) * 1.45 + .03, 1)))); return tuple(out)
def tinted(o, rgb, mask, grain_=None, rough=.10, s=.42, crisp=.9, seed=1, soft=None, gain=1.0, relief=1.0, kuwa=2):
    """something kept to the original's own drawing in all its colours: its pixels as smooth shapes with the texture of the material. mask: which pixels of the original; grain_: None even grit, 'v' / 'h' or a slope for wood"""
    from paint_rooms import checker, epx
    yy, xx = np.where(mask); X0, X1, Y0, Y1 = max(xx.min() - 4, 0), min(xx.max() + 5, 320), max(yy.min() - 4, 0), min(yy.max() + 5, 192); w = mask.astype(f32); a = rgb.astype(f32) / 255; fillc = np.stack([blur(a[..., j] * w, 1.2) / (blur(w, 1.2) + 1e-3) for j in range(3)], -1); a = np.where(mask[..., None], a, fillc)[Y0:Y1, X0:X1]; a = checker((a * 255).astype(np.uint8)); a = np.asarray(a, f32); a = a / 255 if a.max() > 1.5 else a; m = mask[Y0:Y1, X0:X1].astype(f32); m = np.repeat(m[..., None], 3, 2); k = 1
    while k < Q: a, m = epx(a), epx(m); k *= 2
    a = np.dstack([blur(a[..., j].astype(f32), s * Q) for j in range(3)]); l_ = lum_(a); a = np.clip(a * np.clip(1 + crisp * .7 * (l_ - blur(l_.astype(f32), 1.5 * Q)) / (l_ + .04), .3, 1.9)[..., None], 0, 1); m = sm(blur(m[..., 0].astype(f32), Q * .34), .36, .64); c = (slice(Y0 * Q, Y1 * Q), slice(X0 * Q, X1 * Q)); x, y = GX[c], GY[c]
    if grain_ is None: g = tex(N3, x / 22 + seed, y / 22, 1.0) + .8 * tex(N1, x / 22, y / 22 + seed, 2.0)
    else: sl = 0 if grain_ in ('v', 'h') else float(grain_); u, v = (x, y) if grain_ == 'v' else (y - sl * x, x); g = tex(N3, u / 5 + seed, v / 140, 1.0) + .8 * tex(N1, u / 7 + seed, v / 80, 1.0) - 1.2 * np.exp(-(tex(N2, u / 7 + seed, v / 110, 1.0) / .06) ** 2)
    h = blur((lum_(a) * 3 + .06 * g).astype(f32), 1.2); gy, gx = np.gradient(h); a = a * ((1 + rough * g) * np.clip(1 + relief * 3.0 * (gx * .55 + gy * .8), .72, 1.4) * gain)[..., None]; lay(o, c, pc.kuwahara(np.clip(a, 0, 1).astype(f32), kuwa), m)
def boards(o, rgb, pts, joints, R, floor_=.05, seed=1, gain=1.0, r=1.2, slant=0.):
    """upright boards between the joints (their x), lit as in the original, the grain running on into the dark"""
    y0 = lum_(rgb.astype(f32) / 255); p = np.array(pts); c, x, y = win(p[:, 0].min() - 1, p[:, 1].min() - 1, p[:, 0].max() + 1, p[:, 1].max() + 1); L0 = up(blur(vblur(y0, np.ones(y0.shape, f32), r), .5))[c]; js = np.array(sorted(joints)); xs_ = x - slant * (y - p[:, 1].min()); k = np.searchsorted(js, xs_.ravel()).reshape(x.shape); jd = np.min([np.abs(xs_ - j) for j in js], 0); g = tex(N3, xs_ / 5 + k * .37 + seed, y / 150, 1.0); g1 = tex(N1, xs_ / 7 + k * .53, y / 90 + seed, 1.0); sp = np.exp(-(tex(N2, xs_ / 7 + k, y / 120, 1.0) / .05) ** 2); L = (L0 * 1.42 * gain + floor_) * (1 + .15 * g + .13 * g1 - .22 * sp) * (.92 + .16 * hash1((k + seed * 7).astype(int), 5)) * (1 - .86 * np.exp(-(jd / .34) ** 2)) * (1 + .18 * np.exp(-((jd - .75) / .3) ** 2)); lay(o, c, pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1), sm(np.minimum.reduce(edges(pts, x, y)), -.06, .12))
def fluted(o, rgb, x0, x1, y0, y1, R, seed=1, gain=1.0, ry=4.0, flute=.9):
    """a fluted shaft: every channel where the original has it, running through behind whatever hangs in front; worn stone, chips and old cracks"""
    l = lum_(rgb.astype(f32) / 255); w = l > .07; w[:, :x0] = 0; w[:, x1:] = 0; f = vblur(l, w, ry); far = vblur(l, w, 40.); f = np.where(vblur(w.astype(f32), np.ones(w.shape, f32), ry) > .12, f, far); U = up(f); U = np.clip(U + flute * (U - blur(U, 1.4 * Q)), 0, 1); c, x, y = win(x0, y0, x1, y1); g1, g3 = tex(N1, x / 14 + seed, y / 30, 1.2), tex(N3, x / 22 + seed, y / 22, .9); pit = sm(tex(N4, x / 22 + seed, y / 22, 1.1), .9, 1.6); cr = np.exp(-(tex(N2, x / 60 + seed, y / 14, .8) / .018) ** 2) * sm(tex(N1, x / 30, y / 30 + seed, .8), .3, .9); h = blur((.20 * g1 + .10 * g3 - .5 * pit - .5 * cr).astype(f32), 1.0); gy, gx = np.gradient(h, 1. / Q); L = U[c] * 1.42 * gain * (1 + .07 * g1 + .05 * g3 - .22 * pit - .35 * cr) * np.clip(1 + .45 * (gx * .5 + gy * .8), .6, 1.4); d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)); lay(o, c, pc.kuwahara(ramp(np.clip(L, 0, 1), R).astype(f32), 1), sm(d, -.05, .15))
def earth(o, rgb, area, seed=10, slope=.0, streak=1.0, gain=1.0, line=None):
    """trodden ground in the original's colours: soft long sweeps the way the original draws them, fine grit over it"""
    w = area.astype(f32); f = lambda r, e: np.stack([up(blur(rgb[..., j] / 255 * w, r) / (blur(w, r) + e)) for j in range(3)], -1); near = sm(up(blur(w, .9)), .3, .7)[..., None]; F_ = np.clip(f(6, .004) * (1 - near) + f(.75, .02) * near, 0, 1); F_ = np.dstack([blur(F_[..., j].astype(f32), 5) for j in range(3)]); fx, fy = GX / 22, (GY + (slope if not callable(slope) else slope(GX, GY)) * GX) / 22; s1, s2 = tex(N1, fx * .16, fy * 1.9, 1.0), tex(N3, fx * .20, fy * 2.6, 1.0); gr_ = grain(seed, 1.0, 1.9, 3.4); h = blur((streak * (.14 * s1 + .09 * s2) + .15 * gr_).astype(f32), .9); lit = np.clip(1 + 1.0 * (h - np.roll(h, 4, 0)), .65, 1.4)
    F_ = np.clip(F_ + .6 * (F_ - blur(F_, 24)), 0, 1); c = pc.kuwahara(np.clip(F_ * gain * (lit * (1 + streak * (.06 * s1 + .05 * s2) + .05 * gr_))[..., None], 0, 1).astype(f32), 2); m = sm(up(blur(w, .8)) + .05 * tex(N3, GX / 22, GY / 22, .8), .38, .60)
    return (o * (1 - m[..., None]) + c * m[..., None]).astype(f32)
def turf(o, rgb, area, seed=3, h=(.7, 1.8), n=3, gain=1.0, w=.15, every=1):
    """grass: the original's greens underneath, blades of the same greens on top"""
    o = earth(o, rgb, area, seed + 30, 0., .5, .80 * gain); R = np.random.default_rng(seed); b = Brush(); yy, xx = np.where(area)
    for y, x in sorted(zip(yy[::every], xx[::every])):
        c = np.clip(rgb[y, x] / 255 * gain, 0, 1)
        for _ in range(n): px, py = x + R.uniform(-.2, 1.2), y + R.uniform(.1, 1.1); l = R.uniform(*h); e = R.normal(0, .45); k = c * R.uniform(.55, 1.45); b.poly([(px - w, py), (px + e * .4 - w * .7, py - l * .6), (px + e, py - l), (px + e * .4 + w * .8, py - l * .55), (px + w, py)], np.clip(k, 0, 1))
    return b.onto(o)
def tun(o, cx, y0, y1, w, hoops, R, H_, seed=1, lum=.62, lid=1.5, side=.55):
    """a cask standing on its end: bellied staves, a sunk lid, iron hoops that follow the belly; the light on its right as in the original"""
    c, x, y = win(cx - w / 2 - 2, y0 - lid - 1, cx + w / 2 + 2, y1 + lid + 1); t = np.clip((y - y0) / (y1 - y0), 0, 1); hw = w / 2 * (.86 + .14 * np.sin(np.pi * np.clip(t, 0, 1))); u = (x - cx) / hw; cu = np.sqrt(np.clip(1 - u * u, 0, 1)); yb = y - lid * cu; a = np.arcsin(np.clip(u, -1, 1)); n = 11; f = a / np.pi * n + .3; k = np.floor(f); fr = np.minimum(f - k, 1 - f + k) * np.pi / n * hw * cu; g = tex(N3, a * 3 + seed, y / 120, 1.0); g1 = tex(N1, a * 2.4 + seed, y / 60, 1.0); lt = .28 + .72 * np.exp(-((a - side) / .75) ** 2); L = lum * lt * (1 + .14 * g + .13 * g1) * (.86 + .28 * hash1((k + 30 + seed).astype(int), 4)) * (1 - .72 * np.exp(-(fr / .16) ** 2)); m = sm((1 - np.abs(u)) * hw, -.05, .15) * sm(yb - y0, -.1, .1) * sm(y1 - yb, -.1, .1); lay(o, c, ramp(np.clip(L, 0, 1), R), m)
    for yh, hh in hoops: d = np.abs(yb - yh); lh = lt * (.85 + .25 * sm(yb, yh + hh / 2, yh - hh / 2)) * (1 + .10 * g1); mh = sm(hh / 2 - d, -.06, .1) * sm((1 - np.abs(u)) * hw, -.25, .0); o[c] *= (1 - .55 * np.exp(-np.maximum(yb - yh - hh / 2, 0) / .4) * (yb > yh) * m)[..., None]; lay(o, c, ramp(np.clip(lh * .95, 0, 1), H_), mh)
    e = ((x - cx) / (w / 2 * .86)) ** 2 + ((y - y0) / lid) ** 2; lay(o, c, ramp(np.clip(lum * 1.12 * (1 + .12 * g1), 0, 1), R), sm(1 - e, -.05, .12)); e2 = ((x - cx) / (w / 2 * .86 - .9)) ** 2 + ((y - y0 - .15) / (lid - .42)) ** 2; pl = np.abs((((x - cx) / 3.1 + .4) % 1) - .5) * 3.1; lay(o, c, ramp(np.clip(lum * (.55 + .25 * (x - cx) / w) * (1 + .15 * tex(N3, x / 40, y / 6 + seed, 1.)) * (1 - .6 * np.exp(-((1.55 - pl) / .14) ** 2)), 0, 1), R), sm(1 - e2, -.05, .2))
def small(web, n, name, frames, grain_=.10, seed=1, upright=True, dither=False):
    """a thing that moves, frame by frame from the original: smooth shapes, grain of its material"""
    from paint_rooms import epx, checker
    a = np.asarray(Image.open(f'{web}/assets/room{n}/sprites/{name}.png').convert('RGBA'), f32) / 255; w = a.shape[1] // frames; out = []
    for f in range(frames):
        q = np.pad(a[:, f * w:(f + 1) * w], ((4, 4), (4, 4), (0, 0))); m = (q[..., 3] > .5).astype(f32); wd = m + 0; c = q[..., :3] * m[..., None]
        for _ in range(4): b = np.stack([blur(c[..., j] * wd, .8) for j in range(3)] + [blur(wd, .8)], -1); c = np.where(wd[..., None] > 0, c, b[..., :3] / (b[..., 3:] + 1e-3)); wd = ((wd > 0) | (b[..., 3] > .02)).astype(f32)
        if dither: c = np.asarray(checker((np.clip(c, 0, 1) * 255).astype(np.uint8)), f32); m = np.where(blur(m, .8) > .42, 1, 0).astype(f32) * (blur(m, .8) > .3)
        al = np.repeat(m[..., None], 3, 2); k = 1
        while k < Q: c, al = epx(c), epx(al); k *= 2
        c = np.dstack([blur(c[..., j].astype(f32), .36 * Q) for j in range(3)]); c = c + .7 * (c - np.dstack([blur(c[..., j], 1.4 * Q) for j in range(3)])); y, x = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(f32) / Q; x, y = (x, y) if upright else (y, x); g = tex(N3, x / 5 + seed, y / 130, 1.0) + .8 * tex(N1, x / 8 + seed, y / 90, 1.0); c = np.clip(c * (1 + grain_ * g)[..., None], 0, 1); out.append(down_(np.dstack([pc.kuwahara(c.astype(f32), 1), sm(blur(al[..., 0].astype(f32), .3 * Q), .36, .64)])[4 * Q:-4 * Q, 4 * Q:-4 * Q]))
    return np.concatenate(out, 1)
def pebbles(rgb, area, r=1.5, k=1.0, floor=66, small=2):
    """the smallest stones, two or three pixels high: every patch brighter than its surroundings that hangs together (side by side, not corner to corner) is one stone"""
    y = lum_(rgb.astype(f32)); w = area.astype(f32); m = area & (y > floor) & (y > k * blur(y * w, r) / (blur(w, r) + .05)); lab = np.zeros(y.shape, int); n = 0
    for a, b in zip(*np.where(m)):
        if lab[a, b]: continue
        n += 1; todo = [(a, b)]; lab[a, b] = n
        while todo:
            u, v = todo.pop()
            for s, t in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                p, q = u + s, v + t
                if 0 <= p < 192 and 0 <= q < 320 and m[p, q] and not lab[p, q]: lab[p, q] = n; todo.append((p, q))
    c = np.bincount(lab.ravel()); lab[np.isin(lab, np.where(c < small)[0])] = 0; return lab
def hung(frames, fw, fh, R, light, n=5, rail=0, catch=None, seed=1):
    """a door in all its positions: for each one the four corners of the leaf (None = wide open); boards run its whole height. light(t, u): how bright at height t (0 top) and width u; rail: height of a bottom rail; catch: per position (x, y) of the iron handle"""
    out = []; X0, Y0 = 20, 20
    for i, q in enumerate(frames):
        if q is None: out.append(np.zeros((fh * Q, fw * Q, 4), f32)); continue
        o = np.zeros((H, W, 3), f32); (xl, tl), (xr, tr), (_, br), (_, bl) = [(x + X0, y + Y0) for x, y in q]; at = lambda f: (xl + (xr - xl) * f, tl + (tr - tl) * f, bl + (br - bl) * f)
        for k in range(n):
            a, b = at(k / n), at((k + 1) / n); plank(o, [(b[0], b[1] - .3), (a[0], a[1] - .3), (a[0], a[2] + .3), (b[0], b[2] + .3)], R, .55, seed + k, chamfer=.4)
        u = np.clip((GX - xl) / (xr - xl), 0, 1); top, bot = tl + (tr - tl) * u, bl + (br - bl) * u; t = np.clip((GY - top) / (bot - top), 0, 1); o *= (light(t, u) / .55)[..., None]
        if rail: under(o, [(xl, bl - rail - 1), (xr, br - rail - 1), (xr, br - rail), (xl, bl - rail)], .6, .4); plank(o, [(xl, bl - rail), (xl, bl + .3), (xr, br + .3), (xr, br - rail)], R, .42, seed + 9, chamfer=.6)
        b = Brush(); b.poly([(xl, tl), (xr, tr), (xr, br), (xl, bl)], V(1, 1, 1)); al = np.asarray(b.im.filter(ImageFilter.GaussianBlur(Q * .10)), f32)[..., 3] / 255
        if catch and catch[i]:
            x, y = catch[i][0] + X0, catch[i][1] + Y0; b = Brush(); b.poly([(x - .9, y - 3), (x + .7, y - 3.2), (x + .7, y + 3.4), (x - .9, y + 3.2)], V(.10, .10, .11)); b.line([(x - .7, y - 2.8), (x - .7, y + 3)], .3, V(.42, .43, .45)); b.line([(x, y - 1), (x + 1.7, y - .2)], 1.0, V(.30, .31, .33)); b.oval(x + 1.9, y + .1, .85, .95, V(.46, .47, .50)); b.oval(x + 1.7, y - .2, .35, .35, V(.80, .84, .90)); o = b.onto(o); al = np.maximum(al, np.asarray(b.im, f32)[..., 3] / 255)
        out.append(np.dstack([o, al])[Y0 * Q:(Y0 + fh) * Q, X0 * Q:(X0 + fw) * Q])
    return down_(np.concatenate(out, 1).astype(f32))
def parts(m, small=3):
    """number the patches of m that hang together side by side"""
    lab = np.zeros(m.shape, int); n = 0
    for a, b in zip(*np.where(m)):
        if lab[a, b]: continue
        n += 1; todo = [(a, b)]; lab[a, b] = n
        while todo:
            u, v = todo.pop()
            for p, q in ((u, v + 1), (u, v - 1), (u + 1, v), (u - 1, v)):
                if 0 <= p < m.shape[0] and 0 <= q < m.shape[1] and m[p, q] and not lab[p, q]: lab[p, q] = n; todo.append((p, q))
    c = np.bincount(lab.ravel()); lab[np.isin(lab, np.where(c < small)[0])] = 0; return lab
def tiles(rgb, area, rv=1.3, rh=2.6, kv=1.0, kh=.93, floor=30, small=3, tall=9, wide=99):
    """bricks, tiles and flat stones two or more pixels high: a tile is brighter than the joint above and below it, then than the joint to its left and right"""
    y = lum_(rgb.astype(f32)); w = area.astype(f32); v = vblur(y, w, rv); h = vblur(y.T, w.T, rh).T; lab = parts(area & (y > floor) & (y >= kv * v) & (y >= kh * h), small)
    for k in np.unique(lab[lab > 0]):                     # what still hangs together over two courses, or is too long, is cut at its darkest line
        for _ in range(4):
            yy, xx = np.where(lab == k)
            if len(yy) < 2 * small: break
            if np.ptp(yy) + 1 > tall: q = np.arange(yy.min() + 1, yy.max()); c = q[np.argmin([y[yy[yy == i], xx[yy == i]].sum() if (yy == i).any() else 0 for i in q])]; s = yy > c; d = yy == c
            elif np.ptp(xx) + 1 > wide: q = np.arange(xx.min() + 2, xx.max() - 1); c = q[np.argmin([y[yy[xx == i], xx[xx == i]].sum() if (xx == i).any() else 0 for i in q])]; s = xx > c; d = xx == c
            else: break
            lab[yy[d], xx[d]] = 0; lab[yy[s], xx[s]] = lab.max() + 1
    c = np.bincount(lab.ravel()); lab[np.isin(lab, np.where(c < small)[0])] = 0; return lab
def boxes(lab, l=.35, t=.15, r=.35, b=.55, slope=0.):
    """each traced tile as a straight four-cornered piece; l, t, r, b: how far it reaches into the joints"""
    out = []
    for k in np.unique(lab[lab > 0]): yy, xx = np.where(lab == k); x0, x1 = xx.min() - l, xx.max() + 1 + r; y0, y1 = yy.min() - t, yy.max() + 1 + b; s = slope(xx.mean(), yy.mean()) if callable(slope) else slope; m = (x0 + x1) / 2; out.append([(x0, y0 + s * (x0 - m)), (x1, y0 + s * (x1 - m)), (x1, y1 + s * (x1 - m)), (x0, y1 + s * (x0 - m))])
    return out
