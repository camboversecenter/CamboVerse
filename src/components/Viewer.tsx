import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { ExploreControls as OrbitControls } from './ExploreControls';
import { Html } from "@react-three/drei";
import { createXRStore, XR, useXR } from "@react-three/xr";
import { Fragment, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Group, PerspectiveCamera, Vector3 } from "three";
import { HeritageModel } from "./HeritageModel";
import { HeritagePlaceholder } from "./HeritagePlaceholder";
import { ModelErrorBoundary } from "./ModelErrorBoundary";
import { Loader } from "./Loader";
import { Scenery } from "./Scenery";
import { SplatModel } from "./SplatModel";
import { LifeScene } from "./LifeScenes";
import { InspectModel, type Inspect } from "./InspectModel";
import { PoiMarker } from "./PoiMarker";
import { VRRig } from "./VRRig";
import { FirstPersonControls, type WalkInput } from "./FirstPersonControls";
import { CaptureWalkControls } from "./CaptureWalkControls";
import { CaptureAreaControls } from './CaptureAreaControls';
import { CaptureAreaGround } from './CaptureAreaGround';
import { areaEyePosition, areaGroundHeight } from '../captureAreaWalk';
import type { CaptureFlightMode } from '../captureFlight';
import { SceneAssetGroup } from "./SceneAssetGroup";
import type { Poi, PoiCapture } from "../spots";
import type { MutableRefObject } from "react";
import { regionalOverviewCamera } from '../regionalCamera';
import { advanceCameraTravel, viewpointOrbitLimit } from '../cameraNavigation';
import { captureWalkPosition } from '../captureWalk';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import { ObjectHotspotMarkers } from './ObjectHotspots';
import { STAIRCASE_OBJECT_ANCHORS } from '../objectHotspots';
import { CaptureVREntry, CaptureVRMenu, ImmersiveVREntry, type CaptureVRTour } from './CaptureVR';
import {IMMERSIVE_XR_OPTIONS,vrSimulationEnabled} from '../immersiveVR';
import { captureVRArrival,captureVRScale } from '../captureVR';
import {HeritageAmbienceButton,useHeritageAmbience} from './HeritageAmbience';
import {VRCaptureGuide} from './VRCaptureGuide';
import {VRBuildingGuide} from './VRBuildingGuide';
import {BUILDING_VR_HELP} from '../buildingMovement';
import {vrArrival} from '../vrArrival';
import {LIFE_VR_BOUNDS,LIFE_VR_START} from '../lifeVR';
import {LabInteractionProvider} from './LabInteraction';
import {LabVRSimulator} from './LabVRSimulator';
import {useVRSimulation,vrSimulationOn} from './useVRSimulation';
import {LifeVRKit,VRLoading,type LifeVRKitProps} from './LifeVRKit';

const ARTIFACT_OVERVIEW: Poi = { id: "overview", title: "Overview", info: "", target: [0, 1.08, 0], camera: [2.05, 1.72, 3.2] };

/**
 * The 3D viewer surface.
 *
 * A canvas with touch-tuned orbit controls set in an outdoor daytime scene
 * (procedural sky, grass, palms, warm sun, optional reflecting pool). It loads
 * a real glTF heritage model (streamed, with a loading indicator); if that
 * fails it falls back to a primitive placeholder so the canvas never breaks.
 */
