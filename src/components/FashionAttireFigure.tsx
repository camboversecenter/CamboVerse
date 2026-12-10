/**
 * One piece of wedding attire, stood on the Khmer Fashion pedestal.
 *
 * It matches `FashionDayFigure`'s contract (same `quality` and `onStatus`), so
 * the 🎨 Colour by day stage chrome — the caption, the loading line, the
 * Front/Side/Back/Rotate controls — works for the attire unchanged.
 *
 * Each garment is modelled at its own scale and origin, so it is measured and
 * placed here rather than trusted: scaled to a common display height and set
 * down with its lowest point on the pedestal top, so switching pieces does not
 * make the figure jump or sink.
 *
 * Two kinds of model share this stage. The bride, the groom and sbai thom are
 * dressed figures, already upright. The loose sbai are flat sheets of cloth
 * modelled lying down — sbai phuoy is 2.49 m x 1 cm x 0.40 m — so standing one
 * where it lies puts a plank on the floor. Those are turned upright and hung
 * facing the visitor, which is how a scarf is shown.
 */
import { useEffect, useMemo } from 'react';
import { useGLTF } from '@react-three/drei';
import { Box3, Euler, Matrix4, Vector3, type Mesh, type Object3D } from 'three';
import type { AttireDetail, AttirePiece } from '../fashionAttire';
import type { FashionLoadState } from './FashionDayFigure';

/** Top of the pedestal in `FashionView`'s scene. */
const PEDESTAL_TOP = 0.1;
/** Display height, close to the 1.56 m mannequin the collection documents. */
const DISPLAY_HEIGHT = 1.56;

/**
 * Turn a cloth modelled flat (long in x, paper-thin in y) upright and face it
 * forward: z about x brings its length vertical, then y about y turns its width
 * towards the camera. Extents (2.49, 0.01, 0.40) become (0.40, 2.49, 0.01).
 */
const HANG = new Euler(0, Math.PI / 2, Math.PI / 2);
const HANG_M = new Matrix4().makeRotationFromEuler(HANG);

/** A sheet whose thickness is a small fraction of its footprint is loose cloth. */
const isFlatCloth = (size: Vector3) => size.y < Math.max(size.x, size.z) * 0.2;

export function FashionAttireFigure({ piece, quality, onStatus }: {
  piece: AttirePiece;
  quality: AttireDetail;
  onStatus?: (s: FashionLoadState) => void;
}) {
  const url = piece.url[quality];
  const { scene } = useGLTF(url, false, true);

  const fit = useMemo(() => {
    const box = new Box3().setFromObject(scene);
    const hang = isFlatCloth(box.getSize(new Vector3()));
    // Measure what will actually be on the pedestal: for cloth, the box after
    // it is turned upright, so the scale and the drop are both right.
    if (hang) box.applyMatrix4(HANG_M);

    const size = box.getSize(new Vector3());
    const centre = box.getCenter(new Vector3());
    const scale = DISPLAY_HEIGHT / Math.max(size.y, 0.001);
    return {
      hang,
      scale,
      position: [
        -centre.x * scale,
        PEDESTAL_TOP - box.min.y * scale,
        -centre.z * scale,
      ] as [number, number, number],
    };
  }, [scene]);

  useEffect(() => {
    scene.traverse((o: Object3D) => {
      const mesh = o as Mesh;
      if (mesh.isMesh) mesh.castShadow = quality === 'ultra';
    });
  }, [scene, quality]);

  // Suspense has already resolved by the time this renders, so the piece is here.
  useEffect(() => { onStatus?.('ready'); }, [onStatus, url]);

  return (
    <group scale={fit.scale} position={fit.position}>
      <group rotation={fit.hang ? HANG : undefined}>
        <primitive object={scene} />
      </group>
    </group>
  );
}

export default FashionAttireFigure;
