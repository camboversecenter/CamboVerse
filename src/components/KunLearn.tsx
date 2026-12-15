import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState, type RefObject } from 'react';
import { Color, CylinderGeometry, Group, Matrix4, Mesh, MeshStandardMaterial, PerspectiveCamera, SphereGeometry, Vector3, type Object3D } from 'three';
import type { OrbitControls as Controls } from 'three-stdlib';
import { ExploreControls } from './ExploreControls';
import { add, fwd, HEAD_R, left, mul, solvePose, sub, unit, V, type Joints, type Pose } from '../kunBody';
import { KUN_SETS, moveTimeline, type LearnMove, type LearnSet, type MoveTimeline } from '../kunMoves';
import './KunLearn.css';

type Showing = 'both' | 'slow' | 'fast';
type View = 'side' | 'front';
const STEPS = KUN_SETS.flatMap(set => set.moves.slice(1).map(move => ({ set, move })));

const Y = V(0, 1, 0), Z = V(0, 0, 1);
const LIMBS = [['shoL', 'elbL', .045, 'body'], ['elbL', 'wriL', .038, 'body'], ['shoR', 'elbR', .045, 'body'], ['elbR', 'wriR', .038, 'body'],
  ['hipL', 'kneeL', .068, 'shorts'], ['kneeL', 'ankL', .05, 'body'], ['hipR', 'kneeR', .068, 'shorts'], ['kneeR', 'ankR', .05, 'body'],
  ['heelL', 'toeL', .038, 'left'], ['heelR', 'toeR', .038, 'right'], ['chest', 'head', .045, 'body'], ['hips', 'chest', .11, 'body']] as const;
const BALLS = [['sho', .055, 'joint'], ['elb', .042, 'joint'], ['knee', .058, 'joint'], ['ank', .045, 'joint'], ['hip', .075, 'shorts']] as const;
// the clips' own colours: right hand and foot red, left ones blue
const COLOURS = { body: [.52, .4, .29], joint: [.32, .24, .17], right: [.72, .1, .08], left: [.1, .24, .66], shorts: [.16, .16, .18], eye: [.05, .05, .06] } as const;

function between(o: Object3D, a: Vector3, b: Vector3, radius: number) {
  const d = sub(b, a);
  o.position.copy(a).addScaledVector(d, .5); o.quaternion.setFromUnitVectors(Y, unit(d)); o.scale.set(radius, d.length(), radius);
}
const basis = new Matrix4();
function ellipsoid(o: Object3D, at: Vector3, x: Vector3, y: Vector3, z: Vector3, sx: number, sy: number, sz: number) {
  o.position.copy(at); o.quaternion.setFromRotationMatrix(basis.makeBasis(x, y, z)); o.scale.set(sx, sy, sz);
}
const glass = () => new MeshStandardMaterial({ color: new Color(.5, .62, .8), roughness: .5, transparent: true, opacity: .3, depthWrite: false });

