/**
 * 3D gallery of the open collections in `camboverse-instruments/` and
 * `camboverse-dance/`. Files are referenced where they live (no copies) and a
 * model downloads only when it is the one on screen.
 *
 * The wedding attire is deliberately NOT here. It lives in 👗 Khmer Fashion
 * (`src/fashionAttire.ts`), which is where someone looking for Khmer clothes
 * goes; carrying it in both places meant two lists to keep in step.
 */
import { Component, Suspense, useEffect, useMemo, useState, type ReactNode } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import { Html, useAnimations, useGLTF, useProgress } from '@react-three/drei';
import { ExploreControls as OrbitControls } from './ExploreControls';
import { createXRStore, XR, XROrigin } from '@react-three/xr';
import { AnimationMixer, Box3, Vector3, type AnimationClip, type Mesh, type MeshStandardMaterial, type Object3D } from 'three';
import instrumentData from '../../camboverse-instruments/instruments.json';
import danceNormal from '../../camboverse-dance/01-robam-kous-trolaok/models/kous-pair-v1-normal.glb?url';
import danceUltra from '../../camboverse-dance/01-robam-kous-trolaok/models/kous-pair-v1-ultra.glb?url';
import { ARTIFACTS } from '../artifacts';
import { INSTRUMENT_PARTS, partPattern } from '../instrumentParts';
import './GalleryView.css';
import './PartLabels.css';

type Detail = 'normal' | 'ultra';
type Section = 'Instruments' | 'Dance';
interface Item {
  id: string; section: Section; name: string; km?: string; about: string;
  url: Record<Detail, string>; mb: Record<Detail, number>;
}

