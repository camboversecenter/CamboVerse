import { Vector3 } from 'three';

/**
 * The learning mannequin of camboverse-kun-khmer/build/kun.py (Apache-2.0), ported line for line so the app shows the
 * same poses as the team's clips. The fighter faces +x, y is the fighter's LEFT, z is up; metres, the ground at 0.
 */
export const V = (x: number, y: number, z: number) => new Vector3(x, y, z);
const rad = Math.PI / 180;
export const rotZ = (deg: number, v: Vector3) => {
  const c = Math.cos(deg * rad), s = Math.sin(deg * rad);
  return V(c * v.x - s * v.y, s * v.x + c * v.y, v.z);
};
export const fwd = (deg: number) => rotZ(deg, V(1, 0, 0));
export const left = (deg: number) => rotZ(deg, V(0, 1, 0));
export const add = (...vs: Vector3[]) => vs.reduce((sum, v) => sum.add(v), V(0, 0, 0));
export const sub = (a: Vector3, b: Vector3) => a.clone().sub(b);
export const mul = (v: Vector3, k: number) => v.clone().multiplyScalar(k);
export const unit = (v: Vector3) => v.clone().normalize();

// a 1.70 m body
const HIP_W = .10, SPINE = .47, SH_W = .19, NECK = .09;
export const HEAD_R = .105, UPPER_ARM = .29, FOREARM = .27, THIGH = .44, SHIN = .44, ANKLE = .07, FIST = .05;

export type Side = 'L' | 'R';
/** One body position. Angles in degrees; a null pole or foot direction means "knee forward" and "flat foot". */
export interface Pose {
  hip: Vector3;
  /** pelvis turn, extra shoulder turn, forward lean */
  hy: number; tw: number; lean: number;
  /** feet: x, y, lift */
  fL: Vector3; fR: Vector3;
  /** fist centres and elbow directions */
  hL: Vector3; hR: Vector3; eL: Vector3; eR: Vector3;
  /** knee directions and where a lifted foot points */
  kL: Vector3 | null; kR: Vector3 | null; dL: Vector3 | null; dR: Vector3 | null;
  look: Vector3;
}

type Joint = 'hips' | 'chest' | 'neck' | 'head' | 'look' | `${'hip' | 'sho' | 'knee' | 'ank' | 'toe' | 'heel' | 'elb' | 'wri' | 'fist'}${Side}`;
export type Joints = Record<Joint, Vector3>;

function ik2(a: Vector3, target: Vector3, l1: number, l2: number, pole: Vector3): [Vector3, Vector3] {
  const d = sub(target, a), n = Math.max(.05, Math.min(d.length(), l1 + l2 - 1e-4)), u = unit(d);
  const x = (l1 * l1 + n * n - l2 * l2) / (2 * n), h = Math.sqrt(Math.max(l1 * l1 - x * x, 0));
  let p = sub(pole, mul(u, pole.dot(u)));
  if (p.length() < 1e-6) p = sub(V(0, 0, -1), mul(u, -u.z));
  return [add(a, mul(u, x), mul(unit(p), h)), add(a, mul(u, n))];
}

/** Where every joint is for a pose. */
export function solvePose(p: Pose): Joints {
  const J = {} as Joints, { hip: H, hy } = p, sy = hy + p.tw;
  J.hips = H;
  J.hipL = add(H, mul(left(hy), HIP_W)); J.hipR = sub(H, mul(left(hy), HIP_W));
  const lean = p.lean * rad, up = unit(add(mul(fwd(sy), Math.sin(lean)), V(0, 0, Math.cos(lean))));
  J.chest = add(H, mul(up, SPINE));
  J.shoL = add(J.chest, mul(left(sy), SH_W), mul(up, -.03)); J.shoR = add(J.chest, mul(left(sy), -SH_W), mul(up, -.03));
  J.neck = add(J.chest, mul(up, .02));
  let look = unit(sub(p.look, J.neck));
  const level = Math.hypot(look.x, look.y);
  if (level > 1e-6) { // the neck turns at most 100° from the shoulders: in a spin, look over the shoulder
    const turn = ((Math.atan2(look.y, look.x) / rad - sy + 180) % 360 + 360) % 360 - 180;
    if (Math.abs(turn) > 100) { const c = mul(fwd(sy + Math.sign(turn) * 100), level); look = unit(V(c.x, c.y, look.z)); }
  }
  J.look = look;
  J.head = add(J.neck, mul(unit(add(mul(up, .9), mul(look, .25))), NECK + HEAD_R * .9));
  for (const [s, sign] of [['L', 1], ['R', -1]] as const) {
    const f = p[`f${s}`], ankle = V(f.x, f.y, ANKLE + f.z);
    [J[`knee${s}`], J[`ank${s}`]] = ik2(J[`hip${s}`], ankle, THIGH, SHIN, p[`k${s}`] ?? add(fwd(hy), mul(left(hy), .18 * sign)));
    const d = p[`d${s}`];
    if (!d) {
      const flat = fwd(hy - sign * 25);
      J[`toe${s}`] = add(V(ankle.x, ankle.y, f.z + .03), mul(flat, .17)); J[`heel${s}`] = add(V(ankle.x, ankle.y, f.z + .035), mul(flat, -.05));
    } else {
      J[`toe${s}`] = add(J[`ank${s}`], mul(unit(d), .16)); J[`heel${s}`] = add(J[`ank${s}`], mul(unit(d), -.06));
    }
    const hand = p[`h${s}`], shoulder = J[`sho${s}`], wrist = sub(hand, mul(unit(sub(hand, shoulder)), FIST));
    [J[`elb${s}`], J[`wri${s}`]] = ik2(shoulder, wrist, UPPER_ARM, FOREARM, p[`e${s}`]);
    J[`fist${s}`] = add(J[`wri${s}`], mul(unit(sub(J[`wri${s}`], J[`elb${s}`])), FIST));
  }
  return J;
}
