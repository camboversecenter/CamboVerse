import { useMemo } from 'react';
import { Sky } from '@react-three/drei';
import { useXR } from '@react-three/xr';
import { ExtrudeGeometry, Shape } from 'three';
import { Palm } from './Palm';

/**
 * Indoor settings for Khmer Life: a timber home for household things and an
 * open pavilion (sala) for instruments. Illustrative, not a specific building.
 * Walls are one-sided so they never block the view when the visitor orbits.
 */
type Vec = [number, number, number];

function Box({ at, size, color, rotation, shadow }: { at: Vec; size: Vec; color: string; rotation?: Vec; shadow?: boolean }) {
  return <mesh position={at} rotation={rotation} castShadow={shadow} receiveShadow={shadow}>
    <boxGeometry args={size} /><meshStandardMaterial color={color} roughness={.92} />
  </mesh>;
}
function Round({ at, args, color, scale, rotation, shadow }: { at: Vec; args: [number, number, number, number]; color: string; scale?: Vec; rotation?: Vec; shadow?: boolean }) {
  return <mesh position={at} scale={scale} rotation={rotation} castShadow={shadow}>
    <cylinderGeometry args={args} /><meshStandardMaterial color={color} roughness={.85} />
  </mesh>;
}
function Ball({ at, r, color, scale, s, shadow }: { at: Vec; r: number; color: string; scale?: Vec; s: number; shadow?: boolean }) {
  return <mesh position={at} scale={scale} castShadow={shadow}>
    <sphereGeometry args={[r, s, Math.ceil(s / 2)]} /><meshStandardMaterial color={color} roughness={.8} />
  </mesh>;
}
const Wall = ({ at, size, color }: { at: Vec; size: [number, number]; color: string }) =>
  <mesh position={at} receiveShadow><planeGeometry args={size} /><meshStandardMaterial color={color} roughness={1} /></mesh>;

function Floor({ shadow, width }: { shadow: boolean; width: number }) {
  return <>
    <Box at={[0, -.15, 5]} size={[width, .3, 22]} color="#9a6b3f" shadow={shadow} />
    {Array.from({ length: Math.floor(width / 1.2) }, (_, i) => <Box key={i} at={[-width / 2 + .8 + i * 1.2, .004, 5]} size={[.035, .002, 22]} color="#6f4827" />)}
  </>;
}

/** Woven mat with a darker border and a few stripes. */
function Mat({ at, width, depth }: { at: Vec; width: number; depth: number }) {
  return <group position={at}>
    <Box at={[0, .012, 0]} size={[width, .02, depth]} color="#8d4f33" />
    <Box at={[0, .018, 0]} size={[width - .5, .02, depth - .5]} color="#d2b06e" />
    {[-.28, 0, .28].map(k => <Box key={k} at={[0, .03, k * depth]} size={[width - .5, .004, .09]} color="#a8743f" />)}
  </group>;
}

