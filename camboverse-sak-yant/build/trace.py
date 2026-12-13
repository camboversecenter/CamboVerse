"""trace.py <in.png> <x0,y0,x1,y1> <out_dir> : a scanned yantra → clean vector (SVG, potrace) + a 4096 px line-art PNG
(black ink on transparent) for textures. The lines are the book's, only cleaned and smoothed."""
import sys, numpy as np, cv2, potrace
def T(p): return (p.x, p.y)
from PIL import Image, ImageDraw
src, box, out = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], sys.argv[3]
g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)[box[1]:box[3], box[0]:box[2]]
UP = 4
g = cv2.resize(g, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC); g = cv2.GaussianBlur(g, (5, 5), 0)
import os
if os.environ.get("THR"):                                  # soft grey scans: a fixed, stricter ink threshold
    _, bw = cv2.threshold(g, int(os.environ["THR"]), 255, cv2.THRESH_BINARY_INV)
    if os.environ.get("GRID"):                             # + straight grid lines: long strokes in the Otsu mask, thinned
        _, ot = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        ln = cv2.morphologyEx(ot, cv2.MORPH_OPEN, np.ones((1, 81), np.uint8)) | cv2.morphologyEx(ot, cv2.MORPH_OPEN, np.ones((81, 1), np.uint8))
        ln = cv2.erode(ln, np.ones((5, 5), np.uint8))
        bw = bw | ln
else:
    _, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)          # ink = 255
if (bw > 0).mean() > 0.5: bw = 255 - bw                                          # scan stored negative
n, lab, st, _ = cv2.connectedComponentsWithStats(bw, 8)                             # drop specks of dust
keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 40
bw = np.where(keep[lab], 255, 0).astype(np.uint8)
H, W = bw.shape
# potracer: True = background, so pass ink as False
path = potrace.Bitmap(bw == 0).trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.2)
def _full(c):                                                                        # potracer adds the image frame as a curve
    P = [T(c.start_point)] + [T(sg.end_point) for sg in c.segments]
    return max(x for x, y in P) - min(x for x, y in P) >= W - 1 and max(y for x, y in P) - min(y for x, y in P) >= H - 1
path = [c for c in path if not _full(c)]
def pts(curve, k=10):
    P = [T(curve.start_point)]; a = T(curve.start_point)
    for seg in curve.segments:
        if seg.is_corner: P += [T(seg.c), T(seg.end_point)]
        else:
            b, c, d = T(seg.c1), T(seg.c2), T(seg.end_point)
            for t in np.linspace(0, 1, k)[1:]:
                u = 1 - t; P.append((u**3*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*d[0], u**3*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*d[1]))
        a = T(seg.end_point)
    return P
# SVG (even-odd fill: holes are inside outlines)
ds = []
for c in path:
    s = "M%.2f,%.2f" % T(c.start_point)
    for seg in c.segments:
        s += ("L%.2f,%.2fL%.2f,%.2f" % (*T(seg.c), *T(seg.end_point))) if seg.is_corner else ("C%.2f,%.2f %.2f,%.2f %.2f,%.2f" % (*T(seg.c1), *T(seg.c2), *T(seg.end_point)))
    ds.append(s + "Z")
open(out + "/yantra.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><path fill="#000" fill-rule="evenodd" d="%s"/></svg>' % (W, H, " ".join(ds)))
# 4096 px raster, even-odd
R = 4096 / max(W, H); m = np.zeros((int(H * R), int(W * R)), bool)
for c in path:
    im = Image.new("1", (m.shape[1], m.shape[0]), 0); ImageDraw.Draw(im).polygon([(x * R, y * R) for x, y in pts(c)], fill=1)
    m ^= np.array(im)
a = (m * 255).astype(np.uint8); a = cv2.GaussianBlur(a, (3, 3), 0)
rgba = np.zeros(a.shape + (4,), np.uint8); rgba[..., 3] = a
Image.fromarray(rgba).save(out + "/yantra_ink.png")
Image.fromarray(255 - a).save(out + "/yantra_lines.png")
print("curves", len(path), "size", W, H, "->", a.shape)
