import { Component, lazy, Suspense, useMemo, useRef, useState, type ReactNode } from "react";
import {
  BOOK_GROUPS, BOOK_SOURCE, BOOK_YANTRAS, MEDIUM_LABEL, bookImage, bookNumber, detectYantraDetail,
  type BookGroup, type BookYantra, type YantraDetail,
} from "../sakyantBook";
import {
  AREAS, SLOTS, SPOTS, countOf, relayout, spotOfSlot, type Area, type Count, type Design, type Spot,
} from "../sakyantPlacement";
import type { Focus } from "./SakYantBody3D";

/**
 * The two Sak Yant tabs built on the 22 traced yantras of the Khmer yantra book.
 * YantraBook: the chosen yantra big on the left with its notes, the groups and
 * every yantra on the right (stacked on a phone). YantraTryOn: the body model
 * on the left in 3D (SakYantBody3D, like Khmer Fashion), with a panel to build
 * a design of many yantras: choose a spot, then a yantra from the 22 on the right.
 * The Yantra book shows the chosen yantra in 3D (SakYant3D, loaded on demand,
 * one small file per yantra), with the flat drawing one tap away.
 */
const SakYant3D = lazy(() => import("./SakYant3D"));
const SakYantBody3D = lazy(() => import("./SakYantBody3D"));
type Filter = BookGroup | "all";
const byN = (n: number) => BOOK_YANTRAS.find((b) => b.n === n)!;
const groupLabel = (g: BookGroup) => BOOK_GROUPS.find((x) => x.id === g)!.label;

export function YantraBook() {
  const [filter, setFilter] = useState<Filter>("all");
  const [n, setN] = useState(1);
  const [view, setView] = useState<"3d" | "drawing">("3d");
  const [detail, setDetail] = useState<YantraDetail>(detectYantraDetail);
  const art = useRef<HTMLDivElement>(null);
  const list = filter === "all" ? BOOK_YANTRAS : BOOK_YANTRAS.filter((b) => b.group === filter);
  const y = byN(n);

  const pickFilter = (f: Filter) => {
    setFilter(f);
    const next = f === "all" ? BOOK_YANTRAS : BOOK_YANTRAS.filter((b) => b.group === f);
    if (!next.some((b) => b.n === n)) setN(next[0].n);
  };
  const pick = (k: number) => {
    setN(k);
    // Stacked on a phone the picture is above the list: bring it into view.
    if (window.matchMedia("(max-width: 899px)").matches) art.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div className="syb2">
      <div className="syb2-left" ref={art}>
        <figure className="syb2-art">
          <div className="syb2-art-label"><span>{bookNumber(y.n)} / 22</span><span>{groupLabel(y.group)}</span></div>
          {view === "3d" ? (
            <div className="sy3d">
              <Fallback key={`${y.n}-${detail}`} img={<FlatArt y={y} />}>
                <Suspense fallback={<div className="sy3d-wait"><FlatArt y={y} /><span>Loading 3D…</span></div>}>
                  <SakYant3D n={y.n} detail={detail} label={`${y.name} in 3D`} />
                </Suspense>
              </Fallback>
            </div>
          ) : <FlatArt y={y} />}
          <div className="sy3d-bar">
            <div className="sy3d-seg" role="group" aria-label="How to show the yantra">
              <button aria-pressed={view === "3d"} onClick={() => setView("3d")}>3D</button>
              <button aria-pressed={view === "drawing"} onClick={() => setView("drawing")}>Drawing</button>
            </div>
            {view === "3d" && (
              <button className="sy3d-mode" onClick={() => setDetail((d) => (d === "ultra" ? "normal" : "ultra"))}
                title="Normal is lighter for phones; Ultra is finer">
                {detail === "ultra" ? "✨ Ultra" : "🍃 Normal"}
              </button>
            )}
          </div>
          <figcaption>{view === "3d" ? "Drag to turn · the ink lines follow the curve of the back" : "Traced from the book · lines unchanged"}</figcaption>
        </figure>
        <div className="syb2-info">
          <h2 className="khmer">{y.name}</h2>
          <span className="syb2-page">Yantra {bookNumber(y.n)} · book page {y.page}</span>
          <p>{y.use}</p>
          <div className="syb-pills">
            <span>{groupLabel(y.group)}</span>
            <span>{MEDIUM_LABEL[y.medium]}</span>
            {!y.confirmed && <span className="warn">Name to be confirmed</span>}
          </div>
          <p className="syb2-source">Source: {BOOK_SOURCE}.</p>
        </div>
      </div>

      <div className="syb2-right">
        <div className="syb-chips syb2-chips" role="group" aria-label="Filter yantras by group">
          <Chip on={filter === "all"} onClick={() => pickFilter("all")} label="All" count={BOOK_YANTRAS.length} />
          {BOOK_GROUPS.map((g) => (
            <Chip key={g.id} on={filter === g.id} onClick={() => pickFilter(g.id)} label={g.label}
              count={BOOK_YANTRAS.filter((b) => b.group === g.id).length} />
          ))}
        </div>
        <p className="syb-blurb">
          {filter === "all" ? "All 22 drawings, in the book's order." : BOOK_GROUPS.find((g) => g.id === filter)!.blurb}
        </p>
        <ul className="syb2-grid">
          {list.map((b) => (
            <li key={b.n}>
              <Thumb y={b} on={b.n === n} onClick={() => pick(b.n)} />
            </li>
          ))}
        </ul>
        <p className="syb-draft-note">Draft: the names and groups are still being checked by the CamboVerse Center.</p>
      </div>
    </div>
  );
}

