import { Vector3 } from 'three';
import data from '../camboverse-kun-khmer/moves.json';
import { add, fwd, left, mul, V, type Pose } from './kunBody';
import { KUN_POSES, P } from './kunMovePoses';

/** Names, book pages and the partner's place come straight from the team's moves.json, so there is one copy to correct. */
export interface LearnMove { id: string; khmer: string; english: string; book: string; partner: number[] }
export interface LearnSet { id: string; khmer: string; english: string; moves: LearnMove[] }

export const KUN_SETS: LearnSet[] = data.clips.map(clip => {
  const [khmer, ...english] = clip.title.split(' ');
  return {
    id: clip.id.split('-')[1], khmer, english: english.join(' '),
    moves: clip.moves.map(m => ({ id: m.id, khmer: m.kh, english: m.en, book: m.book, partner: m.partner })),
  };
});
export const KUN_MOVE_COUNT = KUN_SETS.reduce((n, set) => n + set.moves.length - 1, 0); // the guard opens every set

interface Frame { time: number; pose: Pose; ease: 's' | 'o' }
export interface MoveTimeline {
  duration: number;
  /** when the slow and the full-speed showing begin; null for the guard, which is held */
  slow: number | null; speed: number | null;
  hits: { time: number; at: Vector3 }[];
  fighter: (time: number) => Pose;
  /** the partner's pose in its own frame; only the blocks set moves it */
  partner: (time: number) => Pose;
}

const SLOW = 2.6, BACK = .45, REST = .45, TITLE = .8;

/** A move as the clips show it: hold the guard, slowly once, then at full speed. */
export function moveTimeline(setId: string, moveId: string): MoveTimeline {
  if (!KUN_SETS.find(s => s.id === setId)?.moves.some(m => m.id === moveId)) throw new Error(`No Kun Khmer move ${setId}/${moveId}`);
  const move = KUN_POSES[moveId];
  const fighter: Frame[] = [{ time: 0, pose: P(), ease: 's' }], partner: Frame[] = [{ time: 0, pose: P(), ease: 's' }];
  const hits: MoveTimeline['hits'] = [];
  let t = 0, slow: number | null = null, speed: number | null = null;
  const key = (pose: Pose, ease: 's' | 'o' = 's', other = P()) => { fighter.push({ time: t, pose, ease }); partner.push({ time: t, pose: other, ease }); };
  if (move.once) for (const [seconds, pose, ease] of move.keys) { t += seconds; key(pose, ease); }
  else {
    t += TITLE; key(P());
    const spin = move.spin ?? 0, home = P({ hy: P().hy + spin });
    for (const k of [SLOW, 1]) {
      if (k === SLOW) slow = t; else speed = t;
      for (const [seconds, pose, ease, hit, other] of move.keys) { t += seconds * k; key(pose, ease, other); if (hit) hits.push({ time: t, at: hit }); }
      t += .35 * k; key(fighter.at(-1)!.pose, 's', partner.at(-1)!.pose);
      t += BACK * k * (spin ? 1.6 : 1); key(home);
      t += REST; key(home);
      if (spin) fighter.push({ time: t + 1e-4, pose: P(), ease: 's' }); // one full turn on is the same stance
    }
  }
  return { duration: t, slow, speed, hits, fighter: time => poseAt(fighter, time), partner: time => poseAt(partner, time) };
}

const POLES = ['kL', 'kR', 'dL', 'dR'] as const;
/** The default knee or flat-foot direction, for blending into and out of a kick. */
function defaultPole(p: Pose, k: typeof POLES[number]) {
  const sign = k[1] === 'L' ? 1 : -1;
  return k[0] === 'k' ? add(fwd(p.hy), mul(left(p.hy), .18 * sign)) : add(fwd(p.hy - sign * 25), V(0, 0, -.25));
}
function poseAt(frames: Frame[], time: number): Pose {
  const i = frames.findIndex((f, n) => n > 0 && time <= f.time);
  if (i < 0) return frames.at(-1)!.pose;
  const from = frames[i - 1], to = frames[i], a = { ...from.pose }, b = { ...to.pose };
  const linear = Math.max(0, Math.min(1, (time - from.time) / Math.max(to.time - from.time, 1e-6)));
  const u = to.ease === 'o' ? 1 - (1 - linear) ** 3 : linear * linear * (3 - 2 * linear);
  for (const k of POLES) { if (a[k] && !b[k]) b[k] = defaultPole(b, k); else if (!a[k] && b[k]) a[k] = defaultPole(a, k); }
  const out = {} as Record<keyof Pose, unknown>;
  for (const k of Object.keys(a) as (keyof Pose)[]) {
    const x = a[k], y = b[k];
    out[k] = x instanceof Vector3 ? x.clone().lerp(y as Vector3, u) : typeof x === 'number' ? x + ((y as number) - x) * u : x;
  }
  return out as Pose;
}
