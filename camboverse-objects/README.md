# CamboVerse Objects

Fifteen Khmer traditional household objects and fishing tools as open 3D models (GLB), built by code in Blender.
Draft: shapes are read from the owner's photos; sizes are estimates (the photos have no scale).

![All objects](previews/sheet.jpg)

| # | Khmer name | What it is | Model |
|---|---|---|---|
| 1 | លាយ | woven cone fish trap | `models/lop-v3.glb` |
| 2 | ទ្រូ | spindle fish trap: cone trap at the side, lid at the right end | `models/tru-v5.glb` |
| 3 | លាន់ | cylinder fish trap: lids at both ends, woven cone entrance at the side | `models/lon-v5.glb` |
| 4 | ទ្រូរង្វើល | tall upright trap | `models/lu-v3.glb` |
| 5 | អង្រុត | plunge basket | `models/angrut-v3.glb` |
| 6 | កន្ត្រងប្រហុក | prahok scoop-sieve: egg-shaped bag on a bundled handle | `models/kantrong-v5.glb` |
| 7 | ឈ្នាង | scoop fishing basket: straight front on a bar, no handles, deep pocket at the back | `models/chhneang-v9.glb` |
| 8 | បង្គី | open carrying basket: scoop shape, no front bar, two cord handles | `models/bangki-v9.glb` |
| 9 | កញ្ច្រែង | shallow oval basket | `models/kanchreng-v3.glb` |
| 10 | ចង្អេរ | large round flat tray | `models/chang-er-v3.glb` |
| 11 | ល្អី | deep round bowl basket | `models/lie-v3.glb` |
| 12 | ឆ្នាំងដី | clay pot with lid | `models/chhnang-v3.glb` |
| 13 | ត្បាល់កិនម្សៅ | stone flour mill | `models/tbal-v3.glb` |
| 14 | រហាត់អំបោះ | yarn reel | `models/rohat-v3.glb` |
| 15 | កាបោយ | coconut-shell ladle | `models/ladle-v3.glb` |

The number in each file name is the model's version. Three preview renders of each are in `previews/`.

Colour: the baskets are usually made from ដើមល្ពាក់ and are dyed to the owner's taste, so colour is not fixed; the
shape is what must be right.

## How it was made

- **Shapes.** The owner's photos were used only to read shapes and proportions: an outline (mask) of each photo,
  then the model's outline is rendered from the same view and the overlap is measured (fit tools in `build/`).
  The photos are private and are not in this repository; nothing from them is used as texture.
- **Textures.** All drawn by code (`build/obj_tex.py`): bamboo, rattan, flat strip, twill, clay, stone, wood,
  coconut shell, yarn, fibre.
- **Models.** `build/objects.py` builds every object from code: lathes, swept tubes, woven strips with over-under,
  rims and lashings. Each function's docstring records the measured proportions.

## Rebuild

Needs Python with `bpy` (Blender 5 as a module), numpy, Pillow; OpenCV for the fit tools.

```bash
python obj_tex.py tex/
```

```bash
python objects.py all tex/ out/ v1 --render --res 900
```

```bash
python sheet.py out/ v1 out/sheet.jpg
```

`objects.py` writes `out/blend/<name>_<tag>.blend`, `out/glb/<name>_<tag>.glb` and `out/renders/<name>_<tag>/`.
