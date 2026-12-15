export type VillageMode = 'normal' | 'ultra';
export type HouseType = 'rong-deung' | 'koh-dach' | 'koh-dach-2' | 'rong-daol' | 'pet' | 'keng' | 'rong' | 'khmer';
export type AssetName = `house-${HouseType}` | 'fence' | 'jar' | 'bench' | 'basket' | 'palm' | 'tree' | 'hall' | 'stupa' | 'buffalo' | 'road' | 'plot' | 'pond' | 'paddy';
/** scale: uniform, or per axis (used to stretch a yard plot to its house). */
export type Placement = { position: [number, number, number]; rotation?: number; scale?: number | [number, number, number] };
type XZ = [number, number];
type Rect = { x0: number; x1: number; z0: number; z1: number };

/**
 * The eight houses of camboverse-houses/ (village versions built by scripts/build-village-houses.mjs).
 * House-local metres, three.js axes: x = east along the house, z = south. bounds = the model's extent with roof
 * and stair; wall = distance from the origin to the wall the stair climbs; stairs = where along that wall
 * (x for a south stair, z for a west one); under = a gap between posts, for things kept under the house.
 */
type HouseSpec = { bounds: [number, number, number, number]; floor: number; side: 'W' | 'S'; wall: number; stairs: number[]; under: XZ };
export const HOUSE_SPECS: Record<HouseType, HouseSpec> = {
  'rong-deung': { bounds: [-7.45, 6.08, -3.65, 3.65], floor: 2.10, side: 'W', wall: 4.75, stairs: [0.62], under: [1.28, 1.38] },
  'koh-dach': { bounds: [-7.24, 9.77, -3.29, 5.20], floor: 2.65, side: 'W', wall: 4.80, stairs: [0.68], under: [1.30, -1.30] },
  'koh-dach-2': { bounds: [-7.95, 6.21, -3.58, 3.58], floor: 2.30, side: 'W', wall: 4.975, stairs: [1.92], under: [1.45, -1.35] },
  'rong-daol': { bounds: [-5.84, 5.43, -3.60, 5.40], floor: 2.30, side: 'S', wall: 2.70, stairs: [-3.6, 3.6], under: [1.20, -1.35] },
  pet: { bounds: [-5.74, 5.74, -3.64, 5.30], floor: 2.10, side: 'S', wall: 2.70, stairs: [0], under: [1.20, -1.35] },
  keng: { bounds: [-5.84, 5.84, -3.74, 5.40], floor: 2.30, side: 'S', wall: 2.70, stairs: [-3.6], under: [1.20, -1.35] },
  rong: { bounds: [-4.93, 4.93, -3.40, 4.90], floor: 2.00, side: 'S', wall: 2.40, stairs: [-3.3], under: [1.10, -1.20] },
  khmer: { bounds: [-3.78, 3.78, -3.10, 4.70], floor: 2.00, side: 'S', wall: 2.20, stairs: [0], under: [0, -1.10] },
};
export const HOUSE_TYPES = Object.keys(HOUSE_SPECS) as HouseType[];
export const ASSETS: AssetName[] = [...HOUSE_TYPES.map(t => `house-${t}` as const), 'fence', 'jar', 'bench', 'basket', 'palm', 'tree', 'hall', 'stupa', 'buffalo', 'road', 'plot', 'pond', 'paddy'];

// ---------------------------------------------------------------- the road and the rows of houses
export const ROAD_HALF = 2.12;           // the road asset is 4.24 m wide
export const ROAD_END = 33;              // main road runs x = -33 … 33 along z = 0
export const LANE = { x: 0, z0: -2.5, z1: -27.5 };   // lane north to the wat
const SETBACK = 5;                       // road centre → foot of the stair: leaves a small front yard
const YARD = { side: 2, back: 3, front: ROAD_HALF + 0.2 };
// One house of each type. The grander raised-gable houses (រោងឌឿង) flank the lane to the wat.
const NORTH: [HouseType, number][] = [['keng', -24], ['rong-deung', -9], ['koh-dach', 8], ['pet', 24.5]];
const SOUTH: [HouseType, number][] = [['rong', -24], ['koh-dach-2', -10], ['rong-daol', 4.5], ['khmer', 19.7]];

export function local(h: Placement, x: number, z: number): Placement {
  const a = h.rotation ?? 0;
  return { position: [h.position[0] + x * Math.cos(a) + z * Math.sin(a), 0, h.position[2] - x * Math.sin(a) + z * Math.cos(a)], rotation: a };
}
const xz = (p: Placement): XZ => [p.position[0], p.position[2]];

export type VillageHouse = {
  type: HouseType; placement: Placement; floor: number;
  footprint: Rect; plot: Rect;
  stairFeet: XZ[]; lamp: [number, number, number]; yard: XZ; north: boolean;
};

