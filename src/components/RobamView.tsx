import { Suspense, useEffect, useMemo, useRef, useState, type MutableRefObject } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Html, useAnimations, useGLTF } from "@react-three/drei";
import type { AnimationAction } from "three";
import { clone } from "three/addons/utils/SkeletonUtils.js";
import modelUrl from "../../camboverse-dance/01-robam-kous-trolaok/models/kous-pair-v1-normal.glb?url";
import { ExploreControls as OrbitControls } from "./ExploreControls";
import { ModelErrorBoundary } from "./ModelErrorBoundary";
import "./RobamView.css";

function formatTime(seconds: number) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

function DancePair({ actionRef, playing, onDuration, onTime }: {
  actionRef: MutableRefObject<AnimationAction | null>;
  playing: boolean;
  onDuration: (seconds: number) => void;
  onTime: (seconds: number) => void;
}) {
  const { scene, animations } = useGLTF(modelUrl, false, false);
  const pair = useMemo(() => clone(scene), [scene]);
  const { actions } = useAnimations(animations, pair);
  const lastSecond = useRef(0);

  useEffect(() => {
    const dance = actions.robam_kous_trolaok;
    if (!dance) return;
    actionRef.current = dance.reset().play();
    onDuration(Math.floor(dance.getClip().duration));
    return () => {
      dance.stop();
      actionRef.current = null;
    };
  }, [actions, actionRef, onDuration]);

  useEffect(() => {
    if (actionRef.current) actionRef.current.paused = !playing;
  }, [actions, actionRef, playing]);

  useFrame(() => {
    const second = Math.floor(actionRef.current?.time ?? 0);
    if (lastSecond.current !== second) {
      lastSecond.current = second;
      onTime(second);
    }
  });

  return <primitive object={pair} dispose={null} />;
}

export default function RobamView({ onBackToMap }: { onBackToMap: () => void }) {
  const action = useRef<AnimationAction | null>(null);
  const [playing, setPlaying] = useState(() => !window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  const [duration, setDuration] = useState(0);
  const [time, setTime] = useState(0);

  function seek(seconds: number) {
    if (!action.current) return;
    action.current.time = seconds;
    setTime(seconds);
  }

  return (
    <section className="robam-view">
      <header className="robam-header">
        <div className="robam-nav">
          <button className="backbtn" onClick={onBackToMap}>← Back to map</button>
          <span>Robam · Khmer Dance</span>
        </div>
        <h1>Robam Kous Trolaok</h1>
        <p lang="km" className="robam-khmer">របាំគោះត្រឡោក</p>
      </header>

      <figure className="robam-stage" aria-label="Robam Kous Trolaok performance">
        <div className="robam-player">
          <ModelErrorBoundary fallback={<p className="robam-message" role="alert">Could not display the 3D dance. Try reopening Robam.</p>}>
            <Canvas camera={{ position: [0.8, 1.6, 5.8], fov: 42 }} dpr={[1, 1.5]} aria-label="3D coconut-shell dance">
              <color attach="background" args={["#202b34"]} />
              <hemisphereLight args={["#fff7e9", "#675848", 2]} />
              <directionalLight position={[3, 5, 4]} intensity={2} />
              <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
                <circleGeometry args={[3.7, 48]} />
                <meshStandardMaterial color="#785d46" />
              </mesh>
              <Suspense fallback={<Html center><p className="robam-message" role="status">Loading dancers…</p></Html>}>
                <DancePair actionRef={action} playing={playing} onDuration={setDuration} onTime={setTime} />
              </Suspense>
              <OrbitControls target={[0, 0.85, 0]} minDistance={2} maxDistance={12} maxPolarAngle={Math.PI / 2} />
            </Canvas>
          </ModelErrorBoundary>
        </div>
        <div className="robam-controls">
          <button type="button" disabled={!duration} onClick={() => setPlaying((value) => !value)}>
            {playing ? "Pause" : "Play"}
          </button>
          <button type="button" disabled={!duration} onClick={() => seek(0)}>Restart</button>
          <input
            type="range"
            aria-label="Dance progress"
            aria-valuetext={`${formatTime(time)} of ${formatTime(duration)}`}
            min={0}
            max={duration}
            value={time}
            disabled={!duration}
            onChange={(event) => seek(event.currentTarget.valueAsNumber)}
          />
          <span className="robam-time">{formatTime(time)} / {formatTime(duration)}</span>
        </div>
        <figcaption>Drag to rotate. Scroll or pinch to zoom.</figcaption>
      </figure>

      <div className="robam-about">
        <h2>The coconut-shell dance</h2>
        <p>In this folk dance from Svay Rieng, partners strike coconut-shell halves in rhythm.</p>
        <p className="robam-credit">Silent draft interpretation · CamboVerse Center (CC BY 4.0)</p>
      </div>
    </section>
  );
}
