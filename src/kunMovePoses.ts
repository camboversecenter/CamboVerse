import { add, ANKLE, FIST, FOREARM, fwd, left, mul, rotZ, SHIN, solvePose, sub, THIGH, unit, UPPER_ARM, V, type Pose, type Side } from './kunBody';
import type { Vector3 } from 'three';

/**
 * The poses of the Kun Khmer learning clips, converted by script from camboverse-kun-khmer/build/kun.py (Apache-2.0).
 * They are the team's reading of the RCAF manual «ក្បាច់គុនកងយោធពលខេមរភូមិន្ទ», chapter 2 (cited, not copied), and no
 * Kun Khmer teacher has reviewed them yet. When a teacher corrects a move, change kun.py and this file together.
 */

/** seconds from the previous key, pose, easing (s: smooth, o: strike), where it lands, the partner's pose in its own frame */
export type Key = [seconds: number, pose: Pose, ease: 's' | 'o', hit?: Vector3 | null, partner?: Pose];
export interface MoveKeys { keys: Key[]; once?: boolean; spin?: number }
type Place = [x: number, y: number, yaw: number];

const TGT = V(.8, 0, 1.5); // the partner's chin
const GUARD: Pose = {
  hip: V(-.02, 0, .86), hy: 40, tw: 0, lean: 6, fL: V(-.26, .15, 0), fR: V(.24, -.13, 0), hR: V(.3, -.1, 1.4), hL: V(.16, .1, 1.44),
  eR: V(.2, -.6, -1), eL: V(.2, .7, -1), kL: null, kR: null, dL: null, dR: null, look: TGT,
};
export const P = (change: Partial<Pose> = {}): Pose => ({ ...GUARD, ...change });
/** a small step in with the front foot */
const stepped = (change: Partial<Pose>) => P({ hip: V(.06, 0, .84), fR: V(.36, -.13, 0), fL: V(-.2, .15, 0), ...change });
/** a deep step in, for hooks and rising punches */
const close = (change: Partial<Pose>) => P({ hip: V(.22, 0, .83), fR: V(.5, -.13, 0), fL: V(-.06, .15, 0), ...change });

/** Aims arm s's elbow at E with the forearm along d; also returns where the elbow really ends up. */
function EL(p: Pose, s: Side, E: Vector3, d: Vector3): [Pose, Vector3] {
  const shoulder = solvePose(p)[`sho${s}`], u = unit(sub(E, shoulder)), elbow = add(shoulder, mul(u, UPPER_ARM));
  const wrist = add(elbow, mul(unit(d), FOREARM));
  return [{ ...p, [`h${s}`]: add(wrist, mul(unit(sub(wrist, shoulder)), FIST)), [`e${s}`]: u }, elbow];
}
/** the head centre of a partner standing at x, y and facing yaw (180 = facing the fighter) */
const partnerHead = ([x, y, yaw]: Place) => add(V(x, y, 1.56), rotZ(yaw - 180, V(.02, 0, 0)));
/** Puts the hands in the guard, carried along with the chest. */
function GH(p: Pose): Pose {
  const J = solvePose(p), sy = p.hy + p.tw, up = unit(sub(J.chest, J.hips));
  const at = (f: number, l: number, u: number) => add(J.chest, mul(fwd(sy), f), mul(left(sy), l), mul(up, u));
  return { ...p, hR: at(.134, -.282, .073), hL: at(.155, -.039, .113), eR: rotZ(sy - 40, GUARD.eR), eL: rotZ(sy - 40, GUARD.eL) };
}
/** A kick: leg s's ankle position, where the foot points, which way the knee goes. */
const KP = (s: Side, ankle: Vector3, d: Vector3, knee: Vector3, change: Partial<Pose>): Pose =>
  GH({ ...P(change), [`f${s}`]: sub(ankle, V(0, 0, ANKLE)), [`d${s}`]: d, [`k${s}`]: knee, look: change.look ?? HK });