function placeHouse(type: HouseType, x: number, north: boolean): VillageHouse {
  const s = HOUSE_SPECS[type];
  const [minX, maxX, minZ, maxZ] = s.bounds;
  // Turn the house so its stair faces the road.
  const rotation = s.side === 'S' ? (north ? 0 : Math.PI) : (north ? Math.PI / 2 : -Math.PI / 2);
  const front = s.side === 'S' ? maxZ : -minX;
  const placement: Placement = { position: [x, 0, north ? -(SETBACK + front) : SETBACK + front], rotation };
  // (along the stair wall, out from it) → house-local → world
  const at = (along: number, out: number) => xz(s.side === 'S' ? local(placement, along, s.wall + out) : local(placement, -(s.wall + out), along));
  const corners = [[minX, minZ], [minX, maxZ], [maxX, minZ], [maxX, maxZ]].map(([cx, cz]) => xz(local(placement, cx, cz)));
  const r = (v: number) => Math.round(v * 100) / 100;
  const footprint: Rect = {
    x0: r(Math.min(...corners.map(c => c[0]))), x1: r(Math.max(...corners.map(c => c[0]))),
    z0: r(Math.min(...corners.map(c => c[1]))), z1: r(Math.max(...corners.map(c => c[1]))),
  };
  const plot: Rect = north
    ? { x0: footprint.x0 - YARD.side, x1: footprint.x1 + YARD.side, z0: footprint.z0 - YARD.back, z1: -YARD.front }
    : { x0: footprint.x0 - YARD.side, x1: footprint.x1 + YARD.side, z0: YARD.front, z1: footprint.z1 + YARD.back };
  const lamp = at(s.stairs[0] + 0.9, 0.12);
  return {
    type, placement, floor: s.floor, footprint, plot, north,
    stairFeet: s.stairs.map(a => at(a, 2.3)),
    lamp: [lamp[0], s.floor + 1.7, lamp[1]],
    yard: at(s.stairs[0] - 2.6, 0.9),
  };
}

export const villageHouses: VillageHouse[] = [
  ...NORTH.map(([t, x]) => placeHouse(t, x, true)),
  ...SOUTH.map(([t, x]) => placeHouse(t, x, false)),
];
export const houses: Placement[] = villageHouses.map(h => h.placement);

/**
 * The house visitors go into: the second Koh Dach house, the one with an open entry porch (រានហាល) in its
 * south-west bay (measured survey: porch x -4.975 … -2.825, z 0 … 2.7 in house-local metres; a double door at
 * z 1.36 leads east into the hall, x -2.825 … 4.975, z -2.7 … 2.7).
 */
export const VISIT_HOUSE = villageHouses.find(h => h.type === 'koh-dach-2')!;
/** House-local (x, height above the floor, z) → world. */
export function inVisitHouse(x: number, up: number, z: number): [number, number, number] {
  const p = local(VISIT_HOUSE.placement, x, z);
  return [p.position[0], VISIT_HOUSE.floor + up, p.position[2]];
}

// ---------------------------------------------------------------- the wat, fields and pond
// The hall and stupa assets were sized beside the old, smaller houses: scaled so the hall stands above the homes.
export const WAT = { hall: [0, 0, -34] as [number, number, number], stupa: [8, 0, -34] as [number, number, number], scale: 1.6 };
export const PADDIES: XZ[] = [[-27, 30], [-18.5, 30], [-10, 30]];
export const POND: XZ = [18, 27];
/** Buffalo graze on a loop between the southern yards and the rice fields. */
export const BUFFALO_LOOP = { x: -18.5, z: 24.3, rx: 3.2, rz: 1.05 };

export const placements = Object.fromEntries(ASSETS.map(a => [a, [] as Placement[]])) as Record<AssetName, Placement[]>;
for (const h of villageHouses) placements[`house-${h.type}`].push(h.placement);

placements.road = [
  ...Array.from({ length: ROAD_END * 2 }, (_, i): Placement => ({ position: [i - ROAD_END + 0.5, 0, 0] })),
  ...Array.from({ length: LANE.z0 - LANE.z1 }, (_, i): Placement => ({ position: [LANE.x, 0.01, LANE.z0 - 0.5 - i], rotation: Math.PI / 2 })),
];
placements.hall = [{ position: WAT.hall, scale: WAT.scale }];
placements.stupa = [{ position: WAT.stupa, scale: WAT.scale }];
placements.pond = [{ position: [POND[0], 0, POND[1]] }];
placements.paddy = PADDIES.map(([x, z]) => ({ position: [x, 0, z] }));
// The moving herd lives in VillageLife; keep the archived static asset reusable.
placements.buffalo = [];

