/**
 * Build the Normal tier for `camboverse-attire/`, and write the manifest the
 * app reads.
 *
 * Ten of the eleven garments shipped as a single file, so 👗 Khmer Fashion
 * served the full model whatever the device: ស្បៃភួយ was 10.9 MB and
 * sbai khviel 8.7 MB on a $150 Android over 4G, which is the one hard
 * acceptance criterion in AGENTS.md. The bride already has a hand-made Normal
 * tier, so it is left alone rather than overwritten.
 *
 * The weight is in two different places, so this does two different things:
 *
 *   Textures. The loose sbai carry three 1024x6144 PNGs each — 9.1 MB of
 *   texture in ស្បៃភួយ alone. Every material in the collection is OPAQUE, so
 *   there is no alpha to lose, and PNG buys nothing here. They become JPEG at
 *   half size, which is the size the bride's own Normal tier already uses.
 *
 *   Geometry. The grooms carry no textures at all: groom-kben is 143k
 *   triangles in 6.2 MB, about 43 bytes a triangle, which is what an exporter
 *   writes when every triangle keeps its own copy of each corner. weld() makes
 *   that back into shared vertices and costs nothing visually.
 *
 * What is left after that is uncompressed float32 attributes, so the result is
 * quantized and packed with EXT_meshopt_compression. That is safe here and only
 * here: 👗 Khmer Fashion and the 3D Gallery both load through drei's useGLTF
 * with the meshopt decoder on, and the decoder is bundled rather than fetched
 * from a CDN, which is the rule this repository already follows for Draco.
 *
 * Run: node scripts/build-attire-tiers.mjs [--dry] [id ...]
 */
import { readFileSync, writeFileSync, statSync } from 'node:fs';
import { resolve, dirname, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, textureCompress, prune, dedup, meshopt } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';

const dir = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'camboverse-attire');

/**
 * Triangle budgets, set per garment by what it has to show.
 *
 * The loose sbai are flat sheets: 78,880 triangles for a rectangle whose
 * surface detail lives entirely in its normal map. They keep enough to hold a
 * gentle curve and their fringe, and no more. The pleated chib phli and the
 * draped thom need their folds, and the grooms are figures with faces and
 * hands, so those keep far more.
 */
const BUDGET = {
  'groom-kben': 45000, 'groom-phay': 45000, 'groom-samloy': 45000,
  'sbai-chib-phli': 40000, 'sbai-thom': 20000,
  'sbai-phuoy': 12000, 'sbai-khviel': 12000, 'sbai-chhiang': 12000,
  'sbai-leat': 12000, 'sbai-tat': 12000,
};

/** id -> the file to build the Normal tier from. */
const SOURCES = {
  'groom-kben': '02-groom-av-phay-av-kot-kar/models/groom-kben-v2.glb',
  'groom-phay': '02-groom-av-phay-av-kot-kar/models/groom-phay-v2.glb',
  'groom-samloy': '02-groom-av-phay-av-kot-kar/models/groom-samloy-v2.glb',
  'sbai-phuoy': '01-bride-sbai-phuoy-samloy/sbai/models/sbai-phuoy-v1.glb',
  'sbai-chhiang': '03-sbai-seven-types/models/sbai-chhiang-v1.glb',
  'sbai-chib-phli': '03-sbai-seven-types/models/sbai-chib-phli-v2.glb',
  'sbai-khviel': '03-sbai-seven-types/models/sbai-khviel-v2.glb',
  'sbai-leat': '03-sbai-seven-types/models/sbai-leat-v1.glb',
  'sbai-tat': '03-sbai-seven-types/models/sbai-tat-v2.glb',
  'sbai-thom': '03-sbai-seven-types/models/sbai-thom-v9.glb',
};

/** The bride is not built here: it already ships a Normal tier of its own. */
const PREBUILT = {
  bride: {
    normal: '01-bride-sbai-phuoy-samloy/models/bride-sbai-phuoy-samloy-v2-normal.glb',
    ultra: '01-bride-sbai-phuoy-samloy/models/bride-sbai-phuoy-samloy-v2-ultra.glb',
  },
};

// Blender writes KHR_materials_* and KHR_texture_transform; an unregistered
// extension is dropped on write, so the Normal tier would lose material data.
// The encoder must be registered on the IO as well as passed to meshopt():
// EXT_meshopt_compression packs the buffers at write time, not in the transform.
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptSimplifier });

const countTris = (doc) => doc.getRoot().listMeshes()
  .flatMap(m => m.listPrimitives())
  .reduce((n, p) => n + (p.getIndices()?.getCount() ?? p.getAttribute('POSITION').getCount()) / 3, 0);

const args = process.argv.slice(2);
const dry = args.includes('--dry');
const only = args.filter(a => !a.startsWith('--'));
const ids = (only.length ? only : Object.keys(SOURCES)).filter(id => SOURCES[id]);

await MeshoptEncoder.ready;

const rows = [];
const manifest = { note: 'Built by scripts/build-attire-tiers.mjs. Do not hand-edit.', pieces: {} };

for (const [id, prebuilt] of Object.entries(PREBUILT)) {
  manifest.pieces[id] = {
    normal: { file: prebuilt.normal, bytes: statSync(resolve(dir, prebuilt.normal)).size },
    ultra: { file: prebuilt.ultra, bytes: statSync(resolve(dir, prebuilt.ultra)).size },
  };
}

for (const id of ids) {
  const src = resolve(dir, SOURCES[id]);
  const out = src.replace(/\.glb$/, '-normal.glb');
  const beforeBytes = statSync(src).size;
  const doc = await io.read(src);
  const beforeTris = countTris(doc);

  await doc.transform(
    weld(),
    // Clamped: a garment already under budget must not be asked to grow.
    simplify({ simplifier: MeshoptSimplifier, ratio: Math.min(1, BUDGET[id] / Math.max(beforeTris, 1)), error: 0.004 }),
    // Half size and JPEG, matching the bride's own Normal tier. Safe for every
    // slot here: nothing in this collection uses alpha.
    textureCompress({ encoder: sharp, targetFormat: 'jpeg', resize: [512, 3072], quality: 86 }),
    prune(),
    dedup(),
    // Quantize and pack. Needs the meshopt decoder at runtime; see the note at
    // the top of this file for why that is available for these garments.
    meshopt({ encoder: MeshoptEncoder }),
  );

  const glb = await io.writeBinary(doc);
  if (!dry) writeFileSync(out, glb);

  const rel = (p) => relative(dir, p).split(sep).join('/');
  manifest.pieces[id] = {
    normal: { file: rel(out), bytes: glb.length },
    ultra: { file: rel(src), bytes: beforeBytes },
  };
  rows.push({
    id,
    tris: `${(beforeTris / 1000).toFixed(0)}k → ${(countTris(doc) / 1000).toFixed(1)}k`,
    size: `${(beforeBytes / 1048576).toFixed(1)} MB → ${(glb.length / 1048576).toFixed(2)} MB`,
    cut: `${Math.round((1 - glb.length / beforeBytes) * 100)}%`,
  });
}

if (!dry) writeFileSync(resolve(dir, 'tiers.json'), `${JSON.stringify(manifest, null, 2)}\n`);

console.table(rows);
const was = rows.reduce((n, r) => n + parseFloat(r.size), 0);
const now = rows.reduce((n, r) => n + parseFloat(r.size.split('→ ')[1]), 0);
console.log(`\nten garments: ${was.toFixed(1)} MB → ${now.toFixed(1)} MB`);
console.log(dry ? '--dry: nothing written.' : 'tiers.json updated.');
