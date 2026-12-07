/**
 * Which pieces of each hand-built object light up for each part.
 *
 * Those models are one merged mesh. Their builder (scripts/lib/temple.mjs) gives
 * every box or cylinder its own faint tone, so `segments` can find them again
 * without changing the files. Numbers are piece indices, e.g. "0-4 7".
 */
export const PIECES: Record<string, Record<string, string>> = {
  kaom: { mouth: '2', belly: '1', base: '0' },
  changkran: { mouth: '10-14', cradle: '7-9', body: '0-6', pot: '15-22' },
  phteah: { stilts: '0-9', stairs: '33-40', veranda: '10 28-32', roof: '41-58', walls: '11-27' },
  ansom: { wrap: '3 9 14', ties: '4-8 10-13', rice: '15', filling: '16' },
  'roteh-koh': { wheels: '0-61', bed: '62-65', yoke: '66-67' },
  krama: { checkers: '0-22', folds: '23-45' },
  angrut: { 'top-opening': '0', 'bamboo-weave': '1', 'wide-base': '2' },
  tbal: { bowl: '4-8', foot: '0-3', angre: '9-11', bok: '8 10' },
  neangkoal: { phal: '1', handle: '2', beam: '3', nim: '4-7' },
  tbaal: { mortar: '0', pestle: '1', lever: '2-3' },
  kancheu: { 'woven-body': '1-3', 'reinforced-rim': '4-5', 'flat-base': '0 6' },
  kantel: { 'woven-stripes': '0-1 3-4', 'the-roll': '5-9', 'sedge-grass': '2' },
};

export function pieceSet(list: string): Set<number> {
  const set = new Set<number>();
  for (const item of list.split(' ')) {
    const [from, to = from] = item.split('-').map(Number);
    for (let i = from; i <= to; i++) set.add(i);
  }
  return set;
}

/** Piece index of every triangle of a non-indexed, builder-made mesh. */
export function segments(id: string, position: ArrayLike<number>, color: ArrayLike<number>): number[] {
  const out: number[] = [];
  // The fish trap is a single cylinder: top cap, woven side, bottom cap.
  if (id === 'angrut') {
    let top = -Infinity, bottom = Infinity;
    for (let v = 1; v < position.length; v += 3) { top = Math.max(top, position[v]); bottom = Math.min(bottom, position[v]); }
    for (let t = 0; t < position.length; t += 9) {
      const ys = [position[t + 1], position[t + 4], position[t + 7]];
      out.push(ys.every(y => top - y < .001) ? 0 : ys.every(y => y - bottom < .001) ? 2 : 1);
    }
    return out;
  }
  let piece = -1;
  let last: number[] = [];
  for (let t = 0; t < position.length; t += 9) {
    // Undo the builder's height shading to leave the piece's own tone.
    const weathering = id === 'kaom' ? .35 : 1;
    const aged = 1 + (Math.max(.62, Math.min(1.12, .74 + .05 * position[t + 1])) - 1) * weathering;
    const tone = [color[t] / aged, color[t + 1] / aged, color[t + 2] / aged];
    if (piece < 0 || tone.some((c, k) => Math.abs(c - last[k]) > .002)) piece++;
    last = tone;
    out.push(piece);
  }
  return out;
}
