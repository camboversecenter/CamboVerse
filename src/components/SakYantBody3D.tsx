import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useThree } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { createXRStore, XR, XROrigin, useXR } from "@react-three/xr";
import type { OrbitControls as Controls } from "three-stdlib";
import { ExploreControls as OrbitControls } from "./ExploreControls";
import { CanvasTexture, Euler, Matrix4, Mesh, MeshStandardMaterial, Object3D, Raycaster, SRGBColorSpace, Texture, Vector3 } from "three";
import { DecalGeometry } from "three/examples/jsm/geometries/DecalGeometry.js";
import { bookImage, yantraModel, type YantraDetail } from "../sakyantBook";
import { AREA_CAMERA, SLOTS, type Area, type Design, type Slot } from "../sakyantPlacement";

/**
 * Try on in 3D: the body from the CamboVerse yantra demo (MakeHuman CC0 base,
 * male, arms lowered, dark red សំពត់) on a pedestal, wearing a design of one or
 * more yantras (see src/sakyantPlacement.ts). Drag to turn, Rotate, Normal /
 * Ultra, skin tone, and VR where the device has it (VR is always Ultra).
 *
 * On the upper back the yantra is the same file the Yantra book loads
 * (`NN-<detail>.glb`), already in the body's coordinates
 * (scripts/build-sakyant-3d.mjs). Every other spot prints the book's line
 * drawing (`NN-lines.webp`, black on white) onto the skin as a decal: no new
 * download per spot.
 */
export interface Focus { area: Area; y: number; rev: number }

const bodyModel = (d: YantraDetail) => `/sakyant/3d/body-${d}.glb`;
const LIFT = 0.918;          // feet (y −0.818 in the file) onto the pedestal top (y 0.1)

