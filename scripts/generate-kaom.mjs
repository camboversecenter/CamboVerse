/**
 * public/models/kaom.glb - ក្អម (k'am), a traditional Khmer earthenware water
 * pot: round terracotta belly, narrow neck, flared lip and open mouth. The
 * profile matches scripts/build-khmer-pot-v1.py; base, belly and neck are
 * separate pieces so each can be highlighted.
 *
 * A stylized, licence-clean stand-in (CC-BY) authored by the CamboVerse Center,
 * pending a real 3DGS capture from a village potter (e.g. Kampong Chhnang).
 * Run: `node scripts/generate-kaom.mjs`
 */
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import * as THREE from "three";
import { createBuilder } from "./lib/temple.mjs";

const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "../public/models/kaom.glb");
const b = createBuilder();
const TERRA = [0.5, 0.22, 0.11];

/** Smooth curve through [height, radius] samples. */
function smooth(points, steps = 2) {
  const out = [];
  for (let i = 0; i < points.length - 1; i++) {
    const [a, p, c, d] = [points[Math.max(0, i - 1)], points[i], points[i + 1], points[Math.min(points.length - 1, i + 2)]];
    for (let j = 0; j < steps; j++) {
      const t = j / steps;
      out.push([0, 1].map((k) => 0.5 * (2 * p[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * p[k] + 4 * c[k] - d[k]) * t * t + (3 * p[k] - a[k] - 3 * c[k] + d[k]) * t ** 3)));
    }
  }
  return [...out, points.at(-1)];
}

const body = smooth([[0, 0.34], [0.12, 0.54], [0.3, 0.74], [0.5, 0.92], [0.72, 1.02], [0.92, 1.03], [1.1, 0.98], [1.28, 0.86], [1.45, 0.68], [1.58, 0.5], [1.7, 0.35], [1.76, 0.38], [1.8, 0.41]]);
const between = (from, to) => body.filter(([y]) => y >= from - 0.001 && y <= to + 0.001);

const pieces = [
  [[0, 0.001], ...between(0, 0.3)], // base
  between(0.3, 1.45), // belly
  // neck and mouth, turning over the lip and down inside the open pot
  [...between(1.45, 1.8), [1.825, 0.39], [1.8, 0.35], [1.7, 0.3], [1.58, 0.45], [1.45, 0.62], [1.3, 0.78], [1.3, 0.001]],
];
pieces.forEach((profile, i) => {
  const geometry = new THREE.LatheGeometry(profile.map(([y, r]) => new THREE.Vector2(r, y)), 36);
  // Cancel the builder's per-piece tone jitter so the pot is one even clay; the
  // tiny step keeps the pieces distinguishable for highlighting.
  const gain = (1 + i * 0.012) / (0.94 + 0.12 * (0.5 + 0.5 * Math.sin(i * 12.9898)));
  b.mesh(geometry, TERRA.map((c) => c * gain));
});

b.build(OUT, { scale: 1, weathering: 0.35 });
