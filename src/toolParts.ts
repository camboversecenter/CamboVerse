/**
 * Which meshes light up for each part of each farm tool in `camboverse-farm-tools/`.
 * Patterns match the model's part names (after `KI3D_<id>_`), as in
 * `instrumentParts.ts`. The Khmer part names are the ones already used for the
 * plough on the Khmer Life page (`artifacts.ts`); the text follows the sources
 * named in `camboverse-farm-tools/README.md`, and says where it is an estimate.
 */
type Group = [title: string, meshes: string, km: string | undefined, info: string];

const neangkoal = (ceremonial: boolean): Group[] => [
  ['The share', 'share', 'ផាល', 'The one piece of iron on the plough: a forged point fitted over the nose of the sole. It cuts the soaked earth so the sole behind it can lift and turn the furrow. Its shape here is an estimate.'],
  ['The sole', 'sole', undefined, ceremonial ? 'The short wooden body that runs in the furrow, lacquered red and gold on this plough. Its size is an estimate.' : 'The short wooden body that runs in the furrow. Its size is an estimate.'],
  ['The handle', 'handle', 'ដៃនង្គ័ល', 'One post rising at the back. The ploughman steers with one hand, pressing down to cut deeper; the other hand drives the oxen. Its curve and height are estimates.'],
  ['The beam', 'beam', 'ដងនង្គ័ល', 'The long beam runs from the handle forward and up to the yoke, and carries the pull of the oxen down to the share. Its length and curve are estimates.'],
  ['Depth peg', 'depth_peg', undefined, 'A peg between the beam and the sole, with a wedge, that sets how deep the share cuts. This is an estimate: our sources do not describe it.'],
  ['The yoke', 'yoke', 'នឹម', ceremonial ? 'The bar that rests on the necks of the two oxen, with pegs on either side of each neck; gilded on this plough.' : 'The bar that rests on the necks of the two oxen or buffalo, with pegs on either side of each neck.'],
  ['Lashing', 'lashing', undefined, ceremonial ? 'The beam is tied to the yoke with rope; red cord on this plough.' : 'The beam is tied to the yoke with rope; rattan here.'],
  ['Prop', 'prop', undefined, 'With the oxen unyoked, a forked stick holds the beam up. This is an estimate, added so the plough stands on its own.'],
  ...(ceremonial ? [
    ['Garland', 'garland', undefined, 'Marigolds and jasmine wound round the beam. At the Royal Ploughing Ceremony the oxen are decorated with flowers and gold; how the plough itself is dressed is a question for review.'] as Group,
    ['Cloths', 'cloths', undefined, 'Red, saffron and white cloths tied at the yoke. Their colours are a choice for this model.'] as Group,
  ] : []),
];

export const TOOL_PARTS: Record<string, Group[]> = {
  neangkoal: neangkoal(false),
  neangkoal_ceremonial: neangkoal(true),
};
