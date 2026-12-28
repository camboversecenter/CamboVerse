"""Makes the skill's own sound effects from pure maths: no recording, no sample, no outside file, so nobody else owns them.
   python3 scripts/sfx.py      writes assets/sound/*.mp3 (needs numpy and ffmpeg; only when you change a sound)"""
import os, subprocess, numpy as np
SR = 48000; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sound"); R = np.random.default_rng(25)
T = lambda d: np.arange(int(SR * d)) / SR
def noise(d, lo, hi):  # noise between two frequencies
    n = int(SR * d); F = np.fft.rfft(R.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-.5 * (np.log2(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log2(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, n); return x / np.abs(x).max()
def sweep(d, f0, f1, k=1.0): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (t / d) ** k) / SR)
def put(a, b, at, v=1.0):  # add b into a at a time
    i = int(at * SR); n = min(len(b), len(a) - i); a[i:i + n] += v * b[:n]; return a
def bell(f, d, bright=1.0): t = T(d); return sum(v * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, v, k in [(1, 1, 4), (2.76, .45 * bright, 7), (5.4, .22 * bright, 12), (2, .25, 5)])
def wood(f, d=.12, k=45): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.42 * t) * np.exp(-t * 30)) * np.exp(-t * k) + .35 * noise(d, f, f * 4) * np.exp(-t * 220)
def whoosh(d, lo, hi, peak=.55): t = T(d); u = t / d; e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.6); w = .5 - .5 * np.cos(np.pi * u); return (noise(d, lo, lo * 3) * (1 - w) + noise(d, hi / 2, hi) * w) * e
S = {}
S["whoosh"] = whoosh(.5, 300, 5200)
S["slide"] = whoosh(.26, 700, 6500, .4)
S["pop"] = sweep(.09, 330, 980, .7) * np.sin(np.pi * T(.09) / .09) ** .6
S["tap"] = wood(520, .16, 32)                    # a word lands: a soft bamboo tap
S["tick"] = wood(1500, .1, 70)
S["snap"] = put(put(np.zeros(int(.2 * SR)), wood(900, .1, 60), 0), wood(1250, .12, 50), .035, .8)
S["ding"] = put(put(np.zeros(int(1.5 * SR)), bell(1046.5, 1.5), 0, .8), bell(1568, 1.38), .11)
S["sparkle"] = np.zeros(int(1.9 * SR))
for i, f in enumerate([1174.7, 1318.5, 1568, 1760, 2093, 2637]): put(S["sparkle"], bell(f, 1.2, .6), i * .085, .55 + .06 * i)
t = T(.55); S["thud"] = np.sin(2 * np.pi * np.cumsum(48 + 95 * np.exp(-t * 26)) / SR) * np.exp(-t * 8) + .25 * noise(.55, 150, 900) * np.exp(-t * 45)
S["rattle"] = np.zeros(int(.7 * SR))             # dry bamboo strips
for i in range(26): put(S["rattle"], wood(R.uniform(700, 2300), .07, R.uniform(70, 130)), .62 * R.random() ** 1.5, R.uniform(.2, .8))
S["clap"] = np.zeros(int(.45 * SR)); put(S["clap"], noise(.03, 1200, 7000) * np.exp(-T(.03) * 150), 0, .3); put(S["clap"], wood(760, .3, 26), .09); put(S["clap"], noise(.12, 900, 6000) * np.exp(-T(.12) * 60), .09, .9)   # film clapper
S["bird"] = np.zeros(int(1.7 * SR))
for at, a, b, d in [(0, 3100, 4200, .09), (.13, 4100, 3300, .11), (.27, 3200, 4500, .08), (.72, 2700, 3700, .1), (.86, 3800, 2900, .13), (1.05, 3000, 4100, .08), (1.16, 3000, 4100, .08), (1.27, 3000, 4100, .08)]: put(S["bird"], sweep(d, a, b) * np.sin(np.pi * T(d) / d) ** 1.4, at, .8)
S["cricket"] = np.zeros(int(2.2 * SR))
for c in range(5):
    for p in range(4): d = .022; put(S["cricket"], np.sin(2 * np.pi * (4350 + 40 * (c % 2)) * T(d)) * np.sin(np.pi * T(d) / d), .06 + c * .42 + p * .034, .55 + .12 * p)
S["drumroll"] = np.zeros(int(2.4 * SR))
for i in range(66): u = i / 65; put(S["drumroll"], noise(.09, 180, 2500) * np.exp(-T(.09) * 45), u * 2.28, .25 + .75 * u ** 1.5)
os.makedirs(OUT, exist_ok=True)
for k, x in S.items():
    n = int(.006 * SR); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); x[:48] *= np.linspace(0, 1, 48); x = x / np.abs(x).max() * .8
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-b:a", "128k", os.path.join(OUT, k + ".mp3")], input=x.astype("<f4").tobytes(), check=True)
    print(f"{k:9} {len(x) / SR:.2f} s")
