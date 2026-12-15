import {readFileSync} from 'node:fs';
import {expect, it} from 'vitest';
import {liveVROnly, simulatorTraces} from '../scripts/live-vr-only';

it('finds simulator code in live files, whichever kind of file it is in', () => {
  expect(simulatorTraces({
    'index.js': {type: 'chunk', code: 'createXRStore({emulate:!1});"Enter VR"'},
    'emulate.js': {type: 'chunk', code: 'Symbol("@iwer/xr-device")'},
    'tools.js': {type: 'chunk', code: 'h("button",null,"PC VR test")'},
    'index.css': {type: 'asset', source: '.lab-vr-simulator{position:fixed}'},
    'photo.jpg': {type: 'asset', source: new Uint8Array([1, 2])},
  })).toEqual(['emulate.js', 'tools.js', 'index.css']);
});

it('recognises the simulator it has to keep out', () => {
  for (const file of ['src/components/LabVRSimulator.tsx', 'src/components/LabVRSimulator.css', 'src/labPlayMode.ts', 'node_modules/iwer/build/iwer.min.js'])
    expect(simulatorTraces({[file]: {type: 'chunk', code: readFileSync(file, 'utf8')}}), file).toEqual([file]);
});

it('swaps only the VR library’s emulator, and only in builds', () => {
  const plugin = liveVROnly() as unknown as {apply: string; resolveId: (source: string, importer?: string) => string | undefined; load: (id: string) => string | undefined};
  expect(plugin.apply).toBe('build');
  const id = plugin.resolveId('./emulate.js', 'D:\\app\\node_modules\\@pmndrs\\xr\\dist\\store.js')!;
  expect(plugin.load(id)).toContain('export function emulate');
  expect(plugin.resolveId('./emulate.js', '/app/node_modules/other/index.js')).toBeUndefined();
  expect(plugin.resolveId('./store.js', '/app/node_modules/@pmndrs/xr/dist/index.js')).toBeUndefined();
  expect(plugin.load('other')).toBeUndefined();
});