/** One plain mannequin, placed joint by joint like the team's clips. The partner is see-through. */
export function createBody(kind: 'fighter' | 'partner', ultra: boolean) {
  const group = new Group(), tube = new CylinderGeometry(1, 1, 1, ultra ? 20 : 10), ball = new SphereGeometry(1, ultra ? 28 : 14, ultra ? 18 : 10);
  const ghost = glass();
  const materials = Object.fromEntries(Object.entries(COLOURS).map(([k, [r, g, b]]) =>
    [k, kind === 'partner' ? ghost : new MeshStandardMaterial({ color: new Color(r, g, b), roughness: .58 })])) as Record<keyof typeof COLOURS, MeshStandardMaterial>;
  const part = (name: string, geometry: CylinderGeometry | SphereGeometry, material: keyof typeof COLOURS) => {
    const mesh = new Mesh(geometry, materials[material]); mesh.name = name;
    mesh.castShadow = ultra && kind === 'fighter'; group.add(mesh); return mesh;
  };
  const limbs = LIMBS.map(([a, b, r, m]) => ({ a, b, r, mesh: part(`${a}-${b}`, tube, m) }));
  const balls = (['L', 'R'] as const).flatMap(s => BALLS.map(([j, r, m]) => { const mesh = part(`${j}${s}`, ball, m); mesh.scale.setScalar(r); return { joint: `${j}${s}` as keyof Joints, mesh }; }));
  const fists = { L: part('fistL', ball, 'left'), R: part('fistR', ball, 'right') };
  const head = part('head', ball, 'body'), nose = part('nose', ball, 'body'), chest = part('chest', ball, 'body'), pelvis = part('pelvis', ball, 'shorts');
  const eyes = [part('eyeL', ball, 'eye'), part('eyeR', ball, 'eye')];
  nose.scale.setScalar(.022); eyes.forEach(e => e.scale.setScalar(.014));
  return {
    group,
    update(pose: Pose) {
      const J = solvePose(pose);
      for (const l of limbs) between(l.mesh, J[l.a], J[l.b], l.r);
      for (const b of balls) b.mesh.position.copy(J[b.joint]);
      for (const s of ['L', 'R'] as const) {
        const d = unit(sub(J[`fist${s}`], J[`wri${s}`])); let side = Z.clone().cross(d);
        if (side.length() < 1e-3) side = V(0, 1, 0);
        side.normalize(); ellipsoid(fists[s], J[`fist${s}`], d, side, d.clone().cross(side), .06, .045, .05);
      }
      const up = unit(sub(J.chest, J.hips)), across = left(pose.hy + pose.tw);
      ellipsoid(chest, add(J.chest, mul(up, -.12)), across.clone().cross(up).normalize(), across, up, .115, .2, .17);
      ellipsoid(pelvis, J.hips, fwd(pose.hy), left(pose.hy), Z, .12, .17, .11);
      const hz = unit(sub(J.head, J.neck)), hx = unit(sub(J.look, mul(hz, J.look.dot(hz)))), hy = hz.clone().cross(hx);
      ellipsoid(head, J.head, hx, hy, hz, HEAD_R * .95, HEAD_R * .9, HEAD_R * 1.12);
      nose.position.copy(add(J.head, mul(hx, HEAD_R * .95), mul(hz, -.01)));
      eyes.forEach((e, i) => e.position.copy(add(J.head, mul(hx, HEAD_R * .8), mul(hy, i ? -.038 : .038), mul(hz, .025))));
    },
    dispose() { tube.dispose(); ball.dispose(); ghost.dispose(); Object.values(materials).forEach(m => m.dispose()); },
  };
}

/** The partner who only stands there and marks where a strike lands. */
function createStandingPartner(ultra: boolean) {
  const group = new Group(), material = glass(), tube = new CylinderGeometry(1, 1, 1, ultra ? 20 : 10), ball = new SphereGeometry(1, ultra ? 28 : 14, ultra ? 18 : 10);
  material.opacity = .36;
  for (const [at, size] of [[V(.02, 0, 1.56), V(.105, .1, .125)], [V(.05, 0, 1.22), V(.12, .2, .22)], [V(.05, 0, .92), V(.11, .16, .1)]]) {
    const mesh = new Mesh(ball, material); mesh.position.copy(at); mesh.scale.copy(size); group.add(mesh);
  }
  for (const s of [1, -1]) for (const [a, b, r] of [[V(.05, .09 * s, .9), V(.08, .126 * s, .05), .06], [V(.05, .21 * s, 1.38), V(.02, .2415 * s, .95), .042]] as const) {
    const mesh = new Mesh(tube, material); between(mesh, a, b, r); group.add(mesh);
  }
  return { group, dispose() { tube.dispose(); ball.dispose(); material.dispose(); } };
}

const rangeOf = (line: MoveTimeline, showing: Showing): [number, number] =>
  line.slow === null || line.speed === null || showing === 'both' ? [0, line.duration] : showing === 'slow' ? [line.slow - .4, line.speed] : [line.speed - .4, line.duration];