function Home({ detailed }: { detailed: boolean }) {
  const s = detailed ? 18 : 8;
  const shadow = detailed;
  const wall = '#a8764a';
  const jar = (at: Vec, k: number) => <group position={at} scale={k}>
    <Ball at={[0, .55, 0]} r={.6} s={s} scale={[1, .92, 1]} color="#a4532f" shadow={shadow} />
    <Round at={[0, 1.12, 0]} args={[.3, .26, .26, s]} color="#8f4527" />
    <Round at={[0, 1.28, 0]} args={[.36, .36, .08, s]} color="#a4532f" />
  </group>;
  return <>
    {/* back wall in four pieces around an open window */}
    <Wall at={[-17.25, 4.5, -6]} size={[29.5, 9]} color={wall} />
    <Wall at={[8.25, 4.5, -6]} size={[15.5, 9]} color={wall} />
    <Wall at={[-1, 1.1, -6]} size={[3.0, 2.2]} color={wall} />
    <Wall at={[-1, 7.4, -6]} size={[3.0, 3.2]} color={wall} />
    {Array.from({ length: 36 }, (_, i) => -30.6 + i * 1.3).filter(x => x < -2.8 || x > .8).map(x =>
      <Box key={x} at={[x, 4.5, -5.99]} size={[.05, 9, .01]} color="#7c522f" />)}
    {/* frame, mullion and the two shutters swung open */}
    {[[-1, 2.2], [-1, 5.8]].map(([x, y]) => <Box key={y} at={[x, y, -5.9]} size={[3.4, .2, .25]} color="#5c3a20" />)}
    {[-2.5, .5].map(x => <Box key={x} at={[x, 4, -5.9]} size={[.2, 3.6, .25]} color="#5c3a20" />)}
    {[-1.5, -.5].map(x => <Round key={x} at={[x, 4, -5.95]} args={[.045, .045, 3.6, 6]} color="#5c3a20" />)}
    <Box at={[-3.25, 4, -5.5]} size={[1.4, 3.6, .12]} rotation={[0, .45, 0]} color="#6f4a2a" shadow={shadow} />
    <Box at={[1.25, 4, -5.5]} size={[1.4, 3.6, .12]} rotation={[0, -.45, 0]} color="#6f4a2a" shadow={shadow} />
    {/* rice field and palms seen through the window */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.2, -34]}><planeGeometry args={[120, 54]} /><meshStandardMaterial color="#8cab3e" roughness={1} /></mesh>
    <Palm position={[-5, -1.2, -22]} scale={1.2} spin={1} />
    <Palm position={[-12, -1.2, -34]} scale={1.3} spin={2.4} />
    <Palm position={[1, -1.2, -40]} scale={1.25} spin={.3} />

    {/* kitchen corner: water jars and stacked firewood */}
    {jar([-8, 0, -4.2], 1.35)}
    {jar([-6.4, 0, -4.8], 1)}
    {[0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => <Round key={i} at={[-10 + (i % 4) * .34 + Math.floor(i / 4) * .17, .16 + Math.floor(i / 4) * .29, -3]}
      args={[.15, .17, 1.5, 7]} rotation={[Math.PI / 2, 0, 0]} color={i % 2 ? '#7d5532' : '#946a42'} shadow={shadow} />)}
    {/* hanging baskets */}
    {[-8.6, -6.9].map((x, i) => <group key={x} position={[x, 4.3 - i * .5, -5.5]}>
      <Round at={[0, 1.3, 0]} args={[.015, .015, 1.9, 5]} color="#4a3220" />
      <Round at={[0, 0, 0]} args={[.55, .34, .55, s]} color="#c29a55" shadow={shadow} />
      <Round at={[0, .3, 0]} args={[.58, .58, .09, s]} color="#8a6430" />
    </group>)}
    {/* shelf of pots, and a krama on a rail */}
    <Box at={[4.2, 4.1, -5.7]} size={[3.4, .14, .55]} color="#5c3a20" shadow={shadow} />
    {jar([3, 4.15, -5.65], .45)}{jar([4.2, 4.15, -5.65], .55)}{jar([5.4, 4.15, -5.65], .38)}
    <Round at={[8.2, 4.8, -5.8]} args={[.06, .06, 2.4, 7]} rotation={[0, 0, Math.PI / 2]} color="#5c3a20" />
    <Box at={[8.2, 3.7, -5.78]} size={[1.5, 2.2, .06]} color="#a8322f" />
    {[-.5, 0, .5].map(k => <Box key={k} at={[8.2 + k, 3.7, -5.73]} size={[.14, 2.2, .02]} color="#eadfcb" />)}
    {[-.7, -.2, .3, .8].map(k => <Box key={k} at={[8.2, 3.7 + k, -5.72]} size={[1.5, .12, .02]} color="#eadfcb" />)}
    {/* fruit tray */}
    <group position={[6.8, 0, -3.2]}>
      <Round at={[0, .35, 0]} args={[.35, .6, .7, s]} color="#6b4326" shadow={shadow} />
      <Round at={[0, .76, 0]} args={[1.15, 1, .14, s]} color="#b8893f" shadow={shadow} />
      {[-.42, .42].map(x => <Ball key={x} at={[x, 1.18, -.15]} r={.38} s={s} color="#6e8a34" shadow={shadow} />)}
      {[0, 1, 2, 3, 4].map(i => <mesh key={i} position={[-.5 + i * .24, .98, .4]} rotation={[Math.PI / 2, 0, (i - 2) * .12]} castShadow={shadow}>
        <capsuleGeometry args={[.1, .45, 3, 8]} /><meshStandardMaterial color="#e2b934" roughness={.7} />
      </mesh>)}
    </group>

    {/* low wooden platform that the object stands on */}
    <Box at={[0, HOME_PLATFORM - .1, .2]} size={[8.6, .2, 5]} color="#74492a" shadow={shadow} />
    {[[-3.9, -2], [3.9, -2], [-3.9, 2.4], [3.9, 2.4]].map(([x, z]) =>
      <Box key={`${x}${z}`} at={[x, (HOME_PLATFORM - .2) / 2, z]} size={[.32, HOME_PLATFORM - .2, .32]} color="#4f301b" shadow={shadow} />)}
    <Mat at={[0, HOME_PLATFORM - .02, .2]} width={8} depth={4.5} />
  </>;
}

