"""kun.py — Kun Khmer LEARNING clips: a plain mannequin shows the basic moves (មេគុន) one by one, slow then at speed,
against a see-through partner that marks where each strike lands. Blender build script for the KOMSAN Blender worker
(endpoint 43n84n3nt32ehd, job "scene_url"), also runs locally with bpy for checks.

Moves follow the description and photo sequences in the RCAF manual «ក្បាច់គុនកងយោធពលខេមរភូមិន្ទ», chapter 2
(stances and punches, book pp 11–19). The book is used to understand the moves only: nothing from it is copied
into the scene. Poses are our reading of its photos and text; a Kun Khmer teacher should check them.

No armature: our own IK places every body part on every frame (keyed), like the dance mannequin.
Fighter faces +X, x forward, y = the fighter's LEFT, z up; ground = 0; metres. The book's guard has the RIGHT foot
and hand forward.

SCENE_ARGS (JSON): {"cam": "side" | "front" | "three", "moves": [names], "fps": 30, "frame_start", "frame_end"}.
"""
import bpy, json, math, os
from mathutils import Vector, Matrix

A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
FPS = int(A.get("fps", 30))
CAM = A.get("cam", "side")

# ---------------------------------------------------------------- body (a 1.70 m man)
HIP_W, SPINE, SH_W, NECK, HEAD_R = 0.10, 0.47, 0.19, 0.09, 0.105
L_UA, L_FA, L_TH, L_SH, ANK = 0.29, 0.27, 0.44, 0.44, 0.07
FIST = 0.05   # wrist → fist centre

def V(*a): return Vector(a)
def rot_z(d, v):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return V(c * v.x - s * v.y, s * v.x + c * v.y, v.z)
def fwd(d): return rot_z(d, V(1, 0, 0))
def left(d): return rot_z(d, V(0, 1, 0))

def ik2(a, t, l1, l2, pole):
    d = t - a; n = d.length
    n = max(0.05, min(n, l1 + l2 - 1e-4)); u = d.normalized(); t = a + u * n
    x = (l1 * l1 + n * n - l2 * l2) / (2 * n); h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    p = pole - u * pole.dot(u)
    if p.length < 1e-6: p = V(0, 0, -1) - u * (-u.z)
    return a + u * x + p.normalized() * h, t

# ---------------------------------------------------------------- poses
# hip: pelvis centre; hy: pelvis yaw (deg, + = right side forward); tw: shoulders' extra yaw; lean: forward pitch;
# fL/fR: foot (x, y, lift); hL/hR: fist centre; eL/eR: elbow pole; kL/kR: knee pole (default forward);
# look: point the head faces.
TGT = V(0.80, 0.0, 1.50)        # the partner's chin (partner stands at x = 0.92)
GUARD = dict(hip=V(-0.02, 0.0, 0.86), hy=40.0, tw=0.0, lean=6.0,
             fL=V(-0.26, 0.15, 0.0), fR=V(0.24, -0.13, 0.0),
             hR=V(0.30, -0.10, 1.40), hL=V(0.16, 0.10, 1.44),
             eR=V(0.2, -0.6, -1.0), eL=V(0.2, 0.7, -1.0), kL=None, kR=None, dL=None, dR=None, look=TGT)
def P(**kw):
    p = dict(GUARD); p.update(kw); return p

# each move: list of (seconds from the previous key, pose, ease), the strike key marked with hit=<point>
# A move is shown twice: slow (SLOW× longer) and at speed.
STEP = 0.12   # a small step in with the front foot (the book: "step forward before you strike")
def stepped(**kw):
    p = P(hip=V(0.06, 0.0, 0.84), fR=V(0.24 + STEP, -0.13, 0.0), fL=V(-0.20, 0.15, 0.0)); p.update(kw); return p
def close(**kw):   # a deep step in: hooks and rising punches land at close range, elbow bent
    p = P(hip=V(0.22, 0.0, 0.83), fR=V(0.50, -0.13, 0.0), fL=V(-0.06, 0.15, 0.0)); p.update(kw); return p

MOVES = {
    # ជំហរបក្សីចាំក្រុង — right foot in front, left behind; right hand guards in front, left hand guards behind
    "guard": dict(kh="ជំហរបក្សីចាំក្រុង", en="Guard stance · right foot and right hand forward", page="book p.14 (stance 10)",
                  keys=[(0.6, P(), "s"), (0.9, P(), "s")], once=True),
    # 9 កណ្ដាប់ដៃសរជ័យ — straight to the target, from the guard
    "sar-chey": dict(kh="កណ្ដាប់ដៃសរជ័យ", en="Straight punch, front hand, to the chin", page="book p.18 (punch 9)",
                     keys=[(0.35, P(hy=48, tw=8, lean=8, hR=V(0.78, -0.03, 1.50), eR=V(0, -0.3, -1),
                                    hL=V(0.14, 0.08, 1.44)), "o", TGT)]),
    # 10 កណ្ដាប់ដៃវាយរង្វង់ព្រះច័ន្ទ (spelling confirmed by the owner) — step in and hit the side of the face (a hook)
    "preah-chan": dict(kh="កណ្ដាប់ដៃវាយរង្វង់ព្រះច័ន្ទ", en="Circling punch (hook): step in, hit the side of the face", page="book p.18 (punch 10)",
                       keys=[(0.25, P(hy=55, tw=-6, hR=V(0.36, -0.42, 1.46), eR=V(-0.4, -1, 0.1)), "s"),
                             (0.3, close(hy=12, tw=-30, lean=10, hR=V(0.76, -0.07, 1.50), eR=V(0.0, -1, 0.25),
                                         hL=V(0.36, 0.10, 1.44)), "o", V(0.79, -0.08, 1.52))]),
    # 11 កណ្ដាប់ដៃដំរីថ្វាយផ្កា — rising punch to the chin (uppercut)
    "domrei": dict(kh="កណ្ដាប់ដៃដំរីថ្វាយផ្កា", en="“Elephant offers a flower”: rising punch to the chin", page="book p.19 (punch 11)",
                   keys=[(0.3, P(hip=V(-0.02, 0, 0.80), lean=14, hy=44, hR=V(0.34, -0.06, 1.06), eR=V(-0.3, -0.4, -1)), "s"),
                         (0.3, close(hip=V(0.22, 0, 0.87), lean=4, hy=40, tw=10, hR=V(0.74, -0.03, 1.42), eR=V(-0.2, -0.3, -1),
                                       hL=V(0.38, 0.10, 1.44)), "o", V(0.79, 0.0, 1.43))]),
    # 1 កណ្ដាប់ដៃរួម — both fists together, straight forward to the face or the chin, stepping in
    "ruam": dict(kh="កណ្ដាប់ដៃរួម", en="Both fists together, straight to the face", page="book p.15 (punch 1)",
                 keys=[(0.25, P(hR=V(0.22, -0.03, 1.38), hL=V(0.22, 0.05, 1.38), hy=30), "s"),
                       (0.35, stepped(hy=18, lean=10, hR=V(0.74, -0.04, 1.50), hL=V(0.74, 0.05, 1.50),
                                      eR=V(0, -0.5, -1), eL=V(0, 0.5, -1)), "o", V(0.79, 0.0, 1.50))]),
    # 2 ដាល់ភ្ញច់ (spelling confirmed by the owner) — swing the fist from above down onto the face; the (rear) foot
    # goes back a little
    "phnhoch": dict(kh="ដាល់ភ្ញច់", en="Swing the fist from above down onto the face", page="book p.15 (punch 2)",
                    keys=[(0.35, P(hip=V(-0.06, 0, 0.87), lean=-4, hy=50, hR=V(-0.02, -0.30, 1.86), eR=V(-0.4, -0.7, 0.5)), "s"),
                          (0.35, P(hip=V(-0.02, 0, 0.84), lean=12, hy=34, tw=-6, fL=V(-0.34, 0.15, 0.0),
                                   hR=V(0.75, -0.04, 1.53), eR=V(0.0, -0.5, 0.6), hL=V(0.14, 0.08, 1.44)),
                           "o", V(0.80, -0.03, 1.54))]),
    # 3 ញាត់សើយ — both fists together, from below up into the chin or the solar plexus; step in first
    "nheat-saeuy": dict(kh="ញាត់សើយ", en="Both fists together, rising into the chin", page="book p.16 (punch 3)",
                        keys=[(0.3, stepped(hip=V(0.04, 0, 0.78), lean=16, hy=24, hR=V(0.34, -0.04, 1.02),
                                            hL=V(0.34, 0.05, 1.02), eR=V(-0.2, -0.5, -1), eL=V(-0.2, 0.5, -1)), "s"),
                              (0.3, close(hip=V(0.20, 0, 0.87), lean=4, hy=20, hR=V(0.73, -0.04, 1.42),
                                          hL=V(0.73, 0.05, 1.42), eR=V(-0.2, -0.6, -1), eL=V(-0.2, 0.6, -1)),
                               "o", V(0.79, 0.0, 1.43))]),
    # 4 ញាត់ខ្វែង — both fists crossed, straight at the chin and the throat; step in first
    "nheat-khveng": dict(kh="ញាត់ខ្វែង", en="Crossed fists, straight at the chin and throat", page="book p.16 (punch 4)",
                         keys=[(0.25, P(hy=28, hR=V(0.24, 0.04, 1.34), hL=V(0.26, -0.04, 1.38)), "s"),
                               (0.35, stepped(hy=18, lean=10, hR=V(0.72, 0.04, 1.44), hL=V(0.73, -0.03, 1.47),
                                              eR=V(0, -0.6, -1), eL=V(0, 0.6, -1)), "o", V(0.78, 0.0, 1.44))]),
}