export function YantraTryOn() {
  const [design, setDesign] = useState<Design>({ "back-upper": 4 });
  const [active, setActive] = useState<string | null>("back-upper");
  const [last, setLast] = useState(4);
  const [area, setArea] = useState<Area>("back");
  const [focus, setFocus] = useState<Focus>({ area: "back", y: 0.44, rev: 0 });
  const [detail, setDetail] = useState<YantraDetail>(detectYantraDetail);
  const model = useRef<HTMLDivElement>(null);
  const shown = active && active in design ? design[active] : last;
  const y = byN(shown);
  const activeSlot = active ? SLOTS.get(active) ?? null : null;
  const activeSpot = active ? spotOfSlot(active) : null;
  const placed = useMemo(() => Object.entries(design).map(([id, n]) => ({ slot: SLOTS.get(id)!, n })).filter((p) => p.slot), [design]);

  const look = (a: Area, yy: number) => setFocus((f) => ({ area: a, y: yy, rev: f.rev + 1 }));
  const pick = (k: number) => {
    setLast(k);
    if (active) setDesign((d) => ({ ...d, [active]: k }));
    // Stacked on a phone the model is above the list: bring it into view.
    if (window.matchMedia("(max-width: 899px)").matches) model.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  const chooseSlot = (id: string) => {
    const slot = SLOTS.get(id)!;
    setActive(id);
    setArea(slot.area);
    setDesign((d) => (id in d ? d : { ...d, [id]: last }));
    if (id in design) setLast(design[id]);
    look(slot.area, slot.from[1]);
  };
  const chooseSpot = (sp: Spot) => chooseSlot(sp.slot ? sp.slot.id : sp.layouts![countOf(design, sp)][0].id);
  const chooseCount = (sp: Spot, c: Count) => {
    const next = relayout(design, sp, c, last);
    setDesign(next);
    const first = sp.layouts![c][0];
    setActive(first.id);
    look(sp.area, first.from[1]);
  };
  const chooseArea = (a: Area) => {
    setArea(a);
    const inArea = active && SLOTS.get(active)?.area === a;
    if (!inArea) setActive(null); // a spot in another part of the body: don't keep changing it from here
    const firstSpot = SPOTS.find((sp) => sp.area === a)!;
    const firstSlot = firstSpot.slot ?? firstSpot.layouts![1][0];
    look(a, inArea ? SLOTS.get(active!)!.from[1] : firstSlot.from[1]);
  };
  const remove = (id: string) => {
    setDesign((d) => { const next = { ...d }; delete next[id]; return next; });
    if (id === active) setActive(null);
  };
  const label = placed.length
    ? `A body model, in 3D, wearing ${placed.map((p) => `${byN(p.n).name} on the ${p.slot.label.toLowerCase()}`).join("; ")}`
    : "A body model, in 3D, with no yantra yet";

  return (
    <div className="syb2 syt2">
      <div className="syb2-left" ref={model}>
        <figure className="syt2-model syt3">
          <Fallback img={<BodyStill y={y} />}>
            <Suspense fallback={<div className="sy3d-wait"><BodyStill y={y} /><span>Loading the body…</span></div>}>
              <SakYantBody3D design={design} focus={focus} detail={detail} onDetail={setDetail} label={label} />
            </Suspense>
          </Fallback>
        </figure>

        <section className="syp" aria-label="Where the yantras go">
          <div className="syp-areas" role="group" aria-label="Part of the body">
            {AREAS.map((a) => {
              const count = placed.filter((p) => p.slot.area === a.id).length;
              return (
                <button key={a.id} aria-pressed={area === a.id} onClick={() => chooseArea(a.id)}>
                  {a.label}{count > 0 && <b>{count}</b>}
                </button>
              );
            })}
          </div>
          <div className="syp-spots" role="group" aria-label="Spot">
            {SPOTS.filter((sp) => sp.area === area).map((sp) => {
              const on = activeSpot?.id === sp.id;
              const filled = sp.slot ? sp.slot.id in design : Object.values(sp.layouts!).flat().some((s) => s.id in design);
              return (
                <span key={sp.id} className={sp.layouts ? "syp-part" : undefined}>
                  <button className={filled ? "filled" : undefined} aria-pressed={on} onClick={() => chooseSpot(sp)}>
                    {sp.label}{filled && <i aria-label=" (has a yantra)">●</i>}
                  </button>
                  {sp.layouts && on && (
                    <span className="syp-count" role="group" aria-label={`How many on the ${sp.label.toLowerCase()}`}>
                      {([1, 2, 3] as Count[]).map((c) => (
                        <button key={c} aria-pressed={countOf(design, sp) === c} onClick={() => chooseCount(sp, c)}>
                          {c === 1 ? "1 big" : c}
                        </button>
                      ))}
                    </span>
                  )}
                </span>
              );
            })}
          </div>
          {activeSpot?.layouts && countOf(design, activeSpot) > 1 && (
            <div className="syp-slots" role="group" aria-label="Which one to change">
              {activeSpot.layouts[countOf(design, activeSpot)].map((s, i) => (
                <button key={s.id} aria-pressed={active === s.id} onClick={() => chooseSlot(s.id)}>
                  {i + 1}{s.id in design && <small>{bookNumber(design[s.id])}</small>}
                </button>
              ))}
            </div>
          )}
          <p className="syp-status" aria-live="polite">
            <span>{activeSlot ? (
              active! in design
                ? <>Changing the <b>{activeSlot.label.toLowerCase()}</b> · pick a yantra on the right</>
                : <>The <b>{activeSlot.label.toLowerCase()}</b> is empty · pick a yantra on the right</>
            ) : <>Choose a spot, then a yantra</>}</span>
            {active && active in design && <button className="syp-remove" onClick={() => remove(active)}>Remove</button>}
          </p>
          {placed.length > 0 && (
            <div className="syp-design">
              <span>Your design · {placed.length}</span>
              <ul>
                {placed.map((p) => (
                  <li key={p.slot.id} className={p.slot.id === active ? "on" : undefined}>
                    <button onClick={() => chooseSlot(p.slot.id)} title={`${byN(p.n).name}, ${p.slot.label}`}>
                      <img src={bookImage(p.n, "thumb")} alt="" width={22} height={22} />
                      {p.slot.label} · {bookNumber(p.n)}
                    </button>
                    <button className="syp-x" aria-label={`Remove from the ${p.slot.label.toLowerCase()}`} onClick={() => remove(p.slot.id)}>×</button>
                  </li>
                ))}
              </ul>
              <button className="syp-clear" onClick={() => { setDesign({}); setActive(null); }}>Clear all</button>
            </div>
          )}
        </section>

        <div className="syb2-info">
          <h2 className="khmer">{y.name}</h2>
          <span className="syb2-page">Yantra {bookNumber(y.n)} · book page {y.page}</span>
          <p>{y.use}</p>
          <p className="syb2-source">A size and placement preview on a body model, not a real Sak Yant. Which yantra may go where is still to be checked with a master.</p>
        </div>
      </div>

      <div className="syb2-right">
        <p className="syb-blurb">Choose a spot on the body, then a yantra for it. Add as many as you like · drag the body to turn it.</p>
        <ul className="syb2-grid">
          {BOOK_YANTRAS.map((b) => (
            <li key={b.n}><Thumb y={b} on={b.n === shown} onClick={() => pick(b.n)} /></li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function BodyStill({ y }: { y: BookYantra }) {
  return <img key={y.n} src={bookImage(y.n, "body")} alt={`${y.name} on the upper back of a body model`} decoding="async" />;
}

function FlatArt({ y }: { y: BookYantra }) {
  return <img key={y.n} src={bookImage(y.n, "lines")} alt={`${y.name}, line drawing from the book`} decoding="async" />;
}

/** No WebGL, or the file failed: show the flat drawing instead of a blank box. */
class Fallback extends Component<{ img: ReactNode; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() { return this.state.failed ? this.props.img : this.props.children; }
}

function Chip({ on, onClick, label, count }: { on: boolean; onClick: () => void; label: string; count: number }) {
  return (
    <button className={on ? "syb-chip on" : "syb-chip"} aria-pressed={on} onClick={onClick}>
      {label}<b>{count}</b>
    </button>
  );
}

function Thumb({ y, on, onClick, small = false }: { y: BookYantra; on: boolean; onClick: () => void; small?: boolean }) {
  return (
    <button className={`syb2-thumb${on ? " on" : ""}${small ? " small" : ""}`} aria-pressed={on} onClick={onClick}
      aria-label={`${bookNumber(y.n)} ${y.name}`} title={y.name}>
      <img src={bookImage(y.n, "thumb")} alt="" loading="lazy" decoding="async" width={300} height={300} />
      <span>{bookNumber(y.n)}</span>
    </button>
  );
}
