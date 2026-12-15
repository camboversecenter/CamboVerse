import { useEffect, useMemo, useRef } from 'react';
import { useGLTF } from '@react-three/drei';
import { Box3, BufferAttribute, BufferGeometry, Group, Mesh, Vector3, type MeshStandardMaterial, type Object3D } from 'three';
import { segments } from '../artifactParts';
import type { Setting } from '../khmerLife';
import { useXR } from '@react-three/xr';
import { vrPlacement, type VRSize } from '../lifeVR';
import { isTap } from '../tap';
import { useLabGrabbable } from './LabInteraction';

export interface Inspect {
  artifactId: string;
  setting: Setting;
  /** Height of the surface it stands on. */
  lift: number;
  /** Longest side in the scene. */
  size: number;
  /** Parts of this object; `has` says whether a named mesh or piece belongs. */
  parts: { id: string; has: (name: string) => boolean }[];
  partId: string | null;
  onPick: (id: string) => void;
  /** Fill the frame on a plain stage instead of standing at real size in its setting. */
  closeUp?: boolean;
  /** Objects with the headset layer (`lifeVR.ts`): true size, and held if light. */
  vr?: { size: VRSize; grab: boolean; resetKey: number };
  /** Reports where the fitted object really sits, so the camera can aim at its middle. */
  onFit?: (fit: { closeUp: boolean; bottom: number; height: number }) => void;
}

/** Split a merged builder mesh into one mesh per piece, named by its index. */
function split(id: string, mesh: Mesh) {
  const { position, normal, color } = mesh.geometry.attributes;
  const triangles: number[][] = [];
  segments(id, position.array, color.array).forEach((piece, t) => (triangles[piece] ??= []).push(t));
  const group = new Group();
  triangles.forEach((list, piece) => {
    const geometry = new BufferGeometry();
    for (const [name, source] of Object.entries({ position, normal, color })) {
      const data = new Float32Array(list.length * 9);
      list.forEach((t, i) => { for (let k = 0; k < 9; k++) data[i * 9 + k] = source.array[t * 9 + k]; });
      geometry.setAttribute(name, new BufferAttribute(data, 3));
    }
    const part = new Mesh(geometry, mesh.material);
    part.name = String(piece);
    group.add(part);
  });
  return group;
}

/** A mesh with several materials loads as a named group of unnamed children. */
const meshName = (o: Object3D) => (o.name.startsWith('KI3D_') || /^\d+$/.test(o.name) || !o.parent ? o.name : o.parent.name);

/** One object standing in its setting, lighting up the chosen part. */
export function InspectModel({ url, inspect }: { url: string; inspect: Inspect }) {
  const { scene } = useGLTF(url, false, true);
  const { artifactId, parts, partId, onPick, closeUp, onFit } = inspect;
  const inVR = useXR(s => s.session != null && s.mode === 'immersive-vr');
  const vr = inVR ? inspect.vr : undefined;
  const root = useRef<Group>(null);
  // Close-up: every object is scaled to the same 2 m frame, resting on the stage floor.
  const display = closeUp ? 2 : inspect.size;
  const lift = closeUp ? 0 : inspect.lift;
  const { object, box } = useMemo(() => {
    let merged: Mesh | undefined;
    scene.traverse(o => { const m = o as Mesh; if (m.isMesh && !m.name.startsWith('KI3D_') && m.geometry.attributes.color && !m.geometry.index) merged = m; });
    const object: Object3D = merged ? split(artifactId, merged) : scene.clone(true);
    object.traverse(o => { o.castShadow = true; o.receiveShadow = true; });
    object.updateMatrixWorld(true);
    // Turn long things (cart, boat) side-on so they are not seen end-first.
    const footprint = new Box3().setFromObject(object).getSize(new Vector3());
    const turned = footprint.z > footprint.x * 1.3;
    const holder = new Group().add(object);
    if (turned) holder.rotation.y = Math.PI / 2;
    holder.updateMatrixWorld(true);
    return { object: holder, box: new Box3().setFromObject(holder) };
  }, [scene, artifactId]);
  const { scale, position, height } = useMemo(() => {
    if (vr) return { ...vrPlacement(box, vr.size, inspect.lift), height: null };
    const size = box.getSize(new Vector3());
    const centre = box.getCenter(new Vector3());
    const scale = Math.min(display / Math.max(size.x, size.y, size.z), 6.2 / size.y);
    return { scale, height: size.y * scale, position: [-centre.x * scale, -box.min.y * scale + .05 + lift, -centre.z * scale] as [number, number, number] };
  }, [box, display, lift, inspect.lift, vr?.size]);

  // Pick it up with a grip; it stays where it is let go until Reset.
  useLabGrabbable(root, !!vr?.grab, { floating: true, large: true, scaleRange: [scale * .5, scale * 2] }, `${artifactId}${scale}${vr?.resetKey}`);
  useEffect(() => {
    root.current?.position.set(...position);
    root.current?.quaternion.identity();
    root.current?.scale.setScalar(scale);
  }, [position, scale, vr?.resetKey]);

  // In a headset the visitor is the camera, so only the screen view needs aiming.
  useEffect(() => { if (height !== null) onFit?.({ closeUp: !!closeUp, bottom: position[1], height }); }, [onFit, closeUp, position, height]);

  useEffect(() => {
    const chosen = parts.find(p => p.id === partId);
    const restore: (() => void)[] = [];
    if (chosen) object.traverse(o => {
      const mesh = o as Mesh;
      if (!mesh.isMesh) return;
      const original = mesh.material as MeshStandardMaterial;
      const material = original.clone();
      if (chosen.has(meshName(mesh))) { material.emissive.set('#ff9d00'); material.emissiveIntensity = .75; material.emissiveMap = null; }
      else { material.transparent = true; material.opacity = .28; }
      mesh.material = material;
      restore.push(() => { mesh.material = original; material.dispose(); });
    });
    return () => restore.forEach(undo => undo());
  }, [object, parts, partId]);

  return <group ref={root} scale={scale} position={position}>
    <primitive object={object} onClick={(e: { delta: number; object: Object3D; stopPropagation: () => void }) => {
      const hit = isTap(e, 6) && parts.find(p => p.has(meshName(e.object)));
      if (hit) { e.stopPropagation(); onPick(hit.id); }
    }} />
  </group>;
}
