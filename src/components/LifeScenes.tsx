import { useLayoutEffect, useMemo, useRef } from 'react';
import { Sky } from '@react-three/drei';
import { useXR } from '@react-three/xr';
import { CatmullRomCurve3, Color, DoubleSide, Euler, ExtrudeGeometry, Matrix4, Quaternion, Shape, Vector3, type InstancedMesh } from 'three';
import type { Setting } from '../khmerLife';
import { Cow, KhmerYard } from './KhmerYard';

/**
 * The scenes Khmer Life objects stand in, one per section of the page:
 * river bank (fishing), Khmer kitchen, eating room (snacks), under the house
 * (cloth and bedding), music class (instruments). Farm things and houses use
 * the village yard in `KhmerYard.tsx`.
 *
 * Illustrative, not reconstructions of a specific place. Every room is closed
 * on all four sides so the visitor can orbit right round and never see an
 * unfinished edge; walls are one-sided planes facing in, so a wall between the
 * camera and the object is invisible from behind and never blocks the view.
 *
 * Normal tier (the ~$150 Android baseline): no shadows, low segment counts,
 * repeated things drawn as one instanced mesh. Ultra adds shadows, rounder
 * shapes and a few extra props. Detail degrades, the room does not.
 */
type Vec = [number, number, number];

/** Height the object stands at in each scene: on a table, a bed, or the floor. */
export const DINING_TABLE = 1.05;
export const BAMBOO_BED = 1.35;
export const SCENE_LIFT: Record<Setting, number> = { yard: 0, river: 0, kitchen: 0, dining: DINING_TABLE, underhouse: BAMBOO_BED, music: 0 };

/** Repeatable scatter: the same scene on every visit. */
const rnd = (n: number) => { const v = Math.sin(n * 91.7) * 43758.5453; return v - Math.floor(v); };

// ── small building blocks ────────────────────────────────────────────────────

function B({ at, size, color, rot, sh, rough = .9 }: { at: Vec; size: Vec; color: string; rot?: Vec; sh?: boolean; rough?: number }) {
  return <mesh position={at} rotation={rot} castShadow={sh} receiveShadow={sh}>
    <boxGeometry args={size} /><meshStandardMaterial color={color} roughness={rough} />
  </mesh>;
}
function Cyl({ at, args, color, rot, scale, sh, rough = .85, emissive }: { at: Vec; args: [number, number, number, number]; color: string; rot?: Vec; scale?: Vec; sh?: boolean; rough?: number; emissive?: string }) {
  return <mesh position={at} rotation={rot} scale={scale} castShadow={sh}>
    <cylinderGeometry args={args} /><meshStandardMaterial color={color} roughness={rough} emissive={emissive ?? '#000'} emissiveIntensity={emissive ? 1.4 : 0} />
  </mesh>;
}
function Sph({ at, r, color, scale, s, sh, rough = .8, emissive }: { at: Vec; r: number; color: string; scale?: Vec; s: number; sh?: boolean; rough?: number; emissive?: string }) {
  return <mesh position={at} scale={scale} castShadow={sh}>
    <sphereGeometry args={[r, s, Math.max(4, Math.ceil(s / 2))]} /><meshStandardMaterial color={color} roughness={rough} emissive={emissive ?? '#000'} emissiveIntensity={emissive ? 1.6 : 0} />
  </mesh>;
}
/** One-sided plane: visible from the side its normal faces, invisible from behind. */
function P({ at, size, color, rot, rough = 1, side }: { at: Vec; size: [number, number]; color: string; rot?: Vec; rough?: number; side?: typeof DoubleSide }) {
  return <mesh position={at} rotation={rot} receiveShadow>
    <planeGeometry args={size} /><meshStandardMaterial color={color} roughness={rough} side={side} />
  </mesh>;
}

/** Many copies of one shape as a single draw call; matrices are built once. */
function Inst({ items, colors, sh, children }: { items: Matrix4[]; colors?: string[]; sh?: boolean; children: React.ReactNode }) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current!;
    items.forEach((m, i) => { mesh.setMatrixAt(i, m); if (colors) mesh.setColorAt(i, new Color(colors[i % colors.length])); });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
  }, [items, colors]);
  return <instancedMesh key={items.length} ref={ref} args={[undefined, undefined, items.length]} castShadow={sh} receiveShadow={sh} frustumCulled={false}>{children}</instancedMesh>;
}
const M = (p: Vec, r: Vec = [0, 0, 0], s: Vec | number = 1) =>
  new Matrix4().compose(new Vector3(...p), new Quaternion().setFromEuler(new Euler(...r)), typeof s === 'number' ? new Vector3(s, s, s) : new Vector3(...s));

/** Sugar palms as two draw calls however many there are. */
function palmGrove(list: [number, number, number, number][]) {
  const trunks: Matrix4[] = [], fronds: Matrix4[] = [];
  for (const [x, z, scale, spin] of list) {
    const base = M([x, 0, z], [0, spin, 0], scale);
    trunks.push(base.clone().multiply(M([0, 2.15, 0])));
    for (let i = 0; i < 9; i++) fronds.push(base.clone().multiply(M([0, 4.25, 0], [0, i / 9 * Math.PI * 2, 0])).multiply(M([.75, -.1, 0], [0, 0, -.5])));
  }
  return { trunks, fronds };
}
function Palms({ grove, sh }: { grove: ReturnType<typeof palmGrove>; sh?: boolean }) {
  return <>
    <Inst items={grove.trunks} sh={sh}><cylinderGeometry args={[.08, .16, 4.3, 6]} /><meshStandardMaterial color="#7c6748" roughness={1} /></Inst>
    <Inst items={grove.fronds} sh={sh}><boxGeometry args={[1.5, .05, .28]} /><meshStandardMaterial color="#3f6f2f" roughness={1} /></Inst>
  </>;
}

/** A banana clump: a soft trunk and six broad leaves. */
function Banana({ at, k = 1 }: { at: Vec; k?: number }) {
  return <group position={at} scale={k}>
    <Cyl at={[0, .8, 0]} args={[.09, .15, 1.6, 6]} color="#7d8a45" />
    {[0, 1, 2, 3, 4, 5].map(i => <group key={i} position={[0, 1.55, 0]} rotation={[0, i * 1.05 + .3, 0]}>
      <Sph at={[.62, .3 - (i % 2) * .14, 0]} r={1} s={7} scale={[.8, .035, .26]} color={i % 2 ? '#4f8a34' : '#639c3b'} />
    </group>)}
  </group>;
}

/** A slightly sagging gable roof, ridge along x, eaves at y = 0. */
function GableRoof({ at, width, height, length, color }: { at: Vec; width: number; height: number; length: number; color: string }) {
  const geometry = useMemo(() => {
    const shape = new Shape();
    shape.moveTo(-width / 2, 0);
    shape.quadraticCurveTo(-width * .17, height * .3, 0, height);
    shape.quadraticCurveTo(width * .17, height * .3, width / 2, 0);
    shape.closePath();
    const g = new ExtrudeGeometry(shape, { depth: length, bevelEnabled: false, curveSegments: 6 });
    g.translate(0, 0, -length / 2);
    return g;
  }, [width, height, length]);
  return <mesh geometry={geometry} position={at} rotation={[0, Math.PI / 2, 0]}><meshStandardMaterial color={color} roughness={.9} /></mesh>;
}

