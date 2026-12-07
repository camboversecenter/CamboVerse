/**
 * Shared helpers for authoring stylized Khmer temple models as binary glTF.
 *
 * Builds meshes from Three.js primitives and serializes POSITION + NORMAL +
 * COLOR_0 by hand (one white PBR material; per-vertex colours carry the stone
 * tone). Vertex colours add cheap realism: height-based weathering (grime low,
 * lighter up), gentle ambient darkening, and slight per-part tone variation -
 * so the models read as aged sandstone rather than flat blocks.
 */
import * as THREE from "three";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";

export const SAND = [0.4, 0.32, 0.22];
export const DARK_SAND = [0.3, 0.24, 0.17];
export const MOSS = [0.26, 0.28, 0.19];
export const WOOD = [0.33, 0.27, 0.2];
export const ROCK = [0.34, 0.31, 0.27];
export const CREAM = [0.74, 0.68, 0.52];
export const GOLD = [0.82, 0.6, 0.2];
export const ROOF = [0.66, 0.3, 0.16];
export const PINK_SAND = [0.58, 0.34, 0.27];
export const PINK_DARK = [0.46, 0.26, 0.21];

export function createBuilder() {
  const parts = []; // { geom, color:[r,g,b] }

  const push = (geom, color) => parts.push({ geom, color });

  function box(w, h, d, x, y, z, color = SAND) {
    const g = new THREE.BoxGeometry(w, h, d).toNonIndexed();
    g.translate(x, y, z);
    push(g, color);
  }
  function cyl(rt, rb, h, seg, x, y, z, color = SAND, rot) {
    const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed();
    if (rot) g.rotateX(rot[0]), g.rotateZ(rot[2] ?? 0);
    g.translate(x, y, z);
    push(g, color);
  }
  /**
   * @param seg Longitudinal segments (latitudinal is half). Default 10 is right
   *        for a lotus finial you stand next to; a tree canopy thirty metres
   *        away needs 5 and costs a quarter as much. toNonIndexed() triples
   *        every vertex, so this multiplier is not academic - a forecourt of
   *        thirty saplings at the default put a 327 KB model up to 2.9 MB.
   */
  function sphere(r, x, y, z, color = SAND, scaleY = 1, seg = 10) {
    const g = new THREE.SphereGeometry(r, seg, Math.max(3, Math.round(seg / 2))).toNonIndexed();
    if (scaleY !== 1) g.scale(1, scaleY, 1);
    g.translate(x, y, z);
    push(g, color);
  }
  function cone(r, h, seg, x, y, z, color = SAND, rot) {
    const g = new THREE.ConeGeometry(r, h, seg).toNonIndexed();
    if (rot) {
      if (rot[0]) g.rotateX(rot[0]);
      if (rot[1]) g.rotateY(rot[1]);
      if (rot[2]) g.rotateZ(rot[2]);
    }
    g.translate(x, y, z);
    push(g, color);
  }

  /** Any authored triangle mesh (position + normal), one tone. */
  function mesh(geom, color = SAND) {
    push(geom.index ? geom.toNonIndexed() : geom, color);
  }

  /** A tapered, tiered prang tower with cornices, base molding and a curved
   *  lotus finial. `faces` adds four outward faces near the top (Bayon). */
  function tower(cx, cz, baseW, y0, totalH, tiers, { faces = false, color = SAND } = {}) {
    const th = totalH / tiers;
    // base molding
    box(baseW * 1.12, th * 0.35, baseW * 1.12, cx, y0 + th * 0.17, cz, DARK_SAND);
    for (let i = 0; i < tiers; i++) {
      const w = baseW * (1 - 0.52 * (i / tiers));
      const y = y0 + (i + 0.5) * th;
      box(w, th, w, cx, y, cz, color);
      // cornice overhang at the top of each tier
      box(w * 1.14, th * 0.16, w * 1.14, cx, y0 + (i + 1) * th - th * 0.08, cz, color);
    }
    if (faces) {
      const fy = y0 + totalH * 0.72;
      const fw = baseW * (1 - 0.52 * 0.72);
      const half = fw / 2;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const px = cx + dx * (half + 0.03);
        const pz = cz + dz * (half + 0.03);
        if (dx !== 0) box(0.12, 0.4, 0.36, px, fy, pz, color);
        else box(0.36, 0.4, 0.12, px, fy, pz, color);
        const rot = dx === 1 ? [0, 0, -Math.PI / 2] : dx === -1 ? [0, 0, Math.PI / 2] : dz === 1 ? [Math.PI / 2, 0, 0] : [-Math.PI / 2, 0, 0];
        cone(0.07, 0.2, 6, cx + dx * (half + 0.12), fy - 0.03, cz + dz * (half + 0.12), color, rot);
      }
    }
    // curved lotus finial: stacked shrinking discs + bud + tip
    const top = y0 + totalH;
    cyl(baseW * 0.3, baseW * 0.36, 0.14, 10, cx, top + 0.07, cz, color);
    cyl(baseW * 0.2, baseW * 0.28, 0.16, 10, cx, top + 0.22, cz, color);
    cone(baseW * 0.2, 0.5, 10, cx, top + 0.5, cz, color); // bud
    cone(baseW * 0.06, 0.18, 6, cx, top + 0.82, cz, color); // tip
  }

  /**
   * @param weathering How much the height-based grime gradient applies, 0–1.
   *        1 is the temple default (dark at the base, bleached at the top),
   *        which is right for aged sandstone and wrong for a building finished
   *        last year - a new painted block reads as dirty rather than new.
   *        Lower it for modern buildings; 0 keeps only the per-part tone jitter
   *        that stops flat colour looking like a screenshot of a colour picker.
   */
  function build(OUT, { scale = 1, weathering = 1 } = {}) {
    const posChunks = parts.map((p) => p.geom.attributes.position.array);
    const normChunks = parts.map((p) => p.geom.attributes.normal.array);
    const vertCount = posChunks.reduce((n, a) => n + a.length / 3, 0);
    const position = new Float32Array(vertCount * 3);
    const normal = new Float32Array(vertCount * 3);
    const color = new Float32Array(vertCount * 3);

    let o = 0;
    for (let pi = 0; pi < parts.length; pi++) {
      const pos = posChunks[pi];
      position.set(pos, o);
      normal.set(normChunks[pi], o);
      // deterministic per-part tone jitter
      const tint = 0.94 + 0.12 * (0.5 + 0.5 * Math.sin(pi * 12.9898));
      const [cr, cg, cb] = parts[pi].color;
      for (let v = 0; v < pos.length; v += 3) {
        const wy = pos[v + 1] * scale;
        // weathering: darker near the ground, lighter higher up
        const aged = Math.max(0.62, Math.min(1.12, 0.74 + 0.05 * wy));
        const shade = (1 + (aged - 1) * weathering) * tint;
        color[o + v] = cr * shade;
        color[o + v + 1] = cg * shade;
        color[o + v + 2] = cb * shade;
      }
      o += pos.length;
    }

    for (let i = 0; i < position.length; i++) position[i] *= scale;

    const min = [Infinity, Infinity, Infinity];
    const max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < position.length; i += 3)
      for (let k = 0; k < 3; k++) {
        min[k] = Math.min(min[k], position[i + k]);
        max[k] = Math.max(max[k], position[i + k]);
      }

    const posB = Buffer.from(position.buffer, position.byteOffset, position.byteLength);
    const normB = Buffer.from(normal.buffer, normal.byteOffset, normal.byteLength);
    const colB = Buffer.from(color.buffer, color.byteOffset, color.byteLength);
    const bin = Buffer.concat([posB, normB, colB]);

    const gltf = {
      asset: { version: "2.0", generator: "CamboVerse temple builder" },
      scene: 0,
      scenes: [{ nodes: [0] }],
      nodes: [{ mesh: 0 }],
      meshes: [{ primitives: [{ attributes: { POSITION: 0, NORMAL: 1, COLOR_0: 2 }, material: 0, mode: 4 }] }],
      materials: [{ pbrMetallicRoughness: { baseColorFactor: [1, 1, 1, 1], metallicFactor: 0, roughnessFactor: 0.95 } }],
      buffers: [{ byteLength: bin.length }],
      bufferViews: [
        { buffer: 0, byteOffset: 0, byteLength: posB.length, target: 34962 },
        { buffer: 0, byteOffset: posB.length, byteLength: normB.length, target: 34962 },
        { buffer: 0, byteOffset: posB.length + normB.length, byteLength: colB.length, target: 34962 },
      ],
      accessors: [
        { bufferView: 0, componentType: 5126, count: vertCount, type: "VEC3", min, max },
        { bufferView: 1, componentType: 5126, count: vertCount, type: "VEC3" },
        { bufferView: 2, componentType: 5126, count: vertCount, type: "VEC3" },
      ],
    };

    const pad = (buf, fill) => {
      const rem = buf.length % 4;
      return rem === 0 ? buf : Buffer.concat([buf, Buffer.alloc(4 - rem, fill)]);
    };
    const jsonChunk = pad(Buffer.from(JSON.stringify(gltf), "utf8"), 0x20);
    const binChunk = pad(bin, 0x00);
    const total = 12 + 8 + jsonChunk.length + 8 + binChunk.length;
    const header = Buffer.alloc(12);
    header.writeUInt32LE(0x46546c67, 0);
    header.writeUInt32LE(2, 4);
    header.writeUInt32LE(total, 8);
    const jh = Buffer.alloc(8);
    jh.writeUInt32LE(jsonChunk.length, 0);
    jh.writeUInt32LE(0x4e4f534a, 4);
    const bh = Buffer.alloc(8);
    bh.writeUInt32LE(binChunk.length, 0);
    bh.writeUInt32LE(0x004e4942, 4);

    mkdirSync(dirname(OUT), { recursive: true });
    writeFileSync(OUT, Buffer.concat([header, jh, jsonChunk, bh, binChunk]));
    console.log(`wrote ${OUT} - ${vertCount} verts, ${(total / 1024).toFixed(1)} KB`);
  }

  /**
   * Sample the accumulated surfaces into a Gaussian-splat cloud and write the
   * antimatter15 ".splat" binary (32 bytes/splat: pos f32×3, scale f32×3, color
   * rgba u8×4, rotation u8×4). Isotropic splats (equal scale) so rotation is
   * irrelevant. Colours reuse the same weathering, gamma-corrected to sRGB.
   * A synthetic, license-clean stand-in for a real photoreal capture.
   */
  function buildSplat(OUT, { modelScale = 1, splatScale = 0.045, count = 40000, alpha = 220 } = {}) {
    const toByte = (lin) => Math.max(0, Math.min(255, Math.round(Math.pow(Math.min(1, Math.max(0, lin)), 1 / 2.2) * 255)));
    const shadeAt = (py, tint) => Math.max(0.62, Math.min(1.12, 0.74 + 0.05 * py * modelScale)) * tint;

    // Collect triangles with per-vertex colour + area.
    const tris = [];
    let totalArea = 0;
    parts.forEach((part, pi) => {
      const pos = part.geom.attributes.position.array;
      const [cr, cg, cb] = part.color;
      const tint = 0.94 + 0.12 * (0.5 + 0.5 * Math.sin(pi * 12.9898));
      for (let v = 0; v < pos.length; v += 9) {
        const P = [
          [pos[v], pos[v + 1], pos[v + 2]],
          [pos[v + 3], pos[v + 4], pos[v + 5]],
          [pos[v + 6], pos[v + 7], pos[v + 8]],
        ];
        const C = P.map(([, y]) => {
          const s = shadeAt(y, tint);
          return [cr * s, cg * s, cb * s];
        });
        const ux = P[1][0] - P[0][0], uy = P[1][1] - P[0][1], uz = P[1][2] - P[0][2];
        const wx = P[2][0] - P[0][0], wy = P[2][1] - P[0][1], wz = P[2][2] - P[0][2];
        const cxp = uy * wz - uz * wy, cyp = uz * wx - ux * wz, czp = ux * wy - uy * wx;
        const area = 0.5 * Math.sqrt(cxp * cxp + cyp * cyp + czp * czp);
        if (area <= 0) continue;
        tris.push({ P, C, area });
        totalArea += area;
      }
    });

    const rec = [];
    for (const { P, C, area } of tris) {
      const n = Math.max(1, Math.round((count * area) / totalArea));
      for (let k = 0; k < n; k++) {
        let a = Math.random(), b2 = Math.random();
        if (a + b2 > 1) { a = 1 - a; b2 = 1 - b2; }
        const w0 = 1 - a - b2;
        const px = (P[0][0] * w0 + P[1][0] * a + P[2][0] * b2) * modelScale;
        const py = (P[0][1] * w0 + P[1][1] * a + P[2][1] * b2) * modelScale;
        const pz = (P[0][2] * w0 + P[1][2] * a + P[2][2] * b2) * modelScale;
        const r = C[0][0] * w0 + C[1][0] * a + C[2][0] * b2;
        const g = C[0][1] * w0 + C[1][1] * a + C[2][1] * b2;
        const bl = C[0][2] * w0 + C[1][2] * a + C[2][2] * b2;
        // drei's Splat expects the 3DGS convention (Y-down, Z-flipped) and
        // un-flips on load; pre-flip Y and Z (180° about X) so our Three-native
        // Y-up cloud ends up upright, not underground.
        rec.push([px, -py, -pz, toByte(r), toByte(g), toByte(bl)]);
      }
    }

    const buf = Buffer.alloc(rec.length * 32);
    rec.forEach((s, i) => {
      const o = i * 32;
      buf.writeFloatLE(s[0], o);
      buf.writeFloatLE(s[1], o + 4);
      buf.writeFloatLE(s[2], o + 8);
      buf.writeFloatLE(splatScale, o + 12);
      buf.writeFloatLE(splatScale, o + 16);
      buf.writeFloatLE(splatScale, o + 20);
      buf[o + 24] = s[3];
      buf[o + 25] = s[4];
      buf[o + 26] = s[5];
      buf[o + 27] = alpha;
      // Unit quaternion (0,0,0,1); isotropic so orientation is irrelevant, but
      // it must be non-degenerate or the covariance is NaN (invisible splats).
      buf[o + 28] = 128;
      buf[o + 29] = 128;
      buf[o + 30] = 128;
      buf[o + 31] = 255;
    });
    mkdirSync(dirname(OUT), { recursive: true });
    writeFileSync(OUT, buf);
    console.log(`wrote ${OUT} - ${rec.length} splats, ${(buf.length / 1024).toFixed(1)} KB`);
  }

  return { box, cyl, cone, sphere, mesh, tower, build, buildSplat };
}
