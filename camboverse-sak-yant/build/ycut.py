"""ycut.py <L_dir> <R_dir> <out.mp4> : joins the two panels side by side and adds the labels (Khmer + English)."""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
L, R, out = sys.argv[1:4]
S = os.path.dirname(os.path.abspath(__file__)) + "/.."
KH = ImageFont.truetype(os.environ.get("KH_FONT", S + "/obj/fonts/NotoSansKhmer-Regular.ttf"), 46)
KHs = ImageFont.truetype(os.environ.get("KH_FONT", S + "/obj/fonts/NotoSansKhmer-Regular.ttf"), 26)
EN = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26)
ENs = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 20)
ov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for y in range(150):                                     # dark bands so the labels stay readable
    d.line([(0, y), (1919, y)], fill=(20, 15, 12, int(215 * min(1, (150 - y) / 60))))
for y in range(1000, 1080):
    d.line([(0, y), (1919, y)], fill=(20, 15, 12, int(215 * min(1, (y - 1000) / 30))))
def ctext(x, y, s, f, col=(245, 232, 205, 255)):
    w = d.textlength(s, font=f); d.text((x - w / 2, y), s, font=f, fill=col)
ctext(480, 22, "យ័ន្តទិព្វចក្រ", KH); ctext(480, 92, "Yantra no. 5 from the book (page 45)", EN, (220, 200, 160, 255))
ctext(1440, 22, "សាក់លើខ្នង", KH); ctext(1440, 92, "Applied as a tattoo on the upper back", EN, (220, 200, 160, 255))
d.line([(960, 0), (960, 1080)], fill=(90, 70, 50, 255), width=2)
parts = [("Source: ", ENs), ("វេទមន្តខ្មែរ", KHs), (" / KHMER MAGIC, compiled by ", ENs), ("អគ្គទត្តោ គល់-សុភាព", KHs), (", 2015. Lines traced from the book.", ENs)]
x = 960 - sum(d.textlength(t, font=f) for t, f in parts) / 2
for t, f in parts:
    d.text((x, 1040 if f is ENs else 1030), t, font=f, fill=(190, 175, 150, 255)); x += d.textlength(t, font=f)
ov.save(out + ".ov.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", L + "/f%04d.png", "-framerate", "30", "-i", R + "/f%04d.png",
                "-i", out + ".ov.png", "-filter_complex", "[0][1]hstack=inputs=2[v];[v][2]overlay=0:0,format=yuv420p",
                "-c:v", "libx264", "-crf", "16", "-preset", "slow", out], check=True)
print("wrote", out)