/** A plain village stilt house for the far distance: posts, box, gable roof. */
function FarHouse({ at, turn = 0, k = 1, wall = '#8a5f3c', roof = '#9c4f2c' }: { at: Vec; turn?: number; k?: number; wall?: string; roof?: string }) {
  return <group position={at} rotation={[0, turn, 0]} scale={k}>
    {[[-2.6, -1.6], [2.6, -1.6], [-2.6, 1.6], [2.6, 1.6], [0, -1.6], [0, 1.6]].map(([x, z]) => <B key={`${x}${z}`} at={[x, 1.1, z]} size={[.25, 2.2, .25]} color="#4d3420" />)}
    <B at={[0, 2.25, 0]} size={[6, .2, 3.8]} color="#5d3e24" />
    <B at={[0, 3.35, 0]} size={[5.6, 2, 3.4]} color={wall} />
    <GableRoof at={[0, 4.3, 0]} width={4.6} height={2.8} length={6.6} color={roof} />
  </group>;
}

/** Sky, sun and fill; the sun casts shadows only at the Ultra tier. */
function Light({ detailed, sun = [10, 14, 9], warm = '#ffdfae', ambient = .4, sky = true }: { detailed: boolean; sun?: Vec; warm?: string; ambient?: number; sky?: boolean }) {
  return <>
    {sky && <Sky sunPosition={[sun[0], sun[1] * .5, sun[2]]} turbidity={6} rayleigh={1.2} />}
    <ambientLight intensity={ambient} color="#fff0dc" />
    <hemisphereLight args={['#fff3e0', '#7a5434', .7]} />
    <directionalLight position={sun} intensity={1.7} color={warm} castShadow={detailed}
      shadow-mapSize={[2048, 2048]} shadow-bias={-.0004} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />
  </>;
}

/**
 * A wall built round its openings, in its own frame: x along the wall from
 * -length/2, y up, facing +z. Each hole is [centre x, width, bottom, top].
 */
function Wall({ length, height, holes = [], color }: { length: number; height: number; holes?: [number, number, number, number][]; color: string }) {
  const pieces: { x: number; y: number; w: number; h: number }[] = [];
  let from = -length / 2;
  for (const [cx, w, y0, y1] of [...holes].sort((a, b) => a[0] - b[0])) {
    const l = cx - w / 2, r = cx + w / 2;
    if (l > from) pieces.push({ x: (from + l) / 2, y: height / 2, w: l - from, h: height });
    if (y0 > 0) pieces.push({ x: cx, y: y0 / 2, w, h: y0 });
    if (y1 < height) pieces.push({ x: cx, y: (y1 + height) / 2, w, h: height - y1 });
    from = r;
  }
  if (from < length / 2) pieces.push({ x: (from + length / 2) / 2, y: height / 2, w: length / 2 - from, h: height });
  return <>{pieces.map((p, i) => <P key={i} at={[p.x, p.y, 0]} size={[p.w, p.h]} color={color} />)}</>;
}

/** A window frame with both shutters swung open, in a wall's frame. */
function Window({ x, w, y0, y1, frame = '#5c3a20', shutter = '#6f4a2a', sh }: { x: number; w: number; y0: number; y1: number; frame?: string; shutter?: string; sh?: boolean }) {
  const h = y1 - y0, y = (y0 + y1) / 2;
  return <group>
    <B at={[x, y0, .08]} size={[w + .4, .2, .3]} color={frame} />
    <B at={[x, y1, .08]} size={[w + .4, .2, .3]} color={frame} />
    {[-1, 1].map(s => <B key={s} at={[x + s * (w / 2 + .1), y, .08]} size={[.2, h, .3]} color={frame} />)}
    {[-1, 1].map(s => <B key={`s${s}`} at={[x + s * (w / 2 + .62), y, .5]} size={[w / 2, h, .1]} rot={[0, s * -.9, 0]} color={shutter} sh={sh} />)}
  </group>;
}

/** Four inward-facing walls round a room; `wall` gets each wall's frame. */
function Room({ x, back, front, height, color, holes, children }: {
  x: number; back: number; front: number; height: number; color: string;
  holes?: Partial<Record<'back' | 'left' | 'right' | 'front', [number, number, number, number][]>>;
  children?: Partial<Record<'back' | 'left' | 'right' | 'front', React.ReactNode>>;
}) {
  const depth = front - back, mid = (front + back) / 2;
  return <>
    <group position={[0, 0, back]}><Wall length={x * 2} height={height} holes={holes?.back} color={color} />{children?.back}</group>
    <group position={[0, 0, front]} rotation={[0, Math.PI, 0]}><Wall length={x * 2} height={height} holes={holes?.front} color={color} />{children?.front}</group>
    <group position={[-x, 0, mid]} rotation={[0, Math.PI / 2, 0]}><Wall length={depth} height={height} holes={holes?.left} color={color} />{children?.left}</group>
    <group position={[x, 0, mid]} rotation={[0, -Math.PI / 2, 0]}><Wall length={depth} height={height} holes={holes?.right} color={color} />{children?.right}</group>
  </>;
}

/** Outside a room: grass, a few palms and a far house, seen through windows. */
const OUTSIDE = palmGrove([[-30, -22, 1.3, 1], [-12, -30, 1.4, 2.4], [8, -34, 1.2, .3], [26, -24, 1.35, 1.7], [36, 4, 1.3, .8], [34, 22, 1.2, 2.2], [-36, 10, 1.3, 1.4], [-34, 28, 1.25, .5], [-6, 42, 1.3, 2], [16, 40, 1.2, 1.1]]);
function Outside({ detailed }: { detailed: boolean }) {
  return <>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -.3, 0]}><planeGeometry args={[400, 400]} /><meshStandardMaterial color="#7c9a42" roughness={1} /></mesh>
    <Palms grove={OUTSIDE} />
    <FarHouse at={[-22, -.3, -40]} turn={.3} k={1.4} />
    <FarHouse at={[30, -.3, -36]} turn={-.4} k={1.2} wall="#9a6b45" />
    {detailed && <FarHouse at={[42, -.3, 30]} turn={1.4} k={1.3} />}
  </>;
}

/** Floor boards: one plank colour and thin dark seams, as two draw calls. */
function Boards({ x, back, front, color, seam, step = 1.2 }: { x: number; back: number; front: number; color: string; seam: string; step?: number }) {
  const seams = useMemo(() => Array.from({ length: Math.floor(x * 2 / step) }, (_, i) => M([-x + step * (i + 1), .004, (front + back) / 2])), [x, back, front, step]);
  return <>
    <B at={[0, -.15, (front + back) / 2]} size={[x * 2, .3, front - back]} color={color} />
    <Inst items={seams}><boxGeometry args={[.04, .002, front - back]} /><meshStandardMaterial color={seam} roughness={1} /></Inst>
  </>;
}

/** A ceiling of boards, facing down: seen from inside, invisible from above. */
function Ceiling({ x, back, front, y, color }: { x: number; back: number; front: number; y: number; color: string }) {
  return <P at={[0, y, (front + back) / 2]} size={[x * 2, front - back]} rot={[Math.PI / 2, 0, 0]} color={color} />;
}

/** Woven mat with a darker border and a few stripes. */
function Mat({ at, w, d, edge = '#8d4f33', field = '#d2b06e', stripe = '#a8743f' }: { at: Vec; w: number; d: number; edge?: string; field?: string; stripe?: string }) {
  return <group position={at}>
    <B at={[0, .012, 0]} size={[w, .02, d]} color={edge} />
    <B at={[0, .02, 0]} size={[w - .5, .02, d - .5]} color={field} />
    {[-.3, -.1, .1, .3].map(k => <B key={k} at={[0, .032, k * d]} size={[w - .5, .004, .1]} color={stripe} />)}
  </group>;
}

/** Clay water jar (ពាង) with a wooden lid. */
function Jar({ at, k = 1, color = '#5e3b25', s }: { at: Vec; k?: number; color?: string; s: number }) {
  return <group position={at} scale={k}>
    <Sph at={[0, .62, 0]} r={.62} s={s} scale={[1, .95, 1]} color={color} rough={.55} />
    <Cyl at={[0, 1.2, 0]} args={[.34, .4, .2, s]} color={color} rough={.55} />
    <Cyl at={[0, 1.33, 0]} args={[.42, .42, .06, s]} color="#7a5232" />
  </group>;
}

