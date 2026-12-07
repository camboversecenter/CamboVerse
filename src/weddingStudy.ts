/** Reading record: docs/WEDDING-REFERENCES.md. Geometry is an interpretation. */
export const WEDDING_BOOKS = [
  { title: 'Traditional Khmer Wedding — Ministry of Culture and Fine Arts', detail: 'Booklet, 2026. Consulted for the rites, their meanings, customs before the wedding and the Khmer names. Summarised here in our own words; no text or photographs are reproduced.' },
  { title: 'The Book of Khmer Marriage — Ker Nou & Nhieuk Nou', detail: 'Translated and edited by Saveros Lewitz, BEFEO 60 (1973), pp. 243–328. Historical framework; the commoner account is dated 1925.', url: 'https://www.persee.fr/doc/befeo_0336-1519_1973_num_60_1_5463' },
  { title: 'Cultural Understanding through Paintings of Southeast Asia and Korea', detail: 'SEAMEO SPAFA / APCEIU / SEAMEO, “Pithi Mangkul Kar”, printed pp. 22–25. Consulted for the house setting, popil, white threads, sword, blossoms and cloth-leading.', url: 'https://www.seameo-spafa.org/wp-content/uploads/2015/10/EIU_paintings.pdf#page=12' },
];

export const WEDDING_OBJECTS = {
  trays: { name: 'Offering trays', note: 'Food offerings replace the previous ribbon-wrapped gift boxes. Contents and number here are illustrative.' },
  betel: { name: 'Betel and areca', note: 'Betel leaves and areca nuts are shown separately, rather than represented by a generic flower mound.' },
  incense: { name: 'Incense and candles', note: 'An offering arrangement for this study. Placement should be checked with a ceremony specialist.' },
  seats: { name: 'Ceremony mats', note: 'The two cushions indicate the couple’s place. Surrounding mats indicate space for family members; people are not yet represented.' },
  water: { name: 'Water vessel', note: 'A rounded metal bowl with a separate foot and rim, beside the seating for the blessing.' },
  grooming: { name: 'Comb, scissors and mirror', note: 'Objects for the symbolic hair-cutting scene. Shapes are illustrative and are not replicas of dated artefacts.' },
  popil: { name: 'Pair of popils', note: 'Metal holders with a handle, used in pairs, each with a lit candle on top. Their shape is simplified; the display supports are for viewing only.' },
  thread: { name: 'White wrist threads', note: 'Cotton thread that the achar, parents and family tie around the couple’s wrists with their blessings.' },
  sword: { name: 'Sheathed sword', note: 'Placed in the couple’s hands at the wrist blessing, then carried by the groom as he follows the bride. Shown sheathed.' },
  flowers: { name: 'Areca blossoms', note: 'Branching pale blossoms for the flower blessing; these are not rose bouquets.' },
  cloth: { name: 'Bride’s sbai', note: 'The scarf worn over the left shoulder, laid toward the doorway to illustrate the groom following the bride. Its colour and pattern are artistic choices.' },
  lac: { name: 'Resin and seeds', note: 'A cooking pot of lac resin and a bowl of roasted seeds for Bok Lac. Vessel shapes and quantities are illustrative.' },
  arrangements: { name: 'Three areca-flower arrangements', note: 'One each for the bride’s parents, maternal aunts and uncles, and elder siblings. Their construction is simplified.' },
} as const;
export type WeddingObject = keyof typeof WEDDING_OBJECTS;
export const WEDDING_ITEMS: Record<string, WeddingObject[]> = {
  'krong-peali': ['incense', 'trays'],
  'cheav-khan-sla': ['trays', 'betel', 'seats'],
  'bok-lac': ['lac', 'seats'],
  'kae-phka-sla': ['arrangements', 'seats'],
  procession: ['trays', 'betel', 'seats'],
  ancestors: ['incense', 'betel', 'trays'],
  monks: ['water', 'seats', 'trays'],
  'hair-cutting': ['grooming', 'seats'],
  candles: ['popil', 'seats'],
  'knot-tying': ['thread', 'sword', 'seats'],
  'areca-flowers': ['flowers', 'thread', 'seats'],
  'scarf-leading': ['cloth', 'sword', 'seats'],
};