def ease(u, kind):
    u = max(0.0, min(1.0, u))
    if kind == "o": return 1 - (1 - u) ** 3            # strikes: fast out, settle at the end
    return u * u * (3 - 2 * u)
def mix(a, b, u):
    if a is None or b is None: return b if u > 0.5 else a
    if isinstance(a, Vector): return a.lerp(b, u)
    return a + (b - a) * u
def deflt(p, k):   # the default knee pole / flat-foot direction of pose p, for blending into a kick
    sgn = 1 if k[1] == "L" else -1
    if k[0] == "k": return fwd(p["hy"]) * 1.0 + left(p["hy"]) * 0.18 * sgn
    return fwd(p["hy"] - sgn * 25) + V(0, 0, -0.25)
def pose_at(t, keys=None):
    KEYS_ = keys or KEYS
    for i in range(1, len(KEYS_)):
        if t <= KEYS_[i][0]:
            ta, pa = KEYS_[i - 1][0], KEYS_[i - 1][1]; tb, pb, e = KEYS_[i][0], KEYS_[i][1], KEYS_[i][2]
            u = ease((t - ta) / max(tb - ta, 1e-6), e)
            for k in ("kL", "kR", "dL", "dR"):
                if (pa[k] is None) != (pb[k] is None):
                    if pa[k] is None: pa = dict(pa); pa[k] = deflt(pa, k)
                    else: pb = dict(pb); pb[k] = deflt(pb, k)
            return {k: mix(pa[k], pb[k], u) for k in pa}
    return KEYS_[-1][1]

def solve(p):
    """pose → joint positions"""
    J = {}; H = p["hip"]; hy = p["hy"]; sy = hy + p["tw"]
    J["hips"] = H
    J["hipL"], J["hipR"] = H + left(hy) * HIP_W, H - left(hy) * HIP_W
    lean = math.radians(p["lean"]); up = (fwd(sy) * math.sin(lean) + V(0, 0, math.cos(lean))).normalized()
    J["chest"] = H + up * SPINE
    J["shoL"], J["shoR"] = J["chest"] + left(sy) * SH_W - up * 0.03, J["chest"] - left(sy) * SH_W - up * 0.03
    J["neck"] = J["chest"] + up * 0.02
    look = (p["look"] - J["neck"]).normalized()
    hl = V(look.x, look.y, 0)
    if hl.length > 1e-6:   # the neck turns at most 100° from the shoulders (spinning kicks: look over the shoulder)
        a = math.degrees(math.atan2(hl.y, hl.x)) - sy; a = (a + 180) % 360 - 180
        if abs(a) > 100:
            c = rot_z(sy + math.copysign(100, a), V(1, 0, 0)) * hl.length; look = V(c.x, c.y, look.z).normalized()
    J["head"] = J["neck"] + (up * 0.9 + look * 0.25).normalized() * (NECK + HEAD_R * 0.9)
    J["look"] = look
    for s, sgn in (("L", 1), ("R", -1)):
        f = p["f" + s]; ank = V(f.x, f.y, ANK + f.z)
        kp = p["k" + s] or (fwd(hy) * 1.0 + left(hy) * 0.18 * sgn)
        J["knee" + s], J["ank" + s] = ik2(J["hip" + s], ank, L_TH, L_SH, kp)
        fd = p.get("d" + s)
        if fd is None:   # flat foot (the punches and elbows clips)
            J["toe" + s] = V(ank.x, ank.y, f.z + 0.03) + fwd(hy - sgn * 25) * 0.17
            J["heel" + s] = V(ank.x, ank.y, f.z + 0.035) - fwd(hy - sgn * 25) * 0.05
        else:            # kicks: the foot points along d from the (reached) ankle
            fd = fd.normalized(); a2 = J["ank" + s]; J["toe" + s] = a2 + fd * 0.16; J["heel" + s] = a2 - fd * 0.06
        hand = p["h" + s]; sh = J["sho" + s]
        d = (hand - sh); wr = hand - d.normalized() * FIST
        J["elb" + s], J["wri" + s] = ik2(sh, wr, L_UA, L_FA, p["e" + s])
        J["fist" + s] = J["wri" + s] + (J["wri" + s] - J["elb" + s]).normalized() * FIST
    return J