// Five tones, lightest to darkest; the middle one is the demo's own colour. The
// darkest stop short of near-black so the ink still reads on screen.
const TONES = [
  { name: "Light", color: "#e2b994" },
  { name: "Light brown", color: "#c99269" },
  { name: "Brown", color: "#a8714f" },
  { name: "Dark brown", color: "#8a5636" },
  { name: "Deep brown", color: "#6a4129" },
] as const;
const SKIN = new MeshStandardMaterial({ color: TONES[2].color, roughness: 0.5, metalness: 0 });
// The sampot is only ~8 mm out from the skin: after simplifying, the skin can poke through, so the cloth wins too.
const SAMPOT = new MeshStandardMaterial({ color: "#6e1712", roughness: 0.5, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
// The ink sits 0.6 mm above the skin; a simplified body can touch it, so the ink always wins the depth test.
const INK = new MeshStandardMaterial({ color: "#0b0f1c", roughness: 0.6, metalness: 0, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });

export default function SakYantBody3D({ design, focus, detail: chosen, onDetail, label }: {
  design: Design; focus: Focus; detail: YantraDetail; onDetail: (d: YantraDetail) => void; label: string;
}) {
  const [body, setBody] = useState<Object3D | null>(null);
  const store = useMemo(() => createXRStore({ emulate: false }), []);
  const [vrSupported, setVrSupported] = useState(false);
  const [inVR, setInVR] = useState(false);
  const [rotating, setRotating] = useState(false);
  const [tone, setTone] = useState(2);
  useEffect(() => { SKIN.color.set(TONES[tone].color); }, [tone]);
  useEffect(() => { setRotating(false); }, [focus]);
  const detail: YantraDetail = inVR ? "ultra" : chosen;
  const ultra = detail === "ultra";

  useEffect(() => {
    const xr = (navigator as Navigator & { xr?: { isSessionSupported(m: string): Promise<boolean> } }).xr;
    xr?.isSessionSupported("immersive-vr").then(setVrSupported).catch(() => setVrSupported(false));
  }, []);

  const placed = Object.entries(design).map(([id, n]) => ({ slot: SLOTS.get(id), n })).filter((p): p is { slot: Slot; n: number } => !!p.slot);
  const backInk = placed.find((p) => p.slot.ink3d);

  return (
    <>
      <Canvas className="syt3-canvas" aria-label={label} role="img" shadows={ultra}
        dpr={ultra ? [1, 2] : [1, 1.25]} gl={{ antialias: ultra }}
        camera={{ position: [0, 1.32, -1.9], fov: 38, near: 0.05, far: 30 }}>
        <XR store={store}>
          <SessionQuality onChange={setInVR} />
          <color attach="background" args={["#e7e3db"]} />
          <hemisphereLight args={["#fff9ed", "#89857b", 1.1]} />
          <directionalLight position={[-2.5, 4, -3.5]} intensity={2.2} castShadow={ultra} shadow-mapSize={[1024, 1024]}
            shadow-camera-left={-1.5} shadow-camera-right={1.5} shadow-camera-top={2.5} shadow-camera-bottom={-0.5} shadow-normalBias={0.02} />
          <directionalLight position={[3, 2, 3]} intensity={1.2} />
          <directionalLight position={[-3, 2, 1]} intensity={0.5} />
          {ultra && <directionalLight position={[2.5, 2.5, -2]} intensity={0.8} color="#dfe8ff" />}
          <mesh position={[0, 0.05, 0]} receiveShadow>
            <cylinderGeometry args={[0.42, 0.44, 0.1, ultra ? 64 : 24]} />
            <meshStandardMaterial color="#c9c1b2" roughness={0.9} />
          </mesh>
          <group position={[0, LIFT, 0]}>
            <Suspense fallback={null}>
              <Body url={bodyModel(detail)} shadows={ultra} onReady={setBody} />
            </Suspense>
            {backInk && (
              <Suspense fallback={null}>
                <Ink key={`${backInk.n}-${detail}`} url={yantraModel(backInk.n, detail)} />
              </Suspense>
            )}
          </group>
          {body && placed.filter((p) => !p.slot.ink3d).map((p) => <Decal key={p.slot.id} body={body} slot={p.slot} n={p.n} />)}
          <XROrigin position={[0, 0, -1.6]} rotation={[0, Math.PI, 0]} />
          <Nav focus={focus} rotating={rotating} onInteract={() => setRotating(false)} />
        </XR>
      </Canvas>

      <div className="syt3-skin" role="radiogroup" aria-label="Skin tone">
        {TONES.map((t, i) => (
          <button key={t.name} role="radio" aria-checked={tone === i} aria-label={t.name} title={t.name}
            style={{ background: t.color }} onClick={() => setTone(i)} />
        ))}
      </div>
      <div className="syt3-quality" role="group" aria-label="Model detail">
        {(["normal", "ultra"] as const).map((q) => (
          <button key={q} aria-pressed={detail === q} disabled={inVR} onClick={() => onDetail(q)}>{q === "normal" ? "Normal" : "Ultra"}</button>
        ))}
        {vrSupported && <button onClick={() => store.enterVR()}>🥽 VR</button>}
      </div>
      <button className="syt3-rotate" aria-pressed={rotating} onClick={() => setRotating((r) => !r)}>{rotating ? "Pause" : "⟳ Rotate"}</button>
    </>
  );
}

function SessionQuality({ onChange }: { onChange: (active: boolean) => void }) {
  const active = useXR((s) => s.session != null);
  useEffect(() => { onChange(active); }, [active, onChange]);
  return null;
}

/** Positions only in the files: give every mesh smooth normals and our material. */
function useDressed(scene: Object3D, pick: (name: string) => MeshStandardMaterial, shadows = false) {
  const model = useMemo(() => {
    const s = scene.clone(true);
    s.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      if (!o.geometry.getAttribute("normal")) o.geometry.computeVertexNormals();
      o.material = pick(o.name);
      o.castShadow = shadows;
    });
    return s;
  }, [scene, pick, shadows]);
  useEffect(() => () => { model.traverse((o) => { if (o instanceof Mesh) o.geometry.dispose(); }); }, [model]);
  return model;
}

const bodyMaterial = (name: string) => (name.includes("sampot") ? SAMPOT : SKIN);
const inkMaterial = () => INK;

function Body({ url, shadows, onReady }: { url: string; shadows: boolean; onReady: (o: Object3D | null) => void }) {
  const { scene } = useGLTF(url);
  const model = useDressed(scene, bodyMaterial, shadows);
  useEffect(() => { onReady(model); return () => onReady(null); }, [model, onReady]);
  return <primitive object={model} />;
}

function Ink({ url }: { url: string }) {
  const { scene } = useGLTF(url);
  return <primitive object={useDressed(scene, inkMaterial)} />;
}

