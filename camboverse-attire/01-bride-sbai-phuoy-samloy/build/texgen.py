"""texgen.py <out_dir> — KA3D textures, drawn from scratch (no photos), seamless tiles.

sarabap_*   gold-brocaded silk for the samloy: ochre-gold twill ground + a small diamond repeat of four-petal flowers
            in brighter supplementary gold weft.
sbai_*      sbai phuoy ribbon (u = along, v = across): border bands on both long edges, inside them the «ចាក់ចន្ទ»
            chak chan diamond lattice drawn as bead lines, with a «ផ្កាចន្ទ» phka chan flower (4 large + 4 small petals,
            a bead centre) in every cell (MoCFA 2026 p. 34, from its words and diagram, not its photo).
bodice_*    the fitted top: the same lattice, smaller, with silver-white beads on gold.
Each set: _col.png (sRGB colour), _metal.png (gold thread / bead = metal-ish), _rough.png, _height.png.
"""
import os, sys, math
import numpy as np
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "tex"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def save(name, arr, mode="RGB"):
    a = np.clip(arr, 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8), mode if a.ndim == 3 else "L").save(os.path.join(OUT, name))

def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return x / n, y / n  # 0..1

def weave(n, pitch, strength):
    """fine twill: diagonal ribs + thread noise (tileable because pitch divides n)."""
    x, y = np.mgrid[0:n, 0:n]
    rib = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) / pitch)
    noise = rng.random((n // 4, n // 4)).repeat(4, 0).repeat(4, 1)
    return 1 - strength + strength * (0.7 * rib + 0.3 * noise)

def flower_mask(u, v, big_r, small_r, rot=0.0, petal_w=0.42):
    """phka chan flower centred at (0,0) in local coords u,v: 4 large pointed petals on the axes, 4 small between."""
    r = np.hypot(u, v); a = np.arctan2(v, u) + rot
    def petals(k_off, R):
        # pointed petal: radius profile cos-shaped, narrow tip
        ang = np.mod(a - k_off + np.pi / 4, np.pi / 2) - np.pi / 4
        prof = R * np.clip(np.cos(ang / petal_w * (np.pi / 2) / (np.pi / 4)), 0, 1) ** 0.6
        return r < prof
    m_big = petals(0.0, big_r)
    m_small = petals(np.pi / 4, small_r)
    return m_big | m_small, r

# ------------------------------------------------------------------ 1. sarabap (samloy)
def sarabap(n=1024):
    x, y = np.mgrid[0:n, 0:n].astype(np.float32)
    w = weave(n, 8, 0.10)
    ground = np.array([0.78, 0.50, 0.10]); gold = np.array([0.98, 0.78, 0.36])
    col = ground[None, None, :] * w[..., None]
    metal = np.zeros((n, n)); height = np.zeros((n, n))
    P = n / 8  # diamond repeat: 8 motifs across the tile
    # diamond (rotated) lattice coordinates
    for off in (0.0, 0.5):
        cu = ((x / P + off) % 1.0) - 0.5; cv = ((y / P + off) % 1.0) - 0.5
        m, r = flower_mask(cu, cv, 0.30 if off == 0 else 0.16, 0.18 if off == 0 else 0.09)
        mm = m.astype(np.float32)
        mm = mm * 0.30
        col = col * (1 - mm[..., None]) + (gold[None, None, :] * (0.85 + 0.15 * w[..., None])) * mm[..., None]
        metal = np.maximum(metal, mm * 0.7); height = np.maximum(height, mm * 0.6)
    # thin diagonal gold lines framing the diamonds (supplementary weft)
    d1 = np.abs(((x + y) / P) % 1.0 - 0.5) < 0.025
    d2 = np.abs(((x - y) / P) % 1.0 - 0.5) < 0.025
    ln = (d1 | d2).astype(np.float32) * 0.15
    col = col * (1 - ln[..., None]) + gold[None, None, :] * ln[..., None]
    metal = np.maximum(metal, ln * 0.6)
    rough = 0.55 - 0.2 * metal
    save("sarabap_col.png", col); save("sarabap_metal.png", metal); save("sarabap_rough.png", rough); save("sarabap_height.png", height)

# ------------------------------------------------------------------ 2. chak chan lattice + phka chan (sbai, bodice)
def lattice(n, cells, ground, line_col, flower_col, centre_col, bead_px):
    """n×n tile, `cells` diamond cells across; bead lines along the diamond grid; a flower in each cell."""
    x, y = np.mgrid[0:n, 0:n].astype(np.float32)
    P = n / cells
    w = weave(n, 8, 0.18)
    col = ground[None, None, :] * w[..., None]
    metal = np.zeros((n, n)); height = np.zeros((n, n))
    # diamond coordinates: a = (x+y)/P, b = (x−y)/P ; cell borders where a or b is integer
    a = (x + y) / P; b = (x - y) / P
    fa = a - np.floor(a); fb = b - np.floor(b)
    # bead lines: a row of round beads along each grid line
    line_d = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)) * P / math.sqrt(2)  # px from the line
    along = np.where(np.minimum(fa, 1 - fa) < np.minimum(fb, 1 - fb), fb, fa) * P * math.sqrt(2)
    bead_spacing = bead_px * 2.2
    bu = (along % bead_spacing) - bead_spacing / 2
    bead_r = np.hypot(bu, line_d)
    bead = np.clip(1 - (bead_r / bead_px) ** 2, 0, 1)
    bm = (bead > 0).astype(np.float32)
    col = col * (1 - bm[..., None]) + line_col[None, None, :] * (0.75 + 0.25 * bead[..., None]) * bm[..., None]
    metal = np.maximum(metal, bm * 0.9); height = np.maximum(height, bead)
    # flower at each cell centre (a and b half-integer)
    cu = (fa - 0.5) * P / math.sqrt(2); cv = (fb - 0.5) * P / math.sqrt(2)
    s = P / math.sqrt(2)  # cell side (px)
    # rotate back so petals point up/down/left/right on the cloth
    u = (cu - cv) / math.sqrt(2) / s; v = (cu + cv) / math.sqrt(2) / s
    m, r = flower_mask(u, v, 0.34, 0.20)
    fm = m.astype(np.float32)
    shade = np.clip(1 - r / 0.36, 0, 1) ** 0.5
    col = col * (1 - fm[..., None]) + flower_col[None, None, :] * (0.7 + 0.3 * shade[..., None]) * fm[..., None]
    metal = np.maximum(metal, fm * 0.75); height = np.maximum(height, fm * (0.4 + 0.4 * shade))
    # petal vein (darker midline) for the embroidered look
    ang = np.arctan2(v, u); vein = (np.abs(np.sin(2 * ang)) < 0.06) & m & (r > 0.05)
    col[vein] *= 0.7
    # bead centre
    c = r < 0.06
    col[c] = centre_col; metal[c] = 0.9; height[c] = 1.0
    # small leaf/scroll dots on the diagonals between petals (the "leaves, flowers and scrolls" inside the pattern)
    for k in range(4):
        ang0 = math.pi / 4 + k * math.pi / 2
        dx, dy = 0.40 * math.cos(ang0), 0.40 * math.sin(ang0)
        d = np.hypot(u - dx, v - dy) < 0.045
        col[d] = flower_col; metal[d] = 0.75; height[d] = 0.6
    return col, metal, height

