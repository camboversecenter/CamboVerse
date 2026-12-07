/**
 * public/models/krama.glb - ក្រមា (krama): the checked cotton scarf, laid open
 * at one end and folded back twice, with knotted fringe at both ends.
 *
 * A stylized, licence-clean stand-in (CC-BY) authored by the CamboVerse Center,
 * pending a real capture. Run: `node scripts/generate-krama.mjs`
 */
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import * as THREE from "three";
import { createBuilder } from "./lib/temple.mjs";

const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "../public/models/krama.glb");
const b = createBuilder();

const WHITE = [0.86, 0.82, 0.74];
const MID = [0.62, 0.18, 0.18];
const DEEP = [0.33, 0.04, 0.07];
const WIDTH = 1.1, CELL = 0.11, R = 0.085, THICK = 0.012;

// Side view of the cloth: along the table, then folded back over itself twice.
const path = [];
const line = (x0, x1, y) => {
  const n = Math.round(Math.abs(x1 - x0) / CELL);
  for (let i = 0; i < n; i++) path.push([x0 + ((x1 - x0) * i) / n, y]);
};
const turn = (x, y, side) => {
  for (let i = 0; i < 6; i++) {
    const a = -Math.PI / 2 + (Math.PI * i) / 6;
    path.push([x + side * R * Math.cos(a), y + R + R * Math.sin(a)]);
  }
};
line(-1.7, 0.75, 0.03);
const folded = path.length; // everything from here on is the folded stack
turn(0.75, 0.03, 1);
line(0.75, -0.45, 0.03 + 2 * R);
turn(-0.45, 0.03 + 2 * R, -1);
line(-0.45, 0.85, 0.03 + 4 * R);
path.push([0.85, 0.03 + 4 * R]);

const COLS = Math.round(WIDTH / CELL);
const length = [0];
for (let i = 1; i < path.length; i++) length.push(length[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
// Gentle wrinkles so it reads as cloth, not board.
const point = (i, j) => {
  const z = -WIDTH / 2 + (j * WIDTH) / COLS;
  return new THREE.Vector3(path[i][0], path[i][1] + 0.014 * Math.sin(z * 8 + length[i] * 5), z + 0.025 * Math.sin(length[i] * 3.1));
};

function cloth(from, to) {
  for (const [tone, color] of [WHITE, MID, DEEP].entries()) {
    const position = [], normal = [];
    for (let i = from; i < to; i++) {
      for (let j = 0; j < COLS; j++) {
        // Gingham: a red band lengthwise, crosswise, both or neither.
        const dark = (Math.floor(length[i] / CELL + 1e-6) % 2) + (j % 2);
        if (dark !== tone) continue;
        const [p, q, r, s] = [point(i, j), point(i, j + 1), point(i + 1, j + 1), point(i + 1, j)];
        const n = new THREE.Vector3().subVectors(q, p).cross(new THREE.Vector3().subVectors(s, p)).normalize();
        for (const [face, tri] of [[1, [p, q, r, p, r, s]], [-1, [p, r, q, p, s, r]]]) {
          for (const v of tri) {
            position.push(v.x + n.x * THICK * face, v.y + n.y * THICK * face, v.z + n.z * THICK * face);
            normal.push(n.x * face, n.y * face, n.z * face);
          }
        }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(position, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(normal, 3));
    b.mesh(g, color);
  }
}

function fringe(i, direction) {
  for (let j = 0; j <= COLS; j += 0.5) {
    const p = point(i, j);
    b.cyl(0.008, 0.008, 0.18, 4, p.x + direction * 0.09, p.y, p.z, Math.floor(j) % 2 ? MID : WHITE, [0, 0, Math.PI / 2]);
  }
}

fringe(0, -1);
cloth(0, folded);
cloth(folded, path.length - 1);
fringe(path.length - 1, 1);

b.build(OUT, { scale: 1 });
