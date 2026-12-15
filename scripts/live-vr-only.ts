import type {Plugin} from 'vite';

const STUB = '\0no-vr-emulator';
// The emulator's own symbols, and the names used by our simulator controls.
const TRACES = /@iwer\/|lab-vr-simulator|lab-vr-play|PC VR test/;

type Output = Record<string, {type: string; code?: string; source?: string | Uint8Array}>;

/** Built files that contain the PC headset simulator. */
export function simulatorTraces(files: Output): string[] {
  return Object.entries(files)
    .filter(([, file]) => TRACES.test(file.code ?? (typeof file.source === 'string' ? file.source : '')))
    .map(([name]) => name);
}

/**
 * Deployed sites offer real headsets only. Leaves the VR library's bundled
 * emulator out of every build, and stops a build that still has simulator code.
 * The local development server is unaffected.
 */
export function liveVROnly(): Plugin {
  return {
    name: 'live-vr-only',
    apply: 'build',
    enforce: 'pre',
    resolveId(source, importer) {
      if (source === './emulate.js' && /@pmndrs[\\/]xr[\\/]/.test(importer ?? '')) return STUB;
    },
    load(id) {
      if (id === STUB) return `export function emulate() { throw new Error('The VR simulator runs in local development only.'); }`;
    },
    generateBundle: {
      order: 'post',
      handler(_, bundle) {
        const found = simulatorTraces(bundle as unknown as Output);
        if (found.length) this.error(`VR simulator code must not be deployed. Found in: ${found.join(', ')}`);
      },
    },
  };
}
