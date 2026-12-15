# CamboVerse Carts: រទេះគោ, the Khmer ox cart, in 3D

An open 3D model of the **rotes ko** (រទេះគោ), the two-wheeled Khmer ox cart, built part by part with code in Blender
and released as glTF (GLB) in two designs and two detail tiers:

- **classic** (`rotes_ko`): oiled hardwood with iron tyres, and a carved crosspiece;
- **painted** (`rotes_ko_painted`): dressed for a festival in red, green and gold, with cloths at the shaft tip.

![The classic ox cart from ahead, on the right](previews/rotes-ko-v1_quarter.jpg)

| Classic | Painted |
|---|---|
| ![The classic cart from the side](previews/rotes-ko-v1_side.jpg) | ![The painted cart from the side](previews/rotes-ko-painted-v1_side.jpg) |
| ![The classic cart from behind](previews/rotes-ko-v1_rear.jpg) | ![The painted cart from ahead](previews/rotes-ko-painted-v1_quarter.jpg) |
| ![The carved crosspiece](previews/rotes-ko-v1_crosspiece.jpg) | ![The painted crosspiece](previews/rotes-ko-painted-v1_crosspiece.jpg) |

Clean drawings on white, side and top: `previews/*_elevation.jpg` and `previews/*_plan.jpg`.

> ⚠️ **Draft.** The main sizes follow the sources; the bed, shaft, yoke and prop are **estimates**, and the carved and
> painted patterns were designed for this model; they copy no cart. It was built by code with AI assistance, and no
> cart-maker has reviewed it yet. Open questions are listed in [carts.json](./carts.json). Corrections from cart-makers
> and farmers are the most useful contribution.

## What is here

| File | What it is |
|---|---|
| `models/rotes-ko-v1-normal.glb`, `models/rotes-ko-painted-v1-normal.glb` | light tier for the web app and phones: 1024-pixel boards, 256-pixel wood (about 310 KB) |
| `models/rotes-ko-v1-ultra.glb`, `models/rotes-ko-painted-v1-ultra.glb` | smoother tier for close-ups: 2048-pixel boards, 512-pixel wood (about 670 KB) |
| `carts.json` | the manifest: names, design, sizes, certainty, open questions, file sizes and triangle counts |
| `previews/` | renders on bare earth (the side, from ahead, from behind, the crosspiece) and clean drawings on white |
| `build/cart.py` | builds the model and draws its textures |
| `build/render_field.py` | renders the previews from a GLB |

The models are in the app's **🧊 3D Gallery → Carts**, where each part lights up when it is chosen.

## The parts

Every part is its own named mesh, `KI3D_<id>_<part>`, the same scheme as
[camboverse-instruments](../camboverse-instruments/).

| Part | Mesh names | Notes |
|---|---|---|
| Wheels | `wheels` | two wheels 1.24 m across, 16 spokes each, the rim built of felloes |
| Iron tyres | `tyres` | an iron band round each wheel |
| Hubs | `hubs` | turned wooden hubs, gilded on the painted cart |
| Axle | `axle` | a wooden axle with a pin at each end, and blocks that carry the bed |
| Frame and shaft | `frame` | two long poles carry the bed, then close together into the shaft, the tip turned up |
| Deck | `deck` | planks laid across the poles |
| Side rails | `rails` | a top rail on spindles, posts at the corners |
| Side boards | `side_boards` | a board along each side, with a row of flowers carved (classic) or painted (painted) |
| Carved crosspiece | `crosspiece` | the board across the front of the bed: a Khmer scroll and a lotus |
| Yoke | `yoke` | the bar across the shaft tip, with pegs on either side of each ox's neck |
| Prop | `prop` | a forked stick holding the shaft up, the oxen unyoked |
| Cloths | `cloths` | painted cart only: red, saffron and white cloths at the shaft tip |

## What is known and what is estimated

**From written sources** (see Sources):
- two-wheeled; about 4 m long and 1.73 m wide; two wooden wheels with 16 spokes, 1.24 m across;
- built from good hardwoods; making the wheel is the hardest part of the work; a few people can make a cart in two
  weeks to a month;
- a craftsman carves a Khmer design on the crosspiece of the shaft;
- ox carts are carved on the walls of the Bayon and Banteay Chhmar, and today's carts are said to follow them;
- used for the rice harvest and on muddy country lanes; other kinds have names such as rotes sarley (a fast cart
  without a roof).

**The usual form of the cart** (from general knowledge, not yet checked against photographs or a cart-maker):
- a long, narrow bed between two tall wheels that rise above it;
- the bed's two poles running forward and closing together into a long shaft, its tip turned up;
- a yoke across the shaft tip for a pair of oxen; low slatted sides.

**Chosen or estimated:**
- the bed (2.07 m long, about 1 m wide), the rail height, the shaft's curve and the yoke;
- the hubs, the axle and its blocks, and the iron tyres' size;
- the prop under the shaft;
- **both patterns**. Classic: a scroll and lotus cut into the crosspiece, four-petal flowers and a zigzag on the side
  boards. Painted: the same patterns in gold, on red and green, with a red frame and green rails;
- the cloths' colours on the painted cart.

## Rebuild

Needs Blender 4.2 or newer (built with 5.3). The textures are drawn with numpy, which Blender includes; no other
package is needed. The last argument is the design, `classic` or `painted`.

```bash
blender -b --factory-startup -P build/cart.py -- normal out v1 classic
```

```bash
blender -b --factory-startup -P build/cart.py -- ultra out v1 painted
```

```bash
blender -b --factory-startup -P build/render_field.py -- /abs/path/models/rotes-ko-v1-ultra.glb /abs/path/previews/rotes-ko-v1 1600 48
```

`cart.py` writes `out/<name>-v1-<tier>.glb` (`rotes-ko` or `rotes-ko-painted`) and the textures it drew in
`out/tex-<name>-<tier>/`; copy the GLBs to `models/` and update the sizes in `carts.json` (the test in
`src/cartParts.test.ts` checks that they match). Give `render_field.py` absolute paths.

## Sources

Used only to understand the cart. None of their text or photos is in this repository.

- IntoCambodia, "Khmer Ox Cart" (size, 16-spoked wheels, kinds of cart, the trade in old carts).
- Luxe Voyage Asia, "Khmer Ox-Cart – An Ancient Vehicle" (4 m × 1.73 m, wheels 1.24 m across; use for the harvest).
- Tourism of Cambodia, "Where have all the ox carts gone?" (2012; carts carved at the Bayon, Banteay Chhmar, Preah Khan
  and Angkor Wat; the hard work of the wheel).
- Phnom Penh Post, "The master oxcart makers of Sarika Keo" (carts carved on the temple walls; the carved crosspiece
  of the shaft).

## Licences

- Models, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Carts — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0** ([../LICENSE](../LICENSE)).
