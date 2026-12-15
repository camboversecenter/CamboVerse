# CamboVerse Farm Tools: នង្គ័ល, the Khmer wooden plough, in 3D

An open 3D model of the **neangkoal** (នង្គ័ល), the wooden plough drawn by a pair of oxen or water buffalo, built part
by part with code in Blender and released as glTF (GLB) in two designs and two detail tiers:

- **classic** (`neangkoal`): hardwood with a forged iron share, the beam tied to the yoke with rattan;
- **ceremonial** (`neangkoal_ceremonial`): red lacquer and gold with a flower garland, designed in the spirit of the
  Royal Ploughing Ceremony (ព្រះរាជពិធីច្រត់ព្រះនង្គ័ល).

It replaces the simple stand-in `public/models/neangkoal.glb` (made by `scripts/generate-neangkoal.mjs`), which the
Khmer Life page still uses.

![The classic plough from ahead, on the right](previews/neangkoal-v1_quarter.jpg)

| Classic | Ceremonial |
|---|---|
| ![The classic plough from the side](previews/neangkoal-v1_side.jpg) | ![The ceremonial plough from the side](previews/neangkoal-ceremonial-v1_side.jpg) |
| ![The classic plough from behind](previews/neangkoal-v1_rear.jpg) | ![The ceremonial plough from ahead](previews/neangkoal-ceremonial-v1_quarter.jpg) |
| ![The iron share, close](previews/neangkoal-v1_close.jpg) | ![The ceremonial share, close](previews/neangkoal-ceremonial-v1_close.jpg) |

Clean drawings on white, side and top: `previews/*_elevation.jpg` and `previews/*_plan.jpg`.

> ⚠️ **Draft.** Every size is an **estimate**. The ceremonial design was made for this model; it copies no real
> plough, and how the plough is dressed at the Royal Ploughing Ceremony is still a question. It was built by code with
> AI assistance, and no farmer or specialist has reviewed it yet. Open questions are listed in
> [tools.json](./tools.json).

## What is here

| File | What it is |
|---|---|
| `models/neangkoal-v1-normal.glb`, `models/neangkoal-ceremonial-v1-normal.glb` | light tier for the web app and phones (about 100 to 180 KB) |
| `models/neangkoal-v1-ultra.glb`, `models/neangkoal-ceremonial-v1-ultra.glb` | smoother tier for close-ups (about 210 to 420 KB) |
| `tools.json` | the manifest: names, design, sizes, certainty, open questions, file sizes and triangle counts |
| `previews/` | renders on bare earth (the side, from ahead, from behind, the share) and clean drawings on white |
| `build/plough.py` | builds the model and draws its textures |
| `build/render_field.py` | renders the previews from a GLB (the same renderer as camboverse-carts, with a close-up of any part) |

The models are in the app's **🧊 3D Gallery → Farm tools**, where each part lights up when it is chosen.

## The parts

Every part is its own named mesh, `KI3D_<id>_<part>`, the same scheme as
[camboverse-instruments](../camboverse-instruments/). The Khmer names are the ones already used on the Khmer Life page.

| Part | Mesh names | Notes |
|---|---|---|
| The share (ផាល) | `share` | a forged iron point fitted over the nose of the sole |
| The sole | `sole` | the short wooden body that runs in the furrow, 76 cm long |
| The handle (ដៃនង្គ័ល) | `handle` | one post rising back from the sole to about 1 m, with a short grip |
| The beam (ដងនង្គ័ល) | `beam` | from the handle forward and up to the yoke, its tip turned up to hold the rope |
| Depth peg | `depth_peg` | a peg and wedge between the beam and the sole |
| The yoke (នឹម) | `yoke` | the bar across the two necks, 1.7 m, with pegs either side of each neck |
| Lashing | `lashing` | rope binding the beam to the yoke: rattan (classic) or red cord (ceremonial) |
| Prop | `prop` | a forked stick holding the beam up, the oxen unyoked |
| Garland | `garland` | ceremonial only: marigolds and jasmine wound round the beam |
| Cloths | `cloths` | ceremonial only: red, saffron and white cloths at the yoke |

## What is known and what is estimated

**From written sources** (see Sources):
- the plough is wooden and drawn by a pair of oxen (or water buffalo) under a yoke;
- a traditional plough's basic parts are the sole (shoe), the share, the body, the handle and the beam, and the beam is
  tied to the yoke with rope;
- at the Royal Ploughing Ceremony two oxen decorated with flowers and gold draw a wooden plough round a sacred field;
  then they are offered food and drink, and what they choose is read as the year's forecast.

**The usual form** (from general knowledge, not yet checked against photographs or a farmer):
- a short sole with an iron point; one handle at the back, steered with one hand; a long beam from the handle to the
  yoke; a peg that sets the depth.

**Chosen or estimated:**
- every size, the curve of the handle and the beam, the depth peg and wedge, the lashing and the prop;
- **the whole ceremonial design**: red lacquer with gold bands and diamonds, the gilded yoke, the garland and the
  cloths.

## Rebuild

Needs Blender 4.2 or newer (built with 5.3). The textures are drawn with numpy, which Blender includes; no other
package is needed. The last argument is the design, `classic` or `ceremonial`.

```bash
blender -b --factory-startup -P build/plough.py -- normal out v1 classic
```

```bash
blender -b --factory-startup -P build/plough.py -- ultra out v1 ceremonial
```

```bash
blender -b --factory-startup -P build/render_field.py -- /abs/path/models/neangkoal-v1-ultra.glb /abs/path/previews/neangkoal-v1 1600 48 share
```

`plough.py` writes `out/<name>-v1-<tier>.glb` (`neangkoal` or `neangkoal-ceremonial`) and the textures it drew in
`out/tex-<name>-<tier>/`; copy the GLBs to `models/` and update the sizes in `tools.json` (the test in
`src/toolParts.test.ts` checks that they match). Give `render_field.py` absolute paths.

## Sources

Used only to understand the plough. None of their text or photos is in this repository.

- FAO, "Animal traction" chapter (the parts of a traditional plough; the beam tied to the yoke with rope).
- Wikipedia, "Royal Ploughing Ceremony"; AKP, "Behind the Royal Ploughing Ceremony"; Cambodgemag, "Royal Ploughing
  Ceremony in Cambodia" (the oxen decorated with flowers and gold, the wooden plough, the forecast).
- The app's own Khmer Life entry for the plough (`src/artifacts.ts`) for the Khmer part names.

## Licences

- Models, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Farm Tools — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0** ([../LICENSE](../LICENSE)).