/** Where the shin meets the target. */
function shin(p: Pose, s: Side, target: Vector3) {
  const J = solvePose(p), a = J[`knee${s}`], d = sub(J[`ank${s}`], a);
  return add(a, mul(d, Math.max(0, Math.min(1, sub(target, a).dot(d) / d.lengthSq()))));
}
/** A knee strike: leg s's knee aimed at K, the shin along d; also returns the kneecap. */
function KN(s: Side, K: Vector3, d: Vector3, { hands = true, ...change }: Partial<Pose> & { hands?: boolean }): [Pose, Vector3] {
  const p = { ...P(change), look: change.look ?? HN }, hip = solvePose(p)[`hip${s}`], u = unit(sub(K, hip)), knee = add(hip, mul(u, THIGH));
  const aimed = { ...p, [`f${s}`]: sub(add(knee, mul(unit(d), SHIN)), V(0, 0, ANKLE)), [`k${s}`]: u, [`d${s}`]: d };
  return [hands ? GH(aimed) : aimed, add(knee, mul(u, .06))];
}
/** the partner's front straight punch, in its own frame */
const punch = (x: number, y: number | Partial<Pose> & { z?: number } = -.03, z = 1.5) => {
  const [side, height] = typeof y === 'number' ? [y, z] : [-.03, y.z ?? z];
  return P({ hy: 46, tw: 6, lean: 8, eR: V(0, -.3, -1), hL: V(.14, .08, 1.44), hR: V(x, side, height) });
};

const SIDE: Place = [.06, -.6, 90], PB: Place = [.92, 0, 180];
const HF = partnerHead([.58, 0, 180]), HN = HF, HS = partnerHead(SIDE), HK = partnerHead([.88, 0, 180]);

type Aim = [pose: Pose, elbow: Vector3, forearm: Vector3];
const emove = (wind: Aim, strike: Aim): MoveKeys => {
  const [a] = EL(wind[0], 'R', wind[1], wind[2]), [b, hit] = EL(strike[0], 'R', strike[1], strike[2]);
  return { keys: [[.3, a, 's'], [.3, b, 'o', hit]] };
};
const nmove = ([wind]: [Pose, Vector3], [strike, hit]: [Pose, Vector3]): MoveKeys => ({ keys: [[.3, wind, 's'], [.28, strike, 'o', hit]] });

const k7 = KP('L', V(1, 0.14, 1.52), V(0.45, -0.85, 0.05), V(0.1, 0.3, 1), { hip: V(0.3, 0.02, 0.95), fR: V(0.3, -0.11, 0), hy: -70, tw: 35, lean: -16, look: HK });
const k8 = KP('L', V(1.08, 0.24, 1.08), V(0.5, -0.85, -0.1), V(0.2, 0.2, 1), { hip: V(0.3, 0.02, 0.88), hy: -60, tw: 30, lean: -10,
        fR: V(0.36, -0.13, 0), look: HK });
const k12 = KP('R', V(1, -0.14, 1.5), V(0.45, 0.85, 0.05), V(0.1, -0.3, 1), { hip: V(0.26, -0.02, 0.95), hy: 100, tw: -55, lean: -14,
         fL: V(0.1, 0.12, 0), look: HK });
const CLINCH = {hR: V(0.62, -0.07, 1.44), hL: V(0.62, 0.07, 1.44), eR: V(0, -0.4, -1), eL: V(0, 0.4, -1)};
// the partner's rear-leg round kick, and the knee lifting before it
const PK_CH = KP('L', V(0.1, 0.4, 0.46), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.5), { hip: V(0.16, 0.02, 0.86), hy: -15, tw: 15,
           fR: V(0.36, -0.13, 0), look: TGT });
const PK_HIT = KP('L', V(0.8, 0.36, 1.02), V(0.5, -0.85, -0.1), V(0.2, 0.2, 1), { hip: V(0.24, 0.02, 0.88), hy: -60, tw: 30,
            lean: -10, fR: V(0.36, -0.13, 0), look: TGT });
const PK_CH2 = KP('L', V(0.02, 0.24, 0.48), V(0.3, -0.1, -0.9), V(1, 0.3, 0.5), { hip: V(0.12, 0.02, 0.86), hy: -15, tw: 15,
            fR: V(0.34, -0.13, 0), look: TGT });
const partnerKnee = add(V(PB[0], PB[1], 0), rotZ(PB[2], solvePose(PK_CH2).kneeL));

