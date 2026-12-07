import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ARTIFACTS } from './artifacts';
import { PIECES, pieceSet, segments } from './artifactParts';

function attributes(url: string) {
  const file = readFileSync(`public${url}`);
  const length = file.readUInt32LE(12);
  const gltf = JSON.parse(file.subarray(20, 20 + length).toString());
  const start = 28 + length;
  const read = (name: string) => {
    const accessor = gltf.accessors[gltf.meshes[0].primitives[0].attributes[name]];
    const offset = start + (gltf.bufferViews[accessor.bufferView].byteOffset ?? 0);
    return Array.from({ length: accessor.count * 3 }, (_, i) => file.readFloatLE(offset + i * 4));
  };
  return [read('POSITION'), read('COLOR_0')] as const;
}

describe('object parts', () => {
  for (const [id, parts] of Object.entries(PIECES)) {
    it(`${id}: every part of the page finds pieces in its model`, () => {
      const artifact = ARTIFACTS.find(a => a.id === id)!;
      expect(Object.keys(parts).sort()).toEqual(artifact.pois.map(p => p.id).sort());
      const found = new Set(segments(id, ...attributes(artifact.model)));
      for (const list of Object.values(parts)) for (const i of pieceSet(list)) expect(found.has(i), `piece ${i}`).toBe(true);
    });
  }
});
