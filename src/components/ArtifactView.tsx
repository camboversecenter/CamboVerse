import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Viewer } from "./Viewer";
import { METHOD_LABEL, DEFAULT_PROVENANCE } from "../artifacts";
import { settingOf, displaySize, type LifeEntry } from "../khmerLife";
import { LIFE_VR, vrNeighbour, type VRSize } from "../lifeVR";
import { SCENE_LIFT } from "./LifeScenes";
import "./PartLabels.css";
import "./LifeView.css";

/**
 * Inspect a single Khmer artifact in 3D orbit it, tap its parts to learn how
 * it works, and read what it's for. Viewable in plain view or in VR (the Viewer
 * provides the Enter-VR button and headset locomotion). Educational first.
 */
export function ArtifactView({ artifact, onBack, onOpen }: {
  artifact: LifeEntry;
  onBack: () => void;
  /** Show another object in place, so a headset visitor can move on without leaving VR. */
  onOpen: (id: string) => void;
}) {
  const [poiId, setPoiId] = useState<string | null>(null);
  const [expanded, setExpanded] = useState(false);
  const [closeUp, setCloseUp] = useState(false);
  const [vrSize, setVrSize] = useState<VRSize>("real");
  const [vrReset, setVrReset] = useState(0);
  const [sheetRef, inset] = useSheetInset();
  // The loaded model's real bottom and height, per framing, so the camera aims at its middle.
  const [fit, setFit] = useState<{ closeUp: boolean; bottom: number; height: number } | null>(null);
  const onFit = useCallback((f: { closeUp: boolean; bottom: number; height: number }) =>
    setFit((p) => (p && p.closeUp === f.closeUp && Math.abs(p.bottom - f.bottom) < 1e-3 && Math.abs(p.height - f.height) < 1e-3 ? p : f)), []);
  useEffect(() => setFit(null), [artifact.id]);
  const fitted = fit && fit.closeUp === closeUp ? fit : null;
  const middle = fitted ? fitted.bottom + fitted.height / 2 : null;
  const pois = artifact.pois;
  const activePoi = pois.find((p) => p.id === poiId) ?? null;
  const pick = (id: string) => { setPoiId(id); playInstrumentSound(artifact.id); };
  const headset = LIFE_VR[artifact.id];
  const resetVR = () => setVrReset((n) => n + 1);
  const setting = settingOf(artifact.id);
  const lift = SCENE_LIFT[setting];
  // Step back on narrow screens so the whole object stays in the frame.
  const overview = useMemo(() => {
    // Close-up: same framing as the plain artifact stage, with its own id so the camera resets on toggle.
    if (closeUp) {
      const cy = middle ?? 1.0;
      return { id: "closeup", title: "Close-up", info: "", target: [0, cy, 0] as [number, number, number], camera: [1.5, cy + 0.45, 2.45] as [number, number, number] };
    }
    // Fit to what the sheet leaves visible: beside it on wide screens, above it on phones.
    const docked = window.innerWidth >= 900;
    const visibleAspect = docked ? (window.innerWidth - 420) / window.innerHeight : window.innerWidth / (window.innerHeight * 0.95);
    const d = Math.max(1, 1.2 / visibleAspect);
    // Same distance for everything, so sizes compare; only the aim height moves.
    // Indoors, look down a little more so flat things on mats can be seen.
    // Aim at the object's measured middle once it loads; until then, a guess from its size.
    const y = middle ?? Math.min(2.6, Math.max(1.1, displaySize(artifact.id) * 0.4)) + lift;
    const rise = setting === "yard" ? 1.1 : 2.3;
    return { id: "overview", title: "Overview", info: "", target: [0, y, 0] as [number, number, number], camera: [3.4 * d, y + rise * d, 9.4 * d] as [number, number, number] };
  }, [artifact, closeUp, middle]);
  const partList = (
    <div className="part-list">
      {pois.map((p) => (
        <button key={p.id} aria-pressed={p.id === poiId} onClick={() => (p.id === poiId ? setPoiId(null) : pick(p.id))}>
          {p.title}
        </button>
      ))}
    </div>
  );

  const prov = artifact.provenance ?? DEFAULT_PROVENANCE;
  const ai = prov.method === "ai-image";
  // Skip the blurb when it only repeats the English name ("Woven cone fish trap.").
  const plain = (t: string) => t.toLowerCase().replace(/[^a-z0-9]+/g, "");
  const blurbAddsSomething = artifact.blurb && plain(artifact.blurb) !== plain(artifact.english);

  return (
    <div className="life-page">
      <Viewer
        modelUrl={artifact.model}
        ultraModelUrl={artifact.ultraModel ?? artifact.model}
        blurb={artifact.blurb}
        overview={overview}
        inspect={{ artifactId: artifact.id, size: displaySize(artifact.id), setting, lift, parts: artifact.parts, partId: poiId, onPick: pick, closeUp, onFit, vr: headset && { size: vrSize, grab: headset.grab, resetKey: vrReset } }}
        lifeVR={headset && {
          entry: artifact, partId: poiId, size: vrSize, resetKey: vrReset, onReset: resetVR,
          onPart: (id) => (id ? pick(id) : setPoiId(null)),
          onSize: (size) => { setVrSize(size); resetVR(); },
          onStep: (step) => { setPoiId(null); setVrSize("real"); resetVR(); onOpen(vrNeighbour(artifact.id, step)); },
        }}
        mode="orbit"
        frameInset={inset}
      />

      <div className="life-topleft">
        <button className="glass-btn" onClick={onBack} aria-label="Back to tools">
          <span aria-hidden="true">←</span> Tools
        </button>
        <div className="glass-seg" role="group" aria-label="View">
          <button aria-pressed={!closeUp} onClick={() => setCloseUp(false)}>In scene</button>
          <button aria-pressed={closeUp} onClick={() => setCloseUp(true)}>Close-up</button>
        </div>
      </div>

      <aside ref={sheetRef} className={`life-sheet${expanded && !activePoi ? " expanded" : ""}`} aria-label={`About the ${artifact.name}`}>
        {activePoi ? (
          <>
            <div className="life-sheet-head">
              <div className="life-sheet-titles">
                <span className="life-kicker">Part of the {artifact.name}</span>
                <h2 className="life-title">
                  {activePoi.khmer && <span className="life-khmer">{activePoi.khmer}</span>}
                  <span className="life-roman">{activePoi.title}</span>
                </h2>
              </div>
              <button className="life-pill" onClick={() => setPoiId(null)}>Done</button>
            </div>
            {activePoi.info && <p className="life-body">{activePoi.info}</p>}
            {partList}
          </>
        ) : (
          <>
            <div className="life-sheet-head">
              <div className="life-sheet-titles">
                <span className="life-kicker">{artifact.category}</span>
                <h1 className="life-title">
                  <span className="life-khmer">{artifact.khmer}</span>
                  <span className="life-roman">{artifact.name}</span>
                </h1>
                <p className="life-sub">{artifact.english}</p>
              </div>
              <button className="life-pill" aria-expanded={expanded} onClick={() => setExpanded((v) => !v)}>
                {expanded ? "Show less" : "Show more"}
                <svg className="life-chev" width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 7.5 6 4l3.5 3.5" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
              </button>
            </div>

            {!expanded && blurbAddsSomething && <p className="life-body">{artifact.blurb}</p>}

            {pois.length > 0 && <>
              <p className="life-label">Parts · tap one to light it up</p>
              {partList}
            </>}

            {expanded && (
              <div className="life-more">
                <p className="life-body">{artifact.story}</p>
                {artifact.utilities.length > 0 && <>
                  <h3 className="life-label">Good to know</h3>
                  <ul className="life-uses">
                    {artifact.utilities.map((u) => <li key={u}>{u}</li>)}
                  </ul>
                </>}
                {artifact.origin && <>
                  <h3 className="life-label">Where it's from</h3>
                  <p className="life-body">{artifact.origin}</p>
                </>}
                <p className="artifact-credit">
                  <span className={`artifact-prov ${prov.method}`}>
                    {ai ? "🤖 " : ""}
                    {METHOD_LABEL[prov.method]}
                  </span>
                  {prov.tool ? ` · ${prov.tool}` : ""}
                  {prov.by ? ` · ${prov.by}` : ""} · {prov.license ?? "CC-BY-4.0"}
                  {prov.sourcePhoto ? ` · source photo: ${prov.sourcePhoto}` : ""}
                </p>
                {ai && (
                  <p className="artifact-ainote">
                    A plausible 3D reconstruction generated from a single photo engaging to explore,
                    but <b>not a measured record</b> of the real object.
                  </p>
                )}
                {prov.method === "procedural" && (
                  <p className="artifact-ainote">
                    A stylised stand-in pending a real capture from an artisan or museum.
                  </p>
                )}
              </div>
            )}
          </>
        )}
      </aside>
    </div>
  );
}