/** The book's black-on-white line drawing as black ink whose alpha is the darkness of each pixel. */
const inks = new Map<string, Promise<{ material: MeshStandardMaterial; aspect: number }>>();
function loadInk(url: string) {
  let p = inks.get(url);
  if (!p) {
    p = new Promise((resolve, reject) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement("canvas");
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        const g = c.getContext("2d")!;
        g.drawImage(img, 0, 0);
        const d = g.getImageData(0, 0, c.width, c.height);
        const px = d.data;
        for (let i = 0; i < px.length; i += 4) {
          const lum = (px[i] + px[i + 1] + px[i + 2]) / 3;
          px[i] = 11; px[i + 1] = 15; px[i + 2] = 28;                 // the ink colour, #0b0f1c
          px[i + 3] = Math.max(0, Math.min(255, (235 - lum) * 1.4));   // paper → clear, line → solid
        }
        g.putImageData(d, 0, 0);
        const map: Texture = new CanvasTexture(c);
        map.colorSpace = SRGBColorSpace;
        map.anisotropy = 4;
        const material = new MeshStandardMaterial({
          map, transparent: true, depthWrite: false, roughness: 0.6, metalness: 0,
          polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
        });
        resolve({ material, aspect: c.height / c.width });
      };
      img.onerror = () => { inks.delete(url); reject(new Error(`Could not load ${url}`)); };
      img.src = url;
    });
    inks.set(url, p);
  }
  return p;
}

/** Lay drawing `n` on the skin at `slot`: find the skin with a ray, then project the drawing there. */
function Decal({ body, slot, n }: { body: Object3D; slot: Slot; n: number }) {
  const [ink, setInk] = useState<{ material: MeshStandardMaterial; aspect: number } | null>(null);
  useEffect(() => {
    let live = true;
    loadInk(bookImage(n, "lines")).then((t) => live && setInk(t)).catch(() => live && setInk(null));
    return () => { live = false; };
  }, [n]);

  const mesh = useMemo(() => {
    if (!ink) return null;
    body.updateWorldMatrix(true, true);
    const skin: Mesh[] = [];
    body.traverse((o) => { if (o instanceof Mesh && !o.name.includes("sampot")) skin.push(o); });
    const origin = new Vector3(...slot.from);
    body.parent?.localToWorld(origin);
    const along = new Vector3(...slot.dir).normalize();
    const hit = new Raycaster(origin, along, 0, 3).intersectObjects(skin, false)[0];
    if (!hit) return null;
    // Face the drawing back along the ray (smoother than the low-poly face normal), its top towards `up`.
    const up = new Vector3(...(slot.up ?? [0, 1, 0])).normalize();
    const rot = new Matrix4().lookAt(new Vector3(), along, up); // +z = −along: the projector faces out of the skin
    const size = new Vector3(slot.width, slot.width * ink.aspect, slot.width * 1.2);
    const geometry = new DecalGeometry(hit.object as Mesh, hit.point, new Euler().setFromRotationMatrix(rot), size);
    const m = new Mesh(geometry, ink.material);
    m.renderOrder = 2;
    return m;
  }, [body, slot, ink]);

  useEffect(() => () => mesh?.geometry.dispose(), [mesh]);
  return mesh ? <primitive object={mesh} /> : null;
}

function Nav({ focus, rotating, onInteract }: { focus: Focus; rotating: boolean; onInteract: () => void }) {
  const inXR = useXR((s) => s.session != null);
  const camera = useThree((s) => s.camera);
  const controls = useRef<Controls>(null);
  useEffect(() => {
    if (inXR) return;
    const { dir, dist, x } = AREA_CAMERA[focus.area];
    const ty = focus.y + LIFT;
    camera.position.set(x + dir[0] * dist, ty + 0.08, dir[2] * dist);
    controls.current?.target.set(x, ty, 0);
    controls.current?.update();
  }, [focus, camera, inXR]);
  if (inXR) return null;
  return (
    <OrbitControls ref={controls} enablePan minDistance={0.5} maxDistance={4.5} maxPolarAngle={Math.PI / 1.9}
      enableDamping dampingFactor={0.08} target={[0, 1.36, 0]} autoRotate={rotating} onStart={onInteract} autoRotateSpeed={0.8} />
  );
}