/** A steep, slightly sagging gable, as on Khmer temple roofs. */
function gable(width: number, height: number, length: number) {
  const shape = new Shape();
  shape.moveTo(-width / 2, 0);
  shape.quadraticCurveTo(-width * .17, height * .27, 0, height);
  shape.quadraticCurveTo(width * .17, height * .27, width / 2, 0);
  shape.closePath();
  const geometry = new ExtrudeGeometry(shape, { depth: length, bevelEnabled: false, curveSegments: 8 });
  geometry.translate(0, 0, -length / 2);
  return geometry;
}

/** One roof tier: tiled slopes, a gilded gable face and horned finials. */
function Roof({ y, width, height, length }: { y: number; width: number; height: number; length: number }) {
  const tiles = useMemo(() => gable(width, height, length), [width, height, length]);
  const face = useMemo(() => gable(width * .78, height * .72, length + .12), [width, height, length]);
  return <group position={[0, y, 0]}>
    <mesh geometry={tiles}><meshStandardMaterial color="#c0602c" roughness={.85} /></mesh>
    <mesh geometry={face} position={[0, .15, 0]}><meshStandardMaterial color="#d9ab45" roughness={.6} /></mesh>
    <Box at={[0, .06, 0]} size={[width + .3, .22, length + .2]} color="#2f6b52" />
    {[-1, 1].map(end => <group key={end} position={[0, height, end * length / 2]}>
      <mesh position={[0, .65, end * .25]} rotation={[end * .4, 0, 0]}><coneGeometry args={[.16, 1.7, 6]} /><meshStandardMaterial color="#e0b44a" roughness={.5} /></mesh>
      {[-1, 1].map(side => <mesh key={side} position={[side * width * .48, -height + .55, 0]} rotation={[0, 0, -side * .7]}>
        <coneGeometry args={[.13, 1.1, 5]} /><meshStandardMaterial color="#e0b44a" roughness={.5} />
      </mesh>)}
    </group>)}
  </group>;
}

/** A temple hall far off: stepped base, colonnade and three nested roofs. */
function Temple({ at }: { at: Vec }) {
  return <group position={at} rotation={[0, .55, 0]}>
    <Box at={[0, .35, 0]} size={[10.4, .7, 15]} color="#cdbf9f" />
    <Box at={[0, .95, 0]} size={[9.4, .5, 14]} color="#ded1b2" />
    <Box at={[0, 3.1, 0]} size={[5.6, 3.8, 10.4]} color="#f0e3c2" />
    {[-1.5, 0, 1.5].map(x => <Box key={x} at={[x, 2.5, 5.22]} size={[.8, x ? 1.9 : 2.6, .06]} color="#7a2c1e" />)}
    {[-1, 1].flatMap(side => [-6, -3.6, -1.2, 1.2, 3.6, 6].map(z =>
      <Box key={`${side}${z}`} at={[side * 4, 3, z]} size={[.4, 3.6, .4]} color="#f6ecd2" />))}
    {[-2.4, 2.4].map(x => <Box key={x} at={[x, 3, 6.4]} size={[.4, 3.6, .4]} color="#f6ecd2" />)}
    <Roof y={4.8} width={10} height={2.8} length={13.8} />
    <Roof y={6.2} width={7} height={3.8} length={11.6} />
    <Roof y={7.8} width={5} height={4.2} length={8.6} />
  </group>;
}

