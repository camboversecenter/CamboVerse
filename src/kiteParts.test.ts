import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import data from '../camboverse-kites/kites.json';
import { KITE_PARTS } from './kiteParts';
import { partPattern } from './instrumentParts';

const gltfOf = (file: string) => {
  const glb = readFileSync(new URL(`../camboverse-kites/${file}`, import.meta.url));
  return { glb, gltf: JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12))) };
};

describe('kites', () => {
  for (const kite of data.kites) for (const tier of ['normal', 'ultra'] as const) {
    it(`${kite.id} ${tier}: every part exists and every mesh belongs to one`, () => {
      const { gltf } = gltfOf(kite.models[tier].file);
      const meshes: string[] = gltf.nodes.filter((n: { mesh?: number }) => n.mesh !== undefined).map((n: { name: string }) => n.name);
      const patterns = KITE_PARTS[kite.id].map(([, m]) => partPattern(kite.id, m));
      for (const p of patterns) expect(meshes.some(m => p.test(m)), String(p)).toBe(true);
      expect(meshes.filter(m => patterns.filter(p => p.test(m)).length !== 1)).toEqual([]);
    });

    it(`${kite.id} ${tier}: the manifest matches the file, and the textures travel inside it`, () => {
      const { glb, gltf } = gltfOf(kite.models[tier].file);
      expect(glb.length).toBe(kite.models[tier].bytes);
      const triangles = gltf.meshes.flatMap((m: { primitives: { indices: number }[] }) => m.primitives)
        .reduce((t: number, p: { indices: number }) => t + gltf.accessors[p.indices].count / 3, 0);
      expect(triangles).toBe(kite.models[tier].triangles);
      expect(gltf.images.length).toBeGreaterThan(0);
      expect(gltf.images.every((i: { bufferView?: number }) => i.bufferView !== undefined)).toBe(true);
    });
  }

  it('keeps the Normal tier light enough for phones', () => {
    for (const kite of data.kites) {
      expect(kite.models.normal.bytes).toBeLessThan(400_000);
      expect(kite.models.normal.triangles).toBeLessThan(12_000);
    }
  });
});
