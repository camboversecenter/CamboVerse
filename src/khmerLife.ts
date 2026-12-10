/**
 * Everything on the Khmer Traditional Life page: the hand-built objects and the
 * 22 instruments, all as the same kind of entry so they share one viewer.
 */
import instrumentData from '../camboverse-instruments/instruments.json';
import objectData from '../camboverse-objects/objects.json';
import { ARTIFACTS, DEFAULT_PROVENANCE, type Artifact } from './artifacts';
import { PIECES, pieceSet } from './artifactParts';
import { INSTRUMENT_PARTS, partPattern } from './instrumentParts';
import type { Poi } from './spots';

/**
 * Rough real-life longest side in metres, so big things look big and small
 * things small. Instrument figures are their models' own size; the others are
 * estimates for display, not measurements.
 */
const METRES: Record<string, number> = {
  phteah: 6, 'roteh-koh': 3.5, neangkoal: 2.5, tbaal: 2.4, kantel: 1.8, angrut: .9,
  kancheu: .6, tbal: .5, kaom: .5, krama: .5, changkran: .4, ansom: .25,
  tro_ou: .89, tro_sau: .85, skor_dai: .39, khim: .86, roneat_aek: 1.24, roneat_thung: 1.33,
  chhap: .23, chhing: .14, kong_vong_toch: 1.15, kong_vong_thom: 1.39, takhe: 1.29,
  roneat_dek: 1.05, skor_sampho: .57, skor_thom: 1.33, sralai: .45, khloy: .46, pey_au: .54,
  pey_pok: .56, sadiev: .93, chapei_dong_veng: 1.22, skor_yike: .45, skor_chhayam: .66,
  ...Object.fromEntries(objectData.objects.map(o => [`obj-${o.id}`, o.metres])),
};
/** Scene size: square root keeps tiny things visible while preserving order. */
export const displaySize = (id: string) => Math.min(8.5, 4.8 * Math.sqrt(METRES[id] ?? 1));

export type Setting = 'yard' | 'home' | 'pavilion';
const YARD = ['phteah', 'roteh-koh', 'neangkoal', 'tbaal', 'angrut', 'skor_chhayam'];
const HOME = ['kaom', 'changkran', 'tbal', 'kancheu', 'kantel', 'krama', 'ansom'];
/** Where each item is shown; the other instruments are in the pavilion. */
export const settingOf = (id: string): Setting => (YARD.includes(id) ? 'yard' : HOME.includes(id) ? 'home' : 'pavilion');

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

const objects: LifeEntry[] = ARTIFACTS.filter(a => !Object.values(OLD_PAGE).includes(a.id)).map(a => ({
  ...a,
  parts: Object.entries(PIECES[a.id] ?? {}).map(([id, list]) => {
    const pieces = pieceSet(list);
    return { id, has: (name: string) => pieces.has(Number(name)) };
  }),
}));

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

export const KHMER_LIFE: LifeEntry[] = [...objects, ...collection, ...instruments];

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
    ids: ['obj-lop', 'obj-tru', 'obj-lon', 'obj-lu', 'obj-angrut', 'angrut', 'obj-kantrong', 'obj-chhneang'],
  },
  {
    id: 'kitchen', title: 'Kitchen and food', khmer: 'ផ្ទះបាយ',
    blurb: 'What water is carried in, what fire is made on, and what food is pounded, ground and wrapped with.',
    ids: ['kaom', 'changkran', 'obj-chhnang', 'tbal', 'obj-tbal', 'obj-ladle'],
  },
  {
    id: 'baskets', title: 'Baskets and trays', khmer: 'កញ្ច្រែង',
    blurb: 'Woven bamboo and rattan for winnowing, drying, storing and carrying.',
    ids: ['obj-kanchreng', 'obj-chang-er', 'obj-lie', 'kancheu'],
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
    blurb: 'The building itself — raised on posts, with a steep roof against the monsoon.',
    ids: ['phteah'],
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
