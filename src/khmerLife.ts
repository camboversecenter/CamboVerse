/**
 * Everything on the Khmer Traditional Life page: the hand-built objects and the
 * 22 instruments, all as the same kind of entry so they share one viewer.
 */
import instrumentData from '../camboverse-instruments/instruments.json';
import objectData from '../camboverse-objects/objects.json';
import { ARTIFACTS, DEFAULT_PROVENANCE, type Artifact } from './artifacts';
import { MESH_PARTS, PIECES, pieceSet } from './artifactParts';
import { INSTRUMENT_PARTS, partPattern } from './instrumentParts';
import type { Poi } from './spots';

/**
 * Rough real-life longest side in metres, so big things look big and small
 * things small. Instrument figures are their models' own size; the others are
 * estimates for display, not measurements.
 */
const METRES: Record<string, number> = {
  phteah: 6, ...Object.fromEntries(['rong-deung-v3', 'koh-dach-v3', 'koh-dach-2-v1', 'rong-daol-v1', 'pet-v1', 'keng-v1', 'rong-v1', 'khmer-v1'].map(f => [`house-${f}`, 12])), 'roteh-koh': 3.5, neangkoal: 2.5, tbaal: 2.4, kantel: 1.8, angrut: .9,
  kancheu: .6, tbal: .5, kaom: .5, krama: .5, changkran: .4, ansom: .25,
  tro_ou: .89, tro_sau: .85, skor_dai: .39, khim: .86, roneat_aek: 1.24, roneat_thung: 1.33,
  chhap: .23, chhing: .14, kong_vong_toch: 1.15, kong_vong_thom: 1.39, takhe: 1.29,
  roneat_dek: 1.05, skor_sampho: .57, skor_thom: 1.33, sralai: .45, khloy: .46, pey_au: .54,
  pey_pok: .56, sadiev: .93, chapei_dong_veng: 1.22, skor_yike: .45, skor_chhayam: .66,
  ...Object.fromEntries(objectData.objects.map(o => [`obj-${o.id}`, o.metres])),
};
/** Scene size: square root keeps tiny things visible while preserving order. */
export const displaySize = (id: string) => Math.min(8.5, 4.8 * Math.sqrt(METRES[id] ?? 1));

/**
 * The scene each object stands in, chosen by the section it belongs to, so a
 * thing is seen where it is used: fishing tools on the river bank, cooking
 * things in the kitchen, snacks on the eating mat, cloth under the house,
 * instruments in a music class, farm things and houses in the village yard.
 */
export type Setting = 'yard' | 'river' | 'kitchen' | 'dining' | 'underhouse' | 'music';
const GROUP_SETTING: Record<string, Setting> = {
  water: 'river', kitchen: 'kitchen', snacks: 'dining', farm: 'yard', house: 'yard', cloth: 'underhouse', instruments: 'music',
};
export const settingOf = (id: string): Setting => GROUP_SETTING[LIFE_GROUPS.find(g => g.ids.includes(id))?.id ?? ''] ?? 'yard';

export interface LifeEntry extends Artifact {
  parts: { id: string; has: (name: string) => boolean }[];
}

/** The three older instrument pages, whose writing the new models keep. */
const OLD_PAGE: Record<string, string> = { roneat_aek: 'roneat', skor_thom: 'skor', chapei_dong_veng: 'chapei' };
const OLD_PART: Record<string, Record<string, string>> = {
  roneat_aek: { Keys: 'bars', Mallets: 'mallets', Resonator: 'body', Ends: 'ends' },
  skor_thom: { Drumheads: 'head', 'Barrel bodies': 'barrel' },
  chapei_dong_veng: { 'The moon-round soundbox': 'soundbox', 'The long neck': 'neck', 'The two strings': 'strings', 'The head & pegs': 'head' },
};