const instrumentUrls = import.meta.glob('../../camboverse-instruments/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;
const instrumentUrl = (file: string) => instrumentUrls[`../../camboverse-instruments/${file}`];

const ITEMS: Item[] = [
  ...instrumentData.instruments.map((i): Item => ({
    id: i.id, section: 'Instruments', name: i.romanised, km: i.khmer,
    about: `${i.english[0].toUpperCase()}${i.english.slice(1)}. ${i.family[0].toUpperCase()}${i.family.slice(1)}.`,
    url: { normal: instrumentUrl(i.models.normal.file), ultra: instrumentUrl(i.models.ultra.file) },
    mb: { normal: i.models.normal.bytes / 1048576, ultra: i.models.ultra.bytes / 1048576 },
  })),
  { id: 'kous', section: 'Dance', name: 'Robam Kous Trolaok', km: 'របាំគោះត្រឡោក', about: 'Coconut-shell dance from Svay Rieng, shown by one animated couple. Without music; not the official choreography.', url: { normal: danceNormal, ultra: danceUltra }, mb: { normal: 3.3, ultra: 6.5 } },
];

/** Parts that light up when chosen. Text exists only where it was already written. */
interface Part { id: string; title: string; km?: string; info?: string; meshes: RegExp }
const OLD_PAGE: Record<string, string> = { roneat_aek: 'roneat', skor_thom: 'skor', chapei_dong_veng: 'chapei' };
const OLD_PART: Record<string, Record<string, string>> = {
  roneat_aek: { Keys: 'bars', Mallets: 'mallets', Resonator: 'body', Ends: 'ends' },
  skor_thom: { Drumheads: 'head', 'Barrel bodies': 'barrel' },
  chapei_dong_veng: { 'The moon-round soundbox': 'soundbox', 'The long neck': 'neck', 'The two strings': 'strings', 'The head & pegs': 'head' },
};
const oldPage = (id: string) => ARTIFACTS.find(a => a.id === OLD_PAGE[id]);
const PARTS: Record<string, Part[]> = Object.fromEntries(Object.entries(INSTRUMENT_PARTS).map(([id, groups]) => [
  id,
  groups.map(([title, meshes]) => {
    const poi = oldPage(id)?.pois.find(p => p.id === OLD_PART[id]?.[title]);
    return { id: title, title, km: poi?.khmer, info: poi?.info, meshes: partPattern(id, meshes) };
  }),
]));
/** A mesh with several materials loads as a named group of unnamed children. */
const partName = (o: Object3D) => (o.name.startsWith('KI3D_') || !o.parent ? o.name : o.parent.name).replace(/_\d$/, m => (o.name.startsWith('KI3D_') ? m : ''));

const store = createXRStore({ emulate: false });

/** Bounds of the whole movement: a dance travels far from its starting pose. */
function motionBounds(scene: Object3D, clips: AnimationClip[]) {
  scene.updateMatrixWorld(true);
  const box = new Box3().setFromObject(scene);
  if (!clips.length) return box;
  const mixer = new AnimationMixer(scene);
  clips.forEach(c => mixer.clipAction(c).play());
  const length = Math.max(...clips.map(c => c.duration));
  const point = new Vector3();
  for (let i = 0; i < 80; i++) {
    mixer.setTime(length * i / 80);
    scene.updateMatrixWorld(true);
    scene.traverse(o => { if ((o as { isBone?: boolean }).isBone || (o as { isMesh?: boolean }).isMesh) box.expandByPoint(o.getWorldPosition(point)); });
  }
  mixer.setTime(0);
  mixer.stopAllAction();
  mixer.uncacheRoot(scene);
  scene.updateMatrixWorld(true);
  return box;
}

/** Step back on narrow screens so wide models stay inside the frame. */
function Frame() {
  const { camera, size, gl } = useThree();
  useEffect(() => {
    if (gl.xr.isPresenting) return;
    const d = Math.min(6.5, Math.max(3.6, 3.3 * size.height / size.width));
    camera.position.set(0, d * .1, d);
    camera.lookAt(0, 0, 0);
  }, [camera, size.width, size.height, gl]);
  return null;
}

function Model({ url, detail, playing, parts, partId, onPart }: {
  url: string; detail: Detail; playing: boolean; parts?: Part[]; partId: string | null; onPart: (id: string) => void;
}) {
  // No Draco CDN; the bundled meshopt decoder only.
  const { scene, animations } = useGLTF(url, false, true);
  const { actions, names, mixer } = useAnimations(animations, scene);
  const fit = useMemo(() => {
    const box = motionBounds(scene, animations);
    const size = box.getSize(new Vector3());
    const centre = box.getCenter(new Vector3());
    const scale = 2 / Math.max(size.x, size.y, size.z);
    return { scale, position: [-centre.x * scale, -centre.y * scale, -centre.z * scale] as [number, number, number] };
  }, [scene, animations]);
  useEffect(() => { scene.traverse(o => { o.castShadow = detail === 'ultra'; o.frustumCulled = false; }); }, [scene, detail]);
  useEffect(() => { names.forEach(n => actions[n]?.play()); return () => { mixer.stopAllAction(); }; }, [actions, names, mixer]);
  useEffect(() => { mixer.timeScale = playing ? 1 : 0; }, [mixer, playing]);
  useEffect(() => {
    const chosen = parts?.find(p => p.id === partId);
    const restore: (() => void)[] = [];
    if (chosen) scene.traverse(o => {
      const mesh = o as Mesh;
      if (!mesh.isMesh) return;
      const original = mesh.material as MeshStandardMaterial;
      const material = original.clone();
      if (chosen.meshes.test(partName(mesh))) { material.emissive.set('#ff9d00'); material.emissiveIntensity = .75; material.emissiveMap = null; }
      else { material.transparent = true; material.opacity = .28; }
      mesh.material = material;
      restore.push(() => { mesh.material = original; material.dispose(); });
    });
    return () => restore.forEach(undo => undo());
  }, [scene, parts, partId]);
  return <group scale={fit.scale} position={fit.position}>
    <primitive object={scene} onClick={(e: { delta: number; object: Object3D; stopPropagation: () => void }) => {
      const hit = e.delta < 6 && parts?.find(p => p.meshes.test(partName(e.object)));
      if (hit) { e.stopPropagation(); onPart(hit.id); }
    }} />
  </group>;
}

function Loading() {
  const { progress } = useProgress();
  return <Html center><p className="gal-status" role="status">Loading model… {Math.round(progress)}%</p></Html>;
}

class LoadGuard extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    return this.state.failed ? <p className="gal-status gal-failed" role="alert">This model could not be loaded. Check the connection and choose it again.</p> : this.props.children;
  }
}

const detect = (): Detail =>
  window.matchMedia('(pointer: coarse)').matches || (navigator.hardwareConcurrency ?? 4) <= 4 ? 'normal' : 'ultra';

