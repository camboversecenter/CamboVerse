"""turn_cut.py <out.mp4> <font.ttf> <clip1.mp4> [clip2.mp4 ...] [--title KH] [--sub EN] — join turntable clips, add
the house's name (Khmer + English, lower left) with a fade in/out, 1920x1080 24 fps H.264."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

AR = sys.argv[1:]
def opt(k, d):
    if k in AR: i = AR.index(k); v = AR[i + 1]; del AR[i:i + 2]; return v
    return d
TITLE = opt("--title", "ផ្ទះរោងឌឿង"); SUB = opt("--sub", "Traditional Khmer stilt house")
OUT, FONT, CLIPS = AR[0], AR[1], AR[2:]
W, H, FPS = 1920, 1080, 24
lay = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
fk = ImageFont.truetype(FONT, 66, layout_engine=lay)
fe = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)

lab = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
x, y = 90, H - 230
d.text((x + 2, y + 2), TITLE, font=fk, fill=(0, 0, 0, 150))
d.text((x, y), TITLE, font=fk, fill=(255, 250, 240, 255))
d.text((x + 2, y + 112), SUB, font=fe, fill=(0, 0, 0, 150))
d.text((x, y + 110), SUB, font=fe, fill=(245, 238, 225, 255))
LA = np.asarray(lab).astype(np.float32); LC, LAL = LA[..., :3], LA[..., 3:] / 255.0

dec = subprocess.Popen(["ffmpeg", "-v", "error"] + sum([["-i", c] for c in CLIPS], []) +
                       ["-filter_complex", "".join("[%d:v]" % i for i in range(len(CLIPS))) + "concat=n=%d:v=1[v]" % len(CLIPS),
                        "-map", "[v]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
frames = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    frames.append(b)
n = len(frames)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
for i, b in enumerate(frames):
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    t = min(1.0, max(0.0, (i - 12) / 18.0), max(0.0, (n - 1 - i) / 18.0))   # label fades in, holds, fades out
    fade = min(1.0, i / 12.0, (n - 1 - i) / 12.0)                            # picture fades from / to black
    f = f * (1 - LAL * t) + LC * LAL * t
    enc.stdin.write((f * fade).clip(0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print("video", OUT, n, "frames")
