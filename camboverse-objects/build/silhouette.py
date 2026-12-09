"""silhouette.py <photo> <out_mask.png> [--close 15]
Object mask from a photo on a black background: drops the white caption letters, fills the gaps of open weaves,
keeps the large parts. Writes a 0/255 PNG. Measurements only; the photo itself is never used as material."""
import sys
import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
CLOSE = int(sys.argv[sys.argv.index("--close") + 1]) if "--close" in sys.argv else 15
im = cv2.imread(src)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
v, s = hsv[..., 2].astype(int), hsv[..., 1].astype(int)
text = ((v > 170) & (s < 60)).astype(np.uint8)
if "--text-above" in sys.argv:          # caption sits in a strip above the object: only remove letters there
    y1 = int(sys.argv[sys.argv.index("--text-above") + 1]); text[y1:] = 0
text = cv2.dilate(text, np.ones((7, 7), np.uint8))
obj = ((v > 38) & (text == 0)).astype(np.uint8)
obj = cv2.morphologyEx(obj, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
# text drawn over the object leaves holes: fill text pixels that sit inside the object
obj = obj | (text & cv2.morphologyEx(obj, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)))
obj = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE, CLOSE)))
n, lab, st, _ = cv2.connectedComponentsWithStats(obj)
keep = np.zeros_like(obj)
big = max(st[1:, cv2.CC_STAT_AREA]) if n > 1 else 0
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 0.04 * big:
        keep[lab == i] = 1
# fill interior holes
ff = keep.copy() * 255
h, w = ff.shape
m = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(ff, m, (0, 0), 128)
keep = np.where(ff == 128, 0, 255).astype(np.uint8)
cv2.imwrite(out, keep)
print(out, "area", int((keep > 0).sum()))
