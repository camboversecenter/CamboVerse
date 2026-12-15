import { useLayoutEffect, useRef, useState } from "react";
import { KHMER_LIFE, LIFE_GROUPS, groupEntries, previewOf, type LifeEntry } from "../khmerLife";
import { ArtifactView } from "./ArtifactView";

/**
 * "Khmer Traditional Life" — everyday Khmer objects, tools, instruments and
 * buildings you can open and inspect in 3D (and VR).
 *
 * The cards are divided by what a thing is *for* (see `LIFE_GROUPS`), because
 * at 49 entries one flat grid read as a heap. Each card carries a picture of
 * its own model, rendered by `src/shootPreviews.ts` at the Normal tier — the
 * model most visitors actually get, so a card never promises detail the page
 * will not deliver. Pictures are ~20 KB and load lazily, which keeps the index
 * cheap on the low-end Android the project is measured against.
 */
export function ToolsView({ onBackToMap }: { onBackToMap: () => void }) {
  // `?life=<id>` opens one object directly: a short link to type in a headset.
  const [openId, setOpenId] = useState<string | null>(() => new URLSearchParams(window.location.search).get("life"));
  const open = KHMER_LIFE.find((a) => a.id === openId) ?? null;
  // The list unmounts while an object is open, so its scroll position is kept
  // here and put back on return: the visitor lands on the card they tapped,
  // not at the top of a 50-card page.
  const list = useRef<HTMLDivElement>(null);
  const scrolled = useRef(0);
  const show = (id: string) => { scrolled.current = list.current?.scrollTop ?? 0; setOpenId(id); };
  useLayoutEffect(() => {
    if (!open && list.current) list.current.scrollTop = scrolled.current;
  }, [open]);

  if (open) return <ArtifactView artifact={open} onBack={() => setOpenId(null)} onOpen={setOpenId} />;

  const card = (a: LifeEntry) => (
    <button key={a.id} className="tool-card" onClick={() => show(a.id)}>
      <span className="tool-card-shot">
        {/* A missing picture must not leave a broken-image glyph in an alt=""
            element; hide it and let the pale panel stand in. */}
        <img
          src={previewOf(a.id)}
          alt=""
          loading="lazy"
          decoding="async"
          width={960}
          height={720}
          onError={(e) => { e.currentTarget.style.visibility = "hidden"; }}
        />
      </span>
      <span className="tool-card-body">
        <span className="tool-card-km">{a.khmer}</span>
        <span className="tool-card-name">{a.name}</span>
        <span className="tool-card-en">{a.english}</span>
        <span className="tool-card-cta">Explore in 3D →</span>
      </span>
    </button>
  );

  return (
    <div className="tools" ref={list}>
      <div className="tools-top">
        <button className="backbtn" onClick={onBackToMap}>
          ← Map
        </button>
        <span className="tools-title">🏺 Khmer Traditional Life</span>
      </div>
      <p className="tools-intro">
        Everyday Khmer objects, tools, instruments and buildings in 3D — {KHMER_LIFE.length} in all.
        Tap one to explore it up close: orbit it, learn its parts, and see how it's used. View in VR
        with a headset.
      </p>

      <nav className="tools-jump" aria-label="Sections">
        {LIFE_GROUPS.map((g) => (
          <a key={g.id} href={`#group-${g.id}`}>
            {g.title} <b>{groupEntries(g).length}</b>
          </a>
        ))}
      </nav>

      {LIFE_GROUPS.map((g) => (
        <section key={g.id} id={`group-${g.id}`} className="tools-group">
          <h2 className="tools-group-head">
            <span className="tools-group-km">{g.khmer}</span>
            <span className="tools-group-title">{g.title}</span>
            <span className="tools-group-n">{groupEntries(g).length}</span>
          </h2>
          <p className="tools-group-blurb">{g.blurb}</p>
          <div className="tools-grid">{groupEntries(g).map(card)}</div>
        </section>
      ))}
    </div>
  );
}