// The plot asset is 7.1 × 8.8 m, z -2.85 … 5.95 with its open side to +z: stretch it to each yard.
const PLOT_ASSET = { w: 7.1, d: 8.8, zMin: -2.85, zMax: 5.95 };
for (const { plot, north } of villageHouses) {
  const sx = (plot.x1 - plot.x0) / PLOT_ASSET.w, sz = (plot.z1 - plot.z0) / PLOT_ASSET.d;
  placements.plot.push({
    position: [(plot.x0 + plot.x1) / 2, 0, north ? plot.z0 - PLOT_ASSET.zMin * sz : plot.z0 + PLOT_ASSET.zMax * sz],
    rotation: north ? 0 : Math.PI, scale: [sx, 1, sz],
  });
}

// Fences: sides and back of each yard, and the road side with a gate in front of each stair.
const FENCE = 2.1;
function fenceLine(a: XZ, b: XZ, gates: XZ[] = []) {
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const n = Math.ceil(len / FENCE), step = len / n;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n;
    const p: XZ = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    if (gates.some(g => Math.hypot(g[0] - p[0], g[1] - p[1]) < 1.9)) continue;
    placements.fence.push({ position: [p[0], 0, p[1]], rotation: a[1] === b[1] ? 0 : Math.PI / 2, scale: step / FENCE });
  }
}
for (const h of villageHouses) {
  const { x0, x1, z0, z1 } = h.plot;
  const road = h.north ? z1 : z0, back = h.north ? z0 : z1;
  fenceLine([x0, z0], [x0, z1]);
  fenceLine([x1, z0], [x1, z1]);
  fenceLine([x0, back], [x1, back]);
  fenceLine([x0, road], [x1, road], h.stairFeet.map(([x]) => [x, road]));
}

// Each household: water jars by the stair (to wash before going up), a bench and basket under the house.
for (const h of villageHouses) {
  const s = HOUSE_SPECS[h.type];
  const at = (along: number, out: number) => s.side === 'S' ? local(h.placement, along, s.wall + out) : local(h.placement, -(s.wall + out), along);
  const a = s.stairs[0], side = s.stairs.length > 1 ? -1 : 1;   // two stairs: jars on the outer side of the first
  placements.jar.push(at(a + side * 1.15, 1.2), at(a + side * 1.15, 2.0));
  placements.bench.push(local(h.placement, ...s.under));
  placements.basket.push(local(h.placement, s.under[0] + 1.0, s.under[1] + 0.2));
  // A shade tree behind the house and a palm in a front corner of the yard.
  const back = h.north ? h.plot.z0 + 1.4 : h.plot.z1 - 1.4;
  const front = h.north ? h.plot.z1 - 1.1 : h.plot.z0 + 1.1;
  const i = placements.tree.length;
  placements.tree.push({ position: [i % 2 ? h.plot.x1 - 1.6 : h.plot.x0 + 1.6, 0, back], scale: 0.62 + (i % 3) * 0.06 });
  placements.palm.push({ position: [i % 2 ? h.plot.x0 + 1.0 : h.plot.x1 - 1.0, 0, front], scale: 0.72 + (i % 2) * 0.1 });
}
// Palms along the road in the gaps between yards, and at each end of the rows.
for (const north of [true, false]) {
  const plots = villageHouses.filter(h => h.north === north).map(h => h.plot).sort((p, q) => p.x0 - q.x0);
  const z = north ? -(YARD.front + 0.9) : YARD.front + 0.9;
  const xs = [plots[0].x0 - 1.2, ...plots.slice(1).map((p, k) => (plots[k].x1 + p.x0) / 2), plots[plots.length - 1].x1 + 1.2];
  for (const x of xs) if (Math.abs(x - LANE.x) > ROAD_HALF + 1) placements.palm.push({ position: [x, 0, z], scale: 0.74 });
}
// The edge of the village: palms and broadleaf trees on every side, clear of the wat, fields and pond.
placements.palm.push(...([[-30, -29], [-22, -31], [-14, -28], [14, -30], [22, -28], [30, -31],
  [-37, -8], [-38, 6], [37, -6], [38, 8], [-34, 24], [-2, 26], [4, 23], [30, 22]] as XZ[]).map(([x, z]) => ({ position: [x, 0, z] as [number, number, number] })));
placements.tree.push(...([[-26, -36], [-10, -38], [11, -38], [26, -36], [-3, -41], [7, -42],
  [-41, -18], [-41, 16], [41, -20], [41, 18], [28, 34], [-34, 37], [0, 36], [-20, 40]] as XZ[]).map(([x, z]) => ({ position: [x, 0, z] as [number, number, number] })));

export function detectVillageMode(): VillageMode {
  const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 4;
  return navigator.hardwareConcurrency <= 4 || memory <= 3 || Math.min(screen.width, screen.height) < 500 ? 'normal' : 'ultra';
}
