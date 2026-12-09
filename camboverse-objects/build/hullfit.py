"""hullfit.py <shape: bangki|chhneang> <mask> <out_overlay.png> <out.json> : fit a convex-outline parametric shape
(proportions + view) to the photo outline. Numbers only."""
import sys, json, itertools, numpy as np, cv2
SH, MASK = sys.argv[1], sys.argv[2]
mask = (cv2.imread(MASK, 0) > 127).astype(np.uint8); H, W = mask.shape
ys, xs = np.nonzero(mask)
mc = np.array([xs.mean(), ys.mean()]); marea = mask.sum()
mC = np.cov(np.stack([xs - mc[0], ys - mc[1]])); ev, V = np.linalg.eigh(mC); mang = np.arctan2(V[1, 1], V[0, 1])

def bangki(p):
    """D-shaped basket: round back (x<0), straight front with rounded corners (x>0). Length 1 (x -0.5..0.5)."""
    t = np.linspace(0, 2 * np.pi, 180, endpoint=False); c, s = np.cos(t), np.sin(t)
    n = np.where(c < 0, p["nb"], p["nf"])
    x = 0.5 * np.sign(c) * np.abs(c) ** (2 / n); y = p["w"] * 0.5 * np.sign(s) * np.abs(s) ** (2 / n)
    pts = []
    for z, g in ((0.0, 1.0 / p["fl"]), (p["h"], 1.0)):
        pts.append(np.stack([x * g, y * g, np.full_like(x, z)], 1))
    return np.vstack(pts)

def chhneang(p):
    """Horn scoop: axis x 0..1, top line straight at z 0, section radius R0 at the heel to R1 at the mouth; the
    mouth's bottom set back by 'tilt'; heel closed by a rounded cap."""
    out = []
    for u in np.linspace(0, 1, 40):
        R = p["R0"] + (p["R1"] - p["R0"]) * u ** p["q"]
        th = np.linspace(0, 2 * np.pi, 48)
        x = u - p["tilt"] * u ** 3 * (1 - np.cos(th)) / 2
        out.append(np.stack([x, R * np.sin(th), -R + p["ez"] * R * np.cos(th) + R * (1 - p["ez"])], 1))
    for ph in np.linspace(0, np.pi / 2, 8):                  # heel cap
        R = p["R0"] * np.cos(ph); th = np.linspace(0, 2 * np.pi, 48)
        out.append(np.stack([np.full_like(th, -p["R0"] * p["cap"] * np.sin(ph)), R * np.sin(th),
                             -p["R0"] + p["ez"] * R * np.cos(th) + p["R0"] * (1 - p["ez"])], 1))
    return np.vstack(out)

SHAPES = dict(bangki=(bangki, dict(w=0.7, h=0.3, fl=1.15, nb=2.2, nf=6.0), dict(w=0.08, h=0.06, fl=0.06, nb=0.4, nf=1.5)),
              chhneang=(chhneang, dict(R0=0.12, R1=0.28, q=1.0, tilt=0.12, ez=1.0, cap=0.6), dict(R0=0.02, R1=0.03, q=0.2, tilt=0.05, ez=0.12, cap=0.2)))
fn, base, steps = SHAPES[SH]

def project(P, el, az):
    el, az = np.radians(el), np.radians(az)
    cam = np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])
    f = -cam; r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return np.stack([P @ r, -(P @ u)], 1)

def score(p, el, az, ret=False):
    q = project(fn(p), el, az)
    hull = cv2.convexHull(q.astype(np.float32)).reshape(-1, 2).astype(float)
    a = cv2.contourArea(hull.astype(np.float32)); m = cv2.moments(hull.astype(np.float32))
    c = np.array([m["m10"] / m["m00"], m["m01"] / m["m00"]])
    mu = np.array([[m["mu20"], m["mu11"]], [m["mu11"], m["mu02"]]]); ev2, V2 = np.linalg.eigh(mu)
    ang0 = mang - np.arctan2(V2[1, 1], V2[0, 1])
    best = (0, None)
    for base_ang in (ang0, ang0 + np.pi):
        for d in np.radians(np.arange(-6, 7, 2)):
            ang = base_ang + d; s = np.sqrt(marea / a)
            R = s * np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
            hh = (hull - c) @ R.T + mc
            im = np.zeros_like(mask); cv2.fillConvexPoly(im, np.round(hh * 4).astype(np.int32), 1, shift=2)
            yy, xx = np.nonzero(im); hh = hh + (mc - np.array([xx.mean(), yy.mean()]))
            im = np.zeros_like(mask); cv2.fillConvexPoly(im, np.round(hh * 4).astype(np.int32), 1, shift=2)
            iou = (im & mask).sum() / (im | mask).sum()
            if iou > best[0]: best = (iou, im)
    return best if ret else best[0]

res = []
for el, az in itertools.product((0, 15, 30, 45, 60, 75), (-60, -40, -20, 0, 20, 40, 60)):
    res.append((score(base, el, az), el, az))
res.sort(reverse=True); print("views", res[:3])
_, el, az = res[0]; p = dict(base); cur = score(p, el, az)
st = dict(steps, el=8, az=8)
for it in range(7):
    for k, v in st.items():
        for sg in (1, -1):
            q = dict(p); e2, a2 = el, az
            if k == "el": e2 += sg * v
            elif k == "az": a2 += sg * v
            else: q[k] = p[k] + sg * v
            sc = score(q, e2, a2)
            if sc > cur: cur, p, el, az = sc, q, e2, a2
    for k in st: st[k] *= 0.6
    print(it, round(cur, 4), {k: round(v, 3) for k, v in p.items()}, round(el, 1), round(az, 1), flush=True)
iou, im = score(p, el, az, ret=True)
vis = np.zeros((H, W, 3), np.uint8); vis[..., 1] = mask * 200; vis[..., 2] = im * 200
cv2.imwrite(sys.argv[3], vis); json.dump(dict(params=p, el=el, az=az, iou=float(iou)), open(sys.argv[4], "w"))