/** How much of the canvas the sheet covers: its height on phones, its width when it docks left. */
function useSheetInset() {
  const ref = useRef<HTMLElement>(null);
  const [inset, setInset] = useState({ bottom: 0, left: 0 });
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const measure = () => {
      const r = el.getBoundingClientRect();
      const docked = window.matchMedia("(min-width: 900px)").matches;
      const next = docked
        // A docked card only covers part of the height: shift by that share, not its full width,
        // or a short card pushes the object off to the right.
        ? { bottom: 0, left: Math.round(r.right * Math.min(1, r.height / window.innerHeight)) }
        : { bottom: Math.round(Math.min(window.innerHeight * 0.5, Math.max(0, window.innerHeight - r.top))), left: 0 };
      setInset((p) => (p.bottom === next.bottom && p.left === next.left ? p : next));
    };
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    window.addEventListener("resize", measure);
    return () => { ro.disconnect(); window.removeEventListener("resize", measure); };
  }, []);
  return [ref, inset] as const;
}

function playInstrumentSound(artifactId: string) {
  const AudioContext = window.AudioContext || (window as any).webkitAudioContext;
  if (!AudioContext) return;
  const ctx = new AudioContext();
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.connect(gain);
  gain.connect(ctx.destination);
  
  if (artifactId === "roneat_aek") {
    osc.type = "sine";
    osc.frequency.setValueAtTime(880, ctx.currentTime);
    gain.gain.setValueAtTime(0, ctx.currentTime);
    gain.gain.linearRampToValueAtTime(0.5, ctx.currentTime + 0.05);
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.5);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.5);
  } else if (artifactId === "skor_thom") {
    osc.type = "triangle";
    osc.frequency.setValueAtTime(150, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(40, ctx.currentTime + 0.3);
    gain.gain.setValueAtTime(0, ctx.currentTime);
    gain.gain.linearRampToValueAtTime(0.8, ctx.currentTime + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.3);
  } else {
    // Generic UI pop for non-musical artifacts
    osc.type = "sine";
    osc.frequency.setValueAtTime(600, ctx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(300, ctx.currentTime + 0.1);
    gain.gain.setValueAtTime(0, ctx.currentTime);
    gain.gain.linearRampToValueAtTime(0.3, ctx.currentTime + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.1);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.1);
  }
}
