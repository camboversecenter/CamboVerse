/**
 * Draft review page for `camboverse-objects/`: loads every object as 3D so the
 * shapes, textures and scale can be judged before the collection is wired into
 * the gallery. Not part of the app bundle — a standalone review entry.
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import data from '../camboverse-objects/objects.json';

const urls = import.meta.glob('../camboverse-objects/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;

const stage = document.getElementById('stage')!;
const status = document.getElementById('status')!;
const list = document.getElementById('list')!;

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x12161a);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.add(new THREE.HemisphereLight(0xd8e6ff, 0x30302a, 1.1));
const key = new THREE.DirectionalLight(0xffffff, 1.6);
key.position.set(2.5, 4, 3);
scene.add(key);

const grid = new THREE.GridHelper(4, 16, 0x3b4a44, 0x242c31);
(grid.material as THREE.Material).transparent = true;
(grid.material as THREE.Material).opacity = 0.42;
scene.add(grid);

const camera = new THREE.PerspectiveCamera(40, 1, 0.01, 120);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

const hud = document.createElement('div');
hud.id = 'hud';
stage.appendChild(hud);
const flags = document.createElement('div');
flags.id = 'flags';
stage.appendChild(flags);

const loader = new GLTFLoader();
let current: THREE.Object3D | null = null;
/** Bumped per request, so a slow load that lost the race cannot add itself. */
let generation = 0;

/** Give the GPU back what an object held; three.js frees none of it for us. */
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

function resize() {
  const { clientWidth: w, clientHeight: h } = stage;
  renderer.setSize(w, h, false);
  renderer.domElement.style.width = w + "px";
  renderer.domElement.style.height = h + "px";
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);

/** Report what the file actually contains, so the panel is evidence, not a guess. */
function inspect(root: THREE.Object3D) {
  let tris = 0, meshes = 0, textured = 0, materials = new Set<string>();
  root.traverse(o => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    meshes++;
    const g = m.geometry as THREE.BufferGeometry;
    tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
    for (const mat of (Array.isArray(m.material) ? m.material : [m.material]) as THREE.MeshStandardMaterial[]) {
      materials.add(mat.name || mat.type);
      if (mat.map) textured++;
    }
  });
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  return { tris: Math.round(tris), meshes, textured, materials: materials.size, size };
}

function show(i: number) {
  const o = (data.objects as any[])[i];
  const url = urls[`../camboverse-objects/${o.models.ultra.file}`];
  for (const b of list.querySelectorAll('.item')) b.setAttribute('aria-current', String(b.getAttribute('data-i') === String(i)));
  hud.innerHTML = `<h2>${o.khmer} · ${o.romanised}</h2><p>${o.about}</p>`;
  flags.innerHTML = '';
  status.textContent = `Loading ${o.models.ultra.file}…`;
  const token = ++generation;
  if (current) { scene.remove(current); release(current); current = null; }
  loader.load(url, gltf => {
    if (token !== generation) { release(gltf.scene); return; }   // a newer pick won
    const root = gltf.scene;
    const r = inspect(root);
    // Centre on the grid, sitting on the floor, and frame it.
    const box = new THREE.Box3().setFromObject(root);
    const c = box.getCenter(new THREE.Vector3());
    root.position.sub(new THREE.Vector3(c.x, box.min.y, c.z));
    scene.add(root);
    current = root;
    const span = Math.max(r.size.x, r.size.y, r.size.z) || 1;
    grid.scale.setScalar(Math.max(span, 0.4) / 1.2);
    controls.target.set(0, r.size.y / 2, 0);
    camera.position.set(span * 1.5, r.size.y * 0.75 + span * 0.5, span * 1.7);
    camera.near = span / 100; camera.far = span * 60; camera.updateProjectionMatrix();
    controls.update();
    const dims = [r.size.x, r.size.y, r.size.z].map(v => v.toFixed(2)).join(' × ');
    status.textContent = `${r.meshes} mesh${r.meshes === 1 ? '' : 'es'} · ${r.tris.toLocaleString()} triangles · ${r.materials} material${r.materials === 1 ? '' : 's'} · ${r.textured} textured · ${dims} m`;
    const f: string[] = [];
    if (r.textured === 0) f.push('no texture maps');
    if (r.tris > 300_000) f.push(`${(r.tris / 1000).toFixed(0)}k triangles — too heavy for Normal`);
    if (span > 3) f.push(`${span.toFixed(1)} m across — check scale`);
    if (span < 0.05) f.push(`${(span * 100).toFixed(0)} cm across — check scale`);
    flags.innerHTML = f.length
      ? f.map(t => `<span class="flag">${t}</span>`).join('')
      : '<span class="flag ok">loads clean</span>';
  }, undefined, err => {
    if (token !== generation) return;
    status.textContent = `FAILED: ${o.models.ultra.file} — ${err}`;
  });
}

(data.objects as any[]).forEach((o, i) => {
  const b = document.createElement('button');
  b.className = 'item';
  b.dataset.i = String(i);
  b.innerHTML = `<span class="km">${o.khmer}</span><span class="en">${o.romanised} — ${o.about.replace(/\.$/, '')}</span>`;
  b.onclick = () => show(i);
  list.appendChild(b);
});

resize();
show(0);
renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