# ---------------------------------------------------------------- elbows (មេគុនកែងដៃ, book pp 19–24)
def EL(p, s, E, d):
    """aim arm s's elbow at the point E, the forearm pointing along d (elbow → wrist). Returns (pose, where the elbow
    really ends up: short of E when E is out of reach)."""
    J = solve(p); S_ = J["sho" + s]; u = (E - S_).normalized(); Ea = S_ + u * L_UA
    W = Ea + d.normalized() * L_FA; p = dict(p); p["h" + s] = W + (W - S_).normalized() * FIST; p["e" + s] = u
    return p, Ea
def phead(x, y, yaw):   # the partner's head centre (the partner faces `yaw`; 180 = facing the fighter)
    return V(x, y, 1.56) + rot_z(yaw - 180, V(0.02, 0, 0))
HF = phead(0.58, 0, 180)          # partner in front, close: face at x ≈ 0.495
def emove(kh, en, page, wind, strike, partner=None, wt=0.3, st=0.3):
    (pw, Ew, dw), (ps, Es, ds) = wind, strike
    a, _ = EL(pw, "R", Ew, dw); b, hit = EL(ps, "R", Es, ds)
    m = dict(kh=kh, en=en, page=page, keys=[(wt, a, "s"), (st, b, "o", hit)])
    if partner: m["partner"] = partner
    return m
SIDE = (0.06, -0.60, 90.0); HS = phead(*SIDE)   # elbow 2: the partner is at the fighter's right side, facing them
MOVES.update({
    # 1 កែងរុញស្រប — step forward and push the elbow straight in at the partner (forearm across the face)
    "rinh-srab": emove("កែងរុញស្រប", "Step in and push the elbow straight forward", "book p.19 (elbow 1)",
                       (P(look=HF), V(0.28, -0.20, 1.40), V(-0.2, 0.9, 0.2)),
                       (stepped(hy=70, lean=8, look=HF), V(0.50, -0.02, 1.50), V(-0.5, 0.85, 0.05))),
    # 2 កែងបុកចំហៀង — for a partner at your side: bring the elbow from above straight to the side
    "bok-chamhieng": emove("កែងបុកចំហៀង", "Partner at your side: elbow from above, out to the side", "book p.20 (elbow 2)",
                           (P(hip=V(-0.02, -0.06, 0.86), fR=V(0.22, -0.24, 0), look=HS), V(0.08, -0.32, 1.86), V(0.2, 0.5, -0.85)),
                           (P(hip=V(-0.02, -0.12, 0.84), fR=V(0.22, -0.30, 0), hy=10, tw=-10, lean=6, look=HS),
                            V(0.06, -0.50, 1.50), V(0.8, 0.45, 0.2)), partner=SIDE),
    # 3 កែងគាស់ទៅក្រោយ — turn the body back, then bring the elbow up from waist height into the chin
    "keas": emove("កែងគាស់ទៅក្រោយ", "Turn back, then lift the elbow from the waist into the chin", "book p.20 (elbow 3)",
                  (P(hip=V(-0.04, 0, 0.79), lean=16, tw=-40, look=HF), V(-0.12, -0.28, 1.10), V(0.5, 0.3, 0.8)),
                  (stepped(hip=V(0.08, 0, 0.88), hy=55, tw=10, lean=3, look=HF), V(0.50, -0.02, 1.45), V(-0.85, -0.05, 0.5))),
    # 4 កែងពុះ — raise the elbow high beside the head, then chop it down from above
    "puh": emove("កែងពុះ", "Raise the elbow high, chop it down from above", "book p.21 (elbow 4)",
                 (P(hip=V(-0.04, 0, 0.88), lean=-3, hy=50, look=HF), V(0.22, -0.18, 1.90), V(-0.2, 0.3, -0.93)),
                 (close(hip=V(0.16, 0, 0.82), lean=16, hy=50, look=HF), V(0.50, -0.02, 1.56), V(-0.8, 0.05, 0.55))),
    # 9 កែងសកស្លាប — swing the elbow back out (backhand) with its tip onto the face
    "sak-slab": emove("កែងសកស្លាប", "Swing the elbow back out, its tip onto the face", "book p.23 (elbow 9)",
                      (P(hy=20, tw=25, look=HF), V(0.30, 0.12, 1.42), V(-0.4, 0.7, 0.2)),
                      (stepped(hip=V(0.10, 0, 0.84), hy=62, tw=15, lean=6, look=HF), V(0.50, -0.08, 1.52), V(-0.45, 0.88, 0.0))),
    # 11 កែងសើយ — body low, the elbow rises from below into the face
    "kaeng-saeuy": emove("កែងសើយ", "From low down, the elbow rises into the face", "book p.24 (elbow 11)",
                         (P(hip=V(-0.02, 0, 0.78), lean=18, look=HF), V(0.28, -0.10, 1.08), V(0.15, 0.15, 0.97)),
                         (stepped(hip=V(0.13, 0, 0.88), lean=2, hy=45, look=HF), V(0.50, -0.02, 1.52), V(-0.85, -0.05, 0.5))),
    # 12 — step close, bend the elbow and hook it hard across into the target
    "kaeng-stang": emove("កែងស្ទាំងឆាប", "Step close, hook the bent elbow across into the face", "book p.24 (elbow 12)",
                         (P(hy=55, tw=-5, look=HF), V(0.10, -0.44, 1.44), V(0.5, 0.85, 0.1)),
                         (close(hip=V(0.24, 0, 0.83), hy=32, tw=-22, lean=8, look=HF), V(0.50, -0.05, 1.50), V(-0.25, 0.97, 0.0))),
})

# ---------------------------------------------------------------- kicks (មេគុនជើង, book pp 25–30)
# The standing kicks only (5, 7–12). Round kicks swing the rear (left, blue) leg unless the book's text implies the
# front leg; the shin or the heel strikes, as the book says.
PK = (0.88, 0.0, 180.0); HK = phead(*PK)   # partner a long step away: head centre x 0.90, face x ≈ 0.80
def GH(p):
    """hands up in the guard, carried along with the chest (the guard's hand offsets in the shoulders' frame)"""
    J = solve(p); sy = p["hy"] + p["tw"]; up = (J["chest"] - J["hips"]).normalized(); c = J["chest"]
    p = dict(p); p["hR"] = c + fwd(sy) * 0.134 + left(sy) * -0.282 + up * 0.073
    p["hL"] = c + fwd(sy) * 0.155 + left(sy) * -0.039 + up * 0.113
    p["eR"] = rot_z(sy - 40, GUARD["eR"]); p["eL"] = rot_z(sy - 40, GUARD["eL"]); return p
def KP(s, ankle, d, knee=None, **kw):
    """a kicking pose: leg s's ankle at `ankle`, the foot pointing along d, knee pole `knee`; hands in the guard"""
    p = P(**kw); p["f" + s] = ankle - V(0, 0, ANK); p["d" + s] = d; p["k" + s] = knee
    p["look"] = kw.get("look", HK); return GH(p)
def shin(p, s, T):   # where the shin meets the target: the point of the knee→ankle line nearest T
    J = solve(p); a, b = J["knee" + s], J["ank" + s]; d = b - a
    u = max(0.0, min(1.0, (T - a).dot(d) / d.length_squared)); return a + d * u