// ── river bank: fishing and the water ────────────────────────────────────────

const RIVER_PALMS = palmGrove([
  [-40, -58, 1.4, 1], [-28, -62, 1.3, 2], [-14, -60, 1.5, .4], [2, -63, 1.3, 1.8], [18, -59, 1.4, .9], [34, -62, 1.3, 2.6], [48, -58, 1.4, .2],
  [-24, 14, 1.3, 1.2], [-30, 26, 1.4, .3], [22, 18, 1.3, 2.1], [30, 30, 1.25, .7], [6, 34, 1.4, 1.5], [-36, -2, 1.2, 2.8], [38, -1, 1.3, 1.9],
]);
const REEDS = Array.from({ length: 120 }, (_, i) => {
  const side = i % 2 ? 1 : -1;
  const x = side * (8 + rnd(i) * 30);
  return M([x, -.1, -4.2 - rnd(i + 7) * 2.6], [(rnd(i + 3) - .5) * .25, 0, (rnd(i + 5) - .5) * .3], [1, .7 + rnd(i + 11) * .9, 1]);
});
const STAKES = Array.from({ length: 22 }, (_, i) => M([14 + i * 1.1, -.2, -16 - Math.sin(i * .35) * 2], [0, 0, (rnd(i) - .5) * .12]));
const RIPPLES = Array.from({ length: 40 }, (_, i) => M([-50 + rnd(i) * 100, -.58, -8 - rnd(i + 2) * 48], [-Math.PI / 2, 0, 0], [1 + rnd(i + 4) * 3, .12, 1]));

function Boat({ at, turn, detailed }: { at: Vec; turn: number; detailed: boolean }) {
  const s = detailed ? 14 : 7;
  return <group position={at} rotation={[0, turn, 0]}>
    <Sph at={[0, 0, 0]} r={1} s={s} scale={[3.6, .55, .85]} color="#5a3a22" />
    <B at={[0, .32, 0]} size={[6.2, .08, 1.3]} color="#6e4a2c" />
    <mesh position={[0, .55, 0]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1]}>
      <cylinderGeometry args={[.9, .9, 2.4, s, 1, true, 0, Math.PI]} />
      <meshStandardMaterial color="#a9874d" roughness={1} side={DoubleSide} />
    </mesh>
    <Cyl at={[2.6, .9, 0]} args={[.03, .03, 2.6, 5]} rot={[0, 0, .9]} color="#7a6040" />
  </group>;
}

/** The lift net (ឆ្នុក) standing in the shallows: crossed bamboo and a net. */
function LiftNet({ at }: { at: Vec }) {
  return <group position={at}>
    {[[1, 1], [-1, 1], [1, -1], [-1, -1]].map(([a, b]) => <Cyl key={`${a}${b}`} at={[a * 1.1, 1.8, b * 1.1]} args={[.05, .06, 4.6, 5]} rot={[b * .5, 0, -a * .5]} color="#b39a5c" />)}
    <Cyl at={[0, 3.9, 0]} args={[.06, .06, 6.5, 5]} rot={[0, 0, 1.1]} color="#a78f55" />
    <P at={[0, -.3, 0]} size={[3.6, 3.6]} rot={[-Math.PI / 2, 0, 0]} color="#3a3c33" side={DoubleSide} />
  </group>;
}

function River({ detailed }: { detailed: boolean }) {
  const sh = detailed;
  return <>
    <Light detailed={detailed} sun={[14, 12, 6]} />
    <fog attach="fog" args={['#dbe4e6', 40, 120]} />
    {/* the near bank, the slope down to the water, and the far bank */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 96]} receiveShadow><planeGeometry args={[400, 200]} /><meshStandardMaterial color="#789343" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .01, -1.2]} receiveShadow><planeGeometry args={[400, 2.4]} /><meshStandardMaterial color="#8b7553" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2 + .45, 0, 0]} position={[0, -.3, -3.3]}><planeGeometry args={[400, 2]} /><meshStandardMaterial color="#6f5a3e" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -.6, -34]}><planeGeometry args={[400, 64]} /><meshStandardMaterial color="#6d8a7c" roughness={.25} metalness={.15} /></mesh>
    <Inst items={RIPPLES}><planeGeometry args={[1, 1]} /><meshStandardMaterial color="#8fa89a" roughness={.3} transparent opacity={.55} /></Inst>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -.4, -166]}><planeGeometry args={[400, 200]} /><meshStandardMaterial color="#7a9446" roughness={1} /></mesh>
    {/* the trodden landing the object rests on */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .02, 1]} scale={[1.5, 1, 1]} receiveShadow><circleGeometry args={[5.5, detailed ? 40 : 20]} /><meshStandardMaterial color="#a08766" roughness={1} /></mesh>

    <Inst items={REEDS} sh={sh}><coneGeometry args={[.18, 1.6, 4]} /><meshStandardMaterial color="#6d8f3a" roughness={1} /></Inst>
    <Inst items={STAKES}><cylinderGeometry args={[.05, .06, 2.4, 5]} /><meshStandardMaterial color="#8a7148" roughness={1} /></Inst>

    {/* a plank jetty with a boat tied at its end */}
    <group position={[-10, 0, -3]}>
      <B at={[0, .25, -6]} size={[1.8, .12, 13]} color="#7b5634" sh={sh} />
      {[-1, 1].flatMap(s => [-.5, -4, -8, -12].map(z => <Cyl key={`${s}${z}`} at={[s * .8, -.5, z]} args={[.08, .09, 1.8, 6]} color="#5b4129" />))}
    </group>
    <Boat at={[-6.6, -.55, -13]} turn={.12} detailed={detailed} />
    <LiftNet at={[9, -.6, -11]} />

    {/* on the near bank: a drying rack of nets, a stilt house behind, palms */}
    <group position={[13, 0, 4]} rotation={[0, -.5, 0]}>
      {[-2, 2].map(x => <Cyl key={x} at={[x, 1.3, 0]} args={[.07, .08, 2.6, 6]} color="#8a6e45" />)}
      <Cyl at={[0, 2.55, 0]} args={[.05, .05, 4.4, 5]} rot={[0, 0, Math.PI / 2]} color="#8a6e45" />
      <P at={[0, 1.7, 0]} size={[3.8, 1.7]} color="#4c4a3d" side={DoubleSide} />
    </group>
    <FarHouse at={[-18, 0, 20]} turn={.6} k={1.5} />
    <FarHouse at={[24, 0, 26]} turn={-.4} k={1.3} wall="#9a6b45" />
    <Banana at={[-11, 0, 9]} k={1.4} /><Banana at={[16, 0, 12]} k={1.2} /><Banana at={[-26, 0, 4]} k={1.3} />
    <Palms grove={RIVER_PALMS} sh={sh} />
    {/* across the water: a village on stilts */}
    <FarHouse at={[-22, -.4, -66]} turn={.1} k={1.6} />
    <FarHouse at={[6, -.4, -68]} turn={-.2} k={1.5} wall="#7d5a3a" />
    <FarHouse at={[30, -.4, -65]} turn={.3} k={1.6} roof="#8a4a2a" />
  </>;
}

// ── Khmer kitchen (ផ្ទះបាយ) ──────────────────────────────────────────────────

