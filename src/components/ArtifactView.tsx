import { useMemo, useState } from "react";
import { Viewer } from "./Viewer";
import { METHOD_LABEL, DEFAULT_PROVENANCE } from "../artifacts";
import { settingOf, displaySize, type LifeEntry } from "../khmerLife";
import { LIFE_VR, vrNeighbour, type VRSize } from "../lifeVR";
import { SCENE_LIFT } from "./LifeScenes";
import "./PartLabels.css";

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
    if (closeUp) return { id: "closeup", title: "Close-up", info: "", target: [0, 1.0, 0] as [number, number, number], camera: [1.5, 1.45, 2.45] as [number, number, number] };
    const d = Math.max(1, 1.2 / (window.innerWidth / (window.innerHeight * 0.6)));
    // Same distance for everything, so sizes compare; only the aim height moves.
    // Indoors, look down a little more so flat things on mats can be seen.
    const y = Math.min(2.6, Math.max(1.1, displaySize(artifact.id) * 0.4)) + lift;
    const rise = setting === "yard" ? 1.1 : 2.3;
    return { id: "overview", title: "Overview", info: "", target: [0, y, 0] as [number, number, number], camera: [3.4 * d, y + rise * d, 9.4 * d] as [number, number, number] };
  }, [artifact, closeUp]);
  const partList = (
    <div className="part-list">
      {pois.map((p) => (
        <button key={p.id} aria-pressed={p.id === poiId} onClick={() => (p.id === poiId ? setPoiId(null) : pick(p.id))}>
          {p.title}
        </button>
      ))}
    </div>
  );

  return (
    <>
      <Viewer
        modelUrl={artifact.model}
        ultraModelUrl={artifact.ultraModel ?? artifact.model}
        blurb={artifact.blurb}
        overview={overview}
        inspect={{ artifactId: artifact.id, size: displaySize(artifact.id), setting, lift, parts: artifact.parts, partId: poiId, onPick: pick, closeUp, vr: headset && { size: vrSize, grab: headset.grab, resetKey: vrReset } }}
        lifeVR={headset && {
          entry: artifact, partId: poiId, size: vrSize, resetKey: vrReset, onReset: resetVR,
          onPart: (id) => (id ? pick(id) : setPoiId(null)),
          onSize: (size) => { setVrSize(size); resetVR(); },
          onStep: (step) => { setPoiId(null); setVrSize("real"); resetVR(); onOpen(vrNeighbour(artifact.id, step)); },
        }}
        mode="orbit"
      />

      <button className="backbtn" onClick={onBack}>
        ← Tools
      </button>
      <button
        aria-pressed={closeUp}
        onClick={() => setCloseUp((v) => !v)}
        style={{ position: "fixed", top: 64, left: 14, zIndex: 11, padding: "8px 12px", borderRadius: 18, border: "1px solid #738175", background: closeUp ? "#e6b95c" : "#18221c", color: closeUp ? "#18221c" : "white", cursor: "pointer" }}
      >
        🔍 Close-up
      </button>

      {activePoi ? (
        <div className="poi-panel">
          <div className="poi-panel-head">
            <span className="poi-count">Part of the {artifact.name}</span>
            <div className="poi-head-actions">
              <button className="poi-close" onClick={() => setPoiId(null)}>
                ✕ Overview
              </button>
            </div>
          </div>
          <h2>
            {activePoi.title}
            {activePoi.khmer && <span className="khmer"> {activePoi.khmer}</span>}
          </h2>
          {activePoi.info && <p>{activePoi.info}</p>}
          {partList}
        </div>
      ) : (
        <div className={expanded ? "artifact-panel expanded" : "artifact-panel"}>
          <div className="artifact-head">
            <div>
              <span className="tag">{artifact.category}</span>
              <h1>
                {artifact.khmer} <span className="artifact-roman">{artifact.name}</span>
              </h1>
              <p className="artifact-en">{artifact.english}</p>
            </div>
            <button className="artifact-toggle" onClick={() => setExpanded((v) => !v)}>
              {expanded ? "▼ Close" : "ⓘ Learn"}
            </button>
          </div>

          {partList}

          {expanded ? (
            <>
              <p className="artifact-story">{artifact.story}</p>
              {artifact.utilities.length > 0 && <>
                <h3>Good to know</h3>
                <ul className="artifact-uses">
                  {artifact.utilities.map((u) => (
                    <li key={u}>{u}</li>
                  ))}
                </ul>
              </>}
              {artifact.origin && <p className="artifact-origin">
                <b>Where it's from:</b> {artifact.origin}
              </p>}
              {(() => {
                const prov = artifact.provenance ?? DEFAULT_PROVENANCE;
                const ai = prov.method === "ai-image";
                return (
                  <>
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
                  </>
                );
              })()}
            </>
          ) : (
            <p className="artifact-blurb">{artifact.blurb}</p>
          )}

          <p className="artifact-hint">◍ Tap a part to light it up · 🥽 or view it in VR</p>
        </div>
      )}
    </>
  );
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