def kmove(kh, en, page, keys, **kw):
    m = dict(kh=kh, en=en, page=page, keys=keys); m.update(kw); return m
k7 = KP("L", V(1.00, 0.14, 1.52), V(0.45, -0.85, 0.05), V(0.1, 0.3, 1.0), hip=V(0.30, 0.02, 0.95), fR=V(0.30, -0.11, 0.0), hy=-70, tw=35, lean=-16, look=HK)
k8 = KP("L", V(1.08, 0.24, 1.08), V(0.5, -0.85, -0.1), V(0.2, 0.2, 1.0), hip=V(0.30, 0.02, 0.88), hy=-60, tw=30, lean=-10,
        fR=V(0.36, -0.13, 0.0), look=HK)
k12 = KP("R", V(1.00, -0.14, 1.50), V(0.45, 0.85, 0.05), V(0.1, -0.3, 1.0), hip=V(0.26, -0.02, 0.95), hy=100, tw=-55, lean=-14,
         fL=V(0.10, 0.12, 0.0), look=HK)
MOVES.update({
    # 5 ធាក់ទប់ — lift the foot from below and push-kick (sole) to stop the partner as they rush in, at the solar plexus
    "thak-tob": kmove("ធាក់ទប់", "Push-kick with the sole to stop the partner coming in", "book p.27 (kick 5)", [
        (0.3, KP("R", V(0.26, -0.08, 0.52), V(0.6, 0, -0.8), V(1, 0, 0.7), hip=V(-0.04, 0, 0.88), hy=30, lean=-4,
                 fL=V(-0.14, 0.12, 0.0)), "s"),
        (0.25, KP("R", V(0.74, -0.05, 1.06), V(0.15, 0, 1), V(1, 0, 0.3), hip=V(0.02, 0, 0.88), hy=30, lean=-14,
                  fL=V(-0.12, 0.12, 0.0)), "o", V(0.80, -0.04, 1.14))]),
    # 7 ផ្ទាប់ចាន — the shin (left or right leg) swung round into the neck or the head, above all the temple
    "phtoab-chan": kmove("ផ្ទាប់ចាន", "Round kick with the shin to the neck or the head (temple)", "book p.28 (kick 7)", [
        (0.3, KP("L", V(0.12, 0.42, 0.62), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.6), hip=V(0.12, 0.02, 0.88), hy=-20, tw=20, lean=-4), "s"),
        (0.3, k7, "o", shin(k7, "L", V(0.88, 0.10, 1.54)))]),
    # 8 ទាត់កាត់ត្រឡាច — step forward a little, then a bent-knee kick with the shin into the side: the waist, ribs, chest
    "kat-tralach": kmove("ទាត់កាត់ត្រឡាច", "Step in, then the shin into the side of the body (ribs)", "book p.28 (kick 8)", [
        (0.3, KP("L", V(0.10, 0.40, 0.46), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.5), hip=V(0.16, 0.02, 0.86), hy=-15, tw=15, lean=0,
                 fR=V(0.36, -0.13, 0.0)), "s"),
        (0.3, k8, "o", shin(k8, "L", V(0.88, 0.20, 1.12)))]),
    # 9 នាគវ៉ាចកន្ទុយ — step forward a little, spin the body round, the leg raised high into the face with the heel
    "neak-vach-kantuy": kmove("នាគវ៉ាចកន្ទុយ", "Step, spin round, the heel high into the face", "book p.29 (kick 9)", [
        (0.32, GH(P(hip=V(0.14, 0.0, 0.86), hy=150, lean=12, fR=V(0.34, -0.13, 0.0), fL=V(-0.02, 0.10, 0.30), dL=V(-0.6, 0, -0.8),
                    kL=V(-1, 0, 0.3), look=HK)), "s"),
        (0.28, KP("L", V(0.82, 0.0, 1.50), V(-0.15, 0.1, -1.0), V(0, 0, -1), hip=V(0.18, 0.02, 0.92), hy=215, lean=26,
                  fR=V(0.34, -0.13, 0.0)), "o", V(0.82, 0.0, 1.50))], spin=360),
    # 10 ហនុមានលេងកន្ទុយ — the foot kicks flicking up, rising straight from below
    "hanuman-leng-kantuy": kmove("ហនុមានលេងកន្ទុយ", "A flicking kick, rising straight up from below into the chin", "book p.30 (kick 10)", [
        (0.28, GH(P(hip=V(0.02, 0, 0.86), hy=20, lean=10, fL=V(-0.36, 0.15, 0.12), dL=V(0.5, 0, -0.85), kL=V(1, 0, -0.2), look=HK)), "s"),
        (0.25, KP("L", V(0.76, 0.0, 1.36), V(0.2, 0, 1.0), V(1, 0, 1), hip=V(0.12, 0.0, 0.90), hy=-20, lean=-12), "o",
         V(0.80, 0.0, 1.46))]),
    # 11 ហនុមានលេង… (last word to confirm) — the heel kicks forward, coming down from above
    "hanuman-leng-2": kmove("ហនុមានលេង…", "The heel comes down from above onto the face", "book p.30 (kick 11)", [
        (0.35, KP("L", V(0.42, 0.06, 1.74), V(0.3, 0, 1.0), V(1, 0, 0.5), hip=V(0.10, 0.02, 0.90), hy=-15, lean=-18), "s"),
        (0.25, KP("L", V(0.80, 0.0, 1.50), V(0.25, 0, 1.0), V(1, 0, 0.5), hip=V(0.20, 0.02, 0.90), hy=-10, lean=-8), "o",
         V(0.82, 0.0, 1.50))]),
    # 12 ហនុមានហូតព្រះខ័ន… (ending to confirm) — the shin kicks across, level, into the side of the face
    "hanuman-hout": kmove("ហនុមានហូតព្រះខ័ន…", "The front leg's shin, level, into the side of the face", "book p.30 (kick 12)", [
        (0.3, KP("R", V(0.14, -0.40, 0.60), V(0.4, 0.2, -0.9), V(0.6, -0.6, 0.6), hip=V(0.06, -0.02, 0.88), hy=60, tw=-20, lean=-4,
                 fL=V(-0.04, 0.13, 0.0)), "s"),
        (0.3, k12, "o", shin(k12, "R", V(0.86, -0.10, 1.54)))]),
})

# ---------------------------------------------------------------- knees (មេគុនជង្គង់, book pp 31–35)
# The standing knees only (5, 7–10). The partner stands close, as for the elbows.
PN = (0.58, 0.0, 180.0); HN = phead(*PN)   # partner's chest front x ≈ 0.51, side y ±0.20
def KN(s, K, d, hands=True, **kw):
    """a knee strike: leg s's knee aimed at K (the thigh points at it), the shin along d; returns (pose, kneecap)"""
    p = P(**kw); p["look"] = kw.get("look", HN); J = solve(p); hip = J["hip" + s]; u = (K - hip).normalized()
    Ka = hip + u * L_TH; A_ = Ka + d.normalized() * L_SH
    p["f" + s] = A_ - V(0, 0, ANK); p["k" + s] = u; p["d" + s] = d
    if hands: p = GH(p)
    return p, Ka + u * 0.06
