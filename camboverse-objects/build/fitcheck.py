"""fitcheck.py <obj_dir> <tag> <name> <photo_no> <horiz|vert|free> [--out overlay.jpg]
Compares the model's outline (sil_*.png renders) with the photo's outline: aligns them (axis, length, centre),
scores the overlap (IoU, 1.0 = identical) for every rendered view and draws the best one:
green = photo outline, red = model outline. Private: the overlay shows the owner's photo."""
import glob, json, os, sys
import cv2
import numpy as np

O, TAG, NAME, PH, MODE = sys.argv[1:6]
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
R = os.path.join(O, "ref", "private")
photo = cv2.imread(os.path.join(R, "%s.jpg" % PH))
pm = cv2.imread(os.path.join(R, "mask_%s.png" % PH), 0) > 127
H, W = pm.shape


def frame(m):
    ys, xs = np.nonzero(m); p = np.stack([xs, ys], 1).astype(float); c = p.mean(0)
    if MODE == "horiz":
        ev, evec = np.linalg.eigh(np.cov((p - c).T)); ax = evec[:, np.argmax(ev)]
    else:
        ax = np.array([0.0, -1.0])
    a = (p - c) @ ax; nrm = np.array([-ax[1], ax[0]]); b = (p - c) @ nrm
    mid = c + ax * (a.max() + a.min()) / 2 + nrm * (b.max() + b.min()) / 2
    return mid, ax, a.max() - a.min(), b.max() - b.min()


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


pmid, pax, plen, pwid = frame(pm)
best = None
for f in sorted(glob.glob(os.path.join(O, "renders", "%s_%s" % (NAME, TAG), "sil", "sil_*.png"))):
    mm = cv2.imread(f, 0) > 127
    if mm.sum() < 50:
        continue
    mmid, max_, mlen, mwid = frame(mm)
    if MODE == "box":
        ys, xs = np.nonzero(pm); pb = (xs.min(), xs.max(), ys.min(), ys.max())
        ys, xs = np.nonzero(mm); mb = (xs.min(), xs.max(), ys.min(), ys.max())
        s = (pb[1] - pb[0]) / (mb[1] - mb[0]); rots = [0.0]
        pmid = np.array([(pb[0] + pb[1]) / 2, (pb[2] + pb[3]) / 2]); mmid = np.array([(mb[0] + mb[1]) / 2, (mb[2] + mb[3]) / 2])
    elif MODE == "free":
        s = np.sqrt(pm.sum() / mm.sum()); rots = [0.0]
        ys, xs = np.nonzero(pm); pmid = np.array([(xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2])
        ys, xs = np.nonzero(mm); mmid = np.array([(xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2])
    else:
        s = plen / mlen
        base = np.degrees(np.arctan2(pax[1], pax[0]) - np.arctan2(max_[1], max_[0]))
        rots = [b + d for b in ([base, base + 180] if MODE == "horiz" else [0.0]) for d in (-3, -2, -1, 0, 1, 2, 3)]
    for rot in rots:
        A = cv2.getRotationMatrix2D((float(mmid[0]), float(mmid[1])), -rot, s)
        A[:, 2] += pmid - mmid
        wm = cv2.warpAffine(mm.astype(np.uint8) * 255, A, (W, H), flags=cv2.INTER_NEAREST) > 127
        wm = cv2.morphologyEx(wm.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
        sc = iou(pm, wm)
        if best is None or sc > best[0]:
            best = (sc, os.path.basename(f), wm, mwid * s / pwid, A, mm.shape)
sc, fname, wm, wratio, A, mshape = best
if "--warp" in sys.argv:          # the beauty render from the same view, put in the photo's frame
    src, dst = sys.argv[sys.argv.index("--warp") + 1], sys.argv[sys.argv.index("--warp") + 2]
    im = cv2.imread(src); im = cv2.resize(im, (mshape[1], mshape[0]), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 11, 10)))
res = {"name": NAME, "iou": round(float(sc), 3), "view": fname[4:-4], "width_model_over_photo": round(float(wratio), 3)}
print(json.dumps(res))
if OUT:
    ov = photo.copy()
    for m, col in ((pm, (0, 255, 0)), (wm, (40, 40, 255))):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cs, -1, col, 2)
    cv2.putText(ov, "overlap %.2f  view %s" % (sc, fname[4:-4]), (10, H - 12), 0, 0.6, (255, 255, 255), 1)
    cv2.imwrite(OUT, ov)
