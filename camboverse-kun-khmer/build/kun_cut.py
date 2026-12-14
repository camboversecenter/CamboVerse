"""kun_cut.py <out.mp4> <font_dir> <info.json> <side.mp4> <front.mp4> — put the two views side by side (each 960×1080)
and add the learning labels: header, the move's Khmer name + English, the book page, and a SLOW / FULL SPEED tag.
Run with an env that has PIL + numpy; ffmpeg does the video."""
import sys, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont

out, fdir, info, side, front = sys.argv[1:6]
I = json.load(open(info)); FPS = I["fps"]; NF = I["frames"]
KH = os.path.join(fdir, "NotoSansKhmer-Regular.ttf")
KHB = os.path.join(fdir, "NotoSansKhmer-Bold.ttf"); KHB = KHB if os.path.exists(KHB) else KH
LAT, LATB = "/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
def F(size, bold=False):   # (Khmer font, Latin font) pair: Noto Sans Khmer has no Latin letters
    return (ImageFont.truetype(KHB if bold else KH, size), ImageFont.truetype(LATB if bold else LAT, int(size * 0.86)))
f_big, f_mid, f_small, f_tag = F(64), F(34), F(24), F(30, True)
def runs(text):
    out = []
    for ch in text:
        k = 0x1780 <= ord(ch) <= 0x17FF or 0x19E0 <= ord(ch) <= 0x19FF or (ch == " " and out and out[-1][0])
        if out and out[-1][0] == k: out[-1][1] += ch
        else: out.append([k, ch])
    return out
class D:
    """ImageDraw wrapper: text() draws Khmer runs in Noto Sans Khmer and the rest in Inter, on one baseline"""
    def __init__(s, im): s.d = ImageDraw.Draw(im)
    def __getattr__(s, k): return getattr(s.d, k)
    def text(s, xy, text, font, fill, anchor="la"):
        rs = [(fk if k else fl, t) for k, t in runs(text) for fk, fl in [font]]
        wid = sum(s.d.textlength(t, font=f) for f, t in rs)
        x, y = xy
        if anchor[0] == "r": x -= wid
        elif anchor[0] == "m": x -= wid / 2
        base = y + font[0].getmetrics()[0]
        for f, t in rs:
            s.d.text((x, base), t, font=f, fill=fill, anchor="ls"); x += s.d.textlength(t, font=f)
W, H = 1920, 1080
INK, MUTED, RED = (34, 30, 28), (110, 102, 96), (178, 34, 24)

def label(t):
    """the RGBA overlay for time t"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = D(im)
    d.rectangle((0, 0, W, 64), fill=(250, 248, 244, 235))
    T = I.get("title") or dict(kh="មេគុនដាល់", en="basic punches")
    d.text((28, 10), "គុនខ្មែរ · %s  Kun Khmer · %s" % (T["kh"], T["en"]), font=f_mid, fill=INK)
    d.text((W - 28, 18), "Learning draft · CamboVerse", font=f_small, fill=MUTED, anchor="ra")
    d.line((W // 2, 64, W // 2, H - 190), fill=(200, 196, 190, 255), width=2)
    d.text((W // 4, 80), "ពីចំហៀង  side", font=f_small, fill=MUTED, anchor="ma")
    d.text((3 * W // 4, 80), "ពីមុខ  front", font=f_small, fill=MUTED, anchor="ma")
    segs = I["segs"]; k = max([i for i, s in enumerate(segs) if s["t0"] <= t] or [0]); s = segs[k]
    d.rectangle((0, H - 190, W, H), fill=(250, 248, 244, 240))
    d.text((28, H - 178), "%d / %d" % (k + 1, len(segs)), font=f_mid, fill=MUTED)
    d.text((150, H - 186), s["kh"], font=f_big, fill=INK)
    d.text((152, H - 92), s["en"], font=f_mid, fill=INK)
    d.text((152, H - 44), "RCAF manual «ក្បាច់គុនកងយោធពលខេមរភូមិន្ទ», " + s["page"], font=f_small, fill=MUTED)
    r = s.get("reps") or {}
    if r:
        tag = ("យឺត · SLOW", MUTED) if t < r["speed"] - 0.05 else ("ល្បឿនពិត · FULL SPEED", RED)
        d.text((W - 32, H - 160), tag[0], font=f_tag, fill=tag[1], anchor="ra")
    d.text((W - 32, H - 44), "ដៃ/ជើងស្ដាំ = ក្រហម · ឆ្វេង = ខៀវ   right = red · left = blue", font=f_small, fill=MUTED, anchor="ra")
    return im

# render one overlay per distinct label state, then let ffmpeg switch between them by time
states, cur = [], None
for f in range(NF):
    t = f / FPS; im = label(t); key = im.tobytes()[::997]
    if cur is None or key != cur[0]:
        cur = (key, f); states.append([f, f, im])
    states[-1][1] = f
tmp = out + ".lbl"; os.makedirs(tmp, exist_ok=True)
inputs, chain = ["-i", side, "-i", front], "[0:v][1:v]hstack=inputs=2[v0];"
for i, (a, b, im) in enumerate(states):
    pth = os.path.join(tmp, "l%03d.png" % i); im.save(pth); inputs += ["-i", pth]
    chain += "[v%d][%d:v]overlay=enable='between(n,%d,%d)'[v%d];" % (i, i + 2, a, b, i + 1)
chain = chain.rstrip(";")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", chain, "-map", "[v%d]" % len(states),
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), out], check=True)
print("wrote", out, len(states), "label states")