export function Viewer({
  inspect,
  lifeVR,
  modelUrl,
  ultraModelUrl,
  heritageUltraUrl,
  overview,
  blurb,
  water = false,
  splatUrl,
  splat = false,
  capture,
  cleanCapture = true,
  onSelectCaptureObject,
  onCaptureFlightChange,
  vrTour,
  buildingMovement=false,
  buildingGuideId,
  walkPaused=false,
  onImmersiveChange,
  pois,
  activePoi = null,
  onSelectPoi,
  mode = "orbit",
  walkInput,
  aerial = false,
  landscape,
  modelScale = 1,
  modelY = 0,
  sceneryGroundY = 0,
  sceneryShadowNormalBias = 0,
  terrainWalking = false,
  walkStart,
  overviewOnly = false,
  float = false,
  frameInset,
}: {
  /** Khmer Life objects: fitted on the study mat, parts glow when chosen. */
  inspect?: Inspect;
  /** Headset panel, teleport and true size for objects listed in `lifeVR.ts`. */
  lifeVR?: LifeVRKitProps;
  /** Pixels of the canvas covered by a floating sheet: the view centres in what is left. */
  frameInset?: { bottom: number; left: number };
  modelUrl: string;
  ultraModelUrl?: string;
  heritageUltraUrl?: string;
  overview?: Poi;
  blurb: string;
  water?: boolean;
  splatUrl?: string;
  splat?: boolean;
  capture?: PoiCapture;
  cleanCapture?: boolean;
  onSelectCaptureObject?: (id:string)=>void;
  onCaptureFlightChange?: (mode:CaptureFlightMode)=>void;
  vrTour?:CaptureVRTour;
  buildingMovement?:boolean;
  buildingGuideId?:string;
  walkPaused?:boolean;
  onImmersiveChange?:(active:boolean)=>void;
  pois?: Poi[];
  activePoi?: Poi | null;
  onSelectPoi?: (id: string) => void;
  mode?: "orbit" | "walk";
  walkInput?: MutableRefObject<WalkInput>;
  aerial?: boolean;
  landscape?: "angkor" | "wat-phnom";
  /** Uniform scale for the heritage model (e.g. Angkor's temple reads larger). */
  modelScale?: number;
  /** Lift the model (e.g. Wat Phnom sits atop its hill). */
  modelY?: number;
  /** Background only: does not move the model, camera, or walking ground. */
  sceneryGroundY?: number;
  sceneryShadowNormalBias?: number;
  terrainWalking?: boolean;
  walkStart?: [number, number, number];
  overviewOnly?: boolean;
  /** Floating micro-animation (used for artifacts). */
  float?: boolean;
}) {
  // The opt-in simulator is only available on the local development server.
  const simulation=!!vrTour&&vrSimulationEnabled(import.meta.env.DEV,window.location.hostname,window.location.search);
  const store = useMemo(() => createXRStore({...IMMERSIVE_XR_OPTIONS,emulate:simulation?{type:'metaQuest3',inject:true,syntheticEnvironment:false}:false}), [simulation]);
  const simulatorError=useVRSimulation(store,!!inspect);
  const ambience=useHeritageAmbience(!!vrTour,store);
  const [arSupported, setArSupported] = useState(false);
  const [detail, setDetail] = useState<"normal" | "ultra">(() => {
    const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 4;
    return navigator.hardwareConcurrency <= 4 || memory <= 3 || Math.min(screen.width, screen.height) < 500 ? "normal" : "ultra";
  });
  const [immersive, setImmersive] = useState(false);
  useEffect(()=>{onImmersiveChange?.(immersive);},[immersive,onImmersiveChange]);
  const [showParts, setShowParts] = useState(false);
  const [vrReset,setVRReset]=useState(0);
  const [vrGuideOpen,setVRGuideOpen]=useState(false);
  const [vrMenuOpen,setVRMenuOpen]=useState(false);
  const onVRMenuChange=useCallback((open:boolean)=>{setVRMenuOpen(open);if(open)setVRGuideOpen(false);},[]);
  useEffect(()=>{setVRGuideOpen(false);},[capture,immersive,vrReset]);
  const detailed = immersive || detail === "ultra";
  const capturePose = useMemo<Poi | null>(() => capture ? {
    id: 'capture-view', title: '3D capture', info: '',
    target: capture.target, camera: capture.camera,
  } : null, [capture]);
  // Wat Phnom's VR tour follows Clean/Full selection, always at Ultra detail.
  const cleanCaptureActive = cleanCapture && !!capture?.cleanup && (!immersive || !capture.walk || !!vrTour);
  const captureFiles = cleanCaptureActive ? capture!.cleanup! : capture;
  const splatSource = captureFiles ? (detailed ? captureFiles.ultra : captureFiles.normal) : splatUrl;
  const arrivalPosition: [number, number, number] = capture
    ? (mode === 'walk' && capture.walkAround ? areaEyePosition(capture.walkAround) : mode === 'walk' && capture.walk ? captureWalkPosition(capture.walk, 0) : capture.camera)
    : overview?.camera ?? (aerial ? [12, 22, 30] : ultraModelUrl ? [2.05, 1.72, 3.2] : [5, 2.8, 14]);
  useEffect(() => {
    const xr = (navigator as Navigator & { xr?: { isSessionSupported(m: string): Promise<boolean> } }).xr;
    xr?.isSessionSupported("immersive-ar").then(setArSupported).catch(() => setArSupported(false));
  }, []);

  // Where the VR visitor stands: on the ground, in front of the site.
  const vrStart: [number, number, number] = overviewOnly && overview
    ? vrArrival({overviewOnly,overviewCamera:overview.camera})
    : lifeVR ? LIFE_VR_START
    : vrTour&&capture ? captureVRArrival(capture).position
    : capture?.walkAround ? [capture.walkAround.start[0],areaGroundHeight(capture.walkAround,...capture.walkAround.start),capture.walkAround.start[1]]
    : capture ? [capture.camera[0], 0, capture.camera[2]] : vrArrival({walkStart,terrainWalking,aerial});
  // Only Khmer Life objects can be picked up here.
  const Hands = inspect ? LabInteractionProvider : Fragment;

  return (
    <div className={`viewer${heritageUltraUrl ? " heritage-viewer" : ""}`}>
      {(heritageUltraUrl || capture) && !immersive && <div className="heritage-detail" role="group" aria-label="Scene detail">
        {(["normal", "ultra"] as const).map(tier => <button key={tier} aria-pressed={detail === tier} onClick={() => setDetail(tier)}>{tier === "normal" ? "Normal" : "Ultra"}</button>)}
      </div>}
      {ultraModelUrl && !immersive && <div className="model-detail">
        {!inspect && <button className="glass-btn" aria-pressed={showParts} onClick={() => setShowParts(v => !v)}>{showParts ? "Hide parts" : "Show parts"}</button>}
        <div className="glass-seg" role="group" aria-label="Detail">
          {(["normal", "ultra"] as const).map((tier) => <button key={tier} aria-pressed={(detailed ? "ultra" : "normal") === tier} onClick={() => setDetail(tier)}>{tier === "normal" ? "Normal" : "Ultra"}</button>)}
        </div>
      </div>}
      <div className="xr-buttons" style={{ position: "absolute", bottom: 20, right: 20, zIndex: 10, display: "flex", gap: "10px" }}>
        {arSupported && (
          <button className="vr-btn" onClick={() => store.enterAR()} style={{ background: "rgba(0,0,0,0.6)", color: "white", padding: "8px 16px", borderRadius: "20px", border: "1px solid white", cursor: "pointer" }}>
            👁️ Enter AR
          </button>
        )}
      </div>
      {vrTour?<CaptureVREntry store={store} tour={vrTour} onStartAmbience={ambience.start}/>:<ImmersiveVREntry store={store} title="Explore in VR" movementHelp={buildingMovement?BUILDING_VR_HELP:undefined}/>}
      {simulation&&!immersive&&<div role="status" style={{position:'fixed',top:70,left:14,zIndex:80,padding:'8px 12px',borderRadius:10,background:'#513918',color:'#fff'}}>Local VR test mode · simulator loads if no headset is available. Press Enter VR and use the emulator controls.</div>}
      {inspect&&vrSimulationOn()&&<LabVRSimulator store={store} error={simulatorError}/>}
      {vrTour&&!immersive&&<HeritageAmbienceButton control={ambience}/>}
      <Canvas
        // Cap DPR so we don't over-render on high-density phone screens.
        dpr={!detailed ? 1 : [1, 2]}
        shadows={detailed && !capture}
        // Aerial sites arrive high above the whole complex; teleporting to a
        // location (POI) then brings the visitor down.
        camera={{ position: arrivalPosition, fov: ultraModelUrl ? 45 : 50 }}
        gl={{ antialias: detailed, powerPreference: "high-performance" }}
      >
        <XR store={store}>
        <Hands {...(inspect ? { hands: true } : {})}>
        <SessionDetail onChange={setImmersive} />
        {frameInset && <FrameInset bottom={frameInset.bottom} left={frameInset.left} />}
        {capture ? <color attach="background" args={['#182322']} />
          : inspect && !inspect.closeUp ? <LifeScene setting={inspect.setting} detailed={detailed} /> : ultraModelUrl ? <ArtifactStudio detailed={detailed} plain={!!inspect?.closeUp} /> : <ConditionalScenery water={water} landscape={landscape} detailed={detailed} authoredSite={!!heritageUltraUrl} groundY={sceneryGroundY} shadowNormalBias={sceneryShadowNormalBias} regional={overviewOnly} />}

        {/* Authored models rise into place on arrival; captures keep their
            calibrated transform fixed around the walking camera. */}
        <Materialize enabled={!capture}>
          <SceneAssetGroup capture={capture} modelScale={modelScale} modelY={modelY}>
            {(capture || splat) && splatSource ? (
              <ModelErrorBoundary key={splatSource} fallback={<Html center><p style={{ color: '#fff', background: '#182322', padding: 12 }}>Capture could not load. Return to the model to continue.</p></Html>}>
                <Suspense fallback={<Loader />}>
                  <SplatModel key={splatSource} url={splatSource} />
                </Suspense>
              </ModelErrorBoundary>
            ) : (
              <ModelErrorBoundary key={detailed ? heritageUltraUrl ?? ultraModelUrl ?? modelUrl : modelUrl} fallback={<HeritagePlaceholder />}>
                <Suspense fallback={immersive && lifeVR ? <VRLoading /> : <Loader />}>
                  {inspect ? <InspectModel url={detailed ? ultraModelUrl ?? modelUrl : modelUrl} inspect={inspect} />
                    : <HeritageModel url={detailed ? heritageUltraUrl ?? ultraModelUrl ?? modelUrl : modelUrl} float={float} />}
                </Suspense>
              </ModelErrorBoundary>
            )}
          </SceneAssetGroup>
        </Materialize>

        {capture?.walkAround && <CaptureAreaGround area={capture.walkAround}/>}

        {capture && onSelectCaptureObject && <ObjectHotspotMarkers key={vrReset} anchors={STAIRCASE_OBJECT_ANCHORS} onSelect={onSelectCaptureObject} vrScale={captureVRScale(capture)} vrPenhGuide vrHidden={vrMenuOpen||vrGuideOpen}/>}

        {/* Points of interest to walk between or a single info hotspot. */}
        {capture || inspect || (ultraModelUrl && !showParts) ? null : pois && pois.length && onSelectPoi ? (
          // Keep a focused stop readable; every stop remains reachable through
          // the menu and Prev/Next while other floating labels are suppressed.
          pois.filter((p) => !heritageUltraUrl || !activePoi || p.id === activePoi.id).map((p) => (
            <PoiMarker key={p.id} poi={p} active={activePoi?.id === p.id} onSelect={onSelectPoi} compact={overviewOnly} index={pois.indexOf(p) + 1} />
          ))
        ) : (
          <Hotspot blurb={blurb} />
        )}
        <CameraRig poi={mode === "orbit" ? capturePose ?? activePoi ?? overview ?? (ultraModelUrl ? ARTIFACT_OVERVIEW : null) : null} fitRegion={overviewOnly && !activePoi} />

        {/* VR player (thumbstick locomotion + glide-to-POI); harmless outside a session. */}
        {lifeVR ? <VRRig position={vrStart} buildingMovement roomBounds={LIFE_VR_BOUNDS} moveSpeed={1.4} resetKey={lifeVR.resetKey}/>
          : <VRRig position={vrStart} poi={capturePose ?? activePoi} elevatedStops={terrainWalking || overviewOnly} area={capture?.walkAround}
          capture={vrTour||buildingMovement?capture:undefined} resetKey={vrReset} buildingMovement={buildingMovement}/>}
        {buildingGuideId&&<VRBuildingGuide locationId={buildingGuideId} scale={capture?captureVRScale(capture):1}/>}
        {vrTour&&<CaptureVRMenu tour={vrTour} onReset={()=>setVRReset(v=>v+1)} resetKey={vrReset} ambience={ambience} onGuide={()=>setVRGuideOpen(true)} onOpenChange={onVRMenuChange}/>}
        {vrTour&&capture&&immersive&&vrGuideOpen&&vrTour.activeId&&<VRCaptureGuide key={vrTour.activeId} locationId={vrTour.activeId} scale={captureVRScale(capture)} onClose={()=>setVRGuideOpen(false)}/>}
        {/* Desktop/mobile controls suppressed while in a VR session. */}
        <Nav
          pose={capturePose ?? activePoi ?? overview ?? (ultraModelUrl ? ARTIFACT_OVERVIEW : null)}
          fitRegion={overviewOnly && !activePoi}
          maxOrbitDistance={overviewOnly ? 330 : undefined}
          mode={mode}
          terrainWalking={terrainWalking}
          walkStart={walkStart}
          walkInput={walkInput}
          aerial={aerial}
          capture={capture}
          onFlightChange={onCaptureFlightChange}
          allowSprint={buildingMovement}
          paused={walkPaused}
          lookLimits={cleanCaptureActive ? capture?.cleanup?.lookLimits : undefined}
        />
        {lifeVR && <LifeVRKit {...lifeVR}/>}
        </Hands>
        </XR>
      </Canvas>
    </div>
  );
}

