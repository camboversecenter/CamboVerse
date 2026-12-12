# CamboVerse Houses

Traditional Khmer houses as open 3D models, built by code in Blender. Draft.

![ផ្ទះរោងឌឿង](previews/rong-deung-v3_sw.jpg)

| Khmer name | What it is | Model | Blender file |
|---|---|---|---|
| ផ្ទះរោងឌឿង | stilt house with a hipped lower roof and a raised gable (ឌឿង) on top | `models/rong-deung-v3.glb` | `blend/rong-deung-v3.blend` |

The number in each file name is the model's version. More views are in `previews/`.

## ផ្ទះរោងឌឿង: what the model contains

All sizes come from a measured survey of a real house (1:50 drawings, see Sources). Metres; ground = 0.

- **Frame.** 15 posts of 15 × 15 cm on a 5 × 3 grid. Bays: 2.20, 2.55, 2.55, 2.20 m along the house (9.50 m),
  2.75, 2.75 m across (5.50 m). Footings sit 0.4 m below the ground.
- **Floor** at +2.10 m. Crossbeams clamp each post line on both faces, with long beams, joists and floorboards
  on top, and a skirt board round the edge.
- **Walls.** Vertical boards 200 × 12 mm on the outside of the posts, with 35 mm battens over the joints. The
  walls run from the floor to the wall plate.
- **Openings.**
  - Doors: 1.0 × 2.1 m, one at each end.
  - Large windows: 0.8 × 1.1 m. Small windows: 0.5 × 0.6 m.
  - Sill height is 0.45 m. Each opening is placed where the survey elevations show it.
- **Stair.** At the west end: 9 steps, 1.2 m wide, a 2.0 m run, and handrails 0.95 m high. It has a lean-to
  roof on struts.
- **Roof.**
  - Shape: a hipped lower roof, with the raised gable (ឌឿង) rising from it to the ridge at +7.15 m.
  - Overhangs past the post lines: 1.19 m at the ends, 0.76 m at the sides.
  - Gable base: the roof plan puts it at ±2.50 × ±1.34 m.
  - Tiles: clay-tile courses, with half-round caps on the ridge and the hips.
- **Ornaments.** Curled hooks at the eave corners and at the base of each gable. A spike on each gable apex. A
  carved panel on each gable face, and a fan ornament at the middle of the ridge. These are simplified shapes
  drawn for this model, not copied from any source.

Estimated, not measured: the roof slope (0.82), read from the end elevation, where the eave tips are at about
4.3 m. With this slope the gable base comes out at 6.05 m; the drawings give 6.15 m.

## How it was made

- `build/house.py` builds the whole house from code; the measured dimensions are constants at the top.
  - Run it with Blender's Python module (`bpy` 5.3).
  - It also runs as a scene on the KOMSAN Blender worker on RunPod. It builds the scene; the worker renders it.
- **Textures** are procedural and drawn by code: wood grain, clay tiles, soil, concrete. The GLB carries flat
  colours instead, because glTF cannot store Blender's procedural textures.
- `build/turn_cut.py` joins turntable clips and adds the house's name.

Rebuild:

```bash
python -I build/house.py blend/rong-deung-v3.blend
```

```bash
python -I build/house.py models/rong-deung-v3.glb
```

Render the views on the Blender worker: `{"scene_url": <house.py>, "scene_args": {"views": ["SW", "NE", "under",
"W", "S", "N", "E"]}, "samples": 128, "res_x": 1920, "res_y": 1080, "frame_start": 1, "frame_end": 7}`.
For a 10-second turntable, use `{"views": ["orbit"], "frames": 240}`.

## Sources

Used only to understand and measure the houses. None of their drawings, photos or text is in this repository,
and nothing from them is used as texture.

- **Measured survey drawings.** Institute of Technology of Cambodia, Department of Architectural Engineering,
  Atelier 1, 2023–2024: the survey of a ផ្ទះរោងឌឿង by group 3 (I2-GAR-A2). The materials and member sizes come
  from the same survey.
- **House types.** A student report on Khmer house types (Norton University).
- **Context and reference photos.** Hok Sokol, "ផ្ទះបុរាណខ្មែរ", *Khmer Renaissance*, chapter 3, yosothor.org
  (© Yosothor.org, all rights reserved).
