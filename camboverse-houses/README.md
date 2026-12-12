# CamboVerse Houses

Traditional Khmer houses as open 3D models, built by code in Blender. Draft.

![ផ្ទះរោងឌឿង](previews/rong-deung-v3_sw.jpg)

| # | Khmer name | What it is | Model |
|---|---|---|---|
| 1 | ផ្ទះរោងឌឿង | stilt house, hipped lower roof with a raised gable (ឌឿង), carved gables, fan ornament on the ridge | `models/rong-deung-v3.glb` |
| 2 | ផ្ទះរោងឌឿង (Koh Dach) | taller, steeper stilt house of the same type, on a raised earth platform, 1 m spire finials (កំពូលមេប្រែ), lower kitchen bay at the back with its own stair | `models/koh-dach-v3.glb` |
| 3 | ផ្ទះរោងឌឿង (Koh Dach, second house) | smaller, lower house of the same type, open entry porch with a railing, concrete pedestals | `models/koh-dach-2-v1.glb` |
| 4 | ផ្ទះរោងដោល | steep gable roof, a hipped skirt (ដោល) with a small raised gable at the west end, a plain full gable at the east end, two front stairs. **Not measured:** shape from photos, sizes estimated | `models/rong-daol-v1.glb` |
| 5 | ផ្ទះប៉ិត | low roof sloping on all four sides, no gable, finials on the ridge ends, one central front stair. **Not measured:** shape from a photo, sizes estimated | `models/pet-v1.glb` |
| 6 | ផ្ទះកឹង | two-tier roof: a low hipped skirt all round, and above it a steep gable roof with sunburst gable faces. **Not measured:** shape from photos, sizes estimated | `models/keng-v1.glb` |
| 7 | ផ្ទះរោង (also ផ្ទះកន្តាំង) | the common, plain house: two-slope roof with board gables at both ends. **Not measured:** shape from a photo and description, sizes estimated | `models/rong-v1.glb` |
| 8 | ផ្ទះខ្មែរ | the basic Khmer house: a single unit standing alone, with a very steep two-slope roof. **Not measured:** shape from a written description only, sizes estimated | `models/khmer-v1.glb` |

The number in each file name is the model's version. More views are in `previews/`.

The Blender files are not in this repository, because the repository ignores `.blend` files. Rebuild them with
`build/house.py` (commands below); copies are kept in the project's R2 storage.

## What the models contain

The sizes of houses 1–3 come from measured surveys of real houses (1:50 drawings, see Sources). Houses 4–8 are not in
the table: see their sections below. Metres; ground = 0.

| | House 1 | House 2 (Koh Dach) | House 3 (Koh Dach, second) |
|---|---|---|---|
| Posts | 15 posts, 15 × 15 cm | 15 posts, 15 × 15 cm | 15 posts, 15 × 15 cm |
| Post grid, along the house | 2.20, 2.55, 2.55, 2.20 = 9.50 | 2.20, 2.60, 2.60, 2.20 = 9.60 | 2.15, 2.85, 2.85, 2.15 = 9.95 |
| Post grid, across | 2.75, 2.75 = 5.50 | 2.60, 2.60 = 5.20 | 2.70, 2.70 = 5.40 |
| Ground | footings 0.4 m down | raised earth platform, 0.4 m | concrete pedestals, 0.33 m high |
| Floor | +2.10 | +2.65 (above the platform) | +2.30 |
| Wall boards | 200 × 12 mm, 35 mm battens | 165 × 12 mm, 35 mm battens | 200 mm boards (width not given) |
| Roof overhang, ends / sides | 1.19 / 0.76 | 0.875 / about 0.55 | 1.096 / 0.745 |
| Eave tips | about +4.3 | +5.15 | +4.40 |
| Gable base | +6.05 (drawings +6.15) | +7.29 (drawings +7.37) | +6.23 |
| Ridge | +7.15 | +8.61 | +7.21 |
| Stair | west end: 9 steps, 1.2 m wide, 2.0 m run | west end: 9 steps, 1.2 m wide, 1.45 m run (steep); back stair at the kitchen (estimated) | west end, onto the porch: 8 steps, 1.18 m clear, about 2 m run, from a 0.45 m concrete landing |
| Kitchen bay | none | east end, 4.4 m (estimated), floor 0.5 m lower, own gable roof | none |
| Porch | none | none | open south-west bay, 0.75 m railing; double door into the hall, single door into the room |
| Doors | one at each end | one at each end | two double doors (porch, east end), one single |
| Windows | large 0.8 × 1.1, small 0.5 × 0.6, sill 0.45 | large 0.75 × 1.1 (sill 0.86), small 0.6 × 0.52 (sill 1.14) | 7 louvred, about 0.75 × 1.1 (sill about 0.72) |
| Gable top | spike | 1 m spire finial (detail drawing): tiered bulbs on a rod | spike |
| Ridge ornament | fan at mid-ridge | none | none |

