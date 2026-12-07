/**
 * Everything on the Khmer Traditional Life page: the hand-built objects and the
 * 22 instruments, all as the same kind of entry so they share one viewer.
 */
import instrumentData from '../camboverse-instruments/instruments.json';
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

export const KHMER_LIFE: LifeEntry[] = [...objects, ...instruments];
