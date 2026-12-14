// Village versions of the eight houses in camboverse-houses/models/.
//
// The village draws each asset as one instanced mesh (src/components/village/VillageAssets.tsx), so each house
// becomes one mesh with one material: every part's flat material colour is baked into COLOR_0, then the parts are
// merged. Normal also drops the wall battens and is simplified, for a ~$150 Android on 4G. Ultra keeps every part.
// Both are quantized and meshopt-compressed (load with useGLTF(url, false, true)).
//
// Run: node scripts/build-village-houses.mjs   →   public/models/village/house-<type>-<normal|ultra>.glb
import { mkdirSync, statSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, flatten, join, meshopt, prune, quantize, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const SRC = new URL('../camboverse-houses/models/', import.meta.url);
const OUT = new URL('../public/models/village/', import.meta.url);

// Village name → current source model (same versions as HOUSES in src/khmerLife.ts).
export const VILLAGE_HOUSES = {
  'rong-deung': 'rong-deung-v3',
  'koh-dach': 'koh-dach-v3',
  'koh-dach-2': 'koh-dach-2-v1',
  'rong-daol': 'rong-daol-v1',
  pet: 'pet-v1',
  keng: 'keng-v1',
  rong: 'rong-v1',
  khmer: 'khmer-v1',
};

// Parts too fine to read from village distance on a small screen.
const NORMAL_DROP = new Set(['battens']);
const NORMAL = { ratio: 0.5, error: 0.004 };

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
await MeshoptSimplifier.ready;
await MeshoptEncoder.ready;
await MeshoptDecoder.ready;

function bakeColours(doc) {
  const root = doc.getRoot();
  const shared = doc.createMaterial('house').setMetallicFactor(0).setRoughnessFactor(0.82).setDoubleSided(true);
  for (const mesh of root.listMeshes()) {
    for (const prim of mesh.listPrimitives()) {
      const [r, g, b] = prim.getMaterial()?.getBaseColorFactor() ?? [0.5, 0.5, 0.5, 1];
      const n = prim.getAttribute('POSITION').getCount();
      const colour = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) colour.set([r, g, b], i * 3);
      prim.setAttribute('COLOR_0', doc.createAccessor().setType('VEC3').setArray(colour).setBuffer(root.listBuffers()[0]));
      prim.setAttribute('TEXCOORD_0', null);
      prim.setMaterial(shared);
    }
  }
}

async function build(type, file, mode) {
  const doc = await io.read(new URL(`${file}.glb`, SRC).pathname);
  if (mode === 'normal') {
    for (const node of doc.getRoot().listNodes()) if (NORMAL_DROP.has(node.getName())) node.dispose();
  }
  bakeColours(doc);
  await doc.transform(prune(), flatten(), join({ keepMeshes: false, keepNamed: false }), prune());
  if (mode === 'normal') {
    // No normals: GLTFLoader then shades flat, which these box-built houses are anyway, and box corners can be
    // shared instead of repeated per face (about a third of the vertices).
    for (const prim of doc.getRoot().listMeshes()[0].listPrimitives()) prim.setAttribute('NORMAL', null);
    await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ...NORMAL }));
  }
  await doc.transform(
    quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }),
    dedup(),
    prune(),
    // EXT_meshopt_compression: decoded in the browser by three-stdlib's bundled MeshoptDecoder (useGLTF's third arg).
    meshopt({ encoder: MeshoptEncoder, level: 'medium' }),
  );

  const root = doc.getRoot();
  const meshes = root.listMeshes();
  const prims = meshes.flatMap(m => m.listPrimitives());
  if (meshes.length !== 1 || prims.length !== 1 || root.listMaterials().length !== 1) {
    throw new Error(`${type}-${mode}: expected 1 mesh/primitive/material, got ${meshes.length}/${prims.length}/${root.listMaterials().length}`);
  }
  root.getAsset().generator = 'CamboVerse scripts/build-village-houses.mjs';
  const out = new URL(`house-${type}-${mode}.glb`, OUT).pathname;
  await io.write(out, doc);
  const tris = (prims[0].getIndices()?.getCount() ?? prims[0].getAttribute('POSITION').getCount()) / 3;
  return { asset: `house-${type}`, mode, source: `${file}.glb`, bytes: statSync(out).size, triangles: tris };
}

mkdirSync(OUT, { recursive: true });
const rows = [];
for (const [type, file] of Object.entries(VILLAGE_HOUSES)) {
  for (const mode of ['normal', 'ultra']) rows.push(await build(type, file, mode));
}
console.table(rows);
for (const mode of ['normal', 'ultra']) {
  const set = rows.filter(r => r.mode === mode);
  console.log(mode, 'total', set.reduce((s, r) => s + r.bytes, 0), 'bytes,', set.reduce((s, r) => s + r.triangles, 0), 'triangles');
}
