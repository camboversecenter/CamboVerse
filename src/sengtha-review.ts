/**
 * Audit page: what reached `main` through Sengtha Chay's merges.
 *
 * The 22 instruments are drawn live rather than as stills, because the point
 * of the page is what the collection actually is.
 *
 * One WebGL context serves every tile — a renderer per tile would exhaust the
 * browser's limit at around sixteen. The shared renderer draws a tile offscreen
 * and the result is copied into that tile's own 2-D canvas. The obvious
 * alternative, one fixed full-page canvas scissored to each tile's rect, ties
 * what is drawn to the live scroll offset: it tears while scrolling and comes
 * out at the wrong offset in any screenshot or print. Copying costs one
 * drawImage per visible tile per frame and is independent of scroll.
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import data from '../camboverse-instruments/instruments.json';

const urls = import.meta.glob('../camboverse-instruments/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;

/** The other pull requests of his that carried 3D, read from git history. */
const OTHER = [
  ['#104', '1 Oct 2026', 'Learning Lab anatomy: 20 individual organs plus body and lungs', 22],
  ['#103', '1 Oct 2026', 'The Learning Lab heart', 1],
  ['#74', '26 Jul 2026', 'Grove Garden campus blocks (institute, annex)', 3],
  ['#49', '15 Jul 2026', 'Ansom, phteah, roneat, skor — the first Khmer Life artifacts', 4],
  ['#47', '15 Jul 2026', 'Changkran, the clay cookstove', 1],
  ['#46', '15 Jul 2026', "K'am, the earthenware water pot", 1],
  ['#24', '14 Jul 2026', 'Wat Phnom — mesh and the first splat capture', 2],
  ['#13', '13 Jul 2026', 'Angkor Wat splat capture', 1],
  ['#12', '13 Jul 2026', 'Banteay Srei, Preah Vihear, Royal Palace', 3],
  ['#10', '13 Jul 2026', 'Ta Prohm', 1],
  ['#9', '13 Jul 2026', 'Bayon', 1],
  ['#8', '13 Jul 2026', 'Angkor Wat', 1],
  ['#3', '13 Jul 2026', 'The first heritage sample model', 1],
] as const;

document.getElementById('other')!.innerHTML = OTHER.map(([pr, date, what, n]) =>
  `<tr><td class="pr">${pr}</td><td class="n">${date}</td><td>${what}</td><td class="n">${n}</td></tr>`).join('');

/* ---- tiles ---------------------------------------------------------- */

const DPR = Math.min(devicePixelRatio, 2);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(DPR);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const pmrem = new THREE.PMREMGenerator(renderer);
const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();   // the generator's own render targets; `env` outlives it
const loader = new GLTFLoader();

interface Tile {
  el: HTMLElement; ctx: CanvasRenderingContext2D;
  scene: THREE.Scene; camera: THREE.PerspectiveCamera; controls: OrbitControls;
  spin: boolean; loaded: boolean; ready: boolean; file: string;
}
const tiles: Tile[] = [];

const grid = document.getElementById('instruments')!;
const capital = (s: string) => s.replace(/(^|[ (])\p{L}/gu, m => m.toUpperCase());

for (const i of data.instruments) {
  const tile = document.createElement('div');
  tile.className = 'tile';
  tile.innerHTML = `
    <div class="view"></div>
    <div class="meta">
      <p class="km">${i.khmer}</p>
      <p class="rom">${capital(i.romanised)}</p>
      <p class="en">${i.english}</p>
      <div class="tags">
        <span class="tag">${i.family}</span>
        <span class="cert ${i.certainty}">${i.certainty} certainty</span>
        <span class="tag">${(i.models.normal.bytes / 1024).toFixed(0)} KB</span>
      </div>
    </div>`;
  grid.appendChild(tile);

  const scene = new THREE.Scene();
  scene.environment = env;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9a9484, 1.5));
  const key = new THREE.DirectionalLight(0xffffff, 1.5);
  key.position.set(2, 3.5, 2.5);
  scene.add(key);

  const camera = new THREE.PerspectiveCamera(34, 1, 0.01, 60);
  const view = tile.querySelector('.view') as HTMLElement;
  const face = document.createElement('canvas');
  view.appendChild(face);
  const controls = new OrbitControls(camera, face);
  controls.enableDamping = true;
  controls.enablePan = false;
  controls.enableZoom = false;

  const t: Tile = {
    el: view, ctx: face.getContext('2d')!, scene, camera, controls,
    spin: true, loaded: false, ready: false, file: i.models.normal.file,
  };
  // A drag is the visitor taking over; stop spinning that one.
  view.addEventListener('pointerdown', () => { t.spin = false; });
  tiles.push(t);
}

/** Load a tile's model the first time it comes near the viewport. */
const io = new IntersectionObserver(entries => {
  for (const e of entries) {
    const t = tiles.find(x => x.el === e.target);
    if (!t || !e.isIntersecting || t.loaded) continue;
    t.loaded = true;
    const url = urls[`../camboverse-instruments/${t.file}`];
    // A blank tile is the worst failure mode for a page whose whole claim is
    // "this is what landed", so a missing model says so on the tile itself.
    const fail = (why: string) => {
      t.el.innerHTML = `<p class="tile-missing" role="alert">model missing<br><small>${t.file}</small></p>`;
      console.error(`sengtha-review: ${t.file} — ${why}`);
    };
    if (!url) return fail('no URL from the glob');
    loader.load(url, gltf => {
      const root = gltf.scene;
      const box = new THREE.Box3().setFromObject(root);
      const c = box.getCenter(new THREE.Vector3());
      const span = Math.max(...box.getSize(new THREE.Vector3()).toArray()) || 1;
      root.position.sub(c);
      // Normalise every instrument to the same tile height; the metadata
      // carries the real size, so the tiles compare shape, not scale.
      root.scale.setScalar(1 / span);
      t.scene.add(root);
      t.camera.position.set(1.0, 0.62, 1.95);
      t.controls.target.set(0, 0, 0);
      t.controls.update();
      t.ready = true;
    }, undefined, err => fail(String(err)));
  }
}, { rootMargin: '300px' });
tiles.forEach(t => io.observe(t.el));

let size = { w: 0, h: 0 };
let last = performance.now();

function frame(now: number) {
  // Seconds since the previous frame, so the spin runs at one speed whether the
  // display is 60 Hz or 120 Hz. Clamped so a backgrounded tab does not jump.
  const dt = Math.min((now - last) / 1000, 0.1);
  last = now;

  for (const t of tiles) {
    if (!t.ready) continue;
    const r = t.el.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.width === 0) continue;

    const w = Math.round(r.width), h = Math.round(r.height);
    if (size.w !== w || size.h !== h) { renderer.setSize(w, h, false); size = { w, h }; }
    const face = t.ctx.canvas;
    if (face.width !== w * DPR) {
      face.width = w * DPR; face.height = h * DPR;
      face.style.width = '100%'; face.style.height = '100%'; face.style.display = 'block';
    }

    if (t.spin) t.scene.rotation.y += 0.25 * dt;
    t.controls.update();
    t.camera.aspect = w / h;
    t.camera.updateProjectionMatrix();
    renderer.render(t.scene, t.camera);

    t.ctx.clearRect(0, 0, face.width, face.height);
    t.ctx.drawImage(renderer.domElement, 0, 0, face.width, face.height);
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