const K = { x: 16, back: -8, front: 20, h: 10.5 };
const WEAVE = [
  ...Array.from({ length: 26 }, (_, i) => M([0, .4 + i * .4, K.back + .02], [0, 0, 0], [K.x * 2, 1, 1])),
  ...Array.from({ length: 26 }, (_, i) => M([-K.x + .02, .4 + i * .4, (K.back + K.front) / 2], [0, Math.PI / 2, 0], [K.front - K.back, 1, 1])),
  ...Array.from({ length: 26 }, (_, i) => M([K.x - .02, .4 + i * .4, (K.back + K.front) / 2], [0, -Math.PI / 2, 0], [K.front - K.back, 1, 1])),
];
const RAFTERS = Array.from({ length: 15 }, (_, i) => M([-K.x + 1 + i * (K.x * 2 - 2) / 14, K.h - .1, (K.back + K.front) / 2], [0, 0, 0], [1, 1, K.front - K.back]));
const LOGS = Array.from({ length: 14 }, (_, i) => M([-13.4 + (i % 5) * .36 + Math.floor(i / 5) * .18, .17 + Math.floor(i / 5) * .3, -5.8], [Math.PI / 2, 0, 0]));
const BOWLS = Array.from({ length: 7 }, (_, i) => M([-15.4, 3.2 + Math.floor(i / 4) * 1.6, -2 + (i % 4) * 1.3], [0, 0, 0], [1, .55, 1]));

