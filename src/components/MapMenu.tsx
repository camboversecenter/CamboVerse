import { useEffect, useId, useRef, useState } from "react";
import "./MapMenu.css";

/** Every page the map can open, apart from the heritage sites themselves. */
export type MapPage =
  | "tools" | "village" | "farm" | "grove"
  | "robam" | "fashion" | "songs"
  | "ceremonies" | "games" | "kunKhmer" | "sakYant" | "meditation"
  | "alphabet" | "lab"
  | "place" | "passport";

interface MenuItem { page: MapPage; icon: string; label: string; note: string }
type MenuEntry = { icon: string; label: string; tone: string } & (
  | { items: MenuItem[]; page?: undefined; small?: undefined }
  | { page: MapPage; small?: boolean; items?: undefined }
);

const KUN_KHMER: MenuItem = { page: "kunKhmer", icon: "🥊", label: "Kun Khmer", note: "Learn and practise the techniques" };

/**
 * The map's menu. Add a page to a group here; a new top-level button should be
 * rare, because sixteen of them is what this menu replaced.
 */
export const MAP_MENU: MenuEntry[] = [
  { icon: "🏺", label: "Khmer Life", tone: "#b5843f", items: [
    { page: "tools", icon: "🏺", label: "Objects & Houses", note: "Tools, instruments and homes in 3D" },
    { page: "village", icon: "🏡", label: "Khmer Village", note: "Explore everyday spaces" },
    { page: "farm", icon: "🌾", label: "Virtual Farm", note: "Follow the rice year" },
    { page: "grove", icon: "🌱", label: "Grove Garden", note: "Gardens grown from real records" },
  ] },
  { icon: "💃", label: "Arts & Dress", tone: "#b0325a", items: [
    { page: "robam", icon: "💃", label: "Robam · Khmer Dance", note: "Watch the coconut-shell dance" },
    KUN_KHMER,
    { page: "fashion", icon: "👗", label: "Khmer Fashion", note: "Daily colours and wedding dress" },
    { page: "songs", icon: "♫", label: "Province Songs & Characters", note: "Meet the voices of Cambodia" },
  ] },
  { icon: "🪷", label: "Traditions & Ceremonies", tone: "#d9736a", items: [
    { page: "ceremonies", icon: "🎊", label: "Ceremonies", note: "Weddings, New Year, Pchum Ben" },
    { page: "games", icon: "🎪", label: "Khmer Games", note: "Learn and play traditional games" },
    KUN_KHMER,
    { page: "sakYant", icon: "🪷", label: "Sak Yant", note: "Lines with a living tradition" },
    { page: "meditation", icon: "🧘", label: "Meditation", note: "Rest in a quiet sanctuary" },
  ] },
  { icon: "🎓", label: "Learn", tone: "#4aa3c4", items: [
    { page: "alphabet", icon: "🔤", label: "Khmer Alphabet", note: "Every letter in 3D" },
    { page: "lab", icon: "🔬", label: "Learning Lab", note: "Explore science hands-on" },
  ] },
  { icon: "🏛", label: "Place", tone: "#b23a34", page: "place" },
  { icon: "🛂", label: "Passport", tone: "#8dc778", page: "passport", small: true },
];

/**
 * A row of buttons on a wide screen, each group dropping its pages down below
 * it. On a phone the same list sits behind "Explore features" (`open`) and the
 * groups unfold in place.
 */
export function MapMenu({ open, onOpen, onUnfold }: {
  open: boolean;
  onOpen: (page: MapPage) => void;
  /** A group was opened, so other panels on the map should close. */
  onUnfold?: () => void;
}) {
  const [group, setGroup] = useState<string | null>(null);
  const nav = useRef<HTMLElement>(null);
  const id = useId();

  useEffect(() => {
    if (!group) return;
    const outside = (e: Event) => { if (!nav.current?.contains(e.target as Node)) setGroup(null); };
    const escape = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      nav.current?.querySelector<HTMLElement>("[aria-expanded=true]")?.focus();
      setGroup(null);
    };
    document.addEventListener("pointerdown", outside, true);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", outside, true);
      document.removeEventListener("keydown", escape);
    };
  }, [group]);

  const choose = (page: MapPage) => { setGroup(null); onOpen(page); };

  return (
    <nav ref={nav} id="map-feature-nav" className={`map-menu${open ? " open" : ""}`} aria-label="CamboVerse features">
      {MAP_MENU.map((entry, i) => {
        const style = { "--tone": entry.tone } as React.CSSProperties;
        if (!entry.items) return (
          <button key={entry.label} type="button" style={style} className={`map-menu-button${entry.small ? " small" : ""}`}
            aria-label={entry.small ? entry.label : undefined} title={entry.small ? entry.label : undefined} onClick={() => choose(entry.page)}>
            <span aria-hidden="true">{entry.icon}</span><span className="map-menu-label">{entry.label}</span>
          </button>
        );
        const unfolded = group === entry.label;
        return (
          <div key={entry.label} className="map-menu-group" style={style}>
            <button type="button" className="map-menu-button" aria-expanded={unfolded} aria-controls={`${id}-${i}`}
              onClick={() => { setGroup(unfolded ? null : entry.label); if (!unfolded) onUnfold?.(); }}>
              <span aria-hidden="true">{entry.icon}</span><span className="map-menu-label">{entry.label}</span>
              <i aria-hidden="true">▾</i>
            </button>
            <div id={`${id}-${i}`} className="map-menu-items" hidden={!unfolded}>
              {unfolded && entry.items.map((item) => (
                <button key={item.page} type="button" onClick={() => choose(item.page)}>
                  <span aria-hidden="true">{item.icon}</span>
                  <span>{item.label}<small>{item.note}</small></span>
                </button>
              ))}
            </div>
          </div>
        );
      })}
    </nav>
  );
}