def nmove(kh, en, page, wind, strike, wt=0.3, st=0.28):
    (pw, _), (ps, hit) = wind, strike
    return dict(kh=kh, en=en, page=page, keys=[(wt, pw, "s"), (st, ps, "o", hit)])
CLINCH = dict(hR=V(0.62, -0.07, 1.44), hL=V(0.62, 0.07, 1.44), eR=V(0, -0.4, -1), eL=V(0, 0.4, -1))
MOVES.update({
    # 5 វាយជង្គង់ខ្លី — hold the partner's neck, pull them off their guard with both hands, then drive the knee into the
    # solar plexus or the stomach
    "kneel-khley": nmove("វាយជង្គង់ខ្លី", "Hold the neck with both hands, the knee into the stomach", "book p.33 (knee 5)",
        KN("L", V(-0.15, 0.15, 0.55), V(-0.4, 0.1, -1), hands=False, hip=V(0.08, 0.02, 0.86), hy=10, lean=8, **CLINCH),
        KN("L", V(0.44, 0.05, 1.08), V(-0.5, 0, -1), hands=False, hip=V(0.05, 0.02, 0.88), hy=-25, lean=12, **CLINCH)),
    # 7 ជង្គង់ស្រួច — step forward (or out to the side), then the knee straight into the solar plexus or the stomach
    "sruoch": nmove("ជង្គង់ស្រួច", "Step in, then the knee straight into the stomach", "book p.34 (knee 7)",
        KN("L", V(-0.10, 0.20, 0.50), V(-0.3, 0, -1), hip=V(0.06, 0.0, 0.86), hy=30, lean=6, fR=V(0.36, -0.13, 0.0)),
        KN("L", V(0.46, 0.03, 1.08), V(-0.35, 0, -1), hip=V(0.03, 0.02, 0.90), hy=-30, lean=-10, fR=V(0.36, -0.13, 0.0))),
    # 8 ហនុមានទល់មេឃ — the front leg's knee drives straight up
    "hanuman-tol-mek": nmove("ហនុមានទល់មេឃ", "The front knee drives straight up", "book p.35 (knee 8)",
        KN("R", V(0.30, -0.10, 0.40), V(-0.2, 0, -1), hip=V(-0.04, 0.0, 0.80), hy=40, lean=14, fL=V(-0.20, 0.15, 0.0)),
        KN("R", V(0.50, -0.05, 1.24), V(-0.3, 0, -1), hip=V(0.08, 0.0, 0.92), hy=30, lean=-8, fL=V(-0.12, 0.13, 0.0))),
    # 9 ហនុមានវែកពពក — the knee bent, it strikes from the side, from outside in, level
    "hanuman-vaek-popok": nmove("ហនុមានវែកពពក", "The bent knee swings level from the side, outside in", "book p.35 (knee 9)",
        KN("L", V(0.10, 0.55, 1.02), V(-0.6, 0.3, -0.5), hip=V(0.06, 0.04, 0.88), hy=0, lean=-4),
        KN("L", V(0.55, 0.22, 1.10), V(-0.6, 0.5, -0.6), hip=V(0.10, 0.02, 0.92), hy=-60, tw=30, lean=-10)),
    # 10 ហនុមានច្រានភ្នំ — the knee level, pulled in, then pushed out
    "hanuman-chran-phnum": nmove("ហនុមានច្រានភ្នំ", "The knee level: pulled in close, then pushed out", "book p.35 (knee 10)",
        KN("R", V(0.12, -0.08, 1.20), V(-0.2, 0, -1), hip=V(-0.06, 0.0, 0.88), hy=30, lean=4, fL=V(-0.16, 0.14, 0.0)),
        KN("R", V(0.46, -0.06, 1.12), V(-0.5, 0, -0.9), hip=V(0.04, 0.0, 0.90), hy=30, lean=-16, fL=V(-0.10, 0.13, 0.0))),
})

# ---------------------------------------------------------------- blocks (មេគុនការពារ, book pp 36–41)
# Each block answers an attack, so in this clip the partner is a moving see-through mannequin (LIVE) that punches,
# strikes or kicks. Its poses are written in its own frame (it faces +x there, like the fighter), then turned round.
PB = (0.92, 0.0, 180.0)
def pw(v): return V(PB[0], PB[1], 0) + rot_z(PB[2], v)                  # partner frame → world
def pl_(w): return rot_z(-PB[2], w - V(PB[0], PB[1], 0))                # world → partner frame
PG = P()                                                                # the partner's guard
def punch(x, y=-0.03, z=1.50, **kw):   # the partner's front (right) straight punch, fist at (x, y, z) in its frame
    q = dict(hy=46, tw=6, lean=8, eR=V(0, -0.3, -1), hL=V(0.14, 0.08, 1.44)); q.update(kw)
    return P(hR=V(x, y, z), **q)
def bmove(kh, en, page, keys): return dict(kh=kh, en=en, page=page, keys=keys)
# the partner's rear-leg round kick to the fighter's right side, and its chamber (knee lifting)
PK_CH = KP("L", V(0.10, 0.40, 0.46), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.5), hip=V(0.16, 0.02, 0.86), hy=-15, tw=15,
           fR=V(0.36, -0.13, 0.0), look=TGT)
PK_HIT = KP("L", V(0.80, 0.36, 1.02), V(0.5, -0.85, -0.1), V(0.2, 0.2, 1.0), hip=V(0.24, 0.02, 0.88), hy=-60, tw=30,
            lean=-10, fR=V(0.36, -0.13, 0.0), look=TGT)
PK_CH2 = KP("L", V(0.02, 0.24, 0.48), V(0.3, -0.1, -0.9), V(1, 0.3, 0.5), hip=V(0.12, 0.02, 0.86), hy=-15, tw=15,
            fR=V(0.34, -0.13, 0.0), look=TGT)                             # block 7: the knee comes forward, not out
