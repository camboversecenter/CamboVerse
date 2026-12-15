# CamboVerse Boats: ទូកង, the Water Festival racing boat, in 3D

An open 3D model of the **tuk ngo** (ទូកង), the long racing boat of the Water Festival (Bon Om Touk), built part by
part with code in Blender and released as glTF (GLB) in two designs and two detail tiers:

- **classic** (`tuk_ngo`): black lacquer with gold, as described in 1884;
- **painted** (`tuk_ngo_painted`): bright festival colours, like the boats in today's races.

![The painted tuk ngo on the river, from ahead of the bow](previews/tuk-ngo-painted-v2_quarter.jpg)

| Classic | Painted |
|---|---|
| ![The classic boat from ahead of the bow](previews/tuk-ngo-v2_quarter.jpg) | ![The painted boat from the side](previews/tuk-ngo-painted-v2_side.jpg) |
| ![The classic prow](previews/tuk-ngo-v2_bow.jpg) | ![The painted prow](previews/tuk-ngo-painted-v2_bow.jpg) |

Clean drawings on white, side and top: `previews/*_elevation.jpg` and `previews/*_plan.jpg`.

> ⚠️ **Draft.** Every size is an **estimate**, and both painted patterns were designed for this model; they copy no
> boat. It was built by code with AI assistance, and no boat builder or team has reviewed it yet. Open questions are
> listed in [boats.json](./boats.json). Corrections from builders, paddlers and boat teams are the most useful
> contribution.

## What is here

| File | What it is |
|---|---|
| `models/tuk-ngo-v2-normal.glb`, `models/tuk-ngo-painted-v2-normal.glb` | light tier for the web app and phones: 2048 × 256 hull texture (about 460 KB) |
| `models/tuk-ngo-v2-ultra.glb`, `models/tuk-ngo-painted-v2-ultra.glb` | smoother tier for close-ups: 4096 × 512 hull texture (about 1.4 MB) |
| `boats.json` | the manifest: names, design, sizes, certainty, open questions, file sizes and triangle counts |
| `previews/` | renders on calm water (the side, from ahead of the bow, the prow) and clean drawings on white |
| `build/boat.py` | builds the model and draws its textures |
| `build/render_water.py` | renders the previews from a GLB |

The models are in the app's **🧊 3D Gallery → Boats**, where each part lights up when it is chosen.

## The parts

Every part is its own named mesh, `KI3D_<id>_<part>`, the same scheme as
[camboverse-instruments](../camboverse-instruments/).

| Part | Mesh names | Notes |
|---|---|---|
| The prow (ក្បាលទូក) | `bow_prow` | the hull rises into a long, plain point about 1.4 m above the water, painted like the hull, with gold bands and a gold tip. **No carved head**, in the Khmer style |
| Cloths at the prow | `bow_cloths` | red, saffron and white cloths tied round the prow |
| Hull | `hull` | one log, hollowed: 25 m long, 1.24 m wide, walls 3.5 cm; painted outside, red inside |
| Gilded rails | `gunwales` | along the top of both sides, rising to the bow and the stern |
| The stern | `stern_tail` | rises into a point like the prow, a little higher |
| Paddlers' seats | `seats` | 30 thwarts, each for two paddlers side by side |
| Paddles | `paddles` | 60, at rest across the rails; 1.55 m with a leaf-shaped blade |

## What is known and what is estimated

**From written sources** (see Sources):
- The racers were long canoes, each "made from a single tree trunk hollowed out with an axe and opened by fire"
  (Leclère, 1901), and "painted black with golden decorations" (Reveillère, 1884).
- The boats are seen as living nagas, with eyes painted on "to see the river", and sometimes hair. A boat is given a
  name. The rail "rises in a graceful curve" at the bow and the stern (Garnier, 1873).
- A dancer often performs at the prow (nak robam kbal tuk, អ្នករាំក្បាលទូក) to call the boat's guardian spirit.
- Crews: about thirty to fifty paddlers in old accounts; "40-plus" today; 64 to 77 in recent winning crews. Paddlers sit,
  kneel or stand.
- Lengths: "twenty-meter boats" (1901); "some more than 30 m" (2023). The record boat is 87.3 m long and 1.99 m wide,
  with 179 oarsmen.

**Read from photographs** (shape and colour only; no photo is in this repository or used as texture):
- a long, low, narrow hull, with paddlers in pairs, side by side;
- the hull itself rising at each end into a plain pointed tip, in the hull's own colours, with coloured cloths tied at
  the prow; no carved dragon head on the Cambodian boats (carved heads belong to boats of neighbouring countries);
- bright painted sides in bands of colour, the eye at the bow, and the boat's name on the side;
- a steerer standing at the stern (not modelled).

**Chosen or estimated:**
- all sizes: 25 m long, 1.24 m wide, the rail 28 cm above the water, 30 rows of two (60 paddlers);
- the hull's cross-section, how it narrows to the ends, and the exact curve of the prow and the stern;
- **both painted patterns**. Classic: a gold rail band, flame leaves, naga scales and red lines on black, and the eye.
  Painted: green, red and blue bands, gold flame leaves, a gold scroll, lotus medallions, the eye and a blank name panel;
- the colours of the cloths;
- the seats, the paddles' length and blade shape, and their resting position.

## Rebuild

Needs Blender 4.2 or newer (built with 5.3). The textures are drawn with numpy, which Blender includes; no other
package is needed. The last argument is the design, `classic` or `painted`.

```bash
blender -b --factory-startup -P build/boat.py -- normal out v2 classic
```

```bash
blender -b --factory-startup -P build/boat.py -- ultra out v2 painted
```

```bash
blender -b --factory-startup -P build/render_water.py -- models/tuk-ngo-v2-ultra.glb previews/tuk-ngo-v2 1600 48
```

`boat.py` writes `out/<name>-v2-<tier>.glb` (`tuk-ngo` or `tuk-ngo-painted`) and the textures it drew in
`out/tex-<name>-<tier>/`; copy the GLBs to `models/` and update the sizes in `boats.json` (the test in
`src/boatParts.test.ts` checks that they match). Give `render_water.py` absolute paths.

## Sources

Used only to understand the boat. None of their text or photos is in this repository.

- Wikipedia, "Bon Om Touk" (Leclère's and Garnier's descriptions; naga beliefs; painted eyes and hair; the dancer at
  the prow; winning crews).
- Wikipedia, "Kambojika Putta Khemara Tarei" (the record boat's length, width and crew).
- Hello Angkor, "Tracing Cambodia's Water Festival: A Journey Through French Colonial Archives" (Reveillère, 1884:
  boats carved from single trees, painted black with golden decorations; Carpeaux, 1901: twenty-metre boats).
- Cambodianess, "Exploring the Roots of the Water Festival" (Ang Choulean: boats as spirits, given hair, eyes and a
  name; crews in the 1950s–60s) and "Boat Races, Floating Lanterns, Boxing" (boats of more than 30 m).
- TravelLocal, "Guide to the Cambodia Water Festival" (crews of 40-plus; painted eyes).
- Photographs of the races found by web image search: shape, proportions and colours only.

## Licences

- Models, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Boats — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0** ([../LICENSE](../LICENSE)).
