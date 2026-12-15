import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import data from '../camboverse-farm-tools/tools.json';
import { TOOL_PARTS } from './toolParts';
import { partPattern } from './instrumentParts';

const gltfOf = (file: string) => {
  const glb = readFileSync(new URL(`../camboverse-farm-tools/${file}`, import.meta.url));
  return { glb, gltf: JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12))) };
};

describe('farm tools', () => {
  for (const tool of data.tools) for (const tier of ['normal', 'ultra'] as const) {
    it(`${tool.id} ${tier}: every part exists and every mesh belongs to one`, () => {
      const { gltf } = gltfOf(tool.models[tier].file);
      const meshes: string[] = gltf.nodes.filter((n: { mesh?: number }) => n.mesh !== undefined).map((n: { name: string }) => n.name);
      const patterns = TOOL_PARTS[tool.id].map(([, m]) => partPattern(tool.id, m));
      for (const p of patterns) expect(meshes.some(m => p.test(m)), String(p)).toBe(true);
      expect(meshes.filter(m => patterns.filter(p => p.test(m)).length !== 1)).toEqual([]);
    });

    it(`${tool.id} ${tier}: the manifest matches the file, and the textures travel inside it`, () => {
      const { glb, gltf } = gltfOf(tool.models[tier].file);
      expect(glb.length).toBe(tool.models[tier].bytes);
      const triangles = gltf.meshes.flatMap((m: { primitives: { indices: number }[] }) => m.primitives)
        .reduce((t: number, p: { indices: number }) => t + gltf.accessors[p.indices].count / 3, 0);
      expect(triangles).toBe(tool.models[tier].triangles);
      expect(gltf.images.length).toBeGreaterThan(0);
      expect(gltf.images.every((i: { bufferView?: number }) => i.bufferView !== undefined)).toBe(true);
    });
  }

  it('keeps the Normal tier light enough for phones', () => {
    for (const tool of data.tools) {
      expect(tool.models.normal.bytes).toBeLessThan(600_000);
      expect(tool.models.normal.triangles).toBeLessThan(15_000);
    }
  });
});