/** The figures at the clock's time. Drawn z-up like the source and stood upright by the one rotation here. */
function Figures({ set, move, line, showing, playing, ultra, clock, slider, onSlow }: {
  set: LearnSet; move: LearnMove; line: MoveTimeline; showing: Showing; playing: boolean; ultra: boolean;
  clock: RefObject<{ time: number }>; slider: RefObject<HTMLInputElement>; onSlow: (slow: boolean) => void;
}) {
  const attacks = set.id === 'blocks', hit = useRef<Mesh>(null);
  const fighter = useMemo(() => createBody('fighter', ultra), [ultra]);
  const attacker = useMemo(() => createBody('partner', ultra), [ultra]);
  const standing = useMemo(() => createStandingPartner(ultra), [ultra]);
  useEffect(() => () => fighter.dispose(), [fighter]);
  useEffect(() => () => attacker.dispose(), [attacker]);
  useEffect(() => () => standing.dispose(), [standing]);
  useFrame((_, dt) => {
    const c = clock.current!, [start, end] = rangeOf(line, showing);
    if (playing) c.time += Math.min(dt, .1);
    if (c.time > end || c.time < start) c.time = start;
    fighter.update(line.fighter(c.time));
    if (attacks) attacker.update(line.partner(c.time));
    // a short flash where the strike lands
    const landed = line.hits.find(h => c.time >= h.time && c.time - h.time < 7 / 30);
    if (hit.current) {
      hit.current.visible = !!landed;
      if (landed) { hit.current.position.copy(landed.at); hit.current.scale.setScalar(.05 * (1 - Math.abs((c.time - landed.time) * 30 - 1.5) / 6)); }
    }
    if (slider.current) slider.current.value = String(c.time);
    onSlow(line.speed !== null && c.time < line.speed);
  });
  const [x, y, yaw] = move.partner;
  return <group rotation={[-Math.PI / 2, 0, 0]}>
    <primitive object={fighter.group} />
    <group position={[x, y, 0]} rotation={[0, 0, (attacks ? yaw : yaw - 180) * Math.PI / 180]}><primitive object={attacks ? attacker.group : standing.group} /></group>
    <mesh ref={hit} visible={false}><sphereGeometry args={[1, 16, 12]} /><meshBasicMaterial color="#ff5a2c" toneMapped={false} /></mesh>
    <mesh receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#c9c5bb" roughness={.9} /></mesh>
    <mesh position={[.1, 0, .003]}><planeGeometry args={[2.6, .012]} /><meshBasicMaterial color="#8d877c" /></mesh>
  </group>;
}

/** The clips' two camera places, pulled back when the picture is narrow. */
function StudyCamera({ set, view, again }: { set: LearnSet; view: View; again: number }) {
  const controls = useRef<Controls>(null), camera = useThree(s => s.camera), size = useThree(s => s.size), invalidate = useThree(s => s.invalidate);
  const close = set.id === 'elbows' || set.id === 'knees';
  const back = Math.max(1, .95 / (size.width / size.height));
  useEffect(() => {
    const c = controls.current; if (!c) return;
    const target = view === 'side' ? V(.4, .86, 0) : V(.3, .86, 0);
    const from = view === 'side' ? V(.4, 1.05, -4.2) : close ? V(3.4, 1.38, -2.9) : V(4.2, 1.38, -2.05);
    c.target.copy(target); camera.position.copy(target).add(mul(sub(from, target), back * 1.08));
    if (camera instanceof PerspectiveCamera) { camera.fov = 35; camera.updateProjectionMatrix(); }
    c.update(); invalidate();
  }, [view, close, back, again, camera, invalidate]);
  return <ExploreControls ref={controls} resetKey={`${view}${close}${again}`} minDistance={1.6} maxDistance={9} maxPolarAngle={Math.PI / 2.02} enableDamping dampingFactor={.08} />;
}
/** While paused nothing redraws by itself, so ask for one picture whenever something changes. */
function Redraw({ when }: { when: unknown[] }) {
  const invalidate = useThree(s => s.invalidate);
  useEffect(() => { invalidate?.(); }, [invalidate, ...when]); // eslint-disable-line react-hooks/exhaustive-deps
  return null;
}

