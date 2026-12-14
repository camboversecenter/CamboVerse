/**
 * Renders one card picture for every entry on the Khmer Traditional Life page
 * and posts it to `scripts/preview-writer.mjs`, which writes it into
 * `public/previews/life/`.
 *
 * Run by hand when models change; the output is committed. It renders the
 * **Normal** tier, because that is the model most visitors actually get, so a
 * card never promises detail the page will not deliver.
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { KHMER_LIFE } from './khmerLife';

const W = 480, H = 360;
const WRITER = 'http://127.0.0.1:4199/shot';
const log = document.getElementById('log')!;
const say = (t: string, cls = '') => { log.innerHTML += `<span class="${cls}">${t}</span>\n`; };

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(2);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;

const env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const loader = new GLTFLoader();

/** Flat parchment behind the object, so cards sit together as one set. */
const backdrop = new THREE.Color(0xf1ede5);

/** Free an object's GPU memory; 49 models in one context otherwise exhaust it. */
function release(root: THREE.Object3D) {
  root.traverse(o => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.geometry?.dispose();
    for (const mat of (Array.isArray(m.material) ? m.material : [m.material]) as THREE.Material[]) {
      if (!mat) continue;
      for (const v of Object.values(mat)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose();
      mat.dispose();
    }
  });
}

const shot = (o: THREE.Object3D) => new Promise<Blob>((done, fail) => {
  const scene = new THREE.Scene();
  scene.background = backdrop;
  scene.environment = env;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9d9684, 1.45));
  const key = new THREE.DirectionalLight(0xffffff, 1.7);
  key.position.set(2.2, 3.4, 2.6);
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xffffff, 0.45);
  fill.position.set(-2.5, 1.2, -1.8);
  scene.add(fill);
  scene.add(o);

  // Centre the object, then pull the camera back until it just fits. Framing
  // by the longest side alone makes a plough or a ladle a speck and a pot
  // enormous; fitting the bounding sphere to the narrower of the two frustum
  // angles gives every card the same visual weight whatever the shape.
  const box = new THREE.Box3().setFromObject(o);
  o.position.sub(box.getCenter(new THREE.Vector3()));

  const camera = new THREE.PerspectiveCamera(32, W / H, 0.01, 200);
  const dir = new THREE.Vector3(1.05, 0.72, 1.95).normalize();
  camera.position.copy(dir);
  camera.lookAt(0, 0, 0);
  camera.updateMatrixWorld();

  const radius = new THREE.Box3().setFromObject(o).getBoundingSphere(new THREE.Sphere()).radius || 1;
  const vFov = THREE.MathUtils.degToRad(camera.fov);
  const hFov = 2 * Math.atan(Math.tan(vFov / 2) * camera.aspect);
  const FILL = 0.82;                                  // leave a margin on every side
  const dist = radius / Math.sin(Math.min(vFov, hFov) / 2) / FILL;
  camera.position.copy(dir).multiplyScalar(dist);
  camera.near = Math.max(dist - radius * 2, 0.001);
  camera.far = dist + radius * 4;
  camera.updateProjectionMatrix();

  renderer.render(scene, camera);
  renderer.domElement.toBlob(b => (b ? done(b) : fail(new Error('toBlob produced nothing'))), 'image/jpeg', 0.82);
});

// `?only=house-` shoots just the entries whose id starts with that, so adding
// a few models does not rewrite every committed card.
const only = new URLSearchParams(location.search).get('only') ?? '';
let ok = 0, failed = 0;
for (const a of KHMER_LIFE.filter(e => e.id.startsWith(only))) {
  try {
    if (!a.model) throw new Error('no Normal model url — check the manifest and the glob');
    const gltf = await loader.loadAsync(a.model);
    const blob = await shot(gltf.scene);
    release(gltf.scene);
    const res = await fetch(`${WRITER}?name=${encodeURIComponent(a.id)}`, { method: 'POST', body: blob });
    if (!res.ok) throw new Error(`writer said ${res.status}`);
    ok++;
    say(`✓ ${a.id.padEnd(22)} ${(blob.size / 1024).toFixed(0)} KB`);
  } catch (e) {
    failed++;
    say(`✗ ${a.id.padEnd(22)} ${e}`, 'err');
  }
}
say(`\n${ok} written, ${failed} failed.`, failed ? 'err' : 'done');