def sbai(nl=1024, nw=512, cells=4, band_f=0.11, stem="sbai", bead_px=4.5):
    """ribbon texture: u (x) along the sbai, v (y) across. Border bands on both long edges.
    stem "sbaiw": the same cloth at full width (more, smaller cells) for the wide chest wrap."""
    ground = np.array([0.74, 0.55, 0.16]); line_col = np.array([0.96, 0.95, 0.90]); flower_col = np.array([1.0, 0.80, 0.30])
    centre = np.array([0.97, 0.97, 0.95])
    col, metal, height = lattice(nw, cells, ground, line_col, flower_col, centre, bead_px=bead_px)
    col = np.concatenate([col, col], 1); metal = np.concatenate([metal, metal], 1); height = np.concatenate([height, height], 1)  # nw × 2nw
    H = nw; Wd = col.shape[1]
    y, x = np.mgrid[0:H, 0:Wd].astype(np.float32)
    band = band_f * H
    gold = np.array([0.88, 0.66, 0.20]); dark = np.array([0.93, 0.91, 0.84])
    for edge in (0, 1):
        dy = y if edge == 0 else (H - 1 - y)
        inb = dy < band
        col[inb] = dark
        # a row of small triangles (teeth) + bead rows along the band
        tooth = (np.abs(((x / (band * 0.9)) % 1.0) - 0.5) * 2 * band * 0.55 > (dy - band * 0.25)) & (dy > band * 0.22) & (dy < band * 0.8)
        col[tooth & inb] = gold; metal[tooth & inb] = 0.8; height[tooth & inb] = 0.5
        for row in (0.12, 0.9):
            bb = (np.abs(dy - band * row) < 3.2) & ((x % 9) < 6)
            col[bb] = np.array([0.98, 0.93, 0.75]); metal[bb] = 0.9; height[bb] = 0.9
    rough = 0.5 - 0.25 * metal
    save(f"{stem}_col.png", col); save(f"{stem}_metal.png", metal); save(f"{stem}_rough.png", rough); save(f"{stem}_height.png", height)

def bodice(n=1024):
    ground = np.array([0.82, 0.62, 0.24]); line_col = np.array([0.98, 0.80, 0.36]); flower_col = np.array([0.93, 0.93, 0.90])
    col, metal, height = lattice(n, 7, ground, line_col, flower_col, np.array([1.0, 0.78, 0.30]), bead_px=4.0)
    rough = 0.5 - 0.25 * metal
    save("bodice_col.png", col); save("bodice_metal.png", metal); save("bodice_rough.png", rough); save("bodice_height.png", height)

def pack_orm():
    """glTF-standard packed map per fabric: R = 1 (no occlusion), G = roughness, B = metallic."""
    for stem in ("sarabap", "sbai", "sbaiw", "bodice"):
        r = np.asarray(Image.open(os.path.join(OUT, f"{stem}_rough.png")).convert("L"))
        m = np.asarray(Image.open(os.path.join(OUT, f"{stem}_metal.png")).convert("L"))
        Image.fromarray(np.dstack([np.full_like(r, 255), r, m]), "RGB").save(os.path.join(OUT, f"{stem}_orm.png"))

def normal_maps(strength=2.0):
    """tangent-space normal map (OpenGL / glTF convention, +Y up) from each height map; tileable (wrapped differences)."""
    for stem in ("sarabap", "sbai", "sbaiw", "bodice"):
        h = np.asarray(Image.open(os.path.join(OUT, f"{stem}_height.png")).convert("L")).astype(np.float32) / 255
        h = (h + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 5  # soften the steps
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength   # rows go down; +Y is up, so ny = +dH/drow
        n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
        save(f"{stem}_nrm.png", n * 0.5 + 0.5)

if __name__ == "__main__":
    sarabap(); sbai(); sbai(nw=1024, cells=10, band_f=0.05, stem="sbaiw", bead_px=4.0); bodice(); pack_orm(); normal_maps(); print("textures ->", OUT)
