/**
 * Build the Normal tier for every model in `camboverse-objects/`.
 *
 *   node scripts/build-object-tiers.mjs [id …] [--dry]
 *
 * The collection shipped one file per object, so the three view modes had
 * nothing to choose between: Normal served the Ultra file. A $150 Android on
 * 4G then downloaded 15 MB for one fishing basket, which is the acceptance
 * criterion in AGENT.md breaking in the open.
 *
 * A **contributor-side** tool: it runs once, its output is committed, and the
 * runtime gains no dependency. Output uses no glTF extensions, matching
 * `camboverse-instruments/`, so any plain glTF viewer reads it.
 *
 * What it does, in order, and why:
 *
 * - **Weld.** These objects are built by code in Blender and come out with
 *   every triangle holding its own copies of its corners. Welding is lossless
 *   and on a woven basket it alone removes most of the file.
 * - **Simplify.** Only then, and only as far as the per-object budget. A woven
 *   lattice is thousands of thin separate strips: simplification cannot see
 *   that a strip must stay a strip, so the budget is set per object and the
 *   result is looked at, not assumed.
 * - **Textures to JPEG.** The source carries PNGs; the weave patterns have no
 *   alpha, so JPEG at 1024 px is the same picture for a fraction of the bytes.
 * - **Prune and dedup.** Drops whatever the first three steps orphaned.
 *
 * Each object's budget lives in BUDGET below, as a triangle count. The
 * default is deliberately generous: losing the weave costs more than the
 * bytes save.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { weld, simplify, textureCompress, prune, dedup } from '@gltf-transform/functions';
import { MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const dir = resolve(root, 'camboverse-objects');
const manifest = JSON.parse(readFileSync(resolve(dir, 'objects.json'), 'utf8'));

/**
 * Triangles the Normal tier may keep. Woven pieces need more than solid ones:
 * a cut strip reads as a hole, while a clay pot's curve survives anything.
 */
const BUDGET = {
  chhneang: 60_000, bangki: 50_000, kantrong: 45_000, tru: 40_000, lop: 30_000,
  lu: 28_000, lon: 25_000, angrut: 22_000, chang_er: 18_000, kanchreng: 18_000,
  lie: 15_000, rohat: 12_000, ladle: 8_000, tbal: 4_000, chhnang: 4_000,
};
const budgetOf = id => BUDGET[id.replace(/-/g, '_')] ?? 25_000;

const io = new NodeIO();
const dry = process.argv.includes('--dry');
const only = process.argv.slice(2).filter(a => !a.startsWith('--'));
const targets = manifest.objects.filter(o => !only.length || only.includes(o.id));

const countTris = doc => doc.getRoot().listMeshes().flatMap(m => m.listPrimitives())
  .reduce((a, p) => a + (p.getIndices() ? p.getIndices().getCount() : p.getAttribute('POSITION').getCount()) / 3, 0);

await MeshoptSimplifier.ready;
const rows = [];

for (const o of targets) {
  const src = resolve(dir, o.file);
  const out = src.replace(/\.glb$/, '-normal.glb');
  const doc = await io.read(src);
  const before = { tris: Math.round(countTris(doc)), bytes: readFileSync(src).length };

  await doc.transform(
    weld(),
    simplify({ simplifier: MeshoptSimplifier, ratio: budgetOf(o.id) / before.tris, error: 0.004 }),
    textureCompress({ encoder: sharp, targetFormat: 'jpeg', resize: [1024, 1024], quality: 82 }),
    prune(),
    dedup(),
  );

  const glb = await io.writeBinary(doc);
  if (!dry) writeFileSync(out, glb);
  rows.push({
    id: o.id,
    tris: `${(before.tris / 1000).toFixed(0)}k → ${(countTris(doc) / 1000).toFixed(1)}k`,
    size: `${(before.bytes / 1e6).toFixed(1)} MB → ${(glb.length / 1e6).toFixed(2)} MB`,
    cut: `${(100 - (glb.length / before.bytes) * 100).toFixed(0)}%`,
    file: out.replace(root + '/', ''),
  });
}

console.table(rows.map(({ file, ...r }) => r));
if (dry) console.log('\n--dry: nothing written.');
