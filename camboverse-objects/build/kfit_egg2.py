"""kfit.py <mask> : fit a parametric scoop (handle + teardrop deep basket) to the photo outline. Numbers only."""
import sys, json, itertools, numpy as np, cv2
mask = (cv2.imread(sys.argv[1], 0) > 127).astype(np.uint8)
H, W = mask.shape

def shape(p):
    """Egg model: the body is round in section around the handle axis, radius R(s) (egg profile), section squashed
    vertically by ez; the opening is cut along the top for |theta| < th0 (theta 0 = straight up)."""
    a, Rm, c, q, th0, ez = p["a"], p["W"], p["c"], p["qw"], p["th0"], p["ez"]
    s = np.linspace(0, 1, 50)
    R = np.where(s < c, Rm * (s / c) ** q, Rm * np.sqrt(np.clip(1 - ((s - c) / (1 - c)) ** 2, 0, 1)))
    th = np.linspace(th0, 2 * np.pi - th0, 40)
    x = a + s * (1 - a)
    P = np.stack([np.stack([np.full_like(th, xi), ri * np.sin(th), ez * ri * np.cos(th)], 1) for xi, ri in zip(x, R)])
    xh = np.linspace(0, a, 30); rh = 0.011 + 0.006 * (xh / a) ** 2
    t = np.linspace(0, 2 * np.pi, 16)
    Hh = np.stack([np.stack([np.full_like(t, xi), ri * np.cos(t), ri * np.sin(t)], 1) for xi, ri in zip(xh, rh)])
    ro = p.get("roll", 0.0); cr, sr = np.cos(ro), np.sin(ro)
    out = []
    for G in (P, Hh):
        G = G.copy(); y, z = G[..., 1].copy(), G[..., 2].copy()
        G[..., 1] = y * cr - z * sr; G[..., 2] = y * sr + z * cr; out.append(G)
    return out

def project(grids, el, az):
    el, az = np.radians(el), np.radians(az)
    cam = np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])
    f = -cam; r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return [np.stack([g @ r, g @ u], -1) for g in grids]

RIM = np.array([(383, 237), (433, 220), (500, 205), (600, 192), (660, 170)], float)
ys, xs = np.nonzero(mask)
def moments(xs, ys):
    c = np.array([xs.mean(), ys.mean()]); C = np.cov(np.stack([xs - c[0], ys - c[1]]))
    ev, V = np.linalg.eigh(C); return c, V[:, 1], np.sqrt(ev[1])
mc, mv, msd = moments(xs.astype(float), ys.astype(float))

def raster(grids2d, T):
    img = np.zeros((H, W), np.uint8)
    for g in grids2d:
        q = g @ T[:, :2].T + T[:, 2]
        for i in range(g.shape[0] - 1):
            for j in range(g.shape[1] - 1):
                poly = np.array([q[i, j], q[i + 1, j], q[i + 1, j + 1], q[i, j + 1]])
                cv2.fillConvexPoly(img, np.round(poly * 4).astype(np.int32), 1, shift=2)
    return img

