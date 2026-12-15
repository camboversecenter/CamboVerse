/**
 * Which meshes light up for each part of each boat in `camboverse-boats/`.
 * Patterns match the model's part names (after `KI3D_<id>_`), as in
 * `instrumentParts.ts`. The text follows the written sources named in
 * `camboverse-boats/README.md`; where nothing was found it says so.
 */
type Group = [title: string, meshes: string, km: string | undefined, info: string];

const tukNgo = (hull: string): Group[] => [
  ['The prow', 'bow_prow', 'ក្បាលទូក', 'In the Khmer style the hull itself rises at the bow into a long, plain point, with no carved head: the naga is the whole painted boat. A dancer often performs at the prow (kbal tuk) to call the boat’s guardian spirit. The exact curve is an estimate.'],
  ['Cloths at the prow', 'bow_cloths', undefined, 'Coloured cloths are tied round the prow, as photographs of the races show. Their colours here (red, saffron, white) are a choice for this model.'],
  ['Hull', 'hull', undefined, hull],
  ['Gilded rails', 'gunwales', undefined, 'The top edge of each side, which rises "in a graceful curve" toward the bow and the stern.'],
  ['The stern', 'stern_tail', undefined, 'The stern rises into a point like the prow, a little higher. Its exact form is an estimate.'],
  ["Paddlers' seats", 'seats', undefined, 'Old accounts give from thirty to fifty paddlers; recent winning crews have more than seventy. This boat seats 60 in pairs, side by side, as photos show. How the seats are built is an estimate.'],
  ['Paddles', 'paddles', undefined, 'One paddle for each paddler, shown at rest across the rails. Their length and blade shape are estimates: none of our sources gives them.'],
];

export const BOAT_PARTS: Record<string, Group[]> = {
  tuk_ngo: tukNgo('Old accounts say each racer was hollowed from a single tree trunk with an axe and opened by fire, then "painted black with golden decorations". The eye at the bow is painted so the boat can "see the river". The pattern here is a design made for this model.'),
  tuk_ngo_painted: tukNgo('Today’s boats are painted in bright colours, each team its own, with the eye at the bow and the boat’s name on the side. This design (green, red and blue bands, gold flame leaves, a gold scroll and lotus medallions) was drawn by code for this model in the spirit of Khmer ornament; it copies no boat. The name panel is left blank.'),
};
