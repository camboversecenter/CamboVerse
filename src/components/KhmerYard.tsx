import { useLayoutEffect, useRef } from 'react';
import { Sky } from '@react-three/drei';
import { useXR } from '@react-three/xr';
import { Color, Object3D, type InstancedMesh } from 'three';
import { Palm } from './Palm';

/**
 * Village yard for the outdoor Khmer Life objects: packed earth, bamboo fence,
 * haystack, two cattle and rice fields. Illustrative, not a specific village.
 * Background props stay low and muted so the object in front reads first.
 */
type Vec = [number, number, number];

/** Repeatable scatter: the same yard on every visit. */
const random = (n: number) => { const v = Math.sin(n * 91.7) * 43758.5453; return v - Math.floor(v); };

/** Many copies of one shape in a single draw call. */
function Many({ count, place, color, children }: {
  count: number;
  place: (i: number, o: Object3D) => void;
  color?: (i: number) => string;
  children: React.ReactNode;
}) {
  const ref = useRef<InstancedMesh>(null);
  useLayoutEffect(() => {
    const mesh = ref.current!;
    const o = new Object3D();
    for (let i = 0; i < count; i++) {
      o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1);
      place(i, o);
      o.updateMatrix();
      mesh.setMatrixAt(i, o.matrix);
      if (color) mesh.setColorAt(i, new Color(color(i)));
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [count, place, color]);
  return <instancedMesh key={count} ref={ref} args={[undefined, undefined, count]} frustumCulled={false}>{children}</instancedMesh>;
}

function Part({ at, color, scale, rotation, shadow, children }: {
  at: Vec; color: string; scale?: Vec; rotation?: Vec; shadow: boolean; children: React.ReactNode;
}) {
  return <mesh position={at} scale={scale} rotation={rotation} castShadow={shadow}>
    {children}<meshStandardMaterial color={color} roughness={1} />
  </mesh>;
}

/** Pale village cattle with a shoulder hump; faces +x. */
export function Cow({ at, turn, coat, grazing, detailed }: { at: Vec; turn: number; coat: string; grazing?: boolean; detailed: boolean }) {
  const s = detailed ? 14 : 7;
  const p = { shadow: detailed };
  return <group position={at} rotation={[0, turn, 0]}>
    <Part {...p} at={[0, 1.15, 0]} rotation={[0, 0, Math.PI / 2]} color={coat}><capsuleGeometry args={[.5, 1.05, 4, s]} /></Part>
    <Part {...p} at={[.5, 1.62, 0]} scale={[1.2, .8, .8]} color={coat}><sphereGeometry args={[.3, s, s / 2]} /></Part>
    <group position={[.95, 1.35, 0]} rotation={[0, 0, grazing ? -1.15 : .15]}>
      <Part {...p} at={[.22, 0, 0]} rotation={[0, 0, -Math.PI / 2]} color={coat}><cylinderGeometry args={[.19, .3, .55, s]} /></Part>
      <Part {...p} at={[.62, 0, 0]} rotation={[0, 0, -Math.PI / 2]} color={coat}><cylinderGeometry args={[.13, .23, .5, s]} /></Part>
      <Part {...p} at={[.9, 0, 0]} color="#5b4638"><sphereGeometry args={[.14, s, s / 2]} /></Part>
      {[-1, 1].map(z => <group key={z}>
        <Part {...p} at={[.46, .27, z * .13]} rotation={[z * .6, 0, .25]} color="#4a3b2c"><coneGeometry args={[.045, .34, 6]} /></Part>
        <Part {...p} at={[.42, .08, z * .27]} rotation={[z * 1.25, 0, 0]} color={coat}><coneGeometry args={[.07, .27, 6]} /></Part>
      </group>)}
    </group>
    {[[.55, .28], [.55, -.28], [-.55, .28], [-.55, -.28]].map(([x, z]) =>
      <Part {...p} key={`${x}${z}`} at={[x, .42, z]} color={coat}><cylinderGeometry args={[.12, .08, .86, s]} /></Part>)}
    <Part {...p} at={[-1.08, .95, 0]} rotation={[0, 0, -.18]} color="#6b5040"><cylinderGeometry args={[.03, .03, .85, 5]} /></Part>
  </group>;
}

/** Rice straw stacked round a centre pole. */
function Haystack({ at, detailed }: { at: Vec; detailed: boolean }) {
  const s = detailed ? 20 : 9;
  const p = { shadow: detailed };
  return <group position={at}>
    <Part {...p} at={[0, .8, 0]} color="#c9a24e"><cylinderGeometry args={[1.45, 1.05, 1.6, s]} /></Part>
    <Part {...p} at={[0, 2.25, 0]} color="#d3ae58"><coneGeometry args={[1.65, 1.7, s]} /></Part>
    <Part {...p} at={[0, 3.35, 0]} color="#6c4a28"><cylinderGeometry args={[.06, .06, .9, 6]} /></Part>
  </group>;
}

function Banana({ at, detailed }: { at: Vec; detailed: boolean }) {
  return <group position={at}>
    <Part shadow={detailed} at={[0, .8, 0]} color="#7d8a45"><cylinderGeometry args={[.09, .15, 1.6, 7]} /></Part>
    {[0, 1, 2, 3, 4, 5].map(i => <group key={i} position={[0, 1.55, 0]} rotation={[0, i * 1.05 + .3, 0]}>
      <Part shadow={detailed} at={[.62, .3 - (i % 2) * .14, 0]} rotation={[0, 0, .35 - (i % 3) * .3]} scale={[.8, .035, .26]} color={i % 2 ? '#4f8a34' : '#639c3b'}>
        <sphereGeometry args={[1, detailed ? 12 : 7, 5]} />
      </Part>
    </group>)}
  </group>;
}

// Fence runs behind the yard, with a gap to the fields.
const POSTS = 30;
const postX = (i: number) => -17 + i * 1.15 + (i > 17 ? 2.2 : 0);
const placePost = (i: number, o: Object3D) => { o.position.set(postX(i), .45, -10.2); o.rotation.z = (random(i) - .5) * .08; };

// Rice fields: plots in two directions of ripening, split by earth dikes.
const PLOTS = Array.from({ length: 24 }, (_, i) => ({ x: -35 + (i % 6) * 14, z: -17 - Math.floor(i / 6) * 11, ripe: random(i + 3) > .55 }));
const TUFTS_PER_ROW = 70;
const placeTuft = (i: number, o: Object3D) => {
  const row = Math.floor(i / TUFTS_PER_ROW);
  o.position.set(-24 + (i % TUFTS_PER_ROW) * .65 + random(i) * .3, .22, -12.6 - row * 1.05 - random(i + 9) * .4);
  o.scale.setScalar(.75 + random(i + 5) * .5);
};
const tuftColor = (i: number) => (random(Math.floor((i % TUFTS_PER_ROW) / 22) + Math.floor(i / TUFTS_PER_ROW / 4) * 7) > .55 ? '#c8a93f' : '#6fa032');

export function KhmerYard({ detailed }: { detailed: boolean }) {
  const inAR = useXR(s => s.session && s.mode === 'immersive-ar');
  if (inAR) return null;
  return <>
    <Sky sunPosition={[16, 5, 10]} turbidity={7} rayleigh={1.4} mieCoefficient={.007} mieDirectionalG={.9} />
    <fog attach="fog" args={['#d7e2ec', 30, 80]} />
    <ambientLight intensity={.3} />
    <hemisphereLight args={['#bcd6ff', '#7a6038', .65]} />
    <directionalLight position={[16, 12, 10]} intensity={2.1} color="#ffe6c0" castShadow={detailed}
      shadow-mapSize={[2048, 2048]} shadow-bias={-.0004} shadow-camera-left={-22} shadow-camera-right={22} shadow-camera-top={22} shadow-camera-bottom={-22} />

    {/* grass, then the swept earth yard under the object */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[400, 400]} /><meshStandardMaterial color="#718c3c" roughness={1} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, .012, 2]} scale={[1.35, 1, 1]} receiveShadow>
      <circleGeometry args={[8.5, detailed ? 56 : 28]} /><meshStandardMaterial color="#b08a5c" roughness={1} />
    </mesh>

    <Many count={POSTS} place={placePost}><cylinderGeometry args={[.07, .08, .9, 6]} /><meshStandardMaterial color="#a98d52" roughness={1} /></Many>
    {[[-7.3, 19.8], [10.2, 12.6]].map(([x, w]) => [.38, .72].map(y =>
      <mesh key={`${x}${y}`} position={[x, y, -10.2]}><boxGeometry args={[w, .07, .07]} /><meshStandardMaterial color="#9c8049" roughness={1} /></mesh>))}

    {PLOTS.map(p => <group key={`${p.x}${p.z}`}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[p.x, .03, p.z]}><planeGeometry args={[13.4, 10.4]} /><meshStandardMaterial color={p.ripe ? '#b9a04a' : '#83ad3f'} roughness={1} /></mesh>
      <mesh position={[p.x, .08, p.z + 5.5]}><boxGeometry args={[14, .16, .5]} /><meshStandardMaterial color="#8d7048" roughness={1} /></mesh>
    </group>)}
    <Many count={TUFTS_PER_ROW * (detailed ? 10 : 4)} place={placeTuft} color={tuftColor}>
      <coneGeometry args={[.22, .55, detailed ? 6 : 4]} /><meshStandardMaterial roughness={1} />
    </Many>

    <Haystack at={[-9, 0, -6.4]} detailed={detailed} />
    <Cow at={[-4, 0, -8.4]} turn={.3} coat="#cdb393" detailed={detailed} />
    <Cow at={[6.4, 0, -6.4]} turn={.5} coat="#a97b55" grazing detailed={detailed} />
    <Banana at={[-11.5, 0, -8.5]} detailed={detailed} />
    <Banana at={[10.5, 0, -9]} detailed={detailed} />
    {([[-16, -14, 1.2], [-6, -34, 1.1], [4, -45, 1.3], [17, -22, 1.15], [-25, -30, 1.25], [14, -8, 1]] as const).map(([x, z, s], i) =>
      <Palm key={i} position={[x, 0, z]} scale={s} spin={i * 1.3} />)}
  </>;
}
