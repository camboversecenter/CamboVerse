import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import data from '../camboverse-instruments/instruments.json';
import { INSTRUMENT_PARTS, partPattern } from './instrumentParts';

describe('instrument parts', () => {
  for (const instrument of data.instruments) for (const tier of ['normal', 'ultra'] as const) {
    it(`${instrument.id} ${tier}: every part exists and every mesh belongs to one`, () => {
      const glb = readFileSync(new URL(`../camboverse-instruments/${instrument.models[tier].file}`, import.meta.url));
      const gltf = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
      const meshes: string[] = gltf.nodes.filter((n: { mesh?: number }) => n.mesh !== undefined).map((n: { name: string }) => n.name);
      const patterns = INSTRUMENT_PARTS[instrument.id].map(([, m]) => partPattern(instrument.id, m));
      for (const p of patterns) expect(meshes.some(m => p.test(m)), String(p)).toBe(true);
      expect(meshes.filter(m => patterns.filter(p => p.test(m)).length !== 1)).toEqual([]);
    });
  }
});
