/**
 * Khmer wedding attire (ព្រះថោងតោងស្បៃ, the Grand Attire) as the 👗 Khmer
 * Fashion page shows it.
 *
 * The models live in `camboverse-attire/` and are referenced where they are, so
 * nothing is copied. Each piece downloads only while it is the one on the
 * pedestal.
 *
 * Khmer names appear ONLY where `camboverse-attire/` already records them. The
 * collection's own manifest says it plainly: "Khmer names are given only where
 * the Ministry reference gives them; null means the Khmer term still needs a
 * specialist." Six of the seven sbai and the groom's chang kben have no Khmer
 * term in the source, so they carry none here either, rather than a guess.
 *
 * Source for the garments: Ministry of Culture and Fine Arts, *Traditional
 * Khmer Wedding*, 2026, pp. 20-25 and 33-34.
 */
import brideNormal from '../camboverse-attire/01-bride-sbai-phuoy-samloy/models/bride-sbai-phuoy-samloy-v2-normal.glb?url';
import brideUltra from '../camboverse-attire/01-bride-sbai-phuoy-samloy/models/bride-sbai-phuoy-samloy-v2-ultra.glb?url';
import groomKben from '../camboverse-attire/02-groom-av-phay-av-kot-kar/models/groom-kben-v2.glb?url';
import groomSamloy from '../camboverse-attire/02-groom-av-phay-av-kot-kar/models/groom-samloy-v2.glb?url';
import groomPhay from '../camboverse-attire/02-groom-av-phay-av-kot-kar/models/groom-phay-v2.glb?url';
import sbaiPhuoy from '../camboverse-attire/01-bride-sbai-phuoy-samloy/sbai/models/sbai-phuoy-v1.glb?url';
import sbaiChhiang from '../camboverse-attire/03-sbai-seven-types/models/sbai-chhiang-v1.glb?url';
import sbaiChibPhli from '../camboverse-attire/03-sbai-seven-types/models/sbai-chib-phli-v2.glb?url';
import sbaiKhviel from '../camboverse-attire/03-sbai-seven-types/models/sbai-khviel-v2.glb?url';
import sbaiLeat from '../camboverse-attire/03-sbai-seven-types/models/sbai-leat-v1.glb?url';
import sbaiTat from '../camboverse-attire/03-sbai-seven-types/models/sbai-tat-v2.glb?url';
import sbaiThom from '../camboverse-attire/03-sbai-seven-types/models/sbai-thom-v9.glb?url';

export type AttireDetail = 'normal' | 'ultra';

/** One garment on the pedestal. */
export interface AttirePiece {
  id: string;
  /** Khmer, where `camboverse-attire/` records one. Never invented. */
  khmer?: string;
  name: string;
  /** Short line under the name. */
  about: string;
  /** Which of the three families it belongs to, for the headings. */
  group: 'Bride' | 'Groom' | 'The seven sbai';
  url: Record<AttireDetail, string>;
  mb: Record<AttireDetail, number>;
  /** A swatch colour, so a piece reads as itself before its model arrives. */
  swatch: string;
}

/** Most pieces ship as a single file, so Normal and Ultra are the same model. */
const one = (url: string, mb: number) => ({ url: { normal: url, ultra: url }, mb: { normal: mb, ultra: mb } });

export const WEDDING_ATTIRE: AttirePiece[] = [
  {
    id: 'bride', khmer: 'ព្រះថោងតោងស្បៃ', name: 'Bride', group: 'Bride',
    about: 'The wedding Grand Attire: a sbai phuoy over a samloy.',
    url: { normal: brideNormal, ultra: brideUltra }, mb: { normal: 3.3, ultra: 10 },
    swatch: '#c9992f',
  },
  {
    id: 'sbai-phuoy', khmer: 'ស្បៃភួយ', name: 'Sbai phuoy', group: 'Bride',
    about: 'Thick, long and bead-embroidered; worn at weddings only.',
    ...one(sbaiPhuoy, 10.9), swatch: '#d4af37',
  },
  {
    id: 'groom-phay', khmer: 'អាវផាយ', name: 'Groom · av phay', group: 'Groom',
    about: 'The outer ceremonial robe of the Grand Attire.',
    ...one(groomPhay, 6.2), swatch: '#8d6b2f',
  },
  {
    id: 'groom-samloy', khmer: 'សម្លុយ', name: 'Groom · samloy', group: 'Groom',
    about: 'High-collared tunic worn with a samloy tube skirt.',
    ...one(groomSamloy, 6.1), swatch: '#a8803a',
  },
  {
    id: 'groom-kben', name: 'Groom · chang kben', group: 'Groom',
    about: 'High-collared tunic with the chang kben wrapped and tucked.',
    ...one(groomKben, 6.2), swatch: '#6f5a35',
  },
  {
    id: 'sbai-leat', name: 'Sbai leat', group: 'The seven sbai',
    about: 'Fine, long and generally undecorated; once worn by women of every class.',
    ...one(sbaiLeat, 1.8), swatch: '#b9a582',
  },
  {
    id: 'sbai-chib-phli', name: 'Sbai chib phli', group: 'The seven sbai',
    about: 'Fine cloth gathered into small pleats.',
    ...one(sbaiChibPhli, 8.5), swatch: '#c08f63',
  },
  {
    id: 'sbai-khviel', name: 'Sbai khviel', group: 'The seven sbai',
    about: 'Worn in the Royal Ballet and in Lakhon Khol theatre.',
    ...one(sbaiKhviel, 8.7), swatch: '#9c5f3c',
  },
  {
    id: 'sbai-chhiang', name: 'Sbai chhiang', group: 'The seven sbai',
    about: 'One of the seven types of sbai.',
    ...one(sbaiChhiang, 5.3), swatch: '#8f7a5c',
  },
  {
    id: 'sbai-tat', name: 'Sbai tat', group: 'The seven sbai',
    about: 'One of the seven types of sbai.',
    ...one(sbaiTat, 1.8), swatch: '#a68b6a',
  },
  {
    id: 'sbai-thom', name: 'Sbai thom', group: 'The seven sbai',
    about: 'One of the seven types of sbai.',
    ...one(sbaiThom, 1.3), swatch: '#7e6a4e',
  },
];

export const ATTIRE_GROUPS = ['Bride', 'Groom', 'The seven sbai'] as const;

/** The pieces of one family, in the order this module lists them. */
export const attireOf = (group: (typeof ATTIRE_GROUPS)[number]): AttirePiece[] =>
  WEDDING_ATTIRE.filter(p => p.group === group);
