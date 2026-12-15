import {readdirSync, readFileSync} from 'node:fs';
import {expect, it} from 'vitest';
import {IMMERSIVE_XR_OPTIONS} from './immersiveVR';

// Left out, the VR library turns on its own emulator (and a keyboard shortcut for it).
it('every page turns the VR library’s own emulator off', () => {
  expect(IMMERSIVE_XR_OPTIONS.emulate).toBe(false);
  const stores = readdirSync('src', {recursive: true, encoding: 'utf8'}).filter(f => /\.tsx?$/.test(f) && !/\.test\./.test(f))
    .flatMap(f => readFileSync(`src/${f}`, 'utf8').split('\n').filter(line => /createXRStore\(/.test(line)).map(line => `${f}: ${line.trim()}`));
  expect(stores.length).toBeGreaterThan(10);
  expect(stores.filter(line => !/emulate:\s*(false|simulation\?|vrSimulationEnabled\()|createXRStore\(IMMERSIVE_XR_OPTIONS\)/.test(line))).toEqual([]);
});