_kn = pw(solve(PK_CH2)["kneeL"])                                         # the partner's knee, chambered (world)
MOVES.update({
    # 1 មេផាត់ — slap (parry) with the palm: the front hand meets the punch and pushes it aside
    "me-phat": bmove("មេផាត់", "Palm parry: slap the punch aside", "book p.36 (block 1)", [
        (0.3, P(), "s", None, punch(0.30, z=1.47)),
        (0.22, P(hy=44, hR=V(0.36, 0.00, 1.50), eR=V(0, -0.6, -1)), "o", V(0.34, 0.0, 1.50), punch(0.60, -0.02)),
        (0.22, P(hy=44, hR=V(0.28, 0.13, 1.47), eR=V(0, -0.6, -1)), "s", None, punch(0.72, -0.24, 1.47))]),
    # 2 មេផាត់កែងដៃ — as the punch comes in, step out to the side; the palm pushes the elbow away hard
    "me-phat-kaengdai": bmove("មេផាត់កែងដៃ", "Step out to the side, push the punching elbow away", "book p.36 (block 2)", [
        (0.3, P(), "s", None, punch(0.35, z=1.47)),
        (0.25, P(hip=V(-0.02, -0.16, 0.84), fR=V(0.24, -0.30, 0.0), fL=V(-0.26, 0.00, 0.0), hy=44, lean=8,
                 hL=V(0.40, 0.15, 1.44), eL=V(0, 0.8, -1), look=V(0.8, 0, 1.5)), "o", V(0.42, 0.14, 1.44), punch(0.80)),
        (0.22, P(hip=V(-0.02, -0.16, 0.84), fR=V(0.24, -0.30, 0.0), fL=V(-0.26, 0.00, 0.0), hy=44, lean=8,
                 hL=V(0.38, 0.26, 1.44), eL=V(0, 0.8, -1)), "s", None, punch(0.74, -0.26, 1.45))]),
    # 3 មេសម — as the punch comes in, step a little and lift both arms, elbows bent, to cover the face
    "me-som": bmove("មេសម", "Lift both arms, elbows bent, to cover the face", "book p.37 (block 3)", [
        (0.25, P(), "s", None, punch(0.35, z=1.50)),
        (0.25, P(hy=30, lean=2, hR=V(0.25, -0.06, 1.64), hL=V(0.25, 0.08, 1.65), eR=V(0.3, -0.3, -1),
                 eL=V(0.3, 0.3, -1)), "o", V(0.31, 0.03, 1.56), punch(0.60, z=1.56))]),
    # 4 មេលឹប — slip out a little and duck the head under the punching arm, the other hand guarding, ready to hit back
    "me-lib": bmove("មេលឹប", "Slip out and duck under the punching arm", "book p.37 (block 4)", [
        (0.25, P(), "s", None, punch(0.35, z=1.50)),
        (0.28, GH(P(hip=V(0.02, 0.14, 0.70), hy=30, lean=28, fL=V(-0.26, 0.30, 0.0), fR=V(0.24, 0.02, 0.0),
                    kL=V(1, 0.3, 0), kR=V(1, -0.1, 0))), "o", None, punch(0.80)),
        (0.25, GH(P(hip=V(0.04, 0.14, 0.84), hy=40, fL=V(-0.26, 0.30, 0.0), fR=V(0.24, 0.02, 0.0))), "s", None, P())]),
    # 5 មេជ្រោង — as the partner strikes, step, slip a little, and one arm props the striking arm up; the other hand
    # stays in the guard, ready to hit back
    "me-chroang": bmove("មេជ្រោង", "One arm props the strike up from below", "book p.38 (block 5)", [
        (0.3, P(), "s", None, P(hip=V(-0.06, 0, 0.87), lean=-4, hy=50, hR=V(-0.02, -0.30, 1.86), eR=V(-0.4, -0.7, 0.5))),
        (0.25, stepped(hy=40, lean=4, hR=V(0.28, 0.06, 1.80), eR=V(0.3, -1, 0.2), hL=V(0.22, 0.10, 1.42)), "o",
         V(0.28, 0.0, 1.76), P(hip=V(-0.02, 0, 0.84), lean=12, hy=34, tw=-6, hR=V(0.62, -0.04, 1.80), eR=V(0, -0.5, 0.6)))]),
    # 6 មេបិទជង្គង់ស្រប — as the partner kicks, lift the leg, bend the knee, and bring the elbow down along the knee
    "me-bet-chungkung": bmove("មេបិទជង្គង់ស្រប", "Against a kick: knee up, the elbow down along it", "book p.38 (block 6)", [
        (0.3, P(), "s", None, PK_CH),
        (0.28, EL(KN("R", V(0.22, -0.18, 1.00), V(-0.15, 0, -1), hands=False, hip=V(-0.04, -0.02, 0.86), hy=40,
                     fL=V(-0.20, 0.15, 0.0), hL=V(0.16, 0.10, 1.46), look=TGT)[0], "R", V(0.30, -0.22, 1.16), V(-0.15, 0.2, 1))[0],
         "o", V(0.20, -0.27, 1.08), PK_HIT)]),
    # 7 ធាក់ទប់ស្រប — as the partner starts a kick, lift the foot and stop it with a stamp on the partner's knee
    "thak-tob-srab": bmove("ធាក់ទប់ស្រប", "Stop the kick: stamp the foot onto the partner's knee", "book p.39 (block 7)", [
        (0.3, P(), "s", None, PK_CH2),
        (0.22, KP("R", _kn + V(-0.07, 0, -0.03), V(0.15, 0, 1), V(1, 0, 0.3), hip=V(0.00, -0.02, 0.88), hy=30, lean=-10,
                  fL=V(-0.12, 0.12, 0.0), look=TGT), "o", _kn + V(-0.03, 0, 0.0), PK_CH2),
        (0.22, KP("R", _kn + V(-0.02, 0, -0.03), V(0.15, 0, 1), V(1, 0, 0.3), hip=V(0.02, -0.02, 0.88), hy=30, lean=-12,
                  fL=V(-0.12, 0.12, 0.0), look=TGT), "s", None, P(hip=V(-0.10, 0, 0.86)))]),
})

CLIPS = {
    "punches": dict(kh="មេគុនដាល់", en="basic punches", partner=(0.92, 0.0, 180.0),
                    order=["guard", "sar-chey", "preah-chan", "domrei", "ruam", "phnhoch", "nheat-saeuy", "nheat-khveng"]),
    "elbows": dict(kh="មេគុនកែងដៃ", en="elbows", partner=(0.58, 0.0, 180.0),
                   order=["guard", "rinh-srab", "bok-chamhieng", "keas", "puh", "sak-slab", "kaeng-saeuy", "kaeng-stang"]),
    "kicks": dict(kh="មេគុនជើង", en="kicks", partner=PK,
                  order=["guard", "thak-tob", "phtoab-chan", "kat-tralach", "neak-vach-kantuy", "hanuman-leng-kantuy",
                         "hanuman-leng-2", "hanuman-hout"]),
    "knees": dict(kh="មេគុនជង្គង់", en="knees", partner=PN,
                  order=["guard", "kneel-khley", "sruoch", "hanuman-tol-mek", "hanuman-vaek-popok", "hanuman-chran-phnum"]),    "blocks": dict(kh="មេគុនការពារ", en="blocks", partner=PB,
                   order=["guard", "me-phat", "me-phat-kaengdai", "me-som", "me-lib", "me-chroang", "me-bet-chungkung",
                          "thak-tob-srab"]),
}
CLIP = CLIPS[A.get("clip", "punches")]
ORDER = A.get("moves") or CLIP["order"]
SLOW, BACK, REST, TITLE = 2.6, 0.45, 0.45, 0.8

