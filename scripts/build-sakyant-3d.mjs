/**
 * Build the Sak Yant page's 3D models: the 22 yantras (Yantra book and Try on)
 * and the body they go on (Try on).
 *
 *   node scripts/build-sakyant-3d.mjs
 *
 * Needs Blender 5 (BLENDER, default the macOS app) and MPFB 2 unzipped into
 * camboverse-sak-yant/mpfb/mpfb (git-ignored). Only its CC0 base mesh and
 * MakeHuman targets are read; base.obj's SHA-256 is checked below, the same file
 * generate-lab-body-makehuman.py pins.
 *
 * The body is the CamboVerse yantra demo's (camboverse-sak-yant/build/ydemo.py,
 * panel "body": MakeHuman base, arms lowered, dark red សំពត់), made **male** with
 * MakeHuman's young-male targets at MakeHuman's default ethnic mix (MALE below).
 * ydemo is run once per yantra; each run gives the body, the sampot and that
 * yantra's ink lines wrapped onto the upper back 0.6 mm above the skin. Written
 * into `public/sakyant/3d/`, all in the body's own coordinates:
 *
 * - `body-normal.glb` / `body-ultra.glb`: body + sampot (the body simplified).
 * - `NN-normal.glb` / `NN-ultra.glb`: the ink lines alone. Try on puts them as
 *   they are on the body; the Yantra book centres them and shows the art alone.
 *
 * Normal is for a $150 Android on 4G; Ultra is finer. Positions only (normals
 * are rebuilt in the browser), 16-bit. The one glTF extension used is
 * KHR_mesh_quantization, which three.js's loader reads with no decoder.
 * Contributor-side, like build-object-tiers.mjs: it runs once, the output is
 * committed, the runtime gains no dependency.
 */
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, simplifyPrimitive, prune, dedup, quantize, transformMesh } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SY = resolve(root, 'camboverse-sak-yant');
const MPFB = resolve(SY, 'mpfb/mpfb/data');
const OBJ = resolve(MPFB, '3dobjs/base.obj');
const OBJ_SHA = '8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c';
const BLENDER = process.env.BLENDER ?? '/Applications/Blender.app/Contents/MacOS/Blender';
const out = resolve(root, 'public/sakyant/3d');

/** Young adult male, MakeHuman's default ethnic mix (its "universal" young-average target is empty). */
const MALE = ['african', 'asian', 'caucasian'].map((e, i) =>
  `${resolve(MPFB, `targets/macrodetails/${e}-male-young.target.gz`)}:${i < 2 ? 0.3333 : 0.3334}`).join(',');
/** Ink triangle budgets. Line art loses letters fast: look, don't assume. */
const INK = { normal: 30_000, ultra: 80_000 };
const INK_ERROR = { normal: 0.0012, ultra: 0.0004 };
/** Body triangle budgets (the export has ~430k). The sampot (~12k) is left as it is. */
const BODY = { normal: 24_000, ultra: 90_000 };

if (createHash('sha256').update(readFileSync(OBJ)).digest('hex') !== OBJ_SHA) throw new Error(`Unexpected base mesh: ${OBJ}`);
mkdirSync(out, { recursive: true });
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
await MeshoptSimplifier.ready;
const tmp = mkdtempSync(join(tmpdir(), 'sakyant-3d-'));
const ids = Array.from({ length: 22 }, (_, i) => String(i + 1).padStart(2, '0'));

try {
  for (const nn of ids) {
    const glb = join(tmp, `${nn}.glb`);
    const r = spawnSync(BLENDER, ['-b', '--factory-startup', '--python', resolve(SY, 'build/ydemo.py'), '--',
      'body', '1', 'x', '10', '10', '1', resolve(SY, 'yantras', nn), OBJ],
    { env: { ...process.env, GLB_OUT: glb, MH_TARGETS: MALE }, encoding: 'utf8' });
    if (r.status !== 0 || !r.stdout.includes('done glb')) throw new Error(`Blender failed for ${nn}:\n${r.stdout}\n${r.stderr}`);
    for (const tier of Object.keys(INK)) await buildInk(glb, nn, tier);
    if (nn === ids[0]) for (const tier of Object.keys(BODY)) await buildBody(glb, tier);
  }
} finally {
  rmSync(tmp, { recursive: true, force: true });
}

