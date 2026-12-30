"""The original's own drawing, enlarged: its tones flow along the lines it draws, so edges come out smooth and clear without anything being added."""
from yard_kit import *
def flow(rgb, mask, near=.30, reach=1.5, crisp=1.1, pad=5):
    """returns (window, picture, how far it covers). mask: the pixels of the original that belong to the thing"""
    from paint_rooms import checker
    yy, xx = np.where(mask); Y0, Y1, X0, X1 = max(yy.min() - pad, 0), min(yy.max() + pad + 1, 192), max(xx.min() - pad, 0), min(xx.max() + pad + 1, 320); w = mask.astype(f32); a = rgb.astype(f32) / 255; f = np.stack([blur(a[..., j] * w, .9) / (blur(w, .9) + 1e-4) for j in range(3)], -1); far = np.stack([blur(a[..., j] * w, 3.) / (blur(w, 3.) + 1e-6) for j in range(3)], -1); f = np.where((blur(w, .9) > .02)[..., None], f, far); a = np.where(mask[..., None], a, f)[Y0:Y1, X0:X1]; k = np.asarray(checker((np.clip(a, 0, 1) * 255).astype(np.uint8)), f32); a = k / 255 if k.max() > 1.5 else k
    big = lambda z: np.asarray(Image.fromarray(z.astype(f32)).resize((z.shape[1] * Q, z.shape[0] * Q), Image.BICUBIC), f32); A = np.dstack([blur(big(a[..., j]), near * Q) for j in range(3)]); cov = blur(big(w[Y0:Y1, X0:X1]), .42 * Q); hh, ww = cov.shape; iy, ix = np.mgrid[0:hh, 0:ww].astype(f32)
    for turn in range(2):
        l = blur(lum_(A).astype(f32), .35 * Q); gy, gx = np.gradient(l); J = [blur((p * q).astype(f32), .8 * Q) for p, q in ((gx, gx), (gy, gy), (gx, gy))]; th = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2; coh = np.sqrt((J[0] - J[1]) ** 2 + 4 * J[2] ** 2) / (J[0] + J[1] + 1e-7); tx, ty = np.cos(th), np.sin(th); acc, tot = A.copy(), 1.
        for sgn in (-1, 1):
            px, py, dx, dy = ix.copy(), iy.copy(), sgn * tx, sgn * ty
            for s_ in range(1, int(reach * Q / 2) + 1):
                px, py = np.clip(px + 2 * dx * coh, 0, ww - 1), np.clip(py + 2 * dy * coh, 0, hh - 1); v, u = (py + .5).astype(int).clip(0, hh - 1), (px + .5).astype(int).clip(0, ww - 1); nx, ny = tx[v, u], ty[v, u]; fl = np.sign(nx * dx + ny * dy) + (nx * dx + ny * dy == 0); dx, dy = nx * fl, ny * fl; g = np.exp(-(s_ * 2 / (reach * Q)) ** 2 * 1.6); acc += A[v, u] * g; tot += g
        A = acc / tot; l = lum_(A).astype(f32); A = A * np.clip(1 + crisp * (l - blur(l, .85 * Q)) / (l + .03), .45, 1.7)[..., None]
    return (slice(Y0 * Q, Y1 * Q), slice(X0 * Q, X1 * Q)), np.clip(A, 0, 1).astype(f32), cov
