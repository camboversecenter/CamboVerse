/**
 * public/models/roteh-koh.glb
 * Run: node scripts/generate-rotehkoh.mjs
 */
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createBuilder } from "./lib/temple.mjs";

const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "../public/models/roteh-koh.glb");
const b = createBuilder();

// Use generic wood colors from the builder (or just hardcode HEX if not exported)
// Actually, I'll just use RGB values.
const WOOD_DARK = [0.35, 0.22, 0.13];
const WOOD_LIGHT = [0.55, 0.40, 0.25];

// Axle
b.box(2.2, 0.15, 0.15, 0, 0.8, 0, WOOD_DARK);

// Wheels: round rim, spokes and hub, standing in the Y-Z plane on the axle.
const RADIUS = 0.68, RIM = 20, SPOKES = 12, Y = 0.8;
for (const x of [-1.0, 1.0]) {
  const chord = 2 * RADIUS * Math.sin(Math.PI / RIM) * 1.08;
  for (let i = 0; i < RIM; i++) {
    const a = (i / RIM) * Math.PI * 2;
    b.cyl(0.07, 0.07, chord, 8, x, Y + RADIUS * Math.cos(a), RADIUS * Math.sin(a), WOOD_LIGHT, [a + Math.PI / 2]);
  }
  for (let i = 0; i < SPOKES; i++) {
    const a = (i / SPOKES) * Math.PI * 2;
    b.cyl(0.035, 0.05, RADIUS, 6, x, Y + (RADIUS / 2) * Math.cos(a), (RADIUS / 2) * Math.sin(a), WOOD_LIGHT, [a]);
  }
  b.cyl(0.15, 0.15, 0.28, 14, x, Y, 0, WOOD_DARK, [0, 0, Math.PI / 2]);
}

// Cart bed
b.box(1.5, 0.1, 2.5, 0, 1.0, 0.5, WOOD_DARK);
// Side rails
b.box(0.1, 0.4, 2.5, -0.7, 1.2, 0.5, WOOD_LIGHT);
b.box(0.1, 0.4, 2.5,  0.7, 1.2, 0.5, WOOD_LIGHT);
// Front/back rails
b.box(1.5, 0.4, 0.1, 0, 1.2, 1.7, WOOD_LIGHT);
b.box(1.5, 0.4, 0.1, 0, 1.2, -0.7, WOOD_LIGHT);

// Drawpole (stretching forward to oxen)
b.box(0.15, 0.15, 3.5, 0, 0.9, -2.0, WOOD_DARK);
// Crossbar for oxen
b.box(1.4, 0.15, 0.15, 0, 0.9, -3.6, WOOD_LIGHT);

b.build(OUT, { scale: 0.6 });
