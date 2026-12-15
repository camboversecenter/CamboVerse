import { describe, expect, it } from "vitest";
import { AREAS, SLOTS, SPOTS, countOf, relayout } from "./sakyantPlacement";

describe("Try on placement", () => {
  it("every slot has a unique id and a ray pointing at the body", () => {
    const ids = SPOTS.flatMap((sp) => (sp.slot ? [sp.slot.id] : Object.values(sp.layouts!).flat().map((s) => s.id)));
    expect(new Set(ids).size).toBe(ids.length);
    expect(SLOTS.size).toBe(ids.length);
    for (const s of SLOTS.values()) {
      const toward = s.from[0] * s.dir[0] + s.from[2] * s.dir[2];
      expect(toward, s.id).toBeLessThan(0);
      expect(s.width).toBeGreaterThan(0.03);
    }
  });

  it("only the upper back uses the 3D ink, and every area has spots", () => {
    expect([...SLOTS.values()].filter((s) => s.ink3d).map((s) => s.id)).toEqual(["back-upper"]);
    for (const a of AREAS) expect(SPOTS.some((sp) => sp.area === a.id)).toBe(true);
  });

  it("changing how many yantras an arm part holds keeps them in order and fills the rest", () => {
    const fore = SPOTS.find((sp) => sp.id === "larm-fore")!;
    let d = relayout({ "back-upper": 4 }, fore, 3, 7);
    expect(countOf(d, fore)).toBe(3);
    d = { ...d, "larm-fore-3-2": 14 };
    const two = relayout(d, fore, 2, 9);
    expect(two).toEqual({ "back-upper": 4, "larm-fore-2-1": 7, "larm-fore-2-2": 14 });
    const one = relayout(two, fore, 1, 9);
    expect(one).toEqual({ "back-upper": 4, "larm-fore-1-1": 7 });
  });
});