export default function GalleryView({ onBack, only, initialId, title = '3D Gallery', backLabel = '← Map' }: {
  onBack: () => void;
  /** Show one section only, without the tabs. */
  only?: Section;
  initialId?: string;
  title?: string;
  backLabel?: string;
}) {
  const [section, setSection] = useState<Section>(only ?? 'Instruments');
  const [id, setId] = useState<string | null>(initialId ?? null);
  const [detail, setDetail] = useState<Detail>(detect);
  const [playing, setPlaying] = useState(true);
  const [vr, setVr] = useState(false);
  const list = ITEMS.filter(i => i.section === section);
  const item = list.find(i => i.id === id) ?? null;
  const parts = item ? PARTS[item.id] : undefined;
  const [partId, setPartId] = useState<string | null>(null);
  useEffect(() => { setPartId(null); }, [id]);
  const chosen = parts?.find(p => p.id === partId);
  useEffect(() => { navigator.xr?.isSessionSupported('immersive-vr').then(setVr).catch(() => {}); }, []);
  const size = (i: Item) => i.mb[detail] < 1 ? `${Math.round(i.mb[detail] * 1024)} KB` : `${i.mb[detail].toFixed(1)} MB`;

  return <div className="gal">
    <header className="gal-top">
      <button onClick={onBack}>{backLabel}</button>
      <h1>{title}</h1>
      <button onClick={() => setDetail(d => d === 'ultra' ? 'normal' : 'ultra')}>{detail === 'ultra' ? '✨ Ultra' : '🍃 Normal'}</button>
      {vr && item && <button onClick={() => { setDetail('ultra'); store.enterVR(); }}>🥽 VR</button>}
    </header>
    {!only && <nav className="gal-tabs">
      {(['Instruments', 'Dance'] as const).map(s => <button key={s} aria-pressed={s === section} onClick={() => { setSection(s); setId(null); }}>{s} · {ITEMS.filter(i => i.section === s).length}</button>)}
    </nav>}
    <main className="gal-stage">
      {item ? <LoadGuard key={item.url[detail]}>
        <Canvas key={detail} dpr={detail === 'ultra' ? [1, 2] : [1, 1.5]} camera={{ position: [0, .35, 3.6], fov: 40 }} gl={{ antialias: detail === 'ultra' }} shadows={detail === 'ultra'}>
          <XR store={store}>
            <Frame />
            <XROrigin position={[0, -1.2, 2.5]} />
            <hemisphereLight args={['#fff6e6', '#6b6a5c', 2]} />
            <directionalLight position={[3, 5, 4]} intensity={2.2} />
            <directionalLight position={[-4, 2, -3]} intensity={1} />
            <Suspense fallback={<Loading />}><Model url={item.url[detail]} detail={detail} playing={playing} parts={parts} partId={partId} onPart={setPartId} /></Suspense>
            <OrbitControls enableDamping minDistance={1} maxDistance={7} />
          </XR>
        </Canvas>
      </LoadGuard> : <p className="gal-empty">Choose an item below to view it in 3D.<br /><small>Each model downloads only when you open it.</small></p>}
      {item?.section === 'Dance' && <button className="gal-play" onClick={() => setPlaying(p => !p)}>{playing ? 'Pause' : 'Play'}</button>}
    </main>
    <section className="gal-panel">
      {item && <div className="gal-info">
        <h2>{item.name} {item.km && <span lang="km">{item.km}</span>}</h2>
        <p>{item.about}</p>
        {parts && <>
          <div className="part-list">
            {parts.map(p => <button key={p.id} aria-pressed={p.id === partId} onClick={() => setPartId(v => v === p.id ? null : p.id)}>{p.title}</button>)}
          </div>
          <p role="status">{chosen ? <><b>{chosen.title}</b> <span lang="km">{chosen.km}</span>{chosen.info && <><br />{chosen.info}</>}</> : 'Tap a part on the instrument, or a name above, to light it up.'}</p>
        </>}
        {oldPage(item.id) && <details>
          <summary>Story</summary>
          <p>{oldPage(item.id)!.story}</p>
          {oldPage(item.id)!.pois.filter(p => !Object.values(OLD_PART[item.id]).includes(p.id) && p.id !== 'lacing').map(p => <p key={p.id}><b>{p.title}.</b> {p.info}</p>)}
        </details>}
      </div>}
      <ul className="gal-list">
        {list.map(i => <li key={i.id}><button aria-pressed={i.id === id} onClick={() => setId(i.id)}><b>{i.name}</b><small>{size(i)}</small></button></li>)}
      </ul>
      <p className="gal-note">Draft interpretive models made with AI assistance, awaiting specialist review. CamboVerse Center, CC BY 4.0.</p>
    </section>
  </div>;
}