# ---------------------------------------------------------------- the timeline: (t, pose, ease, hit, move)
KEYS, SEGS, HITS = [(0.0, P(), "s", None)], [], []
PKEYS = [(0.0, P(), "s")]   # the partner's own poses (blocks clip: the partner attacks), in the partner's frame
t = 0.0
for name in ORDER:
    m = MOVES[name]; t0 = t
    if m.get("once"):
        for dt, p, e in m["keys"]: t += dt; KEYS.append((t, p, e, None)); PKEYS.append((t, P(), "s"))
        SEGS.append(dict(move=name, t0=t0, t1=t, kh=m["kh"], en=m["en"], page=m["page"], partner=m.get("partner", CLIP["partner"]))); continue
    t += TITLE; KEYS.append((t, P(), "s", None)); PKEYS.append((t, P(), "s"))   # hold the guard while the name comes up
    reps = {}
    for rep, k in (("slow", SLOW), ("speed", 1.0)):
        reps[rep] = t
        for key in m["keys"]:
            dt, p, e = key[:3]; t += dt * k; KEYS.append((t, p, e, key[3] if len(key) > 3 else None))
            if len(key) > 3 and key[3] is not None: HITS.append((t, key[3]))
            PKEYS.append((t, key[4] if len(key) > 4 else P(), e))
        t += 0.35 * k; KEYS.append((t, KEYS[-1][1], "s", None)); PKEYS.append((t, PKEYS[-1][1], "s"))   # hold at the end
        sp = m.get("spin", 0)   # a spinning kick finishes its turn: back to the guard one full turn on (the same pose)
        t += BACK * k * (1.6 if sp else 1); KEYS.append((t, P(hy=GUARD["hy"] + sp), "s", None)); PKEYS.append((t, P(), "s"))
        t += REST; KEYS.append((t, P(hy=GUARD["hy"] + sp), "s", None)); PKEYS.append((t, P(), "s"))
        if sp: KEYS.append((t + 1e-4, P(), "s", None))
    SEGS.append(dict(move=name, t0=t0, t1=t, kh=m["kh"], en=m["en"], page=m["page"], reps=reps,
                     partner=m.get("partner", CLIP["partner"])))
T_END = t + 0.4
NF = int(math.ceil(T_END * FPS)) + 1

# ---------------------------------------------------------------- scene
S = bpy.context.scene
for o in list(S.objects): bpy.data.objects.remove(o, do_unlink=True)
def mat(name, rgb, rough=0.55, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if alpha < 1: b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
    if emit: b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, alpha); return m
M_BODY = mat("body", (0.52, 0.40, 0.29)); M_JOINT = mat("joint", (0.32, 0.24, 0.17))
M_R = mat("wrapR", (0.72, 0.10, 0.08), 0.6); M_L = mat("wrapL", (0.10, 0.24, 0.66), 0.6)
M_SH = mat("shorts", (0.16, 0.16, 0.18), 0.7); M_GHOST = mat("partner", (0.85, 0.88, 0.92), 0.4, alpha=0.28)
M_HIT = mat("hit", (1.0, 0.25, 0.1), 0.3, emit=6.0); M_FLOOR = mat("floor", (0.86, 0.84, 0.80), 0.8)
M_LINE = mat("line", (0.55, 0.52, 0.48), 0.8)

def sphere(name, r, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1.0)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    o.scale = (r, r, r); return o
def cyl(name, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=1.0)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def put_seg(o, a, b, r0, r1=None):
    d = b - a; o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(0, 0, 1).rotation_difference(d.normalized())
    o.scale = (r0, r1 or r0, d.length)
def put_ell(o, c, xa, ya, za, sx, sy, sz):
    m = Matrix((xa, ya, za)).transposed(); o.location = c
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = m.to_quaternion(); o.scale = (sx, sy, sz)

# limbs: (name, joint a, joint b, radius, material)
SEGS_B = [("uaL", "shoL", "elbL", 0.045, M_BODY), ("faL", "elbL", "wriL", 0.038, M_BODY),
          ("uaR", "shoR", "elbR", 0.045, M_BODY), ("faR", "elbR", "wriR", 0.038, M_BODY),
          ("thL", "hipL", "kneeL", 0.068, M_SH), ("shL", "kneeL", "ankL", 0.050, M_BODY),
          ("thR", "hipR", "kneeR", 0.068, M_SH), ("shR", "kneeR", "ankR", 0.050, M_BODY),
          ("footL", "heelL", "toeL", 0.038, M_L), ("footR", "heelR", "toeR", 0.038, M_R),
          ("neckS", "chest", "head", 0.045, M_BODY), ("spine", "hips", "chest", 0.11, M_BODY)]
M_EYE = mat("eye", (0.05, 0.05, 0.06), 0.3)
def make_body(pre, mb, mj, mr, ml, msh, meye):
    """one mannequin's parts. SEGS_B's materials are the fighter's; a partner body maps them onto its own."""
    mm = {M_BODY: mb, M_SH: msh, M_L: ml, M_R: mr}
    B = dict(OB={n: cyl(pre + n, mm[m]) for n, *_ , m in SEGS_B})
    B["BALLS"] = {k: sphere(pre + k, r, mm.get(m, mj)) for k, r, m in (("shoLb", 0.055, M_JOINT), ("shoRb", 0.055, M_JOINT),
         ("elbLb", 0.042, M_JOINT), ("elbRb", 0.042, M_JOINT), ("kneeLb", 0.058, M_JOINT), ("kneeRb", 0.058, M_JOINT),
         ("ankLb", 0.045, M_JOINT), ("ankRb", 0.045, M_JOINT), ("hipLb", 0.075, M_SH), ("hipRb", 0.075, M_SH))}
    B["FISTL"] = sphere(pre + "fistL", 1, ml); B["FISTR"] = sphere(pre + "fistR", 1, mr)
    B["HEAD"] = sphere(pre + "head", 1, mb, 32); B["NOSE"] = sphere(pre + "nose", 0.022, mb)
    B["EYES"] = [sphere(pre + "eye%d" % i, 0.014, meye) for i in (0, 1)]
    B["CHEST"] = sphere(pre + "chestE", 1, mb, 32); B["PELV"] = sphere(pre + "pelvis", 1, msh, 32)
    B["ALL"] = list(B["OB"].values()) + list(B["BALLS"].values()) + [B[k] for k in ("FISTL", "FISTR", "HEAD", "NOSE", "CHEST", "PELV")] + B["EYES"]
    return B

def place(B, J, p, yo=0.0):   # yo: the body's yaw in the world (the partner faces the fighter: 180)
    for n, a, b, r, m in SEGS_B: put_seg(B["OB"][n], J[a], J[b], r)
    for k, o in B["BALLS"].items(): o.location = J[k[:-1]]
    for s, o in (("L", B["FISTL"]), ("R", B["FISTR"])):
        d = (J["fist" + s] - J["wri" + s]).normalized(); side = d.cross(V(0, 0, 1))
        if side.length < 1e-3: side = V(0, 1, 0)
        side.normalize(); upv = side.cross(d)
        put_ell(o, J["fist" + s], d, side, upv, 0.060, 0.045, 0.050)
    sy = p["hy"] + p["tw"] + yo; up = (J["chest"] - J["hips"]).normalized(); lf = left(sy)
    fw = lf.cross(up).normalized()
    put_ell(B["CHEST"], J["chest"] - up * 0.12, fw, lf, up, 0.115, 0.20, 0.17)
    hl = left(p["hy"] + yo); hf = fwd(p["hy"] + yo)
    put_ell(B["PELV"], J["hips"] + V(0, 0, 0.0), hf, hl, V(0, 0, 1), 0.12, 0.17, 0.11)
    lk = J["look"]; hz = (J["head"] - J["neck"]).normalized(); hx = (lk - hz * lk.dot(hz)).normalized(); hyv = hz.cross(hx)
    put_ell(B["HEAD"], J["head"], hx, hyv, hz, HEAD_R * 0.95, HEAD_R * 0.9, HEAD_R * 1.12)
    B["NOSE"].location = J["head"] + hx * HEAD_R * 0.95 - hz * 0.01
    for e, sg in zip(B["EYES"], (1, -1)): e.location = J["head"] + hx * HEAD_R * 0.80 + hyv * sg * 0.038 + hz * 0.025