/** The team's Kun Khmer learning clips as a live 3D lesson: five sets, each move slowly and then at full speed. */
export function KunLearn({ ultra, onQuality }: { ultra: boolean; onQuality: (quality: 'normal' | 'ultra') => void }) {
  const [{ set, move }, setStep] = useState(STEPS[0]);
  const [showing, setShowing] = useState<Showing>('both');
  const [view, setView] = useState<View>('side');
  const [again, setAgain] = useState(0);
  const [slow, setSlow] = useState(true);
  const [scrub, setScrub] = useState(0);
  const still = useMemo(() => matchMedia('(prefers-reduced-motion: reduce)').matches, []);
  const [playing, setPlaying] = useState(!still);
  const line = useMemo(() => moveTimeline(set.id, move.id), [set, move]);
  // With reduced motion, open on the moment the move lands instead of playing it.
  const clock = useRef({ time: still ? line.hits[0]?.time ?? 0 : 0 }), slider = useRef<HTMLInputElement>(null), panel = useRef<HTMLElement>(null);
  const [start, end] = rangeOf(line, showing);

  const pick = (nextSet: LearnSet, nextMove: LearnMove) => {
    const next = moveTimeline(nextSet.id, nextMove.id);
    clock.current.time = playing ? 0 : next.hits[0]?.time ?? 0;
    setStep({ set: nextSet, move: nextMove }); setScrub(n => n + 1);
  };
  const index = STEPS.findIndex(s => s.set === set && s.move === move); // −1 on the guard, which opens each set
  const go = (by: 1 | -1) => {
    const first = STEPS.findIndex(s => s.set === set);
    const next = STEPS[((index < 0 ? by > 0 ? first : first - 1 : index + by) + STEPS.length) % STEPS.length];
    pick(next.set, next.move);
  };
  const number = set.moves.indexOf(move);

  return <div className="kk-layout">
    <div className="kk-stage kl-stage">
      <Canvas frameloop={playing ? 'always' : 'demand'} shadows={ultra} dpr={ultra ? [1, 2] : [1, 1.25]} camera={{ position: [.4, 1.05, -4.6], fov: 35 }}>
        <color attach="background" args={['#bfc1be']} /><fog attach="fog" args={['#bfc1be', 8, 20]} />
        <hemisphereLight args={['#ffffff', '#b9b2a6', 2.1]} />
        <directionalLight position={[1.6, 5, -3.4]} intensity={2.3} castShadow={ultra} shadow-mapSize={[1024, 1024]} shadow-normalBias={.02}
          shadow-camera-left={-2} shadow-camera-right={2} shadow-camera-top={2.4} shadow-camera-bottom={-2} />
        <Figures set={set} move={move} line={line} showing={showing} playing={playing} ultra={ultra} clock={clock} slider={slider} onSlow={setSlow} />
        <StudyCamera set={set} view={view} again={again} /><Redraw when={[scrub, move, ultra, showing]} />
      </Canvas>
      <div className="kk-stage-tools">
        <div className="kk-segment" aria-label="View">{(['side', 'front'] as const).map(v => <button key={v} aria-pressed={view === v} onClick={() => { setView(v); setAgain(n => n + 1); }}>{v === 'side' ? 'Side' : 'Front'}</button>)}</div>
        <div className="kk-segment" aria-label="Scene detail">{(['normal', 'ultra'] as const).map(q => <button key={q} aria-pressed={ultra === (q === 'ultra')} onClick={() => onQuality(q)}>{q === 'normal' ? 'Normal' : 'Ultra'}</button>)}</div>
      </div>
      <div className="kl-key"><span><i className="kl-right" />Right</span><span><i className="kl-left" />Left</span>{line.speed !== null && <b>{slow ? 'Slow' : 'Full speed'}</b>}</div>
    </div>
    <section className="kk-panel kl-panel" ref={panel} aria-label="Learn the moves">
      <span className="kk-eyebrow">{number ? `${set.english} · move ${number} of ${set.moves.length - 1}` : `${set.english} · starting stance`}</span>
      <h2 className="khmer" lang="km">{move.khmer}</h2>
      <p className="kk-description">{move.english}</p>
      <input ref={slider} className="kl-slider" type="range" min={start} max={end} step={.01} defaultValue={start} aria-label="Position in the move"
        onChange={e => { clock.current.time = Number(e.target.value); setPlaying(false); setScrub(n => n + 1); }} />
      <div className="kl-transport">
        <button className="kk-secondary" onClick={() => go(-1)}>‹ Previous</button>
        <button className="kk-primary" onClick={() => setPlaying(v => !v)}>{playing ? 'Pause' : 'Play'}</button>
        <button className="kk-secondary" onClick={() => go(1)}>Next ›</button>
      </div>
      {line.speed !== null && <div className="kk-segment kl-speed" aria-label="Speed">{([['both', 'Slow, then fast'], ['slow', 'Slow only'], ['fast', 'Fast only']] as const).map(([id, label]) =>
        <button key={id} aria-pressed={showing === id} onClick={() => { setShowing(id); clock.current.time = rangeOf(line, id)[0]; setPlaying(true); }}>{label}</button>)}</div>}
      <div className="kl-sets" role="group" aria-label="Sets of moves">{KUN_SETS.map(s => <button key={s.id} aria-pressed={s === set} onClick={() => pick(s, s.moves[1])}><span className="khmer" lang="km">{s.khmer}</span>{s.english}</button>)}</div>
      <ol className="kl-moves">{set.moves.map((m, i) => <li key={m.id}><button aria-pressed={m === move} onClick={() => pick(set, m)}><b>{i || '•'}</b><span><span className="khmer" lang="km">{m.khmer}</span>{m.english}</span></button></li>)}</ol>
      <p className="kl-draft"><b>Learning draft.</b> No Kun Khmer teacher has reviewed these poses yet. Use them to recognise the moves and their names, and practise with a teacher.</p>
      <p className="kk-note">This move: {move.book}, from the Royal Cambodian Armed Forces’ martial-arts manual <span className="khmer" lang="km">«ក្បាច់គុនកងយោធពលខេមរភូមិន្ទ»</span>, chapter 2 (cited, not copied). CamboVerse Kun Khmer — CamboVerse Center (CC BY 4.0).</p>
    </section>
  </div>;
}
