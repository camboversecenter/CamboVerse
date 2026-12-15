import {expect, it} from 'vitest';
import data from '../camboverse-kun-khmer/moves.json';
import {KUN_SETS, moveTimeline} from './kunMoves';
import {solvePose} from './kunBody';

const all = KUN_SETS.flatMap(set => set.moves.map(move => ({set, move, name: `${set.id}/${move.id}`})));

it('has the five sets from git: the guard and 33 moves, with their confirmed names', () => {
  expect(KUN_SETS.map(s => [s.khmer, s.english, s.moves.length - 1])).toEqual([
    ['មេគុនដាល់', 'basic punches', 7], ['មេគុនកែងដៃ', 'elbows', 7], ['មេគុនជើង', 'kicks', 7], ['មេគុនជង្គង់', 'knees', 5], ['មេគុនការពារ', 'blocks', 7],
  ]);
  data.clips.forEach((clip, i) => expect(KUN_SETS[i].moves.map(m => [m.id, m.khmer, m.english, m.book])).toEqual(clip.moves.map(m => [m.id, m.kh, m.en, m.book])));
});

it('keeps the timing of the original clips, strike by strike', () => {
  data.clips.forEach((clip, i) => {
    const hits: number[] = [];
    for (const m of clip.moves) {
      const t = moveTimeline(KUN_SETS[i].id, m.id);
      // moves.json rounds each time to a hundredth, so a difference of two can be off by one
      expect(Math.abs(t.duration - (m.clip_s[1] - m.clip_s[0])), m.id).toBeLessThan(.0151);
      if (m.slow_s !== null) expect(Math.abs(t.slow! - (m.slow_s - m.clip_s[0])), m.id).toBeLessThan(.0151);
      if (m.speed_s !== null) expect(Math.abs(t.speed! - (m.speed_s - m.clip_s[0])), m.id).toBeLessThan(.0151);
      hits.push(...t.hits.map(h => h.time + m.clip_s[0]));
    }
    expect(hits).toHaveLength(clip.hits_s.length);
    hits.forEach((h, n) => expect(Math.abs(h - clip.hits_s[n])).toBeLessThan(.0151));
  });
});

it('never stretches a limb, for the fighter or the attacking partner', () => {
  const bones = [['sho', 'elb', .29], ['elb', 'wri', .27], ['hip', 'knee', .44], ['knee', 'ank', .44]] as const;
  for (const {set, move, name} of all) {
    const line = moveTimeline(set.id, move.id);
    for (let t = 0; t <= line.duration; t += 1 / 30) for (const pose of [line.fighter(t), line.partner(t)]) {
      const j = solvePose(pose);
      for (const side of ['L', 'R'] as const) for (const [a, b, length] of bones)
        expect(Math.abs(j[`${a}${side}`].distanceTo(j[`${b}${side}`]) - length), `${name} ${a}${side} at ${t.toFixed(2)}s`).toBeLessThan(.002);
    }
  }
});

it('lands every strike and block where the light shows', () => {
  for (const {set, move, name} of all) {
    const line = moveTimeline(set.id, move.id);
    for (const {time, at} of line.hits) {
      const j = solvePose(line.fighter(time));
      const near = (['L', 'R'] as const).flatMap(s => ([['wri', 'fist'], ['elb', 'wri'], ['knee', 'ank'], ['heel', 'toe']] as const).map(([a, b]) => {
        const from = j[`${a}${s}`], along = j[`${b}${s}`].clone().sub(from);
        return from.clone().addScaledVector(along, Math.min(1, Math.max(0, at.clone().sub(from).dot(along) / along.lengthSq()))).distanceTo(at);
      }));
      // A limb's thickness; the knee-and-elbow block shows its light between the two, 15 cm from either bone.
      expect(Math.min(...near), name).toBeLessThan(.16);
    }
  }
});

it('starts and ends each move in the guard, so it can repeat without a jump', () => {
  for (const {set, move, name} of all) {
    const line = moveTimeline(set.id, move.id), a = solvePose(line.fighter(0)), b = solvePose(line.fighter(line.duration));
    for (const key of ['hips', 'fistL', 'fistR', 'ankL', 'ankR', 'head'] as const) expect(a[key].distanceTo(b[key]), `${name} ${key}`).toBeLessThan(.001);
  }
});
