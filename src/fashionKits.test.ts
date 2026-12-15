import { existsSync, readFileSync, statSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { VARIETIES, FASHION_ERAS } from './fashion';

const dir = 'public/models/fashion';
const kits = [...new Set([...VARIETIES, ...FASHION_ERAS].map(x => x.kit))];

describe('Varieties and Through-the-ages garment kits', () => {
  it('every variety and era names a kit that ships in both tiers', () => {
    for (const s of ['', '-male']) {
      for (const k of kits) for (const t of ['normal', 'ultra']) expect(existsSync(`${dir}/kit-${k}${s}-${t}.glb`), `${k}${s}-${t}`).toBe(true);
      for (const t of ['normal', 'ultra']) expect(existsSync(`${dir}/kits-body${s}-${t}.glb`)).toBe(true);
    }
  });
  it('each kit is a self-contained GLB within a mobile budget, with role-named materials', () => {
    for (const s of ['', '-male']) for (const k of kits) for (const t of ['normal', 'ultra'] as const) {
      const f = readFileSync(`${dir}/kit-${k}${s}-${t}.glb`);
      expect(f.readUInt32LE(0)).toBe(0x46546c67);
      expect(statSync(`${dir}/kit-${k}${s}-${t}.glb`).size).toBeLessThan(t === 'normal' ? 1_400_000 : 2_800_000);
      const doc = JSON.parse(f.toString('utf8', 20, 20 + f.readUInt32LE(12)));
      expect(doc.buffers.every((b: { uri?: string }) => !b.uri)).toBe(true);
            for (const m of doc.materials) expect(m.name).toMatch(/^(skirt|top|krama-check|antique-gold|silver|hair|skin|eye)/);
    }
  });
});