def score(p, el, az, refine=True):
    g2 = project(shape(p), el, az)
    g2 = [np.stack([g[..., 0], -g[..., 1]], -1) for g in g2]  # image y down
    pts = np.concatenate([g.reshape(-1, 2) for g in g2])
    # first pass raster at unit transform to get moments
    lo = pts.min(0); sc0 = 600 / (pts.max(0) - lo).max()
    T0 = np.array([[sc0, 0, -lo[0] * sc0 + 50], [0, sc0, -lo[1] * sc0 + 50]])
    big = np.zeros((1, 1))
    im0 = raster(g2, T0) if False else None
    # moments from dense point sampling of the rendered silhouette
    tmpH, tmpW = H, W
    img = np.zeros((900, 900), np.uint8)
    for g in g2:
        q = g @ T0[:, :2].T + T0[:, 2]
        for i in range(g.shape[0] - 1):
            for j in range(g.shape[1] - 1):
                cv2.fillConvexPoly(img, np.round(np.array([q[i, j], q[i + 1, j], q[i + 1, j + 1], q[i, j + 1]]) * 4).astype(np.int32), 1, shift=2)
    yy, xx = np.nonzero(img); c, v, sd = moments(xx.astype(float), yy.astype(float))
    if np.dot(v, mv) < 0: v = -v
    # handle side must match: photo handle is at the left (min x along axis)
    best = (0, None)
    for dth in (np.linspace(-0.06, 0.06, 7) if refine else [0]):
        for dsc in (np.linspace(0.94, 1.06, 7) if refine else [1]):
            ang = np.arctan2(mv[1], mv[0]) - np.arctan2(v[1], v[0]) + dth
            s = msd / sd * dsc
            R = s * np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
            A = R @ T0[:, :2]; b = R @ (T0[:, 2] - c) + mc
            T = np.concatenate([A, b[:, None]], 1)
            im = raster(g2, T)
            # recentre by centroid
            yy2, xx2 = np.nonzero(im)
            if len(xx2) == 0: continue
            sh = mc - np.array([xx2.mean(), yy2.mean()]); T[:, 2] += sh
            im = raster(g2, T)
            iou = (im & mask).sum() / (im | mask).sum()
            near = g2[0][:, -1] @ T[:, :2].T + T[:, 2]          # rim on the camera side (phi = pi)
            far = g2[0][:, 0] @ T[:, :2].T + T[:, 2]
            rimc = near if near[:, 1].mean() > far[:, 1].mean() else far
            o = np.argsort(rimc[:, 0]); err = np.abs(np.interp(RIM[:, 0], rimc[o, 0], rimc[o, 1]) - RIM[:, 1]).mean()
            sc = iou - 0.008 * err
            if sc > best[0]: best = (sc, T, im, iou, err)
    return best

if __name__ == "__main__":
    base = dict(a=0.47, W=0.135, c=0.70, qw=0.75, th0=0.756, ez=0.85, roll=-0.157)
    res = []
    for el, az, ro in itertools.product((46, 51, 56), (28, 33, 38), (-0.157,)):
        q = dict(base, roll=ro); sc = score(q, el, az, refine=False)[0]; res.append((sc, el, az, ro))
    res.sort(reverse=True); print("views", res[:4])
    el, az = res[0][1], res[0][2]
    p = dict(base, roll=res[0][3]); cur = score(p, el, az)[0]
    steps = dict(th0=0.12, ez=0.1, roll=0.1, a=0.03, W=0.015, c=0.05, qw=0.2, el=4, az=4)
    for it in range(7):
        for key, st in steps.items():
            for sg in (1, -1):
                q = dict(p); e2, a2 = el, az
                if key == "el": e2 = el + sg * st
                elif key == "az": a2 = az + sg * st
                else: q[key] = p[key] + sg * st
                sc = score(q, e2, a2)[0]
                if sc > cur: cur, p, el, az = sc, q, e2, a2
        for kk in steps: steps[kk] *= 0.6
        print(it, round(cur, 4), {k: round(v, 3) for k, v in p.items()}, el, az, flush=True)
    sc, T, im, iou, err = score(p, el, az); print("final iou", round(iou, 3), "rim err px", round(err, 1))
    vis = np.zeros((H, W, 3), np.uint8); vis[..., 1] = mask * 200; vis[..., 2] = im * 200
    g2 = [np.stack([g[..., 0], -g[..., 1]], -1) for g in project(shape(p), el, az)]
    for ph_i in (0, -1):
        q = g2[0][:, ph_i] @ T[:, :2].T + T[:, 2]
        cv2.polylines(vis, [np.round(q).astype(np.int32)], False, (255, 255, 255), 1)
    for x, y in RIM: cv2.circle(vis, (int(x), int(y)), 4, (255, 120, 0), -1)
    cv2.imwrite(sys.argv[2], vis)
    json.dump(dict(params=p, el=el, az=az, iou=float(iou), rim_err_px=float(err)), open(sys.argv[3], "w"))
