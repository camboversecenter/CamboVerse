/**
 * Where yantras can go in Try on, and how a design of several yantras is kept.
 *
 * Coordinates are the body file's (public/sakyant/3d/body-*.glb): feet at
 * y −0.818, head top 0.911, the back faces −z, and the body's LEFT side is +x
 * ("left" always means the wearer's left, as a tattoo master would say it).
 * Each slot casts a ray at the skin from `from` along `dir`; the drawing is laid
 * where it hits, `width` metres across, its top towards `up` (default +y).
 *
 * Which yantra may go where is NOT settled: this is a size and placement
 * preview, to be checked with the CamboVerse Center / a tattoo master.
 */
export type Area = "back" | "chest" | "larm" | "rarm";
type V3 = readonly [number, number, number];

export interface Slot {
  id: string;
  area: Area;
  label: string;
  from: V3;
  dir: V3;
  up?: V3;
  width: number;
  /** Shown with the raised 3D ink built for the upper back, not a printed drawing. */
  ink3d?: boolean;
}

/** One choice in the placement panel: a single slot, or an arm part that holds 1, 2 or 3. */
export interface Spot {
  id: string;
  area: Area;
  label: string;
  /** Present on arm parts: the slots for each count. */
  layouts?: Readonly<Record<Count, readonly Slot[]>>;
  slot?: Slot;
}
export type Count = 1 | 2 | 3;

export const AREAS: readonly { id: Area; label: string }[] = [
  { id: "back", label: "Back" },
  { id: "chest", label: "Chest" },
  { id: "larm", label: "Left arm" },
  { id: "rarm", label: "Right arm" },
];

const single = (s: Slot): Spot => ({ id: s.id, area: s.area, label: s.label, slot: s });

// The upper-back yantra covers x ±0.11, y 0.33–0.56: the other back spots sit clear of it.
const BACK: Spot[] = [
  single({ id: "back-upper", area: "back", label: "Upper back", from: [0, 0.44, -1], dir: [0, 0, 1], width: 0.225, ink3d: true }),
  single({ id: "back-lower", area: "back", label: "Lower back", from: [0, 0.255, -1], dir: [0, 0, 1], width: 0.12 }),
  single({ id: "back-left", area: "back", label: "Left shoulder blade", from: [0.14, 0.52, -1], dir: [0, 0, 1], width: 0.07 }),
  single({ id: "back-right", area: "back", label: "Right shoulder blade", from: [-0.14, 0.52, -1], dir: [0, 0, 1], width: 0.07 }),
  single({ id: "back-nape", area: "back", label: "Nape", from: [0, 0.655, -1], dir: [0, 0, 1], width: 0.075 }),
];

// The upper-chest yantra covers x ±0.085, y 0.385–0.555: left and right chest sit beside it.
const CHEST: Spot[] = [
  single({ id: "chest-upper", area: "chest", label: "Upper chest", from: [0, 0.47, 1], dir: [0, 0, -1], width: 0.17 }),
  single({ id: "chest-lower", area: "chest", label: "Stomach", from: [0, 0.28, 1], dir: [0, 0, -1], width: 0.13 }),
  single({ id: "chest-left", area: "chest", label: "Left chest", from: [0.13, 0.47, 1], dir: [0, 0, -1], width: 0.065 }),
  single({ id: "chest-right", area: "chest", label: "Right chest", from: [-0.13, 0.47, 1], dir: [0, 0, -1], width: 0.065 }),
];

/** The upper arm hangs straight down: slots stack from the shoulder (y 0.5) to the elbow (y 0.3). */
const UPPER: Record<Count, readonly { y: number; z: number; w: number }[]> = {
  1: [{ y: 0.40, z: 0.015, w: 0.075 }],
  2: [{ y: 0.45, z: 0.01, w: 0.062 }, { y: 0.35, z: 0.02, w: 0.062 }],
  3: [{ y: 0.47, z: 0.01, w: 0.052 }, { y: 0.40, z: 0.015, w: 0.052 }, { y: 0.33, z: 0.03, w: 0.052 }],
};
/** The forearm's centre line slopes forward at 45° from the elbow (y 0.25, z 0.055) to the wrist (y 0.12, z 0.185). */
const ELBOW = { y: 0.25, z: 0.055 }, WRIST = { y: 0.12, z: 0.185 };
const FORE: Record<Count, readonly { t: number; w: number }[]> = {
  1: [{ t: 0.5, w: 0.062 }],
  2: [{ t: 0.28, w: 0.05 }, { t: 0.72, w: 0.05 }],
  3: [{ t: 0.15, w: 0.042 }, { t: 0.5, w: 0.042 }, { t: 0.85, w: 0.042 }],
};
const FORE_UP: V3 = [0, 0.707, -0.707]; // along the forearm, towards the elbow

