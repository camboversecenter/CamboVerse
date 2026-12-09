"""sheet.py <obj_dir> <tag> <out.jpg> [--private] [--tags name=tag,...]  — one row per object: Khmer title, (private: the owner's photo), 3 renders."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

O, TAG, OUT = sys.argv[1:4]
PRIV = "--private" in sys.argv
TAGS = dict(t.split("=") for t in sys.argv[sys.argv.index("--tags") + 1].split(",")) if "--tags" in sys.argv else {}
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
# name: (Khmer title as written on the owner's photo, English, photo number)
TITLES = {
    "lop": ("លាយ", "woven cone fish trap", 4),
    "tru": ("ទ្រូ", "spindle fish trap", 5),
    "chhnang": ("ឆ្នាំងដី", "clay pot", 6),
    "tbal": ("ត្បាល់កិនម្សៅ", "stone flour mill", 7),
    "angrut": ("អង្រុត", "plunge basket", 8),
    "ladle": ("កាបោយ", "coconut-shell ladle", 9),
    "kantrong": ("កន្ត្រងប្រហុក", "prahok scoop-sieve", 10),
    "lon": ("លាន់", "cylinder fish trap", 11),
    "lu": ("ទ្រូរង្វើល", "tall upright trap", 12),
    "rohat": ("រហាត់អំបោះ", "yarn reel", 13),
    "kanchreng": ("កញ្ច្រែង", "shallow oval basket", 14),
    "chang_er": ("ចង្អេរ", "round flat tray", 15),
    "lie": ("ល្អី", "round bowl basket", 16),
    "chhneang": ("ឈ្នាង", "scoop fishing basket", 17),
    "bangki": ("បង្គី", "open carrying basket", 18),
}
KH = ImageFont.truetype(os.path.join(O, "fonts", "NotoSansKhmer-Regular.ttf"), 46, layout_engine=ImageFont.Layout.RAQM)
EN = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
RH = 300
rows = []
for name, (kh, en, ph) in TITLES.items():
    if ONLY and name not in ONLY:
        continue
    d = os.path.join(O, "renders", "%s_%s" % (name, TAGS.get(name, TAG)))
    if not os.path.isdir(d):
        continue
    ims = []
    pp = os.path.join(O, "ref", "private", "%d.jpg" % ph)
    if PRIV and os.path.exists(pp):
        ims.append(Image.open(pp).convert("RGB"))
    for f in [os.path.join(d, "match.png")] + [os.path.join(d, "view_%d.png" % k) for k in range(3)]:
        if os.path.exists(f):
            ims.append(Image.open(f).convert("RGB"))
    ims = [im.resize((int(im.width * RH / im.height), RH)) for im in ims]
    w = 300 + sum(im.width for im in ims) + 10 * len(ims)
    row = Image.new("RGB", (w, RH + 20), (18, 17, 16)); dr = ImageDraw.Draw(row)
    dr.text((20, 90), kh, font=KH, fill=(240, 226, 196))
    dr.text((20, 170), en, font=EN, fill=(170, 160, 145))
    x = 300
    for im in ims:
        row.paste(im, (x, 10)); x += im.width + 10
    rows.append(row)
W = max(r.width for r in rows)
out = Image.new("RGB", (W, sum(r.height for r in rows)), (18, 17, 16)); y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height
out.save(OUT, quality=86)
print("sheet", OUT, out.size)
