"""texgen.py — textures drawn by code for the instrument models (no photo is traced or sampled).
  python texgen.py OUTDIR SIZE
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
out, N = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True)
GOLD, GOLD_D, LAC = (214, 168, 52), (150, 106, 24), (14, 11, 10)

def spiral(dr, cx, cy, r0, turns, w, col, sgn=1, s=1.0):
    pts = []
    for i in range(80):
        u = i / 79; a = sgn * u * turns * 2 * math.pi; r = r0 * (1 - 0.85 * u)
        pts.append((cx + r * math.cos(a) * s, cy + r * math.sin(a) * s))
    dr.line(pts, fill=col, width=max(1, int(w)), joint="curve")

def leaf(dr, x, y, L, ang, w, col):
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    pts = [(x + dx * L * t + nx * w * math.sin(math.pi * t) * (1 - 0.3 * t), y + dy * L * t + ny * w * math.sin(math.pi * t) * (1 - 0.3 * t)) for t in [i / 12 for i in range(13)]]
    pts += [(x + dx * L * t - nx * w * 0.6 * math.sin(math.pi * t), y + dy * L * t - ny * w * 0.6 * math.sin(math.pi * t)) for t in [1 - i / 12 for i in range(13)]]
    dr.polygon(pts, fill=col)

def scroll_band(W, H, seed=3):
    """Black lacquer panel with a running gold vine: a curl on every half wave, fanned leaves, a lotus in the middle
    (Khmer «ក្បាច់» style, drawn freely by code)."""
    rnd = random.Random(seed); im = Image.new("RGB", (W, H), LAC); dr = ImageDraw.Draw(im)
    cy = H / 2; per = H * 1.1; amp = H * 0.16; lw = max(2, H // 26)
    yv = lambda x: cy + math.sin(x / per * 2 * math.pi) * amp
    dr.line([(x, yv(x)) for x in range(0, W + 1, 3)], fill=GOLD, width=lw)
    n = int(W / (per / 2)) + 2
    for i in range(n):
        x = (i + 0.25) * per / 2; up = -1 if i % 2 == 0 else 1          # curl away from the vine, alternating sides
        y = yv(x); cx, cyy = x + per * 0.12, y + up * H * 0.17
        spiral(dr, cx, cyy, H * 0.17, 1.6, lw * 0.9, GOLD, sgn=up)
        dr.line([(x, y), (cx - H * 0.12, cyy - up * H * 0.02)], fill=GOLD, width=lw)
        for j in range(5):                                             # leaf fan at the base of the curl
            ang = (-90 if up < 0 else 90) + (j - 2) * 28 + rnd.uniform(-6, 6) + 180
            leaf(dr, x - per * 0.04, y, H * rnd.uniform(0.16, 0.24), ang, H * 0.045, GOLD)
        spiral(dr, x + per * 0.28, y - up * H * 0.10, H * 0.07, 1.3, max(1, lw // 2), GOLD_D, sgn=-up)
        for t in range(3):                                             # small buds along the vine
            bx = x + per * (0.08 + 0.1 * t); leaf(dr, bx, yv(bx), H * 0.08, -60 * up + rnd.uniform(-20, 20) - 90, H * 0.025, GOLD_D)
    cx = W / 2; base = cy + H * 0.30                                   # the lotus
    dr.rectangle((cx - H * 0.45, cy - H * 0.38, cx + H * 0.45, cy + H * 0.38), fill=LAC)
    for k, a in enumerate(range(-75, 76, 25)):
        leaf(dr, cx, base, H * (0.55 - abs(a) / 400), -90 + a, H * 0.075, GOLD if k % 2 == 0 else GOLD_D)
    leaf(dr, cx, base, H * 0.62, -90, H * 0.09, GOLD)
    dr.ellipse((cx - H * 0.12, base - H * 0.05, cx + H * 0.12, base + H * 0.06), fill=GOLD_D)
    for sg in (-1, 1): spiral(dr, cx + sg * H * 0.30, base - H * 0.05, H * 0.12, 1.3, lw * 0.8, GOLD, sgn=sg)
    im = im.filter(ImageFilter.SMOOTH)
    dr = ImageDraw.Draw(im); b = max(2, H // 20)
    dr.rectangle((0, 0, W - 1, b), fill=GOLD); dr.rectangle((0, H - 1 - b, W - 1, H - 1), fill=GOLD)
    return im

def wood(W, H, base, dark, seed=1, streak=0.6):
    rnd = random.Random(seed); im = Image.new("RGB", (W, H), base); dr = ImageDraw.Draw(im)
    for i in range(int(H * streak)):
        y = rnd.uniform(0, H); amp = rnd.uniform(1, 6); ph = rnd.uniform(0, 6.28); f = rnd.uniform(0.002, 0.01)
        c = tuple(int(base[j] + (dark[j] - base[j]) * rnd.uniform(0.2, 1.0)) for j in range(3))
        dr.line([(x, y + amp * math.sin(x * f * 6.28 + ph)) for x in range(0, W + 1, 8)], fill=c, width=1)
    return im.filter(ImageFilter.GaussianBlur(0.7))

def carved_shell(W, H, seed=5):
    """Polished coconut shell, dark brown, with a band of engraved (lighter) scrolls."""
    im = wood(W, H, (52, 28, 16), (28, 14, 8), seed, 0.25); dr = ImageDraw.Draw(im); rnd = random.Random(seed)
    lite = (150, 108, 72)
    for row in (0.38, 0.62):
        for i in range(10):
            spiral(dr, (i + 0.5) / 10 * W, row * H, H * 0.10, 1.5, max(2, W // 300), lite, sgn=1 if i % 2 else -1)
    for i in range(40):
        x = i / 40 * W; dr.line([(x, H * 0.25), (x + 6, H * 0.27)], fill=lite, width=1); dr.line([(x, H * 0.75), (x + 6, H * 0.73)], fill=lite, width=1)
    return im.filter(ImageFilter.SMOOTH)

def carved_bone(W, H, seed=7):
    """Ivory-white bone head carved with a dense floral relief (shown by darker grooves)."""
    im = Image.new("RGB", (W, H), (236, 228, 206)); dr = ImageDraw.Draw(im); rnd = random.Random(seed)
    groove = (172, 156, 120)
    for i in range(int(W * H / 900)):
        spiral(dr, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 16) * W / 256, 1.2, max(1, W // 200), groove, sgn=rnd.choice((1, -1)))
    for y in (0.06, 0.94): dr.rectangle((0, int(H * y) - 2, W, int(H * y) + 2), fill=groove)
    return im.filter(ImageFilter.GaussianBlur(0.6))

scroll_band(N * 2, N // 2).save(f"{out}/roneat_band.png")
_v = scroll_band(N * 2, N // 2, seed=9).crop((0, 0, N, N // 2)).rotate(90, expand=True)     # the vine set upright
_e = Image.new("RGB", (N // 2, N), LAC); _e.paste(_v, (0, 0)); _e.save(f"{out}/roneat_endpanel.png")
wood(N, N, (38, 24, 18), (16, 10, 8), 2).save(f"{out}/lacquer_wood.png")
wood(N, N, (68, 40, 24), (36, 18, 10), 4, 0.8).save(f"{out}/keys_wood.png")
wood(N, N, (58, 30, 18), (30, 14, 8), 6, 0.9).save(f"{out}/rosewood.png")
carved_shell(N * 2, N).save(f"{out}/coconut_carved.png")
carved_bone(N // 2, N).save(f"{out}/bone_carved.png")

def vgrain(im): return im.rotate(90, expand=True)          # grain along v (the long axis of a lathe part)

def bamboo(W, H, seed=11, burnt=False):
    """Bamboo skin, grain along v; burnt=True adds the burnt-in flower and band motifs of pey and khloy."""
    rnd = random.Random(seed); im = Image.new("RGB", (W, H), (206, 172, 112)); dr = ImageDraw.Draw(im)
    for i in range(W // 2):
        x = rnd.uniform(0, W); c = tuple(int(v * rnd.uniform(0.86, 1.04)) for v in (206, 172, 112))
        dr.line([(x, 0), (x + rnd.uniform(-2, 2), H)], fill=c, width=1)
    if burnt:
        B = (96, 52, 22)
        for k in range(4):
            cy = (k + 0.5) / 4 * H; cx = W * (0.25 if k % 2 else 0.75)
            for p in range(8):
                a = p * math.pi / 4; leaf(dr, cx, cy, H * 0.07, math.degrees(a), H * 0.018, B)
            dr.ellipse((cx - H * 0.012, cy - H * 0.012, cx + H * 0.012, cy + H * 0.012), fill=(60, 30, 12))
        for y in (0.04, 0.96):
            for x in range(0, W, 6): dr.line([(x, y * H - 6), (x + 4, y * H + 6)], fill=B, width=2)
    return im.filter(ImageFilter.GaussianBlur(0.5))

def skin(W, H, seed=13):
    rnd = random.Random(seed); im = Image.new("RGB", (W, H), (214, 196, 160)); dr = ImageDraw.Draw(im)
    for i in range(W * H // 300):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, W / 18)
        c = tuple(int(v * rnd.uniform(0.82, 1.02)) for v in (214, 196, 160)); dr.ellipse((x - r, y - r, x + r, y + r), fill=c)
    return im.filter(ImageFilter.GaussianBlur(W / 120))

def redlac_gold(W, H, seed=15):
    """Red-brown lacquered drum shell with a gold petal band near each head (v = along the drum's axis)."""
    im = wood(W, H, (92, 22, 16), (60, 12, 10), seed, 0.2); dr = ImageDraw.Draw(im)
    for v0 in (0.08, 0.92):
        y = v0 * H; bw = H * 0.07; dr.rectangle((0, y - bw / 2, W, y + bw / 2), fill=GOLD)
        n = 16
        for i in range(n):
            x = (i + 0.5) / n * W; s = 1 if v0 < 0.5 else -1
            leaf(dr, x, y + s * bw / 2, H * 0.06, 90 * s, W / n * 0.35, GOLD)
    return im.filter(ImageFilter.SMOOTH)

def carved_wood(W, H, seed=17):
    im = wood(W, H, (150, 72, 30), (96, 40, 16), seed, 0.6); dr = ImageDraw.Draw(im); rnd = random.Random(seed)
    for i in range(14): spiral(dr, (i + 0.5) / 14 * W, H / 2, H * 0.32, 1.3, max(2, W // 200), (92, 40, 14), sgn=1 if i % 2 else -1)
    return im

vgrain(wood(N, N, (58, 30, 18), (30, 14, 8), 6, 0.9)).save(f"{out}/rosewood_v.png")
vgrain(wood(N, N, (150, 74, 34), (100, 44, 16), 21, 0.7)).save(f"{out}/redwood_v.png")
wood(N, N, (150, 74, 34), (100, 44, 16), 21, 0.7).save(f"{out}/redwood.png")
wood(N, N, (196, 120, 60), (150, 84, 36), 23, 0.6).save(f"{out}/lightwood.png")
vgrain(wood(N, N, (196, 120, 60), (150, 84, 36), 23, 0.6)).save(f"{out}/lightwood_v.png")
wood(N, N, (204, 150, 84), (170, 112, 56), 25, 0.5).save(f"{out}/keys_bamboo.png")
bamboo(N // 2, N).save(f"{out}/bamboo.png"); bamboo(N // 2, N, burnt=True).save(f"{out}/bamboo_burnt.png")
skin(N // 2, N // 2).save(f"{out}/skin.png")
redlac_gold(N, N).save(f"{out}/redlac_gold.png")
carved_wood(N, N // 4).save(f"{out}/carved_band.png")
print("textures", N)