function armSpots(area: "larm" | "rarm"): Spot[] {
  const s = area === "larm" ? 1 : -1;
  const side = area === "larm" ? "Left" : "Right";
  const counts: Count[] = [1, 2, 3];
  const upper = Object.fromEntries(counts.map((c) => [c, UPPER[c].map((p, i): Slot => ({
    id: `${area}-upper-${c}-${i + 1}`, area, label: `${side} upper arm${c > 1 ? ` ${i + 1}/${c}` : ""}`,
    from: [s, p.y, p.z], dir: [-s, 0, 0], width: p.w,
  }))])) as Record<Count, Slot[]>;
  const fore = Object.fromEntries(counts.map((c) => [c, FORE[c].map((p, i): Slot => ({
    id: `${area}-fore-${c}-${i + 1}`, area, label: `${side} forearm${c > 1 ? ` ${i + 1}/${c}` : ""}`,
    from: [s, ELBOW.y + (WRIST.y - ELBOW.y) * p.t, ELBOW.z + (WRIST.z - ELBOW.z) * p.t], dir: [-s, 0, 0], up: FORE_UP, width: p.w,
  }))])) as Record<Count, Slot[]>;
  return [
    { id: `${area}-upper`, area, label: "Upper arm", layouts: upper },
    { id: `${area}-fore`, area, label: "Forearm", layouts: fore },
  ];
}

export const SPOTS: readonly Spot[] = [...BACK, ...CHEST, ...armSpots("larm"), ...armSpots("rarm")];

export const SLOTS: ReadonlyMap<string, Slot> = new Map(
  SPOTS.flatMap((sp) => (sp.slot ? [sp.slot] : Object.values(sp.layouts!).flat())).map((s) => [s.id, s]),
);

/** The design so far: slot id → yantra number. */
export type Design = Readonly<Record<string, number>>;

export const spotOfSlot = (slotId: string): Spot =>
  SPOTS.find((sp) => sp.slot?.id === slotId || (sp.layouts && Object.values(sp.layouts).some((l) => l.some((s) => s.id === slotId))))!;

/** How many yantras an arm part holds right now (from the design; 1 when empty). */
export function countOf(design: Design, spot: Spot): Count {
  if (!spot.layouts) return 1;
  for (const c of [3, 2, 1] as Count[]) if (spot.layouts[c].some((s) => s.id in design)) return c;
  return 1;
}

/**
 * Change an arm part to hold `count` yantras: the yantras already there move to
 * the new slots in order, and any new slot gets `fill`.
 */
export function relayout(design: Design, spot: Spot, count: Count, fill: number): Design {
  if (!spot.layouts) return design;
  const old = (Object.values(spot.layouts).flat() as Slot[]).filter((s) => s.id in design);
  const kept = old.map((s) => design[s.id]);
  const next: Record<string, number> = { ...design };
  for (const s of old) delete next[s.id];
  spot.layouts[count].forEach((s, i) => { next[s.id] = kept[i] ?? fill; });
  return next;
}

/** Camera for each area: which side to look from, and how close. */
export const AREA_CAMERA: Readonly<Record<Area, { dir: V3; dist: number; x: number }>> = {
  back: { dir: [0, 0, -1], dist: 1.45, x: 0 },
  chest: { dir: [0, 0, 1], dist: 1.45, x: 0 },
  larm: { dir: [1, 0, 0], dist: 0.95, x: 0.2 },
  rarm: { dir: [-1, 0, 0], dist: 0.95, x: -0.2 },
};