/** Strip a Blender export down to positions, welded; drop the extensions it used. */
async function clean(file) {
  const doc = await io.read(file);
  const r = doc.getRoot();
  for (const ext of r.listExtensionsUsed()) ext.dispose();
  for (const mesh of r.listMeshes()) for (const p of mesh.listPrimitives()) {
    for (const s of p.listSemantics()) if (s !== 'POSITION') p.setAttribute(s, null);
  }
  return doc;
}

async function finish(doc, dest, note) {
  const r = doc.getRoot();
  // 16-bit positions and, where the vertices allow, 16-bit indices
  await doc.transform(prune(), quantize({ quantizePosition: 16, pattern: /POSITION/ }));
  for (const mesh of r.listMeshes()) for (const p of mesh.listPrimitives()) {
    const ix = p.getIndices(); if (ix && p.getAttribute('POSITION').getCount() < 65536) ix.setArray(Uint16Array.from(ix.getArray()));
  }
  await io.write(dest, doc);
  console.log(`${note}  ${(statSync(dest).size / 1024).toFixed(0)} KB`);
}

async function buildInk(file, nn, tier) {
  const doc = await clean(file);
  const r = doc.getRoot();
  const scene = r.listScenes()[0];
  const ink = r.listNodes().find((n) => n.getName() === 'yantra_tattoo');
  // bake the ink into body space, then drop the body and sampot
  transformMesh(ink.getMesh(), ink.getWorldMatrix());
  ink.setTranslation([0, 0, 0]).setRotation([0, 0, 0, 1]).setScale([1, 1, 1]);
  scene.addChild(ink);
  for (const n of r.listNodes()) if (n !== ink) { n.getMesh()?.dispose(); n.dispose(); }
  await doc.transform(weld(), dedup(), prune());
  const prim = ink.getMesh().setName('yantra').listPrimitives()[0];
  const before = tris(prim);
  const ratio = Math.min(1, INK[tier] / before);
  if (ratio < 1) await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio, error: INK_ERROR[tier], lockBorder: false }), prune());
  for (const m of r.listMaterials()) m.dispose();
  prim.setMaterial(doc.createMaterial('ink').setBaseColorFactor([0.02, 0.025, 0.04, 1]).setRoughnessFactor(0.55).setMetallicFactor(0));
  await finish(doc, resolve(out, `${nn}-${tier}.glb`), `${nn} ${tier.padEnd(6)} ink ${before} → ${tris(prim)} tris`);
}

async function buildBody(file, tier) {
  const doc = await clean(file);
  const r = doc.getRoot();
  for (const n of r.listNodes()) if (n.getName() === 'yantra_tattoo') { n.getMesh()?.dispose(); n.dispose(); }
  await doc.transform(weld(), dedup(), prune());
  const body = r.listNodes().find((n) => n.getName() === 'body').getMesh().listPrimitives()[0];
  const before = tris(body);
  simplifyPrimitive(body, { simplifier: MeshoptSimplifier, ratio: Math.min(1, BODY[tier] / before), error: 0.002 });
  for (const m of r.listMaterials()) m.dispose();
  const skin = doc.createMaterial('skin').setBaseColorFactor([0.27, 0.145, 0.085, 1]).setRoughnessFactor(0.5).setMetallicFactor(0);
  const cloth = doc.createMaterial('sampot').setBaseColorFactor([0.16, 0.012, 0.01, 1]).setRoughnessFactor(0.45).setMetallicFactor(0);
  for (const n of r.listNodes()) for (const p of n.getMesh()?.listPrimitives() ?? []) p.setMaterial(n.getName() === 'sampot' ? cloth : skin);
  await finish(doc, resolve(out, `body-${tier}.glb`), `body ${tier}: ${before} → ${tris(body)} tris`);
}

function tris(p) {
  const i = p.getIndices();
  return (i ? i.getCount() : p.getAttribute('POSITION').getCount()) / 3;
}
