import { useEffect, useRef, useState } from 'react';
import { Group, Mesh, MeshStandardMaterial } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { KitId, Outfit } from '../fashion';
import type { FashionLoadState, FashionQuality } from './FashionDayFigure';

/**
 * The standing mannequin wearing one garment kit (Varieties and Through the ages).
 * Body and kit are separate GLBs so the mannequin downloads once and each garment
 * set is small. Cloth materials are named by role and tinted from the Outfit.
 */
function dispose(root: Group) {
  root.traverse(o => {
    if (!(o instanceof Mesh)) return;
    o.geometry.dispose();
    (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => m.dispose());
  });
}

function tint(root: Group, outfit: Outfit) {
  root.traverse(o => {
    if (!(o instanceof Mesh)) return;
    (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => {
      if (!(m instanceof MeshStandardMaterial)) return;
      if (m.name.startsWith('skirt')) m.color.set(outfit.skirt);
      else if (m.name.startsWith('top')) m.color.set(outfit.topColor);
      else if (m.name.startsWith('antique-gold')) { m.metalness = .35; m.roughness = .4; }  // no environment map to reflect
    });
  });
}

const load = (url: string) => new Promise<Group>((res, rej) => new GLTFLoader().load(url, g => res(g.scene), undefined, rej));

export type Mannequin = 'female' | 'male';

export function FashionKitFigure({ kit, outfit, quality, sex = 'female', onStatus }: {
  kit: KitId; sex?: Mannequin; outfit: Outfit; quality: FashionQuality; onStatus: (s: FashionLoadState) => void;
}) {
  const [model, setModel] = useState<{ key: string; root: Group } | null>(null);
  const latest = useRef(outfit);
  latest.current = outfit;
  const key = `${kit}-${sex}-${quality}`;
  const sfx = sex === 'male' ? '-male' : '';

  useEffect(() => {
    let live = true;
    let body: Group | undefined, garments: Group | undefined;
    onStatus('loading');
    Promise.all([load(`/models/fashion/kits-body${sfx}-${quality}.glb`), load(`/models/fashion/kit-${kit}${sfx}-${quality}.glb`)])
      .then(([b, g]) => {
        body = b; garments = g;
        if (!live) { dispose(b); dispose(g); return; }
        const root = new Group();
        root.add(b, g);
        root.traverse(o => { if (o instanceof Mesh) { o.castShadow = o.receiveShadow = quality === 'ultra'; } });
        tint(root, latest.current);
        setModel({ key, root });
        onStatus('ready');
      })
      .catch(() => { if (live) onStatus('error'); });
    return () => { live = false; if (body) dispose(body); if (garments) dispose(garments); };
  }, [kit, quality, key, sfx, onStatus]);

  useEffect(() => { if (model) tint(model.root, outfit); }, [model, outfit]);
  return model?.key === key ? <primitive object={model.root} position={[0, .1, 0]} dispose={null} /> : null;
}