function Kitchen({ detailed }: { detailed: boolean }) {
  const s = detailed ? 16 : 8, sh = detailed;
  const wall = '#b49660';
  return <>
    <Light detailed={detailed} sun={[12, 15, 10]} ambient={.32} />
    <Outside detailed={detailed} />
    {/* packed-earth floor, a worn patch where people squat and cook */}
    <B at={[0, -.15, (K.back + K.front) / 2]} size={[K.x * 2, .3, K.front - K.back]} color="#8a6a48" />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .005, 1]} scale={[1.4, 1, 1]}><circleGeometry args={[5, detailed ? 36 : 18]} /><meshStandardMaterial color="#9b7a55" roughness={1} /></mesh>
    {/* woven bamboo walls on posts; a door at the back, a window on the right */}
    <Room x={K.x} back={K.back} front={K.front} height={K.h} color={wall}
      holes={{ back: [[9.5, 3.6, 0, 6.6]], right: [[-2, 4.6, 3, 6.6]], left: [[8, 4, 3, 6.4]] }}
      children={{
        right: <Window x={-2} w={4.6} y0={3} y1={6.6} frame="#5a3d22" shutter="#7a5a34" sh={sh} />,
        left: <Window x={8} w={4} y0={3} y1={6.4} frame="#5a3d22" shutter="#7a5a34" sh={sh} />,
      }} />
    <Inst items={WEAVE}><boxGeometry args={[1, .05, .02]} /><meshStandardMaterial color="#8f7444" roughness={1} /></Inst>
    {[[-K.x + .3, K.back + .3], [K.x - .3, K.back + .3], [-K.x + .3, K.front - .3], [K.x - .3, K.front - .3], [0, K.back + .3], [-K.x + .3, 6], [K.x - .3, 6]].map(([x, z]) =>
      <B key={`${x}${z}`} at={[x, K.h / 2, z]} size={[.5, K.h, .5]} color="#5b3d24" />)}
    {/* thatch seen from below, on rafters */}
    <Ceiling x={K.x} back={K.back} front={K.front} y={K.h} color="#7d6640" />
    <Inst items={RAFTERS}><boxGeometry args={[.16, .16, 1]} /><meshStandardMaterial color="#5a3f24" roughness={1} /></Inst>

    {/* the hearth: a raised clay platform, two clay stoves, pots on the fire */}
    <group position={[-7, 0, -6.4]}>
      <B at={[0, .55, 0]} size={[7.6, 1.1, 2.8]} color="#9b5c3a" sh={sh} />
      <B at={[0, 1.12, 0]} size={[7.8, .06, 3]} color="#7d4a2e" />
      {[-1.9, 1.9].map(x => <group key={x} position={[x, 1.15, 0]}>
        <Cyl at={[0, .45, 0]} args={[.85, 1, .9, s]} color="#a8653f" sh={sh} />
        <B at={[0, .32, .82]} size={[.7, .5, .3]} color="#1d1410" />
        <Sph at={[0, .32, .7]} r={.22} s={8} color="#ff8a2a" emissive="#ff6a10" />
        <Sph at={[0, 1.3, 0]} r={.72} s={s} scale={[1, .78, 1]} color="#22201d" rough={.5} sh={sh} />
        <Cyl at={[0, 1.78, 0]} args={[.5, .5, .08, s]} color="#2e2a25" />
      </group>)}
      {detailed && <pointLight position={[0, 2.2, 1.6]} intensity={14} distance={9} color="#ff9a4a" />}
      {/* soot on the wall above the fire */}
      <mesh position={[0, 5.2, -1.38]}><planeGeometry args={[6.4, 6.5]} /><meshStandardMaterial color="#2a1f18" roughness={1} transparent opacity={.55} /></mesh>
    </group>
    <Inst items={LOGS} sh={sh}><cylinderGeometry args={[.15, .17, 1.6, 6]} /><meshStandardMaterial color="#7d5532" roughness={1} /></Inst>
    {/* dried fish and chillies hung on a string over the hearth */}
    <Cyl at={[-7, 7.2, -5.6]} args={[.015, .015, 7, 4]} rot={[0, 0, Math.PI / 2]} color="#3a2a1a" />
    {[-9.6, -8.8, -8, -6, -5.2, -4.4].map((x, i) => <Sph key={x} at={[x, 6.6, -5.6]} r={.5} s={8} scale={[.32, 1, .08]} color={i < 3 ? '#a98a5c' : '#b8322a'} />)}

    {/* along the left wall: big water jars and a bamboo shelf of bowls */}
    <Jar at={[-13.8, 0, 2.5]} k={1.6} s={s} />
    <Jar at={[-13.6, 0, 5.4]} k={1.25} s={s} color="#6a4128" />
    <Jar at={[-11.9, 0, 3.8]} k={.9} s={s} color="#8f4b2c" />
    {[3, 4.6].map(y => <B key={y} at={[-15.3, y, 0]} size={[1.2, .1, 5.6]} color="#b89a5c" />)}
    <Inst items={BOWLS}><sphereGeometry args={[.42, s, 5, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color="#c9b79a" roughness={.6} side={DoubleSide} /></Inst>
    {[-.6, .4].map(z => <Cyl key={z} at={[-15.5, 6.3, z]} args={[.04, .04, 1.4, 5]} color="#6b4b2c" />)}
    {[-.6, .4].map(z => <Sph key={`b${z}`} at={[-15.5, 5.5, z]} r={.3} s={8} scale={[1, .6, 1]} color="#5a3c22" />)}

    {/* under the right window: a low bamboo table with a board, bowls and a pestle */}
    <group position={[13, 0, -2]}>
      <B at={[0, 1.1, 0]} size={[2.4, .12, 5]} color="#c2a466" sh={sh} />
      {[[-1, -2.2], [1, -2.2], [-1, 2.2], [1, 2.2]].map(([x, z]) => <B key={`${x}${z}`} at={[x, .55, z]} size={[.14, 1.1, .14]} color="#9d8250" />)}
      <B at={[0, 1.22, -1]} size={[1.4, .12, 2]} color="#7a5230" />
      <Sph at={[0, 1.4, 1.3]} r={.4} s={s} scale={[1, .5, 1]} color="#d8cdb8" />
      <Cyl at={[.3, 1.6, -1.2]} args={[.08, .1, 1, 6]} rot={[0, 0, .9]} color="#5b3d24" />
    </group>
    {/* hanging baskets and a winnowing tray on the back wall */}
    {[4, 6.2].map((x, i) => <group key={x} position={[x, 5.2 - i * .5, -7.3]}>
      <Cyl at={[0, 1.4, 0]} args={[.015, .015, 2, 4]} color="#4a3220" />
      <Cyl at={[0, 0, 0]} args={[.6, .38, .6, s]} color="#c29a55" sh={sh} />
    </group>)}
    <Cyl at={[1, 5, -7.85]} args={[1.4, 1.4, .06, s]} rot={[Math.PI / 2, 0, 0]} color="#c7a25c" />
    {detailed && <><Jar at={[11, 0, 14]} k={1.1} s={s} /><Jar at={[12.6, 0, 15.6]} k={.8} s={s} color="#8f4b2c" /></>}
  </>;
}

// ── eating room: snacks ──────────────────────────────────────────────────────

const D = { x: 15, back: -8, front: 18, h: 10 };
const BATTENS = [
  ...Array.from({ length: 23 }, (_, i) => M([-D.x + 1.3 * (i + 1), D.h / 2, D.back + .02])),
  ...Array.from({ length: 19 }, (_, i) => M([-D.x + .02, D.h / 2, D.back + 1.3 * (i + 1)], [0, Math.PI / 2, 0])),
  ...Array.from({ length: 19 }, (_, i) => M([D.x - .02, D.h / 2, D.back + 1.3 * (i + 1)], [0, -Math.PI / 2, 0])),
];
/** Triangular pillows (ខ្នើយ) along the walls, the way a Khmer room is sat in. */
const PILLOWS = [
  ...[-10, -6, -2, 2, 6, 10].map(x => M([x, .55, D.back + .9], [0, 0, Math.PI / 2], [1, 1, 1])),
  ...[-3, 1, 5, 9].map(z => M([-D.x + .9, .55, z], [0, Math.PI / 2, Math.PI / 2], [1, 1, 1])),
];
const PILLOW_COLORS = ['#a8322f', '#c58a2c', '#7a2a3a', '#b5532a'];

function Dining({ detailed }: { detailed: boolean }) {
  const s = detailed ? 18 : 8, sh = detailed;
  const t = DINING_TABLE;
  const bowl = (at: Vec, food = '#f2efe6') => <group position={at}>
    <mesh scale={[1, .6, 1]}><sphereGeometry args={[.42, s, 5, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color="#e9e4da" roughness={.4} side={DoubleSide} /></mesh>
    <Sph at={[0, -.02, 0]} r={.36} s={s} scale={[1, .3, 1]} color={food} />
  </group>;
  return <>
    <Light detailed={detailed} sun={[-12, 14, 8]} ambient={.42} />
    <Outside detailed={detailed} />
    <Boards x={D.x} back={D.back} front={D.front} color="#9a6b3f" seam="#6f4827" />
    <Room x={D.x} back={D.back} front={D.front} height={D.h} color="#a8764a"
      holes={{ back: [[-5, 4, 2.4, 6.2], [5, 4, 2.4, 6.2]], right: [[0, 3.4, 0, 7]], left: [[10, 4, 2.4, 6.2]] }}
      children={{
        back: <><Window x={-5} w={4} y0={2.4} y1={6.2} sh={sh} /><Window x={5} w={4} y0={2.4} y1={6.2} sh={sh} /></>,
        left: <Window x={10} w={4} y0={2.4} y1={6.2} sh={sh} />,
        right: <P at={[0, 3.5, .1]} size={[3.2, 6.8]} color="#b0433a" side={DoubleSide} />,
      }} />
    <Inst items={BATTENS}><boxGeometry args={[.08, D.h, .02]} /><meshStandardMaterial color="#7c522f" roughness={1} /></Inst>
    <Ceiling x={D.x} back={D.back} front={D.front} y={D.h} color="#8c5f38" />
    {/* a lamp over the meal */}
    <Cyl at={[0, D.h - 1.2, 0]} args={[.015, .015, 2.4, 4]} color="#2a2018" />
    <Cyl at={[0, D.h - 2.5, 0]} args={[.2, .9, .6, s]} color="#e3c27a" />
    <Sph at={[0, D.h - 2.75, 0]} r={.22} s={8} color="#fff6d8" emissive="#ffd98a" />
    {detailed && <pointLight position={[0, D.h - 3, 0]} intensity={6} distance={12} color="#ffe2a8" />}

    {/* the mat, and the low round table the meal is laid on */}
    <Mat at={[0, 0, .8]} w={13} d={10} edge="#7a3b2a" field="#d9b878" stripe="#b56a3c" />
    <group>
      <Cyl at={[0, t - .07, 0]} args={[2.7, 2.7, .14, detailed ? 40 : 18]} color="#6b3f22" sh={sh} rough={.5} />
      <Cyl at={[0, t - .2, 0]} args={[2.4, 2.4, .14, detailed ? 40 : 18]} color="#5a341c" />
      {[0, 1, 2, 3].map(i => <B key={i} at={[Math.cos(i * Math.PI / 2 + .78) * 1.8, (t - .2) / 2, Math.sin(i * Math.PI / 2 + .78) * 1.8]} size={[.22, t - .2, .22]} color="#4f2d17" />)}
      {/* rice, soup and fish round the edge, the snack in the middle */}
      {bowl([-1.7, t + .12, .6])}
      {bowl([1.7, t + .12, .5])}
      {bowl([.4, t + .12, -1.9], '#c48a3a')}
      <Cyl at={[-.9, t + .04, -1.6]} args={[.7, .6, .08, s]} color="#e9e4da" rough={.4} />
      <Sph at={[-.9, t + .12, -1.6]} r={.5} s={s} scale={[1, .25, .45]} color="#b9773c" />
      <group position={[1.7, t, -1.3]}>
        <Sph at={[0, .38, 0]} r={.38} s={s} scale={[1, .85, 1]} color="#7a4a2c" rough={.4} />
        <Cyl at={[.42, .5, 0]} args={[.05, .07, .5, 6]} rot={[0, 0, -1]} color="#7a4a2c" />
        <Cyl at={[0, .72, 0]} args={[.12, .12, .1, 8]} color="#5e3a22" />
      </group>
      {[[2.2, .9], [2.3, -.4]].map(([x, z]) => <Cyl key={x + z} at={[x, t + .14, z]} args={[.16, .13, .28, 8]} color="#efe9dc" rough={.4} />)}
    </group>
    {/* fruit tray on its stand beside the mat */}
    <group position={[-7.6, 0, 3]}>
      <Cyl at={[0, .4, 0]} args={[.35, .6, .8, s]} color="#b8893f" sh={sh} />
      <Cyl at={[0, .86, 0]} args={[1.1, .95, .14, s]} color="#c99b3b" />
      {[-.4, .4].map(x => <Sph key={x} at={[x, 1.25, -.1]} r={.36} s={s} color="#6e8a34" />)}
      {[0, 1, 2, 3].map(i => <mesh key={i} position={[-.4 + i * .26, 1.05, .45]} rotation={[Math.PI / 2, 0, (i - 1.5) * .12]}><capsuleGeometry args={[.1, .42, 3, 6]} /><meshStandardMaterial color="#e2b934" roughness={.7} /></mesh>)}
    </group>
    <Inst items={PILLOWS} colors={PILLOW_COLORS}><cylinderGeometry args={[.6, .6, 2.6, 3]} /><meshStandardMaterial roughness={.9} /></Inst>
    {/* a glass-fronted cupboard of plates, and photographs on the back wall */}
    <group position={[D.x - 1.1, 0, -4.4]}>
      <B at={[0, 3, 0]} size={[1.8, 6, 3.4]} color="#5e3a20" sh={sh} />
      <P at={[-.92, 3.6, 0]} size={[3, 3.6]} rot={[0, -Math.PI / 2, 0]} color="#b9d0d4" rough={.2} />
      {[2.4, 3.6, 4.8].flatMap(y => [-1, 0, 1].map(z => <Cyl key={`${y}${z}`} at={[-.8, y, z * .9]} args={[.38, .38, .05, 10]} rot={[0, 0, Math.PI / 2]} color="#efe9dc" />))}
    </group>
    {[-11, -9, 10].map((x, i) => <group key={x} position={[x, 6.6 + (i % 2) * .4, D.back + .05]}>
      <B at={[0, 0, 0]} size={[1.3, 1.6, .06]} color="#c7a04a" />
      <P at={[0, 0, .04]} size={[1.05, 1.35]} color={['#8a7a6a', '#6f7c84', '#9a8670'][i]} />
    </group>)}
  </>;
}

// ── under the house: cloth and bedding ───────────────────────────────────────

const U = { floor: 9.6, x: 17, back: -14, front: 6.5 };
const POSTS: [number, number][] = [-14, -5, 5, 14].flatMap(x => [-12, -4.5, 4.5].map(z => [x, z] as [number, number]));
const JOISTS = Array.from({ length: 13 }, (_, i) => M([0, U.floor - .3, U.back + .8 + i * 1.6], [0, 0, 0], [U.x * 2, 1, 1]));
const UNDER_BOARDS = Array.from({ length: 28 }, (_, i) => M([-U.x + .6 + i * 1.22, U.floor - .52, (U.back + U.front) / 2], [0, 0, 0], [1, 1, U.front - U.back]));
const SLATS = Array.from({ length: 14 }, (_, i) => M([0, BAMBOO_BED - .07, -2.3 + i * .36], [0, 0, Math.PI / 2]));
const STEPS = Array.from({ length: 9 }, (_, i) => M([19 + (8 - i) * .55, .5 + i * 1, -2.5]));
const FENCE_RING = [
  ...Array.from({ length: 50 }, (_, i) => M([-34 + i * 1.4, .45, -30], [0, 0, (rnd(i) - .5) * .08])),
  ...Array.from({ length: 40 }, (_, i) => M([-34, .45, -30 + i * 1.4], [0, 0, (rnd(i + 50) - .5) * .08])),
  ...Array.from({ length: 40 }, (_, i) => M([36, .45, -30 + i * 1.4], [0, 0, (rnd(i + 90) - .5) * .08])),
];
const YARD_PALMS = palmGrove([[-28, -24, 1.4, 1], [-20, -36, 1.3, 2], [10, -38, 1.5, .4], [28, -26, 1.3, 1.8], [44, -6, 1.4, .9], [42, 20, 1.3, 2.6], [-42, 12, 1.4, .2], [-40, 30, 1.3, 1.2], [-14, 36, 1.4, .3], [18, 34, 1.3, 2.1]]);
const SARONG_COLORS = ['#7a2a5a', '#2f5a7a', '#b8852a', '#6a2a2a'];

function UnderHouse({ detailed }: { detailed: boolean }) {
  const s = detailed ? 14 : 7, sh = detailed;
  // The sling is drawn round its own centre so it can be flattened into cloth.
  const hammock = useMemo(() => new CatmullRomCurve3([new Vector3(-4.2, 1.1, 0), new Vector3(0, -1, 0), new Vector3(4.2, 1.1, 0)]), []);
  return <>
    <Light detailed={detailed} sun={[14, 16, 12]} ambient={.38} />
    <fog attach="fog" args={['#dfe6ea', 45, 120]} />
    {/* sunny yard all round, and the shaded swept earth under the floor */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[400, 400]} /><meshStandardMaterial color="#7d9a42" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .01, -3]} receiveShadow><planeGeometry args={[U.x * 2 + 10, U.front - U.back + 12]} /><meshStandardMaterial color="#a48a62" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .02, (U.back + U.front) / 2]}><planeGeometry args={[U.x * 2, U.front - U.back]} /><meshStandardMaterial color="#8a7150" roughness={1} /></mesh>

    {/* the house above: posts on pedestals, beams, joists, the floor's underside */}
    {POSTS.map(([x, z]) => <group key={`${x}${z}`}>
      <B at={[x, U.floor / 2, z]} size={[.55, U.floor, .55]} color="#5b3b22" sh={sh} />
      <B at={[x, .2, z]} size={[.9, .4, .9]} color="#b5aea0" />
    </group>)}
    {[-12, -4.5, 4.5].map(z => <B key={z} at={[0, U.floor - .8, z]} size={[U.x * 2, .5, .4]} color="#4d321d" />)}
    <Inst items={JOISTS}><boxGeometry args={[1, .3, .2]} /><meshStandardMaterial color="#5a3b22" roughness={1} /></Inst>
    <B at={[0, U.floor, (U.back + U.front) / 2]} size={[U.x * 2, .5, U.front - U.back]} color="#6e4a2c" sh={sh} />
    <Inst items={UNDER_BOARDS}><boxGeometry args={[.03, .02, 1]} /><meshStandardMaterial color="#4a2f1a" roughness={1} /></Inst>
    {/* walls and roof above, so the house reads as a house from outside */}
    <B at={[0, U.floor + 3.4, (U.back + U.front) / 2]} size={[U.x * 2 - 1, 6.4, U.front - U.back - 1]} color="#8a5f3c" />
    <GableRoof at={[0, U.floor + 6.5, (U.back + U.front) / 2]} width={U.front - U.back + 3} height={9} length={U.x * 2 + 3} color="#9c4f2c" />
    {/* the stair up to the door */}
    <Inst items={STEPS} sh={sh}><boxGeometry args={[.5, .14, 2.4]} /><meshStandardMaterial color="#6e4a2c" roughness={1} /></Inst>
    {[-3.7, -1.3].map(z => <Cyl key={z} at={[21.3, 4.6, z]} args={[.09, .09, 11, 6]} rot={[0, 0, .5]} color="#5b3b22" />)}

    {/* the bamboo platform bed (គ្រែ) the cloth is laid on */}
    <group>
      <Inst items={SLATS} sh={sh}><cylinderGeometry args={[.17, .17, 8.4, s]} /><meshStandardMaterial color="#c8ae6a" roughness={.8} /></Inst>
      {[-2.6, 2.6].map(z => <B key={z} at={[0, BAMBOO_BED - .3, z]} size={[8.8, .3, .3]} color="#9d8250" />)}
      {[[-4, -2.4], [4, -2.4], [-4, 2.4], [4, 2.4]].map(([x, z]) => <Cyl key={`${x}${z}`} at={[x, (BAMBOO_BED - .3) / 2, z]} args={[.17, .17, BAMBOO_BED - .3, 8]} color="#9d8250" />)}
    </group>
    {/* a hammock (អង្រឹង) slung between two posts */}
    <mesh castShadow={sh} position={[-9.5, 3.1, -4.5]} scale={[1, .35, 2.2]}><tubeGeometry args={[hammock, 20, .4, detailed ? 8 : 5, false]} /><meshStandardMaterial color="#b33b32" roughness={.9} side={DoubleSide} /></mesh>
    {[-13.7, -5.3].map(x => <Cyl key={x} at={[x, 4.4, -4.5]} args={[.02, .02, .7, 4]} color="#3a2a1a" />)}
    {/* a silk loom at the back, warp threads catching the light */}
    <group position={[-9.5, 0, -11]}>
      {[[-2.2, -1.2], [2.2, -1.2], [-2.2, 1.2], [2.2, 1.2]].map(([x, z]) => <B key={`${x}${z}`} at={[x, 1.6, z]} size={[.22, 3.2, .22]} color="#6b4526" sh={sh} />)}
      {[3.1, 1.6].map(y => <B key={y} at={[0, y, 0]} size={[4.6, .14, 2.6]} color="#7a5230" />)}
      <P at={[0, 1.66, 0]} size={[3.6, 2.2]} rot={[-Math.PI / 2, 0, 0]} color="#d9c07a" side={DoubleSide} rough={.4} />
      <B at={[0, .5, 2.2]} size={[2, .2, .8]} color="#6b4526" />
    </group>
    {/* sarongs and a krama drying on a line */}
    <Cyl at={[9.5, 5.6, -12]} args={[.02, .02, 9, 4]} rot={[0, 0, Math.PI / 2]} color="#3a2a1a" />
    {[6.4, 8.6, 10.8, 13].map((x, i) => <P key={x} at={[x, 4.5, -12]} size={[1.9, 2.2]} color={SARONG_COLORS[i]} side={DoubleSide} />)}
    <Jar at={[14.8, 0, 3.2]} k={1.3} s={s} />
    <Jar at={[-15, 0, -12.8]} k={1.1} s={s} color="#6a4128" />

    {/* the yard beyond: fence, palms, a cow, bananas */}
    <Inst items={FENCE_RING}><cylinderGeometry args={[.07, .08, .9, 5]} /><meshStandardMaterial color="#a98d52" roughness={1} /></Inst>
    <Palms grove={YARD_PALMS} sh={sh} />
    <Cow at={[-24, 0, 14]} turn={.9} coat="#cdb393" detailed={detailed} />
    <Banana at={[24, 0, 10]} k={1.3} /><Banana at={[-26, 0, -6]} k={1.4} /><Banana at={[8, 0, 22]} k={1.2} />
    <FarHouse at={[-52, 0, -18]} turn={.8} k={1.5} />
    <FarHouse at={[54, 0, 14]} turn={-.6} k={1.4} wall="#9a6b45" />
  </>;
}

