import { Component, Suspense, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { Canvas, useThree } from '@react-three/fiber';
import { ExploreControls as OrbitControls } from './ExploreControls';
import { Html } from '@react-three/drei';
import { createXRStore, XR, XROrigin, useXR } from '@react-three/xr';
import { VillageAssets } from './village/VillageAssets';
import { VillageLife } from './village/VillageLife';
import { VillageNight } from './village/VillageNight';
import { HouseholdPlacements, VillageHousehold } from './village/VillageHousehold';
import { detectVillageMode, inVisitHouse, VISIT_HOUSE, type VillageMode } from './village/layout';
import './village/village.css';
class AssetBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    return this.state.failed ? <Html center><div className="village-loading" role="alert">The village models could not load. Return to the map and try again.</div></Html> : this.props.children;
  }
}
const VIEWS = {
  overview: { camera: [40,31,48], target: [0,1,-3] },
  // House & yard, veranda and inside all visit the same house (VISIT_HOUSE: the one with a porch).
  house: { camera: [VISIT_HOUSE.placement.position[0]-9,5.5,2.5], target: inVisitHouse(-2.5,.6,1.2) },
  wat: { camera: [1.2,5.5,-3], target: [0,4,-34] },
  fields: { camera: [2,11,46], target: [-12,0,27] },
  // Standing on the porch by the hall door, looking out over the railing to the yard and the road.
  veranda: { camera: inVisitHouse(-3.1,1.55,1.1), target: inVisitHouse(-7.5,-.6,1.9) },
  // Just inside the double door, looking across the hall to the household things along the north wall.
  inside: { camera: inVisitHouse(-1.6,1.5,0.9), target: inVisitHouse(1.0,.35,-2.0) },
} as const;
type View = keyof typeof VIEWS;
const INITIAL_CAMERA = { position: [40,31,48] as [number,number,number], fov:48 };
function Scene({ mode, view, night, paused, onXR }: { mode: VillageMode; view: View; night: boolean; paused: boolean; onXR: (active: boolean) => void }) {
  const inXR = useXR(s => s.session != null);
  const effective = inXR ? 'ultra' : mode;
  const camera = useThree(s => s.camera);
  const gl = useThree(s => s.gl);
  useEffect(() => { onXR(inXR); }, [inXR, onXR]);
  useEffect(() => { gl.shadowMap.enabled = effective === 'ultra'; }, [gl,effective]);
  useEffect(() => {
    if (!inXR) {
      const [x,y,z] = VIEWS[view].camera;
      const [tx,ty,tz] = VIEWS[view].target;
      camera.position.set(x,y,z); camera.lookAt(tx,ty,tz);
    }
  }, [camera,view,inXR]);
  return <>
    <color attach="background" args={[night?'#0c172d':'#d9e3da']} />
    <fog attach="fog" args={[night?'#0c172d':'#d9e3da',70,150]} />
    <hemisphereLight args={[night?'#94aedd':'#fff2d5',night?'#303b49':'#66734b',night?.7:1.6]} />
    <directionalLight position={[22,40,18]} color={night?'#a5bcf1':'#fff8e8'} intensity={night?.65:2.4} castShadow={effective === 'ultra'} shadow-mapSize={[2048,2048]} shadow-camera-left={-46} shadow-camera-right={46} shadow-camera-top={46} shadow-camera-bottom={-46} shadow-camera-far={130} shadow-normalBias={.05} />
    <VillageNight night={night} />
    <VillageLife mode={effective} paused={paused} />
    <AssetBoundary><HouseholdPlacements mode={effective}/></AssetBoundary>
    <mesh rotation={[-Math.PI/2,0,0]} receiveShadow><circleGeometry args={[95,64]} /><meshStandardMaterial color="#89905c" roughness={1} /></mesh>
    <AssetBoundary key={effective}><Suspense fallback={<Html center><div role="status" className="village-loading">Loading village…</div></Html>}><VillageAssets mode={effective} /></Suspense></AssetBoundary>
    <XROrigin position={[0,0,-1]} />
    {!inXR && <OrbitControls key={view} makeDefault target={[...VIEWS[view].target]} minDistance={(view==='inside'||view==='veranda')?.3:3} maxDistance={view==='inside'?4:95} maxPolarAngle={Math.PI/2.06} enableDamping />}
  </>;
}
export function VillageView({ onBackToMap }: { onBackToMap: () => void }) {
  const store = useMemo(() => createXRStore({ emulate: false }), []);
  const [mode,setMode] = useState<VillageMode>(detectVillageMode);
  const [view,setView] = useState<View>('overview');
  const [vrSupported,setVrSupported] = useState(false);
  const [inXR,setInXR] = useState(false);
  const [vrError,setVrError] = useState('');
  const [night,setNight] = useState(false);
  const [household,setHousehold] = useState(false);
  // The guide can be tucked away to see the village; remembered between visits.
  const [guideOpen,setGuideOpen] = useState(() => { try { return localStorage.getItem('village-guide') !== 'hidden'; } catch { return true; } });
  const guideShow = useRef<HTMLButtonElement>(null);
  const guideHide = useRef<HTMLButtonElement>(null);
  const guideToggled = useRef(false);
  const toggleGuide = (open: boolean) => { guideToggled.current = true; setGuideOpen(open); try { localStorage.setItem('village-guide', open ? 'shown' : 'hidden'); } catch { /* private mode */ } };
  // Keep keyboard focus on the control that replaced the one just pressed.
  useEffect(() => { if (guideToggled.current) (guideOpen ? guideHide : guideShow).current?.focus(); }, [guideOpen]);
  const [paused,setPaused] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  useEffect(() => {
    let alive = true;
    const xr = (navigator as Navigator & { xr?: { isSessionSupported(mode: string): Promise<boolean> } }).xr;
    xr?.isSessionSupported('immersive-vr').then(ok => { if (alive) setVrSupported(ok); }).catch(() => {});
    return () => { alive = false; };
  }, []);
  return <div className="village village-refined">
    <Canvas shadows={mode === 'ultra' || inXR} dpr={mode === 'normal' && !inXR ? 1 : [1,1.5]} camera={INITIAL_CAMERA} gl={{ antialias:true }}>
      <XR store={store}><Scene mode={mode} view={view} night={night} paused={paused} onXR={setInXR} /></XR>
    </Canvas>
    <header className="village-toolbar">
      <button onClick={onBackToMap}>← Map</button>
      <div className="village-heading"><strong>Khmer Village</strong><span>ភូមិខ្មែរ · Architecture study</span></div>
      <div className="village-modes" aria-label="Rendering quality">
        {(['normal','ultra'] as const).map(m => <button key={m} aria-pressed={(inXR ? 'ultra' : mode) === m} disabled={inXR} onClick={() => setMode(m)}>{m === 'normal' ? 'Normal' : 'Ultra'}</button>)}
      </div>
      <div className="village-time" role="group" aria-label="Time of day">
        <button aria-pressed={!night} onClick={() => setNight(false)}>Day</button>
        <button aria-pressed={night} onClick={() => setNight(true)}>Night</button>
      </div>
      {vrSupported && <button onClick={() => { setVrError(''); store.enterVR().catch(() => setVrError('VR could not start. Please try again.')); }}>Enter VR</button>}
    </header>
    {!guideOpen && <button ref={guideShow} className="village-guide-show" aria-expanded={false} aria-controls="village-guide" onClick={() => toggleGuide(true)}>
      <span aria-hidden="true">☰</span> Views
    </button>}
    <section id="village-guide" className="village-guide" aria-label="Explore village" hidden={!guideOpen}>
      <button ref={guideHide} className="village-guide-hide" aria-expanded={true} aria-controls="village-guide" aria-label="Hide the guide" onClick={() => toggleGuide(false)}>Hide <span aria-hidden="true">↙</span></button>
      <span className="village-eyebrow">EXPLORE EVERYDAY SPACES</span>
      <h1>{view === 'inside' ? 'Inside the household.' : view === 'veranda' ? 'On the veranda.' : view === 'house' ? 'A house, a courtyard, a home.' : view === 'wat' ? 'The village gathering place.' : view === 'fields' ? 'At the edge of the village.' : 'Follow the road home.'}</h1>
      <p>Drag to orbit · pinch or scroll to zoom · two fingers or right-drag to pan.</p>
      <nav>{(Object.keys(VIEWS) as View[]).map(v => <button key={v} aria-pressed={view === v} onClick={() => setView(v)}>{({overview:'Village',house:'House & yard',wat:'Wat',fields:'Rice fields',veranda:'Visit veranda',inside:'Inside house'})[v]}</button>)}</nav>
      <button onClick={()=>{setView('house');setHousehold(true);}}>Explore household life</button>
      <small>Guided orbit viewpoints, not free walking · original stylized concept · architectural review pending</small>
      <button className="village-motion" aria-pressed={paused} onClick={() => setPaused(p => !p)}>{paused?'Resume village life':'Pause village life'}</button>
      {vrError && <p role="alert">{vrError}</p>}
    </section>
    {household && <VillageHousehold mode={inXR?'ultra':mode} onClose={()=>setHousehold(false)}/>}
  </div>;
}