function SessionDetail({ onChange }: { onChange: (active: boolean) => void }) {
  const active = useXR((s) => s.session != null);
  useEffect(() => { onChange(active); }, [active, onChange]);
  return null;
}

/**
 * Centre the view in the part of the canvas a floating sheet leaves visible.
 * The canvas stays full-bleed; a projection view offset moves the optical
 * centre up (sheet below) or right (panel on the left). Eases between sizes
 * so opening the sheet doesn't jolt the scene. Off in a headset.
 */
function FrameInset({ bottom, left }: { bottom: number; left: number }) {
  const { camera, size, gl, invalidate } = useThree();
  const cur = useRef({ b: 0, l: 0 });
  const instant = useMemo(() => window.matchMedia("(prefers-reduced-motion: reduce)").matches, []);
  useEffect(() => { invalidate(); }, [bottom, left, invalidate]);
  useEffect(() => () => { const cam = camera as PerspectiveCamera; cam.clearViewOffset?.(); cam.aspect = gl.domElement.clientWidth / Math.max(1, gl.domElement.clientHeight); cam.updateProjectionMatrix?.(); }, [camera, gl]);
  useFrame(() => {
    const cam = camera as PerspectiveCamera;
    if (!cam.isPerspectiveCamera || gl.xr.isPresenting) return;
    const c = cur.current, k = instant ? 1 : 0.2;
    c.b += (bottom - c.b) * k; c.l += (left - c.l) * k;
    if (Math.abs(bottom - c.b) < 0.5) c.b = bottom;
    if (Math.abs(left - c.l) < 0.5) c.l = left;
    const fw = size.width + c.l, fh = size.height + c.b;
    const v = cam.view;
    if (v && v.enabled && v.fullWidth === fw && v.fullHeight === fh && v.offsetY === c.b && cam.aspect === fw / fh) return;
    cam.setViewOffset(fw, fh, 0, c.b, size.width, size.height);
    if (c.b !== bottom || c.l !== left) invalidate();
  });
  return null;
}