// ── music class: instruments ─────────────────────────────────────────────────

const C = { x: 18, back: -9, front: 22, h: 12 };
const CUSHIONS = Array.from({ length: 18 }, (_, i) => M([-10 + (i % 6) * 4, .12, 9 + Math.floor(i / 6) * 3.6]));
const GONGS = Array.from({ length: 16 }, (_, i) => {
  const a = -Math.PI * .85 + i / 15 * Math.PI * 1.7;
  return M([Math.cos(a) * 1.5, .95, Math.sin(a) * 1.5], [0, 0, 0], [1, .45, 1]);
});
const BARS = Array.from({ length: 21 }, (_, i) => M([-2.2 + i * .22, 1.55, 0], [0, 0, 0], [1, 1, 1 - Math.abs(i - 10) * .012]));
const CHALK = Array.from({ length: 24 }, (_, i) => M([-5 + (i % 8) * 1.45 + rnd(i) * .4, 6.8 - Math.floor(i / 8) * .9, C.back + .06], [0, 0, 0], [.6 + rnd(i + 3) * .7, 1, 1]));
const FLOOR_SEAMS = { step: 1.1 };

function MusicClass({ detailed }: { detailed: boolean }) {
  const s = detailed ? 16 : 8, sh = detailed;
  return <>
    <Light detailed={detailed} sun={[-14, 16, 6]} ambient={.42} />
    <Outside detailed={detailed} />
    <Boards x={C.x} back={C.back} front={C.front} color="#8c5a34" seam="#5e3a20" step={FLOOR_SEAMS.step} />
    <Room x={C.x} back={C.back} front={C.front} height={C.h} color="#eadcbf"
      holes={{ left: [[-6, 4.4, 3, 8], [8, 4.4, 3, 8]], right: [[-6, 4.4, 3, 8], [8, 4.4, 3, 8]], front: [[0, 4, 0, 8]] }}
      children={{
        left: <><Window x={-6} w={4.4} y0={3} y1={8} sh={sh} /><Window x={8} w={4.4} y0={3} y1={8} sh={sh} /></>,
        right: <><Window x={-6} w={4.4} y0={3} y1={8} sh={sh} /><Window x={8} w={4.4} y0={3} y1={8} sh={sh} /></>,
      }} />
    {/* dark wood wainscot all round */}
    <B at={[0, 1.4, C.back + .1]} size={[C.x * 2, 2.8, .1]} color="#6e4426" />
    {[-1, 1].map(side => <B key={side} at={[side * (C.x - .1), 1.4, (C.back + C.front) / 2]} size={[.1, 2.8, C.front - C.back]} color="#6e4426" />)}
    {/* red posts with gilt collars, as in a sala */}
    {[-1, 1].flatMap(side => [-6, 2, 12].map(z => <group key={`${side}${z}`} position={[side * (C.x - .8), 0, z]}>
      <Cyl at={[0, C.h / 2, 0]} args={[.36, .4, C.h, s]} color="#8e2f22" sh={sh} />
      {[.4, C.h - .6].map(y => <Cyl key={y} at={[0, y, 0]} args={[.5, .5, .3, s]} color="#c99b3b" />)}
    </group>))}
    <Ceiling x={C.x} back={C.back} front={C.front} y={C.h} color="#7a4c2c" />
    {/* ceiling fan */}
    <group position={[0, C.h - 1, 2]}>
      <Cyl at={[0, .5, 0]} args={[.05, .05, 1, 5]} color="#333" />
      <Cyl at={[0, 0, 0]} args={[.3, .3, .3, 10]} color="#c9c2b2" />
      {[0, 1, 2].map(i => <B key={i} at={[Math.cos(i * 2.09) * 1.3, 0, Math.sin(i * 2.09) * 1.3]} size={[2.2, .04, .4]} rot={[0, -i * 2.09, 0]} color="#7a5232" />)}
    </group>

    {/* the chalkboard the teacher writes the melody on */}
    <B at={[0, 6, C.back + .02]} size={[13.4, 5.2, .1]} color="#6b4526" />
    <P at={[0, 6, C.back + .09]} size={[12.6, 4.4]} color="#2f4a3a" />
    <Inst items={CHALK}><boxGeometry args={[1, .07, .01]} /><meshStandardMaterial color="#e8eadf" roughness={1} /></Inst>
    <B at={[0, 3.25, C.back + .3]} size={[12.6, .12, .4]} color="#6b4526" />
    <B at={[0, 10.1, C.back + .05]} size={[4.6, 1.2, .06]} color="#c99b3b" />
    <P at={[0, 10.1, C.back + .1]} size={[4.2, .85]} color="#7a1f1a" />

    {/* the mat in the middle, where the instrument is played sitting down */}
    <Mat at={[0, 0, .6]} w={12} d={9} edge="#7a1f1a" field="#c9a45c" stripe="#8e2f22" />
    <Inst items={CUSHIONS} sh={sh}><boxGeometry args={[2, .24, 1.8]} /><meshStandardMaterial color="#8e3a2a" roughness={.9} /></Inst>

    {/* the rest of the ensemble, waiting along the walls */}
    <group position={[-13, 0, -5]} rotation={[0, .5, 0]}>
      <Sph at={[0, 1, 0]} r={1} s={s} scale={[2.5, .45, .7]} color="#6e3a1e" />
      <B at={[0, .4, 0]} size={[1.4, .8, .9]} color="#5a2e16" />
      <Inst items={BARS}><boxGeometry args={[.18, .06, 1.2]} /><meshStandardMaterial color="#c9955a" roughness={.6} /></Inst>
    </group>
    <group position={[13, 0, -5]}>
      <mesh position={[0, .7, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[1.5, .1, 6, detailed ? 40 : 20, Math.PI * 1.7]} /><meshStandardMaterial color="#8a5a2c" roughness={.8} /></mesh>
      <Inst items={GONGS}><sphereGeometry args={[.24, s, 6]} /><meshStandardMaterial color="#b8923a" roughness={.35} metalness={.6} /></Inst>
    </group>
    {[-14.5, -12.5].map((x, i) => <group key={x} position={[x, 0, 6 + i * 1.6]}>
      <Cyl at={[0, .9, 0]} args={[.75, .75, 1.2, s]} rot={[Math.PI / 2, 0, 0]} color="#5e2f18" sh={sh} />
      {[-.62, .62].map(z => <Cyl key={z} at={[0, .9, z]} args={[.72, .72, .04, s]} rot={[Math.PI / 2, 0, 0]} color="#d7c39c" />)}
      <B at={[0, .25, 0]} size={[1.2, .5, 1]} color="#4f2a16" />
    </group>)}
    <group position={[14, 0, 7]} rotation={[0, 0, .12]}>
      <Cyl at={[0, 2, 0]} args={[.05, .05, 4, 6]} color="#3a2a1a" />
      <Sph at={[0, .45, 0]} r={.42} s={s} color="#4d3220" />
    </group>
    {/* the teacher's low table with water and an offering of flowers */}
    <group position={[8, 0, -5.4]}>
      <B at={[0, .6, 0]} size={[3, .14, 1.6]} color="#5e3a20" sh={sh} />
      {[[-1.3, -.6], [1.3, -.6], [-1.3, .6], [1.3, .6]].map(([x, z]) => <B key={`${x}${z}`} at={[x, .3, z]} size={[.14, .6, .14]} color="#4a2c18" />)}
      <Cyl at={[-.8, .9, 0]} args={[.14, .12, .45, 8]} color="#cfe3ea" rough={.2} />
      <Cyl at={[.6, .85, 0]} args={[.4, .3, .35, s]} color="#c99b3b" />
      {[[-.15, 0], [.15, .1], [0, -.15]].map(([x, z]) => <Sph key={`${x}${z}`} at={[.6 + x, 1.15, z]} r={.16} s={8} scale={[1, 1.4, 1]} color="#e990aa" />)}
    </group>
  </>;
}

// ── village yard, all the way round: farm things and houses ──────────────────

/**
 * `KhmerYard` was built to be seen from the front: fence, fields and cattle
 * all lie behind the object. A house is walked round, so this closes the other
 * three sides — the fence carried round with a gate at the front, fields and
 * neighbours beyond it, palms, bananas, a well and the yard's daily clutter.
 */
const FENCE_SIDES = [
  ...Array.from({ length: 22 }, (_, i) => M([-18.4, .45, -10.2 + i * 1.4], [0, 0, (rnd(i + 200) - .5) * .08])),
  ...Array.from({ length: 22 }, (_, i) => M([19.6, .45, -10.2 + i * 1.4], [0, 0, (rnd(i + 230) - .5) * .08])),
  ...Array.from({ length: 28 }, (_, i) => M([-18.4 + i * 1.4 + (i > 12 ? 3.2 : 0), .45, 20.6], [0, 0, (rnd(i + 260) - .5) * .08])),
];
const FIELD_COLORS = ['#83ad3f', '#b9a04a', '#7aa43a', '#a99a48'];
const FIELDS = [
  ...Array.from({ length: 12 }, (_, i) => M([-30 - (i % 3) * 13, .03, -6 + Math.floor(i / 3) * 11], [-Math.PI / 2, 0, 0], [12.4, 10.2, 1])),
  ...Array.from({ length: 12 }, (_, i) => M([31 + (i % 3) * 13, .03, -6 + Math.floor(i / 3) * 11], [-Math.PI / 2, 0, 0], [12.4, 10.2, 1])),
  ...Array.from({ length: 10 }, (_, i) => M([-26 + (i % 5) * 13, .03, 34 + Math.floor(i / 5) * 11], [-Math.PI / 2, 0, 0], [12.4, 10.2, 1])),
];
const SIDE_PALMS = palmGrove([
  [-22, -4, 1.3, .4], [-23, 12, 1.4, 1.9], [-21, 26, 1.2, 2.7], [24, -2, 1.35, 1.1], [23, 15, 1.25, .2], [25, 27, 1.4, 2.2],
  [-8, 26, 1.3, 1.4], [10, 27, 1.2, .9], [-40, 40, 1.4, 2], [44, 42, 1.3, .6], [0, 52, 1.5, 1.6],
]);

function YardRound({ detailed }: { detailed: boolean }) {
  const s = detailed ? 14 : 7, sh = detailed;
  return <>
    <Inst items={FENCE_SIDES}><cylinderGeometry args={[.07, .08, .9, 5]} /><meshStandardMaterial color="#a98d52" roughness={1} /></Inst>
    {[.38, .72].map(y => <group key={y}>
      <B at={[-18.4, y, 4.6]} size={[.07, .07, 30.8]} color="#9c8049" />
      <B at={[19.6, y, 4.6]} size={[.07, .07, 30.8]} color="#9c8049" />
      <B at={[-9.9, y, 20.6]} size={[17, .07, .07]} color="#9c8049" />
      <B at={[12.2, y, 20.6]} size={[14.8, .07, .07]} color="#9c8049" />
    </group>)}
    {/* the gate posts and the path in from it */}
    {[-.9, 2.3].map(x => <Cyl key={x} at={[x, 1, 20.6]} args={[.14, .16, 2, 6]} color="#7a5a34" />)}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[.7, .015, 15.5]}><planeGeometry args={[3, 10]} /><meshStandardMaterial color="#b4936a" roughness={1} /></mesh>
    <Inst items={FIELDS} colors={FIELD_COLORS}><planeGeometry args={[1, 1]} /><meshStandardMaterial roughness={1} /></Inst>
    <Palms grove={SIDE_PALMS} sh={sh} />
    <FarHouse at={[-44, 0, 6]} turn={Math.PI / 2} k={1.5} />
    <FarHouse at={[46, 0, 12]} turn={-Math.PI / 2 + .2} k={1.4} wall="#9a6b45" />
    <FarHouse at={[-16, 0, 56]} turn={.2} k={1.4} roof="#8a4a2a" />
    <FarHouse at={[24, 0, 60]} turn={-.3} k={1.5} />
    {/* inside the fence: a well, water jars, firewood, a bench, bananas */}
    <group position={[-13, 0, 11]}>
      <Cyl at={[0, .5, 0]} args={[1.1, 1.2, 1, s]} color="#b5aea0" sh={sh} />
      <Cyl at={[0, 1.02, 0]} args={[.9, .9, .04, s]} color="#3d4a4c" />
      {[-1.2, 1.2].map(x => <B key={x} at={[x, 1.6, 0]} size={[.14, 3.2, .14]} color="#6b4526" />)}
      <B at={[0, 3.2, 0]} size={[2.8, .14, .14]} color="#6b4526" />
      <Cyl at={[0, 2.2, 0]} args={[.2, .25, .4, 8]} color="#7a6a5a" />
    </group>
    <Jar at={[16.5, 0, 6]} k={1.3} s={s} /><Jar at={[16.8, 0, 8.4]} k={1} s={s} color="#8f4b2c" />
    <group position={[12, 0, 14]} rotation={[0, -.4, 0]}>
      <B at={[0, 1, 0]} size={[4, .14, 1.6]} color="#c2a466" sh={sh} />
      {[[-1.8, -.6], [1.8, -.6], [-1.8, .6], [1.8, .6]].map(([x, z]) => <B key={`${x}${z}`} at={[x, .5, z]} size={[.14, 1, .14]} color="#9d8250" />)}
    </group>
    <Banana at={[-16, 0, -2]} k={1.3} /><Banana at={[17, 0, -3]} k={1.4} /><Banana at={[-15.5, 0, 17]} k={1.2} />
    {detailed && <Cow at={[-27, 0, 20]} turn={2.2} coat="#a97b55" grazing detailed />}
  </>;
}

// ── which scene ──────────────────────────────────────────────────────────────

/** The scene an object stands in; nothing in AR, where the real room is the scene. */
export function LifeScene({ setting, detailed }: { setting: Setting; detailed: boolean }) {
  const inAR = useXR(s => s.session && s.mode === 'immersive-ar');
  if (inAR) return null;
  switch (setting) {
    case 'river': return <River detailed={detailed} />;
    case 'kitchen': return <Kitchen detailed={detailed} />;
    case 'dining': return <Dining detailed={detailed} />;
    case 'underhouse': return <UnderHouse detailed={detailed} />;
    case 'music': return <MusicClass detailed={detailed} />;
    default: return <><KhmerYard detailed={detailed} /><YardRound detailed={detailed} /></>;
  }
}