BF = make_body("", M_BODY, M_JOINT, M_R, M_L, M_SH, M_EYE); ALL = BF["ALL"]
LIVE = A.get("clip") == "blocks"   # the partner is a moving see-through mannequin that attacks
if LIVE:
    M_PG = mat("pghost", (0.82, 0.86, 0.92), 0.4, alpha=0.34)
    BP = make_body("p_", M_PG, M_PG, M_PG, M_PG, M_PG, M_PG); ALL = ALL + BP["ALL"]
def to_world(J, pl):   # partner joints from its own frame to the world
    T = V(pl[0], pl[1], 0); return {k: (rot_z(pl[2], v) if k == "look" else T + rot_z(pl[2], v)) for k, v in J.items()}

# partner (see-through, standing still, facing the fighter) and the hit marker
PARTNER = bpy.data.objects.new("partner", None); S.collection.objects.link(PARTNER)
def ghost():
    px = 0.0
    parts = [(V(px + 0.02, 0, 1.56), (0.105, 0.10, 0.125)), (V(px + 0.05, 0, 1.22), (0.12, 0.20, 0.22)),
             (V(px + 0.05, 0, 0.92), (0.11, 0.16, 0.10))]
    for i, (c, s) in enumerate(parts):
        o = sphere("partner%d" % i, 1, M_GHOST, 32); o.location = c; o.scale = s; o.parent = PARTNER
    for y in (0.09, -0.09):
        o = cyl("partnerLeg", M_GHOST); put_seg(o, V(px + 0.05, y, 0.90), V(px + 0.08, y * 1.4, 0.05), 0.06); o.parent = PARTNER
    for y in (0.21, -0.21):
        o = cyl("partnerArm", M_GHOST); put_seg(o, V(px + 0.05, y, 1.38), V(px + 0.02, y * 1.15, 0.95), 0.042); o.parent = PARTNER
if not LIVE: ghost()
HIT = sphere("hit", 1, M_HIT); HIT.scale = (0, 0, 0)

bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.name = "floor"; fl.data.materials.append(M_FLOOR)
for x0, y0, x1, y1 in ((-1.2, 0, 1.4, 0),):   # a centre line on the mat, along the line of attack
    o = cyl("line", M_LINE); put_seg(o, V(x0, y0, 0.002), V(x1, y1, 0.002), 0.006); o.scale.x = 0.006; o.scale.y = 0.006

def partner_at(t):   # where the partner stands: each move's place, sliding there in the first 0.5 s of the move
    k = max([i for i, g in enumerate(SEGS) if g["t0"] <= t] or [0]); a = SEGS[max(k - 1, 0)]["partner"]; b = SEGS[k]["partner"]
    u = ease((t - SEGS[k]["t0"]) / 0.5, "s")
    return tuple(x + (y - x) * u for x, y in zip(a, b))

# ---------------------------------------------------------------- keyframes
F0 = int(A.get("frame_start", 1)); F1 = int(A.get("frame_end", NF))
PICK = A.get("pick")          # a list of times: render only those moments, one per frame (cheap tests)
TIMES = PICK or [(f - 1) / FPS for f in range(1, NF + 1)]
S.frame_start, S.frame_end = 1, len(TIMES)
S.render.fps = FPS
for f, tt in enumerate(TIMES, 1):
    p = pose_at(tt); J = solve(p); place(BF, J, p)
    if LIVE:
        pp = pose_at(tt, PKEYS); pl = CLIP["partner"]; place(BP, to_world(solve(pp), pl), pp, yo=pl[2])
    for o in ALL:
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        o.keyframe_insert("scale", frame=f)
    # hit marker: a quick flash at the landing point
    r = 0.0; pos = V(0, 0, -1)
    for th, pt in HITS:
        u = (tt - th) * FPS
        if -0.5 <= u <= 7: r = 0.05 * (1 - abs(u - 1.5) / 6.0) if u > 0 else 0.0; pos = pt
    HIT.location = pos; HIT.scale = (max(r, 0),) * 3
    px, py, pyaw = partner_at(tt); PARTNER.location = (px, py, 0); PARTNER.rotation_euler = (0, 0, math.radians(pyaw - 180))
    PARTNER.keyframe_insert("location", frame=f); PARTNER.keyframe_insert("rotation_euler", frame=f)
    HIT.keyframe_insert("location", frame=f); HIT.keyframe_insert("scale", frame=f)
for o in ALL + [HIT, PARTNER]:
    if o.animation_data and o.animation_data.action:
        for fc in getattr(o.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---------------------------------------------------------------- light, world, camera
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.93, 0.93, 0.92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
bpy.ops.object.light_add(type="SUN", location=(0, 0, 6)); sun = bpy.context.object
sun.data.energy = 3.2; sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
bpy.ops.object.light_add(type="AREA", location=(1.5, -3.0, 3.0)); ar = bpy.context.object
ar.data.energy = 400; ar.data.size = 3.0
ar.rotation_euler = (V(0.2, 0, 1.1) - ar.location).to_track_quat("-Z", "Y").to_euler()
# side: from the fighter's chest side (+y), the line of attack across the screen. front: from the fighter's chest side (+y, the guard turns the chest
# that way), past the partner's shoulder. three: from behind the fighter.
VIEWS = {"side": (V(0.40, 4.2, 1.05), V(0.40, 0.0, 0.72), 38),
         "front": (V(4.2, 2.05, 1.38), V(0.30, 0.0, 0.70), 38),
         "three": (V(-2.6, -3.4, 1.6), V(0.35, 0.0, 1.00), 40)}
if A.get("clip") in ("elbows", "knees"):   # the partner stands close: look at the fighter's chest, past the partner's shoulder
    VIEWS["front"] = (V(3.4, 2.9, 1.38), V(0.30, 0.0, 0.70), 38)
loc, aim, lens = VIEWS[CAM]
bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; S.camera = cam
cam.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
S.render.engine = "CYCLES"
try: S.cycles.device = "GPU"
except Exception: pass
S.view_settings.view_transform = "AgX"

INFO = dict(fps=FPS, frames=NF, segs=SEGS, hits=[h[0] for h in HITS], title=dict(kh=CLIP["kh"], en=CLIP["en"]))
print("KUNINFO " + json.dumps(INFO, ensure_ascii=False))
