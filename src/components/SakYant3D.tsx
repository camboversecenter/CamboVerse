import { Suspense, useEffect, useMemo, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF } from "@react-three/drei";
import { ACESFilmicToneMapping, Box3, DoubleSide, Group, Mesh, MeshStandardMaterial, NoToneMapping, Vector3 } from "three";
import { yantraModel, type YantraDetail } from "../sakyantBook";

/**
 * One yantra in 3D: the traced ink lines alone, as real shapes that keep the
 * curve of the upper back, swaying slowly like the CamboVerse demo
 * video. Drag to turn it; it goes back to swaying on its own.
 *
 * Two of the three view modes (AGENT.md): **normal** loads a ~30k-triangle
 * file (≤ ~330 KB over the wire) at a capped pixel ratio, no antialias;
 * **ultra** loads the finer file with antialias and tone mapping. Both carry
 * the same yantra, so nothing is gated behind Ultra.
 */
export default function SakYant3D({ n, detail, label }: { n: number; detail: YantraDetail; label: string }) {
  const ultra = detail === "ultra";
  return (
    <Canvas
      key={detail}
      className="sy3d-canvas"
      aria-label={label}
      role="img"
      dpr={ultra ? [1, 2] : [1, 1.25]}
      gl={{ antialias: ultra, powerPreference: ultra ? "high-performance" : "low-power" }}
      camera={{ position: [0, 0, 0.42], fov: 35, near: 0.01, far: 5 }}
      onCreated={({ gl }) => { gl.toneMapping = ultra ? ACESFilmicToneMapping : NoToneMapping; }}
    >
      <hemisphereLight args={["#fff6ea", "#3a2a22", ultra ? 0.9 : 1.2]} />
      <directionalLight position={[-0.6, 0.8, 1]} intensity={ultra ? 2.2 : 1.8} color="#ffeedd" />
      {ultra && <directionalLight position={[0.9, -0.2, -0.4]} intensity={1.1} color="#cfe0ff" />}
      <Suspense fallback={null}>
        <Swaying key={n} url={yantraModel(n, detail)} />
      </Suspense>
      <OrbitControls makeDefault enablePan={false} minDistance={0.22} maxDistance={0.7}
        minPolarAngle={Math.PI * 0.25} maxPolarAngle={Math.PI * 0.75} />
      <ScrollWithFinger />
    </Canvas>
  );
}

/**
 * OrbitControls takes every touch (touch-action: none), so on a phone a swipe
 * over the box would trap the page. Give vertical swipes back to the page;
 * sideways drags still turn the yantra.
 */
function ScrollWithFinger() {
  const gl = useThree((s) => s.gl);
  const controls = useThree((s) => s.controls);
  useEffect(() => { gl.domElement.style.touchAction = "pan-y"; }, [gl, controls]);
  return null;
}

const INK = new MeshStandardMaterial({ color: "#0b0f1c", roughness: 0.6, metalness: 0, side: DoubleSide });

function Swaying({ url }: { url: string }) {
  const { scene } = useGLTF(url);
  const sway = useRef<Group>(null);
  const model = useMemo(() => {
    const s = scene.clone(true);
    s.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      if (!o.geometry.getAttribute("normal")) o.geometry.computeVertexNormals();
      o.material = INK;
    });
    // centre it and make it face the camera (the source faces -z)
    const box = new Box3().setFromObject(s);
    const c = box.getCenter(new Vector3()), size = box.getSize(new Vector3());
    s.position.sub(c);
    // every yantra fills the frame the same way, whatever its real size (18–27 cm)
    const g = new Group(); g.add(s); g.rotation.y = Math.PI; g.scale.setScalar(0.2 / Math.max(size.x, size.y));
    return g;
  }, [scene]);

  useEffect(() => () => { model.traverse((o) => { if (o instanceof Mesh) o.geometry.dispose(); }); }, [model]);

  useFrame(({ clock }) => {
    const t = clock.getElapsedTime();
    if (!sway.current) return;
    sway.current.rotation.y = 0.5 * Math.sin(t * 0.55);        // about ±28°, the demo's sway
    sway.current.rotation.x = 0.08 * Math.sin(t * 0.37);
  });

  return <group ref={sway}><primitive object={model} /></group>;
}
