/**
 * The Khmer yantra book: the 22 yantra drawings in វេទមន្តខ្មែរ / KHMER MAGIC
 * (compiled by អគ្គទត្តោ គល់-សុភាព, Kampong Chhnang, 2015), traced into clean lines.
 * Source data, tracing and GLBs: camboverse-sak-yant/ (see its README).
 * Web images: public/sakyant/book/, made by camboverse-sak-yant/build/webassets.sh.
 *
 * DRAFT. The names, the six groups and which yantras are shown on the body are
 * read from the book's notes and are not yet confirmed by the CamboVerse Center
 * or a master. Every entry carries `confirmed: false` until they are.
 */

export type BookGroup = "protect" | "flag" | "place" | "charm" | "worn" | "power";
/** Where the book says the yantra is used; the detail view shows it there. */
export type BookMedium = "body" | "flag" | "door" | "plate" | "paper" | "cloth";

export interface BookYantra {
  /** Number in the book's order, 1-22. */
  n: number;
  name: string;
  page: number;
  /** What the book says it is for, in English. */
  use: string;
  group: BookGroup;
  medium: BookMedium;
  confirmed: boolean;
}

export const BOOK_SOURCE = "វេទមន្តខ្មែរ / KHMER MAGIC, compiled by អគ្គទត្តោ គល់-សុភាព, 2015";

export const BOOK_GROUPS: readonly { id: BookGroup; label: string; blurb: string }[] = [
  { id: "protect", label: "Protection", blurb: "Guards against weapons, blows and enemies." },
  { id: "flag", label: "Flags and victory", blurb: "Put in the centre of victory and war flags." },
  { id: "place", label: "House and place", blurb: "Hung over doors, set at the corners of a place, or buried in the 8 directions." },
  { id: "charm", label: "Charm and goodwill", blurb: "For affection, goodwill and being well liked." },
  { id: "worn", label: "Worn and carried", blurb: "Worn on the body, drawn on cloth, or engraved on silver or gold." },
  { id: "power", label: "Great power", blurb: "The chief yantras, including the four ព្យ៉ាគៅលឿន." },
];

export const MEDIUM_LABEL: Readonly<Record<BookMedium, string>> = {
  body: "On the body", flag: "On a flag", door: "Over a door",
  plate: "On a gold plate", paper: "On paper", cloth: "On cloth",
};

const y = (n: number, name: string, page: number, group: BookGroup, medium: BookMedium, use: string): BookYantra =>
  ({ n, name, page, group, medium, use, confirmed: false });

export const BOOK_YANTRAS: readonly BookYantra[] = [
  y(1, "យ័ន្តសិទ្ធិពល", 30, "worn", "plate", "For engraving on silver or gold."),
  y(2, "យ័ន្តប្រជុំធាតុ", 32, "place", "paper", "Placed at the four corners of a place."),
  y(3, "យ័ន្តព្យ៉ាគៅលឿន", 35, "place", "paper", "Eight sheets are buried in the eight directions, or it is worn on white cloth as a headband."),
  y(4, "ចក្រាវុធិទ្ធ", 38, "protect", "body", "Protection against weapons."),
  y(5, "យ័ន្តទិព្វចក្រ", 45, "worn", "body", "Worn on the body."),
  y(6, "យ័ន្តមហានិយម", 49, "charm", "paper", "A charm: used to wipe the face, or kept in a shirt pocket."),
  y(7, "យ័ន្តមហាសណ្តំ", 53, "worn", "cloth", "Drawn on paper, on red, white or yellow cloth, or on a shirt."),
  y(8, "យន្តទ្វាទសរាសី", 71, "flag", "flag", "Also called «មហាប្រយុទ្ធ». Put in the centre of a victory flag."),
  y(9, "យន្តសិទ្ធិវាសុំ", 84, "power", "body", "The chief of all yantras. The book explains its 12 centre cells."),
  y(10, "យន្តមហានពវេស្ស", 86, "protect", "body", "Also called «ឈ្នះសត្រូវច្រើន». Guards against weapons and enemies."),
  y(11, "យន្តចក្កវត្តិសារា", 87, "flag", "flag", "Strong protection. Put on war flags; guards from the four directions."),
  y(12, "យន្តបណ្ដូលបិដក", 89, "power", "body", "Great power. Its mantra roots are taken from the three Pitakas."),
  y(13, "យ័ន្តមហាអំដ្ឋាន", 91, "protect", "body", "Also called «បណ្ដូលករណីយ៍». Wards off weapons."),
  y(14, "យ័ន្តទង់ជ័យ", 94, "flag", "flag", "Put in the centre of a victory flag carried before the army or the group."),
  y(15, "យ័ន្តមហានាម", 96, "flag", "flag", "Great power. Put on a flag, worn on the head or as a waist cloth; drives off thieves."),
  y(16, "យន្តមណីចិន្ដា", 98, "charm", "body", "Named after the Manicinta gem. For affection and goodwill (ស្នេហ៍)."),
  y(17, "យ័ន្តទ្វាទសគុណ", 100, "place", "door", "Hung over the doors of temples, huts, halls and houses. Wards off black magic, harmful spirits and ghosts."),
  y(18, "យន្តអដ្ឋាន", 101, "protect", "body", "Guards against blows and all weapons from every side: front, back, left, right, above and below."),
  y(19, "យ័ន្តព្យ៉ាគៅលឿន ទី១", 118, "power", "body", "First of the four «ព្យ៉ាគៅលឿន» yantras."),
  y(20, "យ័ន្តព្យ៉ាគៅលឿន ទី២", 119, "power", "body", "Second of the four «ព្យ៉ាគៅលឿន» yantras."),
  y(21, "យ័ន្តព្យ៉ាគៅលឿន ទី៣", 120, "power", "body", "Third of the four «ព្យ៉ាគៅលឿន» yantras."),
  y(22, "យ័ន្តព្យ៉ាគៅលឿន ទី៤", 121, "power", "body", "Fourth of the four «ព្យ៉ាគៅលឿន» yantras. The book says it has great power."),
];

const pad = (n: number) => String(n).padStart(2, "0");
export const bookImage = (n: number, kind: "thumb" | "lines" | "body") => `/sakyant/book/${pad(n)}-${kind}.webp`;
export const bookNumber = pad;

/** Normal: the light file for a $150 phone on 4G. Ultra: the finer one. Both show the same yantra. */
export type YantraDetail = "normal" | "ultra";

export const yantraModel = (n: number, detail: YantraDetail) => `/sakyant/3d/${bookNumber(n)}-${detail}.glb`;

/** A guess from the device; the visitor can always switch. */
export function detectYantraDetail(): YantraDetail {
  if (typeof navigator === "undefined") return "normal";
  const cores = navigator.hardwareConcurrency ?? 4;
  const mem = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 4;
  const small = typeof window !== "undefined" && Math.min(window.screen.width, window.screen.height) < 500;
  return cores <= 4 || mem <= 3 || small ? "normal" : "ultra";
}