Houses 1–3 have the same roof form:
- a hipped lower roof, with a raised gable (ឌឿង) rising from it to the ridge;
- clay-tile courses, with half-round caps on the ridge and the hips;
- curled hooks at the eave corners and the gable-base corners;
- a carved panel on each gable face;
- a lean-to roof on struts over the stair (houses 1 and 2; house 3's stair is open).

The carvings and hooks are simplified shapes drawn for these models, not copied from any source.

## House 4: ផ្ទះរោងដោល (estimated)

No measured survey of this type was available. Its form follows a photo and two scale models in the Norton
University report (pp 5–6):
- a steep gable roof along the house;
- at the west end, a lower hipped skirt (ដោល) with a small raised gable and a carved panel;
- at the east end, a plain full gable, boarded from the wall plate to the roof, with curled bargeboard tips and an
  apex spike;
- two stairs straight out from the front (south) wall, each to a door.

Every size is an estimate:
- **From the measured houses:** post grid 2.40 × 4 = 9.60 by 2.70 × 2 = 5.40, floor +2.30 on concrete pedestals,
  walls 2.40, 200 mm boards, window and door sizes.
- **From the photo:** roof pitch about 46° (1.05), so the ridge is about +7.7.
- **Chosen:** the stair places (straight, 2 m run), the 0.6 m gable-end overhang, the window layout.

## House 5: ផ្ទះប៉ិត (estimated)

No measured survey of this type was available. Its form follows a photo and the description in the Norton
University report (pp 10–11):
- a roof that slopes down on all four sides, with no gable (ហោ);
- finials on both ends of a short ridge, curled hooks at the eave corners;
- one stair straight up the middle of the front wall to the door, a louvred window on each side.

Every size is an estimate:
- **From the measured houses:** post grid 9.60 × 5.40, concrete pedestals, walls 2.40, 200 mm boards, window and
  door sizes.
- **From the photo:** floor +2.10 (judged against the stair); a low pitch of about 29° (0.55), the same on all four
  sides, so the ridge is about +6.2.
- **Chosen:** the 0.8 m overhang, the windows on the back and the ends, the finial shape.
- The photo's small tin awning over the door looks like a later addition and is not modelled.

## House 6: ផ្ទះកឹង (estimated)

No measured survey of this type was available. Its form follows a photo (p10) and the description (p9) in the
Norton University report:
- a roof in two tiers: a low hipped skirt all round (like a ផ្ទះប៉ិត), and above it, past a short boarded band, a
  steep gable roof whose eaves lap over the skirt;
- plain board gable faces with a sunburst of battens, curled bargeboard tips, an apex spike;
- tall louvred windows.

Every size is an estimate:
- **From the measured houses:** post grid 9.60 × 5.40, floor +2.30 on concrete pedestals, 200 mm boards.
- **From the photo:** walls 2.60; roof pitches about 22° (skirt, 0.40) and 45° (upper roof, 1.0), so the ridge is
  about +7.7.
- **Chosen:** the upper block 8.2 × 4.0, the 0.35 m band, the stair (the photo shows none), the window layout.

## House 7: ផ្ទះរោង, also called ផ្ទះកន្តាំង (estimated)

The Norton University report (pp 8–9) describes it as the common house, easy and cheap to build, with a plain
two-slope roof, and shows a photo (p9). The name ផ្ទះកន្តាំង came later, from the Chinese word for Canton; the
house is the Khmer ផ្ទះរោង.
- a plain gable roof with board gable faces at both ends, curled bargeboard tips, an apex spike;
- board-and-batten walls, shutters, one front stair, concrete pedestals.

Every size is an estimate, a little smaller than the measured houses (it is the modest everyday house): post grid
4 × 2.20 = 8.80 by 2 × 2.40 = 4.80, floor +2.00, walls 2.30; pitch about 31° (0.60) from the photo, so the ridge
is about +6.0. The report also mentions a variant with an added lean-to roof (ផ្ទះរោងកន្តាំងក្លាយ); this model
is the plain one. The photo's house has framed panel walls; the model uses board-and-batten like the others.

## House 8: ផ្ទះខ្មែរ, the basic house (estimated)

The Norton University report (p4) describes the basic Khmer house in words only, with no photo or drawing: two roof
slopes meeting very steeply, built as a single unit standing alone (as in temple paintings of the early 20th
century), or joined in pairs or in rows. This model is the single unit:
- a steep gable roof (about 54°, pitch 1.40) with plain board gables at both ends, curled bargeboard tips, an apex
  spike;
- board-and-batten walls, shutters, one front stair, concrete pedestals.

Every size is an estimate: a small three-bay house, post grid 3 × 2.20 = 6.60 by 2 × 2.20 = 4.40, floor +2.00,
walls 2.00, ridge about +7.9. The report names no roof material; the model uses clay tile like the others. The
paired and row versions are not modelled.

**Estimated, not measured.**
- House 1: the roof slope (0.82) is read from the end elevation.
- House 2: the side overhang is measured off the roof plan.
- House 2's survey text gives the whole house as 14 × 6 m, with a lower kitchen bay and "a stair on the right
  side". The drawings show only the 9.6 m main house, so the kitchen (v3) is estimated:
  - length 14 − 9.6 = 4.4 m, in two 2.2 m bays;
  - floor 0.5 m below the house floor, with two steps down from the east door;
  - its gable roof: ridge +5.05, eaves +4.0;
  - door and window places;
  - the back stair: on the south side, at the kitchen door, 1.9 m run.
- `models/koh-dach-v2.glb` is house 2 without the kitchen, kept for comparison.
- House 3: the window sizes and sills are measured off the elevations. Its hand-drawn sections give slightly different
  post spacing from the measured plans; the plans are used. The plan's last bay reads 2.10 m, but its 9.95 m total
  gives 2.15 m, which is used. The rear elevation draws a stair under the east door, but the plan and side
  elevations show none, so the model has none. The stair length follows the stair drawing, not the plan.

## How it was made

- `build/house.py` builds either house from code.
  - The measured dimensions of each house are in the `HOUSES` table at the top.
  - Choose the house with `HOUSE=rong-deung`, `HOUSE=koh-dach`, `HOUSE=koh-dach-2`, `HOUSE=rong-daol`, `HOUSE=pet`, `HOUSE=keng`, `HOUSE=rong` or `HOUSE=khmer`, or with `"house"` in the worker's
    `scene_args`.
  - It runs with Blender's Python module (`bpy` 5.3), and also as a scene on the KOMSAN Blender worker on RunPod.
    It builds the scene; the worker renders it.
- **Textures** are procedural and drawn by code: wood grain, clay tiles, soil, concrete. The GLB carries flat
  colours instead, because glTF cannot store Blender's procedural textures.
- `build/turn_cut.py` joins turntable clips and adds the house's name.

Rebuild:

```bash
HOUSE=rong-deung python -I build/house.py blend/rong-deung-v3.blend
```

```bash
HOUSE=rong-deung python -I build/house.py models/rong-deung-v3.glb
```

```bash
HOUSE=koh-dach python -I build/house.py blend/koh-dach-v3.blend
```

```bash
HOUSE=koh-dach-2 python -I build/house.py models/koh-dach-2-v1.glb
```

```bash
HOUSE=rong-daol python -I build/house.py models/rong-daol-v1.glb
```

```bash
HOUSE=pet python -I build/house.py models/pet-v1.glb
```

```bash
HOUSE=keng python -I build/house.py models/keng-v1.glb
```

```bash
HOUSE=rong python -I build/house.py models/rong-v1.glb
```

```bash
HOUSE=khmer python -I build/house.py models/khmer-v1.glb
```

```bash
HOUSE=koh-dach python -I build/house.py models/koh-dach-v3.glb
```

Render the views on the Blender worker: `{"scene_url": <house.py>, "scene_args": {"house": "koh-dach", "views":
["SW", "NE", "under", "W", "S", "N", "E"]}, "samples": 128, "res_x": 1920, "res_y": 1080, "frame_start": 1,
"frame_end": 7}`. For a 10-second turntable, use `"views": ["orbit"], "frames": 240`.

## Sources

Used only to understand and measure the houses. None of their drawings, photos or text is in this repository,
and nothing from them is used as texture.

- **Measured survey drawings.** Institute of Technology of Cambodia, Department of Architectural Engineering,
  Atelier 1, 2023–2024:
  - House 1: the survey of a ផ្ទះរោងឌឿង by group 3 (I2-GAR-A2).
  - House 2: the survey of a ផ្ទះរោងឌឿង on Koh Dach, Phnom Penh, by group 4 (I3-GAR-A2).
  - House 3: the survey of another ផ្ទះរោងឌឿង on Koh Dach, by group 2.

  The materials and member sizes come from the same surveys.
- **House types.** A student report on Khmer house types (Norton University). House 4's form comes from its photo and
  scale models of a ផ្ទះរោងដោល, house 5's from its photo and description of a ផ្ទះប៉ិត, house 6's from its
  photo and description of a ផ្ទះកឹង, house 7's from its photo and description of a ផ្ទះរោង.
- **Context and reference photos.** Hok Sokol, "ផ្ទះបុរាណខ្មែរ", *Khmer Renaissance*, chapter 3, yosothor.org
  (© Yosothor.org, all rights reserved).
