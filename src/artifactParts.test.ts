import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ARTIFACTS } from './artifacts';
import { MESH_PARTS, PIECES, pieceSet, segments } from './artifactParts';
import { partPattern } from './instrumentParts';
import toolData from '../camboverse-farm-tools/tools.json';
import cartData from '../camboverse-carts/carts.json';

/** Where each rebuilt model's files are: its collection folder and its manifest entry. */
const BUILT = [
  ...toolData.tools.map(t => ({ dir: 'camboverse-farm-tools', ...t })),
  ...cartData.carts.map(c => ({ dir: 'camboverse-carts', ...c })),
];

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

describe('rebuilt object parts', () => {
  for (const [id, { model, parts }] of Object.entries(MESH_PARTS)) {
    it(`${id}: every part of the page lights up meshes in its new model`, () => {
      const artifact = ARTIFACTS.find(a => a.id === id)!;
      expect(Object.keys(parts).sort()).toEqual(artifact.pois.map(p => p.id).sort());
      expect(PIECES[id]).toBeUndefined();
      const built = BUILT.find(b => b.id === model)!;
      const glb = readFileSync(`${built.dir}/${built.models.normal.file}`);
      const gltf = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
      const names: string[] = gltf.nodes.filter((n: { mesh?: number }) => n.mesh !== undefined).map((n: { name: string }) => n.name);
      for (const meshes of Object.values(parts)) expect(names.some(n => partPattern(model, meshes).test(n)), meshes).toBe(true);
    });
  }
});