/** Only the new authored artifact opts into this inexpensive inspection stage. */
function ArtifactStudio({ detailed, plain = false }: { detailed: boolean; plain?: boolean }) {
  const inAR = useXR((s) => s.session != null && s.mode === "immersive-ar");
  return <>
    <hemisphereLight args={["#fff4e7", "#7d857f", 1.5]} />
    <directionalLight position={[3, 6, 4]} intensity={2} castShadow={detailed} shadow-mapSize={[1024, 1024]} />
    <directionalLight position={[-4, 3, -2]} intensity={0.8} />
    {!inAR && <>
      <color attach="background" args={["#b7c1bd"]} />
      {!plain && <KhmerLifeBackdrop detailed={detailed} />}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -.015, 0]} receiveShadow={detailed}>
        <planeGeometry args={[200, 200]} /><meshStandardMaterial color="#a0aaa5" roughness={1} />
      </mesh>
    </>}
  </>;
}

/** A small, licence-clean Khmer household display setting for artifact studies.
 * Normal uses a few low-cost meshes; Ultra adds warm materials and shadows.
 * It is an illustrative environment, not a reconstruction of a specific home.
 */
function KhmerLifeBackdrop({ detailed }: { detailed: boolean }) {
  const wood = detailed ? "#6c3d20" : "#76502e";
  const wall = detailed ? "#c8b997" : "#b7c1bd";
  const mat = detailed ? "#9b7044" : "#8c7656";
  return <group>
    {/* warm plaster wall and a simple timber rail */}
    <mesh position={[0, 2.4, -2.7]} receiveShadow={detailed}>
      <planeGeometry args={[18, 8]} /><meshStandardMaterial color={wall} roughness={1} />
    </mesh>
    <mesh position={[0, 1.75, -2.55]} castShadow={detailed}>
      <boxGeometry args={[10, .12, .18]} /><meshStandardMaterial color={wood} roughness={.82} />
    </mesh>
    {[[-4.5, 2.7], [4.5, 2.7]].map(([x, y]) => <mesh key={x} position={[x, y, -2.56]} castShadow={detailed}>
      <cylinderGeometry args={[.07, .09, 4.8, detailed ? 12 : 6]} /><meshStandardMaterial color={wood} roughness={.9} />
    </mesh>)}
    {/* woven mat under the object; the stripes remain visible in Normal */}
    <mesh position={[0, .012, .15]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow={detailed}>
      <planeGeometry args={[3.8, 3.2]} /><meshStandardMaterial color={mat} roughness={.95} />
    </mesh>
    {[-1.25, -.42, .42, 1.25].map((z) => <mesh key={z} position={[0, .018, z]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[3.8, .035]} /><meshStandardMaterial color={detailed ? "#b8965d" : "#a88d62"} roughness={1} />
    </mesh>)}
    {/* sugar-palm-inspired greenery at the edges, kept out of the study area */}
    <mesh position={[-3.9, .8, -1.9]} castShadow={detailed}>
      <cylinderGeometry args={[.11, .16, 1.6, detailed ? 14 : 7]} /><meshStandardMaterial color="#604226" roughness={1} />
    </mesh>
    <mesh position={[-3.9, 1.65, -1.9]} castShadow={detailed}>
      <sphereGeometry args={[.62, detailed ? 16 : 8, detailed ? 10 : 5]} /><meshStandardMaterial color="#486548" roughness={1} />
    </mesh>
    <mesh position={[3.9, .8, -1.9]} castShadow={detailed}>
      <cylinderGeometry args={[.11, .16, 1.6, detailed ? 14 : 7]} /><meshStandardMaterial color="#604226" roughness={1} />
    </mesh>
    <mesh position={[3.9, 1.65, -1.9]} castShadow={detailed}>
      <sphereGeometry args={[.62, detailed ? 16 : 8, detailed ? 10 : 5]} /><meshStandardMaterial color="#486548" roughness={1} />
    </mesh>
  </group>;
}

/** Renders the flat-screen controls, but not while a VR session is active
 *  (in VR the headset + thumbstick locomotion drive the view). */
function Nav({
  pose,
  fitRegion,
  walkStart,
  maxOrbitDistance,
  mode,
  terrainWalking,
  walkInput,
  aerial,
  capture,
  lookLimits,
  onFlightChange,
  allowSprint=false,
  paused=false,
}: {
  pose: Poi | null;
  fitRegion: boolean;
  maxOrbitDistance?: number;
  walkStart?: [number, number, number];
  mode: "orbit" | "walk";
  terrainWalking?: boolean;
  walkInput?: MutableRefObject<WalkInput>;
  aerial: boolean;
  capture?: PoiCapture;
  lookLimits?: NonNullable<PoiCapture['cleanup']>['lookLimits'];
  onFlightChange?: (mode:CaptureFlightMode)=>void;
  allowSprint?:boolean;
  paused?:boolean;
}) {
  const inXR = useXR((s) => s.session != null);
  const size = useThree(s => s.size);
  const baseline = maxOrbitDistance ?? (capture ? 12 : aerial ? 55 : 20);
  const orbitLimit = pose ? viewpointOrbitLimit(fitRegion ? regionalOverviewCamera(pose, size.width / Math.max(1, size.height)) : pose.camera, pose.target, baseline) : baseline;
  if (inXR) return null;
  return mode === "walk" && walkInput ? (
    capture?.walkAround ? <CaptureAreaControls area={capture.walkAround} input={walkInput} onFlightChange={onFlightChange} allowSprint={allowSprint} allowDoubleJump={allowSprint} enabled={!paused}/> : capture?.walk ? (
      <CaptureWalkControls
        input={walkInput}
        path={capture.walk}
        lookLimits={lookLimits}
        onFlightChange={onFlightChange}
      />
    ) : <FirstPersonControls input={walkInput} terrainWalking={terrainWalking} start={walkStart} />
  ) : (
    <OrbitControls
      resetKey={pose?.id ?? 'overview'}
      makeDefault
      enablePan
      minDistance={capture ? .7 : 1.2}
      maxDistance={orbitLimit}
      maxPolarAngle={Math.PI / 2.15}
      enableDamping
      dampingFactor={0.08}
      target={capture ? capture.target : [0, aerial ? 0.6 : 1.2, aerial ? 5 : 0]}
    />
  );
}

/**
 * Eases the camera + orbit target to the active point of interest, then hands
 * control back so the visitor can look around from there. With no active POI,
 * free orbit is unchanged.
 */
function CameraRig({ poi, fitRegion = false }: { poi: Poi | null; fitRegion?: boolean }) {
  const size = useThree((s) => s.size);
  // OrbitControls registers itself here via makeDefault.
  const controls = useThree((s) => s.controls) as OrbitControlsImpl | null;
  const inXR = useXR((s) => s.session != null);
  const travel = useRef({ done: false, elapsed: 0 });

  const camVec = useMemo(() => (poi ? new Vector3(...(fitRegion ? regionalOverviewCamera(poi, size.width / Math.max(1, size.height)) : poi.camera)) : null), [poi, fitRegion, size.width, size.height]);
  const tgtVec = useMemo(() => (poi ? new Vector3(...poi.target) : null), [poi]);

  useEffect(() => {
    travel.current = { done: false, elapsed: 0 };
    // Keep gestures enabled: touching the view cancels guided travel immediately.
    const cancel = () => { travel.current.done = true; };
    controls?.addEventListener('start', cancel);
    return () => controls?.removeEventListener('start', cancel);
  }, [poi, controls, camVec, inXR]);

  useFrame((_, dt) => {
    // In VR the headset owns the camera don't fight it.
    if (inXR || !poi || !controls || !camVec || !tgtVec) return;
    advanceCameraTravel(controls, camVec, tgtVec, travel.current, dt);
  });
  return null;
}

/** Entrance animation: the site scales up and rises into place on teleport-in. */
function Materialize({ children, enabled = true }: { children: ReactNode; enabled?: boolean }) {
  const ref = useRef<Group>(null);
  const t = useRef(0);
  useLayoutEffect(() => {
    // A capture's calibrated floor must stay still around the visitor.
    t.current = enabled ? 0 : 1;
    ref.current?.scale.setScalar(enabled ? 0.9 : 1);
    if (ref.current) ref.current.position.y = enabled ? -0.25 : 0;
  }, [enabled]);
  useFrame((_, dt) => {
    const g = ref.current;
    if (!g || t.current >= 1) return;
    t.current = Math.min(1, t.current + dt / 0.6);
    const e = 1 - Math.pow(1 - t.current, 3); // easeOutCubic
    g.scale.setScalar(0.9 + 0.1 * e);
    g.position.y = (1 - e) * -0.25;
  });
  return (
    <group ref={ref} scale={enabled ? 0.9 : 1} position={[0, enabled ? -0.25 : 0, 0]}>
      {children}
    </group>
  );
}

/** Example information hotspot the core v1 interaction ("explore + info"). */
function Hotspot({ blurb }: { blurb: string }) {
  const [open, setOpen] = useState(false);
  return (
    <Html position={[0, 3.4, 0]} center distanceFactor={10} occlude>
      <button
        onClick={() => setOpen((v) => !v)}
        style={{
          all: "unset",
          cursor: "pointer",
          padding: open ? "10px 14px" : "6px 12px",
          maxWidth: open ? 240 : "none",
          borderRadius: open ? 12 : 999,
          background: open ? "#4c8a3f" : "rgba(76,138,63,0.9)",
          color: "#ffffff",
          font: open ? "500 12px/1.4 system-ui, sans-serif" : "600 12px system-ui, sans-serif",
          whiteSpace: open ? "normal" : "nowrap",
          textAlign: "center",
          boxShadow: "0 2px 10px rgba(0,0,0,0.4)",
        }}
      >
        {open ? blurb : "ⓘ Info"}
      </button>
    </Html>
  );
}

/** Renders scenery only if NOT in immersive-ar mode */
function ConditionalScenery({ water, landscape, detailed, authoredSite, groundY, shadowNormalBias, regional }: { water?: boolean; landscape?: "angkor" | "wat-phnom"; detailed: boolean; authoredSite: boolean; groundY: number; shadowNormalBias: number; regional?: boolean }) {
  const inAR = useXR((s) => s.session && s.mode === "immersive-ar");
  if (inAR) return null;
  return <Scenery water={water} landscape={landscape} detailed={detailed} authoredSite={authoredSite} groundY={groundY} shadowNormalBias={shadowNormalBias} regional={regional} />;
}
