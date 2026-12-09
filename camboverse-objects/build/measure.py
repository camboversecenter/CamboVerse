"""measure.py <mask.png> <out.json> <horiz|vert> [--flip]
Profile of a round object from its photo outline: finds the long axis (PCA), turns it level, and reads the outline's
half-width along the axis. Writes numbers only: t (0..1 along the axis) and r/L (half-width over axis length)."""
import json, sys
import cv2
import numpy as np

src, out, mode = sys.argv[1:4]
flip = "--flip" in sys.argv
m = cv2.imread(src, 0) > 127
ys, xs = np.nonzero(m)
pts = np.stack([xs, ys], 1).astype(float)
c = pts.mean(0)
if mode == "horiz":
    ev, evec = np.linalg.eigh(np.cov((pts - c).T)); ax = evec[:, np.argmax(ev)]
    if ax[0] < 0: ax = -ax
else:
    ax = np.array([0.0, -1.0])        # upright objects: axis is the image vertical, bottom to top
ang = np.degrees(np.arctan2(ax[1], ax[0]))
nrm = np.array([-ax[1], ax[0]])
a = (pts - c) @ ax; b = (pts - c) @ nrm
if flip: a = -a
a0, a1 = a.min(), a.max(); L = a1 - a0
bins = np.linspace(a0, a1, 101)
t, r, ctr = [], [], []
for i in range(100):
    sel = (a >= bins[i]) & (a < bins[i + 1])
    if sel.sum() < 3:
        continue
    lo, hi = np.percentile(b[sel], 1), np.percentile(b[sel], 99)
    t.append((bins[i] + bins[i + 1]) / 2 - a0); r.append((hi - lo) / 2); ctr.append((hi + lo) / 2)
t = np.array(t) / L; r = np.array(r) / L
json.dump({"axis_deg": round(float(ang), 2), "length_px": round(float(L), 1), "t": np.round(t, 4).tolist(),
           "r_over_L": np.round(r, 4).tolist(), "centre_offset_over_L": np.round(np.array(ctr) / L, 4).tolist()},
          open(out, "w"))
print(out, "axis %.1f deg, L %.0f px, max r/L %.3f at t=%.2f, ends r/L %.3f / %.3f" % (ang, L, r.max(), t[r.argmax()], r[0], r[-1]))
