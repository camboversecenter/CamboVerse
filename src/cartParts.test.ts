import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import data from '../camboverse-carts/carts.json';
import { CART_PARTS } from './cartParts';
import { partPattern } from './instrumentParts';

const gltfOf = (file: string) => {
  const glb = readFileSync(new URL(`../camboverse-carts/${file}`, import.meta.url));
  return { glb, gltf: JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12))) };
};

describe('carts', () => {
  for (const cart of data.carts) for (const tier of ['normal', 'ultra'] as const) {
    it(`${cart.id} ${tier}: every part exists and every mesh belongs to one`, () => {
      const { gltf } = gltfOf(cart.models[tier].file);
      const meshes: string[] = gltf.nodes.filter((n: { mesh?: number }) => n.mesh !== undefined).map((n: { name: string }) => n.name);
      const patterns = CART_PARTS[cart.id].map(([, m]) => partPattern(cart.id, m));
      for (const p of patterns) expect(meshes.some(m => p.test(m)), String(p)).toBe(true);
      expect(meshes.filter(m => patterns.filter(p => p.test(m)).length !== 1)).toEqual([]);
    });

    it(`${cart.id} ${tier}: the manifest matches the file, and the textures travel inside it`, () => {
      const { glb, gltf } = gltfOf(cart.models[tier].file);
      expect(glb.length).toBe(cart.models[tier].bytes);
      const triangles = gltf.meshes.flatMap((m: { primitives: { indices: number }[] }) => m.primitives)
        .reduce((t: number, p: { indices: number }) => t + gltf.accessors[p.indices].count / 3, 0);
      expect(triangles).toBe(cart.models[tier].triangles);
      expect(gltf.images.length).toBeGreaterThan(0);
      expect(gltf.images.every((i: { bufferView?: number }) => i.bufferView !== undefined)).toBe(true);
    });
  }

  it('keeps the Normal tier light enough for phones', () => {
    for (const cart of data.carts) {
      expect(cart.models.normal.bytes).toBeLessThan(600_000);
      expect(cart.models.normal.triangles).toBeLessThan(15_000);
    }
  });
});
