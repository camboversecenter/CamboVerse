import { describe, expect, it } from 'vitest';
import { BUFFALO_LOOP, HOUSE_TYPES, LANE, PADDIES, POND, ROAD_END, ROAD_HALF, WAT, placements, villageHouses } from './layout';

type Rect = { x0: number; x1: number; z0: number; z1: number };
const overlaps = (a: Rect, b: Rect) => a.x0 < b.x1 && b.x0 < a.x1 && a.z0 < b.z1 && b.z0 < a.z1;
const box = (x: number, z: number, hx: number, hz: number): Rect => ({ x0: x - hx, x1: x + hx, z0: z - hz, z1: z + hz });
const inside = (r: Rect, x: number, z: number) => x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1;

// Measured extents of the other village assets (public/models/village/*-normal.glb).
const ROAD: Rect = { x0: -ROAD_END, x1: ROAD_END, z0: -ROAD_HALF, z1: ROAD_HALF };
const LANE_RECT: Rect = { x0: LANE.x - ROAD_HALF, x1: LANE.x + ROAD_HALF, z0: LANE.z1, z1: LANE.z0 };
const HALL: Rect = { x0: WAT.hall[0] - 3.1 * WAT.scale, x1: WAT.hall[0] + 3.1 * WAT.scale, z0: WAT.hall[2] - 3.5 * WAT.scale, z1: WAT.hall[2] + 3.76 * WAT.scale };
const STUPA = box(WAT.stupa[0], WAT.stupa[2], WAT.scale, WAT.scale);
const POND_RECT = box(POND[0], POND[1], 6.21, 4.6);
const PADDY_RECTS = PADDIES.map(([x, z]) => box(x, z, 4.15, 3.65));
const BUFFALO = box(BUFFALO_LOOP.x, BUFFALO_LOOP.z, BUFFALO_LOOP.rx + 1, BUFFALO_LOOP.rz + 1);
const LANDMARKS: [string, Rect][] = [['road', ROAD], ['lane', LANE_RECT], ['hall', HALL], ['stupa', STUPA], ['pond', POND_RECT],
  ...PADDY_RECTS.map((r, i): [string, Rect] => [`paddy ${i}`, r]), ['buffalo loop', BUFFALO]];

describe('village layout', () => {
  it('has each of the eight houses once', () => {
    expect(villageHouses.map(h => h.type).sort()).toEqual([...HOUSE_TYPES].sort());
  });

  it('keeps yards apart, and off the road, lane, wat, fields and pond', () => {
    for (const [i, a] of villageHouses.entries()) {
      for (const b of villageHouses.slice(i + 1)) expect(overlaps(a.plot, b.plot), `${a.type} / ${b.type}`).toBe(false);
      for (const [name, r] of LANDMARKS) expect(overlaps(a.plot, r), `${a.type} yard / ${name}`).toBe(false);
    }
  });

  it('keeps every house inside its own yard', () => {
    for (const h of villageHouses) {
      expect(h.footprint.x0 >= h.plot.x0 && h.footprint.x1 <= h.plot.x1 && h.footprint.z0 >= h.plot.z0 && h.footprint.z1 <= h.plot.z1, h.type).toBe(true);
    }
  });

  it('turns every stair to the road', () => {
    for (const h of villageHouses) {
      const centre = (h.footprint.z0 + h.footprint.z1) / 2;
      for (const [, z] of h.stairFeet) {
        expect(Math.abs(z), `${h.type} stair is nearer the road than the house middle`).toBeLessThan(Math.abs(centre));
        expect(Math.abs(z), `${h.type} stair foot is off the road`).toBeGreaterThan(ROAD_HALF);
      }
    }
  });

  it('plants no trunk inside a house, on a road, or in the wat, fields or pond', () => {
    const blocked: [string, Rect][] = [...villageHouses.map((h): [string, Rect] => [h.type, h.footprint]), ...LANDMARKS];
    for (const kind of ['palm', 'tree'] as const) {
      for (const p of placements[kind]) {
        const [x, , z] = p.position;
        for (const [name, r] of blocked) expect(inside(r, x, z), `${kind} at ${x},${z} in ${name}`).toBe(false);
      }
    }
  });

  it('keeps jars, benches and baskets off the road and inside the yards', () => {
    for (const kind of ['jar', 'bench', 'basket'] as const) {
      for (const p of placements[kind]) {
        const [x, , z] = p.position;
        expect(villageHouses.some(h => inside(h.plot, x, z)), `${kind} at ${x},${z}`).toBe(true);
      }
    }
  });
});
