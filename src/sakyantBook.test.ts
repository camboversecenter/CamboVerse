import { existsSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BOOK_GROUPS, BOOK_YANTRAS, bookImage, yantraModel } from "./sakyantBook";

const pub = (url: string) => `public${url}`;

describe("Sak Yant yantra book", () => {
  it("lists the book's 22 yantras in order", () => {
    expect(BOOK_YANTRAS.map((y) => y.n)).toEqual(Array.from({ length: 22 }, (_, i) => i + 1));
  });

  it("puts every yantra in a group, and leaves no group empty", () => {
    const ids = new Set(BOOK_GROUPS.map((g) => g.id));
    for (const y of BOOK_YANTRAS) expect(ids.has(y.group)).toBe(true);
    for (const g of BOOK_GROUPS) expect(BOOK_YANTRAS.some((y) => y.group === g.id)).toBe(true);
  });

  it("has a thumbnail, a drawing and a body-model still for every yantra", () => {
    for (const y of BOOK_YANTRAS) {
      for (const kind of ["thumb", "lines", "body"] as const) expect(existsSync(pub(bookImage(y.n, kind)))).toBe(true);
    }
  });

  it("has a Normal and an Ultra 3D model for every yantra, Normal light enough for 4G", () => {
    for (const y of BOOK_YANTRAS) {
      for (const d of ["normal", "ultra"] as const) expect(existsSync(pub(yantraModel(y.n, d)))).toBe(true);
      expect(statSync(pub(yantraModel(y.n, "normal"))).size).toBeLessThan(520 * 1024);
    }
  });

  it("has the Try on body in both tiers", () => {
    for (const d of ["normal", "ultra"]) expect(existsSync(`public/sakyant/3d/body-${d}.glb`)).toBe(true);
    expect(statSync("public/sakyant/3d/body-normal.glb").size).toBeLessThan(450 * 1024);
  });

  it("stays a draft until the Center confirms the names", () => {
    expect(BOOK_YANTRAS.every((y) => y.confirmed === false)).toBe(true);
  });
});
