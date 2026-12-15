/**
 * Which meshes light up for each part of each cart in `camboverse-carts/`.
 * Patterns match the model's part names (after `KI3D_<id>_`), as in
 * `instrumentParts.ts`. The text follows the written sources named in
 * `camboverse-carts/README.md`; where nothing was found it says so.
 */
type Group = [title: string, meshes: string, km: string | undefined, info: string];

const rotesKo = (painted: boolean): Group[] => [
  ['Wheels', 'wheels', undefined, 'Two tall wooden wheels, 1.24 m across, each with 16 spokes, as the sources give. The rim is built of curved segments (felloes). Making the wheel is said to be the hardest part of the work.'],
  ['Iron tyres', 'tyres', undefined, 'A band of iron round each wheel holds the rim together and takes the wear of the road. Its size here is an estimate.'],
  ['Hubs', 'hubs', undefined, painted ? 'The hubs, gilded on this cart, turn on the wooden axle. Their size is an estimate.' : 'The thick wooden hubs turn on the axle, and the spokes are set into them. Their size is an estimate.'],
  ['Axle', 'axle', undefined, 'A wooden axle under the bed, held in the hubs by pins at each end, with blocks that carry the bed. Its form is an estimate.'],
  ['Frame and shaft', 'frame', undefined, 'Two long poles carry the bed, then run forward and close together into the shaft between the two oxen, its tip turned up. The curve and the sizes are estimates.'],
  ['Deck', 'deck', undefined, 'Planks laid across the poles to carry rice, seed and people. The cart was used for the rice harvest and on muddy country lanes.'],
  ['Side rails', 'rails', undefined, painted ? 'Low rails on spindles keep the load in, painted green on this cart. Their height is an estimate.' : 'Low rails on spindles keep the load in. Their height is an estimate.'],
  ['Side boards', 'side_boards', undefined, painted ? 'Boards along each side of the bed, painted here with red flowers on green. The design was made for this model.' : 'Boards along each side of the bed with a carved row of flowers. The design was made for this model.'],
  ['Carved crosspiece', 'crosspiece', undefined, painted ? 'Cart-makers carve a Khmer design on the crosspiece of the shaft. On this cart the scroll and lotus are painted gold on red; the pattern was drawn for this model and copies no cart.' : 'Cart-makers carve a Khmer design on the crosspiece of the shaft. The scroll and lotus here were drawn for this model; they copy no cart.'],
  ['Yoke', 'yoke', undefined, 'The bar across the shaft tip that rests on the necks of the two oxen, with pegs on either side of each neck. Its form is an estimate.'],
  ['Prop', 'prop', undefined, 'With the oxen unyoked, a forked stick holds the shaft up. This is an estimate: our sources do not say how the cart is rested.'],
  ...(painted ? [['Cloths', 'cloths', undefined, 'Coloured cloths tied at the shaft tip for a festival. Their colours (red, saffron, white) are a choice for this model.'] as Group] : []),
];

export const CART_PARTS: Record<string, Group[]> = {
  rotes_ko: rotesKo(false),
  rotes_ko_painted: rotesKo(true),
};
