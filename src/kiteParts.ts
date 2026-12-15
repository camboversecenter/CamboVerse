/**
 * Which meshes light up for each part of each kite in `camboverse-kites/`.
 * Patterns match the model's part names (after `KI3D_<id>_`), as in
 * `instrumentParts.ts`. The text follows the written sources named in
 * `camboverse-kites/README.md`; where nothing was found it says so.
 */
type Group = [title: string, meshes: string, km: string | undefined, info: string];

const khlengEk = (cover: string): Group[] => [
  ['The ek (humming bow)', 'ek_bow|ek_post|ek_tie\\d', 'អេក', 'A bow of bamboo fixed above the kite. It is what makes the khleng ek sing: in the wind it hums, and a skilled maker can tune it to give several tones.'],
  ['The ek string', 'ek_string', undefined, 'A fine strip of rattan or bamboo stretched tight across the bow. This is the part that vibrates.'],
  ['Paper cover', 'cover', undefined, cover],
  ['Bamboo frame', 'spine|spar_.*|rib\\d+|rib_outline', undefined, 'Bamboo split into thin ribs, soaked in water so they bend, and tied with cotton thread on a wooden jig. The kite must be symmetrical, or it spins and falls.'],
  ['Red tassels', 'tassel\\d+', undefined, 'Red tassels at the horn tips of the wing and at the curled tips, as seen on festival kites.'],
  ['Bridle', 'bridle|bridle_ring', undefined, 'The lines that hold the kite at an angle to the wind. No source we found describes the khleng ek’s bridle, so this simple two-leg bridle is an estimate.'],
];

export const KITE_PARTS: Record<string, Group[]> = {
  khleng_ek: khlengEk('Old kites were covered with silk. Today most makers use brown paper, like the paper of cement bags, glued with sticky-rice paste. The red and black band is one simple painted pattern; many kites are plain.'),
  khleng_ek_painted: khlengEk('Festival kites are often painted all over. This design (lotus medallions, gold scrolls and flame leaves on green) was drawn by code for this model in the spirit of Khmer ornament; it is not a documented pattern and copies no kite.'),
};