function Pavilion({ detailed }: { detailed: boolean }) {
  const s = detailed ? 16 : 8;
  const shadow = detailed;
  return <>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.2, 0]}><planeGeometry args={[300, 300]} /><meshStandardMaterial color="#78933f" roughness={1} /></mesh>
    <Temple at={[-14, -1.2, -44]} />
    <Palm position={[8, -1.2, -24]} scale={1.2} spin={1} />
    <Palm position={[15, -1.2, -30]} scale={1.3} spin={2} />
    <Palm position={[-27, -1.2, -34]} scale={1.2} spin={.4} />

    {/* back row of painted posts with gilt collars, rail and tiled eave */}
    {[-11, -6.6, 6.6, 11].map(x => <group key={x} position={[x, 0, -5.6]}>
      <Round at={[0, 3.1, 0]} args={[.3, .34, 6.2, s]} color="#8e2f22" shadow={shadow} />
      {[.35, 5.5].map(y => <Round key={y} at={[0, y, 0]} args={[.42, .42, .28, s]} color="#c99b3b" />)}
    </group>)}
    <Box at={[0, 6.35, -5.6]} size={[24, .45, .5]} color="#6d241a" />
    <Box at={[0, 7.05, -5.1]} size={[25, .3, 1.8]} rotation={[.5, 0, 0]} color="#b4572f" />
    {Array.from({ length: 35 }, (_, i) => <mesh key={i} position={[-11.9 + i * .7, 6.45, -4.35]} rotation={[Math.PI, 0, 0]}>
      <coneGeometry args={[.2, .45, 4]} /><meshStandardMaterial color="#c99b3b" roughness={.6} />
    </mesh>)}
    <Box at={[0, 1.15, -5.9]} size={[22, .16, .18]} color="#6f4a2a" />
    {Array.from({ length: 29 }, (_, i) => <Round key={i} at={[-11.2 + i * .8, .55, -5.9]} args={[.08, .08, 1.1, 6]} color="#8a5c34" />)}

    {/* flower offering and incense */}
    <group position={[6, 0, -2.6]}>
      <Round at={[0, .4, 0]} args={[.25, .55, .8, s]} color="#b98c33" shadow={shadow} />
      <Round at={[0, .86, 0]} args={[.8, .62, .16, s]} color="#d0a444" shadow={shadow} />
      {[[-.35, 0], [0, -.3], [.35, .05], [0, .3]].map(([x, z]) => <group key={`${x}${z}`} position={[x, 1.15, z]}>
        <Ball at={[0, 0, 0]} r={.17} s={s} scale={[1, 1.5, 1]} color="#e990aa" />
        <Ball at={[0, -.17, 0]} r={.18} s={s} scale={[1, .5, 1]} color="#5f8a3a" />
      </group>)}
      {[-.1, 0, .1].map(x => <Round key={x} at={[x, 1.75, 0]} args={[.015, .015, 1.1, 5]} color="#9c4a2c" />)}
    </group>

    <Mat at={[0, 0, .3]} width={9} depth={6} />
  </>;
}

export const HOME_PLATFORM = .6;

export function KhmerIndoor({ variant, detailed }: { variant: 'home' | 'pavilion'; detailed: boolean }) {
  const inAR = useXR(s => s.session && s.mode === 'immersive-ar');
  if (inAR) return null;
  return <>
    <Sky sunPosition={[16, 6, -4]} turbidity={6} rayleigh={1.2} />
    <ambientLight intensity={.35} color="#fff0dc" />
    <hemisphereLight args={['#fff3e0', '#7a5434', .75]} />
    <directionalLight position={[8, 11, 9]} intensity={1.8} color="#ffdfae" castShadow={detailed}
      shadow-mapSize={[2048, 2048]} shadow-bias={-.0004} shadow-camera-left={-16} shadow-camera-right={16} shadow-camera-top={16} shadow-camera-bottom={-16} />
    <Floor shadow={detailed} width={variant === 'home' ? 60 : 28} />
    {variant === 'home' ? <Home detailed={detailed} /> : <Pavilion detailed={detailed} />}
  </>;
}