export const KUN_POSES: Record<string, MoveKeys> = {
  // ---- punches (មេគុនដាល់)
  // ជំហរបក្សីចាំក្រុង — right foot in front, left behind; right hand guards in front, left hand guards behind
  guard: {keys: [[0.6, P(), 's'], [0.9, P(), 's']], once: true},
  // 9 កណ្ដាប់ដៃសរជ័យ — straight to the target, from the guard
  'sar-chey': {keys: [[0.35, P({ hy: 48, tw: 8, lean: 8, hR: V(0.78, -0.03, 1.5), eR: V(0, -0.3, -1),
                                  hL: V(0.14, 0.08, 1.44) }), 'o', TGT]]},
  // 10 កណ្ដាប់ដៃវាយរង្វង់ព្រះច័ន្ទ (spelling confirmed by the owner) — step in and hit the side of the face (a hook)
  'preah-chan': {keys: [[0.25, P({ hy: 55, tw: -6, hR: V(0.36, -0.42, 1.46), eR: V(-0.4, -1, 0.1) }), 's'],
                           [0.3, close({ hy: 12, tw: -30, lean: 10, hR: V(0.76, -0.07, 1.5), eR: V(0, -1, 0.25),
                                       hL: V(0.36, 0.1, 1.44) }), 'o', V(0.79, -0.08, 1.52)]]},
  // 11 កណ្ដាប់ដៃដំរីថ្វាយផ្កា — rising punch to the chin (uppercut)
  domrei: {keys: [[0.3, P({ hip: V(-0.02, 0, 0.8), lean: 14, hy: 44, hR: V(0.34, -0.06, 1.06), eR: V(-0.3, -0.4, -1) }), 's'],
                       [0.3, close({ hip: V(0.22, 0, 0.87), lean: 4, hy: 40, tw: 10, hR: V(0.74, -0.03, 1.42), eR: V(-0.2, -0.3, -1),
                                     hL: V(0.38, 0.1, 1.44) }), 'o', V(0.79, 0, 1.43)]]},
  // 1 កណ្ដាប់ដៃរួម — both fists together, straight forward to the face or the chin, stepping in
  ruam: {keys: [[0.25, P({ hR: V(0.22, -0.03, 1.38), hL: V(0.22, 0.05, 1.38), hy: 30 }), 's'],
                     [0.35, stepped({ hy: 18, lean: 10, hR: V(0.74, -0.04, 1.5), hL: V(0.74, 0.05, 1.5),
                                    eR: V(0, -0.5, -1), eL: V(0, 0.5, -1) }), 'o', V(0.79, 0, 1.5)]]},
  // 2 ដាល់ភ្ញច់ (spelling confirmed by the owner) — swing the fist from above down onto the face; the (rear) foot
  // goes back a little
  phnhoch: {keys: [[0.35, P({ hip: V(-0.06, 0, 0.87), lean: -4, hy: 50, hR: V(-0.02, -0.3, 1.86), eR: V(-0.4, -0.7, 0.5) }), 's'],
                        [0.35, P({ hip: V(-0.02, 0, 0.84), lean: 12, hy: 34, tw: -6, fL: V(-0.34, 0.15, 0),
                                 hR: V(0.75, -0.04, 1.53), eR: V(0, -0.5, 0.6), hL: V(0.14, 0.08, 1.44) }),
                         'o', V(0.8, -0.03, 1.54)]]},
  // 3 ញាត់សើយ — both fists together, from below up into the chin or the solar plexus; step in first
  'nheat-saeuy': {keys: [[0.3, stepped({ hip: V(0.04, 0, 0.78), lean: 16, hy: 24, hR: V(0.34, -0.04, 1.02),
                                          hL: V(0.34, 0.05, 1.02), eR: V(-0.2, -0.5, -1), eL: V(-0.2, 0.5, -1) }), 's'],
                            [0.3, close({ hip: V(0.2, 0, 0.87), lean: 4, hy: 20, hR: V(0.73, -0.04, 1.42),
                                        hL: V(0.73, 0.05, 1.42), eR: V(-0.2, -0.6, -1), eL: V(-0.2, 0.6, -1) }),
                             'o', V(0.79, 0, 1.43)]]},
  // 4 ញាត់ខ្វែង — both fists crossed, straight at the chin and the throat; step in first
  'nheat-khveng': {keys: [[0.25, P({ hy: 28, hR: V(0.24, 0.04, 1.34), hL: V(0.26, -0.04, 1.38) }), 's'],
                             [0.35, stepped({ hy: 18, lean: 10, hR: V(0.72, 0.04, 1.44), hL: V(0.73, -0.03, 1.47),
                                            eR: V(0, -0.6, -1), eL: V(0, 0.6, -1) }), 'o', V(0.78, 0, 1.44)]]},

  // ---- elbows (មេគុនកែងដៃ)
  // 1 កែងរុញស្រប — step forward and push the elbow straight in at the partner (forearm across the face)
  'rinh-srab': emove([P({ look: HF }), V(0.28, -0.2, 1.4), V(-0.2, 0.9, 0.2)],
                     [stepped({ hy: 70, lean: 8, look: HF }), V(0.5, -0.02, 1.5), V(-0.5, 0.85, 0.05)]),
  // 2 កែងបុកចំហៀង — for a partner at your side: bring the elbow from above straight to the side
  'bok-chamhieng': emove([P({ hip: V(-0.02, -0.06, 0.86), fR: V(0.22, -0.24, 0), look: HS }), V(0.08, -0.32, 1.86), V(0.2, 0.5, -0.85)],
                         [P({ hip: V(-0.02, -0.12, 0.84), fR: V(0.22, -0.3, 0), hy: 10, tw: -10, lean: 6, look: HS }),
                          V(0.06, -0.5, 1.5), V(0.8, 0.45, 0.2)]),
  // 3 កែងគាស់ទៅក្រោយ — turn the body back, then bring the elbow up from waist height into the chin
  keas: emove([P({ hip: V(-0.04, 0, 0.79), lean: 16, tw: -40, look: HF }), V(-0.12, -0.28, 1.1), V(0.5, 0.3, 0.8)],
                [stepped({ hip: V(0.08, 0, 0.88), hy: 55, tw: 10, lean: 3, look: HF }), V(0.5, -0.02, 1.45), V(-0.85, -0.05, 0.5)]),
  // 4 កែងពុះ — raise the elbow high beside the head, then chop it down from above
  puh: emove([P({ hip: V(-0.04, 0, 0.88), lean: -3, hy: 50, look: HF }), V(0.22, -0.18, 1.9), V(-0.2, 0.3, -0.93)],
               [close({ hip: V(0.16, 0, 0.82), lean: 16, hy: 50, look: HF }), V(0.5, -0.02, 1.56), V(-0.8, 0.05, 0.55)]),
  // 9 កែងសកស្លាប — swing the elbow back out (backhand) with its tip onto the face
  'sak-slab': emove([P({ hy: 20, tw: 25, look: HF }), V(0.3, 0.12, 1.42), V(-0.4, 0.7, 0.2)],
                    [stepped({ hip: V(0.1, 0, 0.84), hy: 62, tw: 15, lean: 6, look: HF }), V(0.5, -0.08, 1.52), V(-0.45, 0.88, 0)]),
  // 11 កែងសើយ — body low, the elbow rises from below into the face
  'kaeng-saeuy': emove([P({ hip: V(-0.02, 0, 0.78), lean: 18, look: HF }), V(0.28, -0.1, 1.08), V(0.15, 0.15, 0.97)],
                       [stepped({ hip: V(0.13, 0, 0.88), lean: 2, hy: 45, look: HF }), V(0.5, -0.02, 1.52), V(-0.85, -0.05, 0.5)]),
  // 12 — step close, bend the elbow and hook it hard across into the target
  'kaeng-stang': emove([P({ hy: 55, tw: -5, look: HF }), V(0.1, -0.44, 1.44), V(0.5, 0.85, 0.1)],
                       [close({ hip: V(0.24, 0, 0.83), hy: 32, tw: -22, lean: 8, look: HF }), V(0.5, -0.05, 1.5), V(-0.25, 0.97, 0)]),

  // ---- kicks (មេគុនជើង)
  // 5 ធាក់ទប់ — lift the foot from below and push-kick (sole) to stop the partner as they rush in, at the solar plexus
  'thak-tob': { keys: [
      [0.3, KP('R', V(0.26, -0.08, 0.52), V(0.6, 0, -0.8), V(1, 0, 0.7), { hip: V(-0.04, 0, 0.88), hy: 30, lean: -4,
               fL: V(-0.14, 0.12, 0) }), 's'],
      [0.25, KP('R', V(0.74, -0.05, 1.06), V(0.15, 0, 1), V(1, 0, 0.3), { hip: V(0.02, 0, 0.88), hy: 30, lean: -14,
                fL: V(-0.12, 0.12, 0) }), 'o', V(0.8, -0.04, 1.14)]] },
  // 7 ផ្ទាប់ចាន — the shin (left or right leg) swung round into the neck or the head, above all the temple
  'phtoab-chan': { keys: [
      [0.3, KP('L', V(0.12, 0.42, 0.62), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.6), { hip: V(0.12, 0.02, 0.88), hy: -20, tw: 20, lean: -4 }), 's'],
      [0.3, k7, 'o', shin(k7, 'L', V(0.88, 0.1, 1.54))]] },
  // 8 ទាត់កាត់ត្រឡាច — step forward a little, then a bent-knee kick with the shin into the side: the waist, ribs, chest
  'kat-tralach': { keys: [
      [0.3, KP('L', V(0.1, 0.4, 0.46), V(0.4, -0.2, -0.9), V(0.6, 0.6, 0.5), { hip: V(0.16, 0.02, 0.86), hy: -15, tw: 15, lean: 0,
               fR: V(0.36, -0.13, 0) }), 's'],
      [0.3, k8, 'o', shin(k8, 'L', V(0.88, 0.2, 1.12))]] },
  // 9 នាគវ៉ាចកន្ទុយ — step forward a little, spin the body round, the leg raised high into the face with the heel
  'neak-vach-kantuy': { keys: [
      [0.32, GH(P({ hip: V(0.14, 0, 0.86), hy: 150, lean: 12, fR: V(0.34, -0.13, 0), fL: V(-0.02, 0.1, 0.3), dL: V(-0.6, 0, -0.8),
                  kL: V(-1, 0, 0.3), look: HK })), 's'],
      [0.28, KP('L', V(0.82, 0, 1.5), V(-0.15, 0.1, -1), V(0, 0, -1), { hip: V(0.18, 0.02, 0.92), hy: 215, lean: 26,
                fR: V(0.34, -0.13, 0) }), 'o', V(0.82, 0, 1.5)]], spin: 360 },
  // 10 ហនុមានលេងកន្ទុយ — the foot kicks flicking up, rising straight from below
  'hanuman-leng-kantuy': { keys: [
      [0.28, GH(P({ hip: V(0.02, 0, 0.86), hy: 20, lean: 10, fL: V(-0.36, 0.15, 0.12), dL: V(0.5, 0, -0.85), kL: V(1, 0, -0.2), look: HK })), 's'],
      [0.25, KP('L', V(0.76, 0, 1.36), V(0.2, 0, 1), V(1, 0, 1), { hip: V(0.12, 0, 0.9), hy: -20, lean: -12 }), 'o',
       V(0.8, 0, 1.46)]] },
  // 11 ហនុមានលេងរាង — the heel kicks forward, coming down from above
  'hanuman-leng-2': { keys: [
      [0.35, KP('L', V(0.42, 0.06, 1.74), V(0.3, 0, 1), V(1, 0, 0.5), { hip: V(0.1, 0.02, 0.9), hy: -15, lean: -18 }), 's'],
      [0.25, KP('L', V(0.8, 0, 1.5), V(0.25, 0, 1), V(1, 0, 0.5), { hip: V(0.2, 0.02, 0.9), hy: -10, lean: -8 }), 'o',
       V(0.82, 0, 1.5)]] },
  // 12 ហនុមានហូតព្រះខ័ន — the shin kicks across, level, into the side of the face
  'hanuman-hout': { keys: [
      [0.3, KP('R', V(0.14, -0.4, 0.6), V(0.4, 0.2, -0.9), V(0.6, -0.6, 0.6), { hip: V(0.06, -0.02, 0.88), hy: 60, tw: -20, lean: -4,
               fL: V(-0.04, 0.13, 0) }), 's'],
      [0.3, k12, 'o', shin(k12, 'R', V(0.86, -0.1, 1.54))]] },

  // ---- knees (មេគុនជង្គង់)
  // 5 វាយជង្គង់ខ្លី (ចង្វាយផ្ដៅ) — hold the partner's neck, pull them off their guard with both hands, then drive the knee into the
  // solar plexus or the stomach
  'kneel-khley': nmove(KN('L', V(-0.15, 0.15, 0.55), V(-0.4, 0.1, -1), { hands: false, hip: V(0.08, 0.02, 0.86), hy: 10, lean: 8, ...CLINCH }),
      KN('L', V(0.44, 0.05, 1.08), V(-0.5, 0, -1), { hands: false, hip: V(0.05, 0.02, 0.88), hy: -25, lean: 12, ...CLINCH })),
  // 7 ជង្គង់ស្រួច — step forward (or out to the side), then the knee straight into the solar plexus or the stomach
  sruoch: nmove(KN('L', V(-0.1, 0.2, 0.5), V(-0.3, 0, -1), { hip: V(0.06, 0, 0.86), hy: 30, lean: 6, fR: V(0.36, -0.13, 0) }),
      KN('L', V(0.46, 0.03, 1.08), V(-0.35, 0, -1), { hip: V(0.03, 0.02, 0.9), hy: -30, lean: -10, fR: V(0.36, -0.13, 0) })),
  // 8 ហនុមានទល់មេឃ — the front leg's knee drives straight up
  'hanuman-tol-mek': nmove(KN('R', V(0.3, -0.1, 0.4), V(-0.2, 0, -1), { hip: V(-0.04, 0, 0.8), hy: 40, lean: 14, fL: V(-0.2, 0.15, 0) }),
      KN('R', V(0.5, -0.05, 1.24), V(-0.3, 0, -1), { hip: V(0.08, 0, 0.92), hy: 30, lean: -8, fL: V(-0.12, 0.13, 0) })),
  // 9 ហនុមានវែកពពក — the knee bent, it strikes from the side, from outside in, level
  'hanuman-vaek-popok': nmove(KN('L', V(0.1, 0.55, 1.02), V(-0.6, 0.3, -0.5), { hip: V(0.06, 0.04, 0.88), hy: 0, lean: -4 }),
      KN('L', V(0.55, 0.22, 1.1), V(-0.6, 0.5, -0.6), { hip: V(0.1, 0.02, 0.92), hy: -60, tw: 30, lean: -10 })),
  // 10 ហនុមានច្រានភ្នំ — the knee level, pulled in, then pushed out
  'hanuman-chran-phnum': nmove(KN('R', V(0.12, -0.08, 1.2), V(-0.2, 0, -1), { hip: V(-0.06, 0, 0.88), hy: 30, lean: 4, fL: V(-0.16, 0.14, 0) }),
      KN('R', V(0.46, -0.06, 1.12), V(-0.5, 0, -0.9), { hip: V(0.04, 0, 0.9), hy: 30, lean: -16, fL: V(-0.1, 0.13, 0) })),

  // ---- blocks (មេគុនការពារ): the partner attacks
  // 1 មេផាត់ — slap (parry) with the palm: the front hand meets the punch and pushes it aside
  'me-phat': { keys: [
      [0.3, P(), 's', null, punch(0.3, { z: 1.47 })],
      [0.22, P({ hy: 44, hR: V(0.36, 0, 1.5), eR: V(0, -0.6, -1) }), 'o', V(0.34, 0, 1.5), punch(0.6, -0.02)],
      [0.22, P({ hy: 44, hR: V(0.28, 0.13, 1.47), eR: V(0, -0.6, -1) }), 's', null, punch(0.72, -0.24, 1.47)]] },
  // 2 មេផាត់កែងដៃ — as the punch comes in, step out to the side; the palm pushes the elbow away hard
  'me-phat-kaengdai': { keys: [
      [0.3, P(), 's', null, punch(0.35, { z: 1.47 })],
      [0.25, P({ hip: V(-0.02, -0.16, 0.84), fR: V(0.24, -0.3, 0), fL: V(-0.26, 0, 0), hy: 44, lean: 8,
               hL: V(0.4, 0.15, 1.44), eL: V(0, 0.8, -1), look: V(0.8, 0, 1.5) }), 'o', V(0.42, 0.14, 1.44), punch(0.8)],
      [0.22, P({ hip: V(-0.02, -0.16, 0.84), fR: V(0.24, -0.3, 0), fL: V(-0.26, 0, 0), hy: 44, lean: 8,
               hL: V(0.38, 0.26, 1.44), eL: V(0, 0.8, -1) }), 's', null, punch(0.74, -0.26, 1.45)]] },
  // 3 មេសម — as the punch comes in, step a little and lift both arms, elbows bent, to cover the face
  'me-som': { keys: [
      [0.25, P(), 's', null, punch(0.35, { z: 1.5 })],
      [0.25, P({ hy: 30, lean: 2, hR: V(0.25, -0.06, 1.64), hL: V(0.25, 0.08, 1.65), eR: V(0.3, -0.3, -1),
               eL: V(0.3, 0.3, -1) }), 'o', V(0.31, 0.03, 1.56), punch(0.6, { z: 1.56 })]] },
  // 4 មេលឹប — slip out a little and duck the head under the punching arm, the other hand guarding, ready to hit back
  'me-lib': { keys: [
      [0.25, P(), 's', null, punch(0.35, { z: 1.5 })],
      [0.28, GH(P({ hip: V(0.02, 0.14, 0.7), hy: 30, lean: 28, fL: V(-0.26, 0.3, 0), fR: V(0.24, 0.02, 0),
                  kL: V(1, 0.3, 0), kR: V(1, -0.1, 0) })), 'o', null, punch(0.8)],
      [0.25, GH(P({ hip: V(0.04, 0.14, 0.84), hy: 40, fL: V(-0.26, 0.3, 0), fR: V(0.24, 0.02, 0) })), 's', null, P()]] },
  // 5 មេជ្រោង — as the partner strikes, step, slip a little, and one arm props the striking arm up; the other hand
  // stays in the guard, ready to hit back
  'me-chroang': { keys: [
      [0.3, P(), 's', null, P({ hip: V(-0.06, 0, 0.87), lean: -4, hy: 50, hR: V(-0.02, -0.3, 1.86), eR: V(-0.4, -0.7, 0.5) })],
      [0.25, stepped({ hy: 40, lean: 4, hR: V(0.28, 0.06, 1.8), eR: V(0.3, -1, 0.2), hL: V(0.22, 0.1, 1.42) }), 'o',
       V(0.28, 0, 1.76), P({ hip: V(-0.02, 0, 0.84), lean: 12, hy: 34, tw: -6, hR: V(0.62, -0.04, 1.8), eR: V(0, -0.5, 0.6) })]] },
  // 6 មេបិទជង្គង់ស្រប — as the partner kicks, lift the leg, bend the knee, and bring the elbow down along the knee
  'me-bet-chungkung': { keys: [
      [0.3, P(), 's', null, PK_CH],
      [0.28, EL(KN('R', V(0.22, -0.18, 1), V(-0.15, 0, -1), { hands: false, hip: V(-0.04, -0.02, 0.86), hy: 40,
                   fL: V(-0.2, 0.15, 0), hL: V(0.16, 0.1, 1.46), look: TGT })[0], 'R', V(0.3, -0.22, 1.16), V(-0.15, 0.2, 1))[0],
       'o', V(0.2, -0.27, 1.08), PK_HIT]] },
  // 7 ធាក់ទប់ស្រប — as the partner starts a kick, lift the foot and stop it with a stamp on the partner's knee
  'thak-tob-srab': { keys: [
      [0.3, P(), 's', null, PK_CH2],
      [0.22, KP('R', add(partnerKnee, V(-0.07, 0, -0.03)), V(0.15, 0, 1), V(1, 0, 0.3), { hip: V(0, -0.02, 0.88), hy: 30, lean: -10,
                fL: V(-0.12, 0.12, 0), look: TGT }), 'o', add(partnerKnee, V(-0.03, 0, 0)), PK_CH2],
      [0.22, KP('R', add(partnerKnee, V(-0.02, 0, -0.03)), V(0.15, 0, 1), V(1, 0, 0.3), { hip: V(0.02, -0.02, 0.88), hy: 30, lean: -12,
                fL: V(-0.12, 0.12, 0), look: TGT }), 's', null, P({ hip: V(-0.1, 0, 0.86) })]] },
};