const urls = import.meta.glob('../camboverse-instruments/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;
const objectUrls = import.meta.glob('../camboverse-objects/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;
const capital = (s: string) => s.replace(/(^|[ (])\p{L}/gu, m => m.toUpperCase());
const point: Pick<Poi, 'target' | 'camera'> = { target: [0, .9, 0], camera: [2.05, 1.72, 3.2] };

const instruments: LifeEntry[] = instrumentData.instruments.map(i => {
  const old = ARTIFACTS.find(a => a.id === OLD_PAGE[i.id]);
  const about = `${i.english[0].toUpperCase()}${i.english.slice(1)}.`;
  const groups = INSTRUMENT_PARTS[i.id] ?? [];
  return {
    id: i.id,
    khmer: i.khmer,
    name: capital(i.romanised),
    english: about,
    category: 'Musical instrument',
    blurb: old?.blurb ?? `${about} ${capital(i.family)}.`,
    story: old?.story ?? 'The story of this instrument has not been written yet.',
    utilities: old?.utilities ?? [],
    origin: old?.origin ?? '',
    model: urls[`../camboverse-instruments/${i.models.normal.file}`],
    ultraModel: urls[`../camboverse-instruments/${i.models.ultra.file}`],
    provenance: { ...DEFAULT_PROVENANCE, tool: 'Draft model made with AI assistance, awaiting review by makers and musicians' },
    pois: groups.map(([title]): Poi => {
      const poi = old?.pois.find(p => p.id === OLD_PART[i.id]?.[title]);
      return { id: title, title, khmer: poi?.khmer, info: poi?.info ?? '', ...point };
    }),
    parts: groups.map(([title, meshes]) => {
      const pattern = partPattern(i.id, meshes);
      return { id: title, has: (name: string) => pattern.test(name) };
    }),
  };
});

/**
 * Older hand-built entries the page no longer shows: `angrut` was a plain cone
 * beside the real woven `obj-angrut`, and `phteah` gave way to the eight houses
 * in `camboverse-houses/`. They stay in `ARTIFACTS` for the pages that use them.
 */
const RETIRED = ['angrut', 'phteah'];

const objects: LifeEntry[] = ARTIFACTS.filter(a => !Object.values(OLD_PAGE).includes(a.id) && !RETIRED.includes(a.id)).map(a => {
  const rebuilt = MESH_PARTS[a.id];
  return {
    ...a,
    parts: rebuilt
      ? Object.entries(rebuilt.parts).map(([id, meshes]) => {
        const pattern = partPattern(rebuilt.model, meshes);
        return { id, has: (name: string) => pattern.test(name) };
      })
      : Object.entries(PIECES[a.id] ?? {}).map(([id, list]) => {
        const pieces = pieceSet(list);
        return { id, has: (name: string) => pieces.has(Number(name)) };
      }),
  };
});

/**
 * `camboverse-objects/`: fifteen household objects and fishing tools built by
 * code in Blender. Draft — shapes come from the owner's photos and the sizes
 * are estimates, so each one says so rather than posing as a measured record.
 * Ids are prefixed so they never collide with the older hand-built artifacts
 * (the collection has its own `angrut` and `tbal`).
 */
const collection: LifeEntry[] = objectData.objects.map(o => ({
  id: `obj-${o.id}`,
  khmer: o.khmer,
  name: o.romanised,
  english: o.about.replace(/\.$/, ''),
  category: o.category,
  blurb: o.about,
  story: 'This object has not been written up yet. The model is a draft: its shape was read from photographs of the owner\'s own object, and its size is an estimate, not a measurement.',
  utilities: [],
  origin: '',
  model: objectUrls[`../camboverse-objects/${o.models.normal.file}`],
  ultraModel: objectUrls[`../camboverse-objects/${o.models.ultra.file}`],
  provenance: {
    ...DEFAULT_PROVENANCE,
    tool: 'Built by code in Blender from the owner\'s photographs; draft awaiting review by makers',
  },
  pois: [],
  parts: [],
}));

/**
 * `camboverse-houses/`: eight traditional houses built by code in Blender.
 * Houses 1–3 follow measured 1:50 surveys; 4–8 are estimated from photos and
 * descriptions, and say so. Draft. See `camboverse-houses/README.md`.
 */
const houseUrls = import.meta.glob('../camboverse-houses/models/*.glb', { query: '?url', import: 'default', eager: true }) as Record<string, string>;
const HOUSES: { file: string; khmer: string; name: string; english: string; measured: boolean }[] = [
  { file: 'rong-deung-v3', khmer: 'ផ្ទះរោងឌឿង', name: 'Phteah Rong Deung', english: 'Stilt house with a hipped lower roof and a raised gable', measured: true },
  { file: 'koh-dach-v3', khmer: 'ផ្ទះរោងឌឿង (កោះដាច់)', name: 'Phteah Rong Deung, Koh Dach', english: 'Taller stilt house with spire finials and a kitchen bay at the back', measured: true },
  { file: 'koh-dach-2-v1', khmer: 'ផ្ទះរោងឌឿង (កោះដាច់ ទី២)', name: 'Phteah Rong Deung, Koh Dach II', english: 'Smaller house of the same type, with an open entry porch', measured: true },
  { file: 'rong-daol-v1', khmer: 'ផ្ទះរោងដោល', name: 'Phteah Rong Daol', english: 'Steep gable roof with a hipped skirt at one end', measured: false },
  { file: 'pet-v1', khmer: 'ផ្ទះប៉ិត', name: 'Phteah Pet', english: 'Low roof sloping on all four sides, with no gable', measured: false },
  { file: 'keng-v1', khmer: 'ផ្ទះកឹង', name: 'Phteah Keng', english: 'Two-tier roof: a low skirt all round and a steep gable above', measured: false },
  { file: 'rong-v1', khmer: 'ផ្ទះរោង', name: 'Phteah Rong (Kantang)', english: 'The common plain house, two-slope roof with board gables', measured: false },
  { file: 'khmer-v1', khmer: 'ផ្ទះខ្មែរ', name: 'Phteah Khmer', english: 'The basic Khmer house, one unit with a very steep roof', measured: false },
];
const houses: LifeEntry[] = HOUSES.map(h => {
  const url = houseUrls[`../camboverse-houses/models/${h.file}.glb`];
  return {
    id: `house-${h.file}`,
    khmer: h.khmer,
    name: h.name,
    english: h.english,
    category: 'House',
    blurb: `${h.english}.`,
    story: h.measured
      ? 'Built by code from a measured survey of a real house (1:50 drawings): post grid, floor height, roof and stair follow the drawings. The carvings are simplified shapes drawn for this model.'
      : 'Not measured: no survey of this type was available, so its shape follows photos and written descriptions and every size is an estimate.',
    utilities: [],
    origin: '',
    // One file serves both modes: at 8–16k triangles and under 1 MB each house
    // is already within the Normal budget, and simplifying it saved under 4%.
    model: url,
    provenance: { ...DEFAULT_PROVENANCE, tool: h.measured ? 'Built by code in Blender from measured survey drawings; draft' : 'Built by code in Blender, shape and sizes estimated from photos; draft' },
    pois: [],
    parts: [],
  };
});

export const KHMER_LIFE: LifeEntry[] = [...objects, ...collection, ...houses, ...instruments];

/**
 * How the page is divided. The flat list had grown to 49 cards across nine
 * loose categories ("Household item" and "Household object" were two names for
 * one thing), which read as one undivided heap. These groups are by what a
 * thing is *for*, which is how a visitor looks for it, and each entry belongs
 * to exactly one — `UNGROUPED` below fails the test if a new model is added
 * and forgotten here, so nothing can quietly drop off the page.
 */
export interface LifeGroup { id: string; title: string; khmer: string; blurb: string; ids: string[] }

export const LIFE_GROUPS: LifeGroup[] = [
  {
    id: 'water', title: 'Fishing and the water', khmer: 'នេសាទ',
    blurb: 'Traps, scoops and sieves for the flooded field, the pond and the river.',
    ids: ['obj-lop', 'obj-tru', 'obj-lon', 'obj-lu', 'obj-angrut', 'obj-chhneang'],
  },
  {
    id: 'kitchen', title: 'Kitchen and food', khmer: 'ផ្ទះបាយ',
    blurb: 'What water is carried in, what fire is made on, what food is pounded, ground, sieved and wrapped with, and the woven baskets and trays it is winnowed, dried and stored in.',
    ids: ['kaom', 'changkran', 'obj-chhnang', 'tbal', 'obj-tbal', 'obj-ladle', 'obj-kantrong', 'obj-kanchreng', 'obj-chang-er', 'obj-lie', 'kancheu'],
  },
  {
    id: 'snacks', title: 'Snacks', khmer: 'នំ',
    blurb: 'What is wrapped, steamed and eaten by hand — festival food and everyday sweets.',
    ids: ['ansom'],
  },
  {
    id: 'farm', title: 'Farming and transport', khmer: 'ស្រែចម្ការ',
    blurb: 'The rice year: breaking the field, husking the grain, carrying it and moving it.',
    ids: ['neangkoal', 'tbaal', 'obj-bangki', 'roteh-koh'],
  },
  {
    id: 'house', title: 'The house', khmer: 'ផ្ទះខ្មែរ',
    blurb: 'The building itself — raised on posts, with a steep roof against the monsoon. Eight types; the first three from measured surveys, the rest estimated.',
    ids: HOUSES.map(h => `house-${h.file}`),
  },
  {
    id: 'cloth', title: 'Cloth and bedding', khmer: 'សំពត់ និង កន្ទេល',
    blurb: 'What is worn, what is slept on, and what the thread is wound on before either is woven.',
    ids: ['krama', 'kantel', 'obj-rohat'],
  },
  {
    id: 'instruments', title: 'Musical instruments', khmer: 'ឧបករណ៍តន្ត្រី',
    blurb: 'All 22 of the collection, listed strings first, then winds, then percussion and gongs.',
    ids: [
      'tro_ou', 'tro_sau', 'takhe', 'khim', 'sadiev', 'chapei_dong_veng',
      'khloy', 'sralai', 'pey_au', 'pey_pok',
      'roneat_aek', 'roneat_thung', 'roneat_dek', 'kong_vong_toch', 'kong_vong_thom',
      'chhing', 'chhap', 'skor_dai', 'skor_sampho', 'skor_thom', 'skor_yike', 'skor_chhayam',
    ],
  },
];

/** Entries no group claims. Must be empty — `khmerLifeGroups.test.ts` asserts it. */
export const UNGROUPED = KHMER_LIFE
  .filter(a => !LIFE_GROUPS.some(g => g.ids.includes(a.id)))
  .map(a => a.id);

const BY_ID = new Map(KHMER_LIFE.map(a => [a.id, a]));

/** The entries of a group, in the order the group lists them. */
export const groupEntries = (g: LifeGroup): LifeEntry[] =>
  g.ids.map(id => BY_ID.get(id)).filter((a): a is LifeEntry => !!a);

/** Card picture, rendered by `src/shootPreviews.ts`. */
export const previewOf = (id: string) => `/previews/life/${id}.jpg`;
