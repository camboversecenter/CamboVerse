# 01 — The bride: «ស្បៃភួយ» sbai phuoy + «សម្លុយ» samloy (draft v2)

The bride's half of the «ព្រះថោងតោងស្បៃ» Preah Thong Taong Sbai ensemble, the wedding "Grand Attire"
(MoCFA 2026, pp. 20–25, 33–34): a gold **sbai phuoy** over the **left** shoulder with its end falling down the back, a
fitted top, a gold **sarabap samloy** (tube skirt), a gold belt, the bridal jewellery, and an updo with a gold fan of
hairpins. This ensemble has **no chang kben** (p. 21).

> ⚠️ **Draft v2.** An interpretive model authored in Blender by code, with AI assistance, from the Ministry booklet
> alone. Not a scan, not an official pattern. The figure is a generic mannequin, not a real person.

![Front](./previews/v2/full_000.jpg)
![Each piece on its own](./previews/v2/assets.jpg)
![Close-ups](./previews/v2/closeups.jpg)

**What changed in v2.** The sbai is now worn the way a dresser puts it on: one 240 cm length, folded lengthwise so both
bordered edges show (22 cm wide), wrapped once round the waist, taken up across the front to the left shoulder, over
the shoulder, and its end falls straight down the back. It is the same width all along, and its folds come from a cloth
simulation (`build/wear_sim.py`). The sbai's own design (pattern, borders, fringe) is in [`sbai/`](./sbai/). The small
"waist fan" is removed. The lining is a dull silver. v1 files are kept below for comparison.

Video: [`previews/v2/blender_vs_ai.mp4`](./previews/v2/blender_vs_ai.mp4), the 3D model turning (left) and an AI video made
from it (right): a photoreal still from the first frame, animated to follow the 3D motion. The AI bride is a made-up person.

## Files
| Path | What |
|---|---|
| `models/bride-sbai-phuoy-samloy-v2-normal.glb` | **v2** web tier: 46,962 triangles, 3.4 MB, 512 px textures |
| `models/bride-sbai-phuoy-samloy-v2-ultra.glb` | **v2** detail tier: 119,070 triangles, 10.4 MB, 1024 px textures |
| `models/bride-sbai-phuoy-samloy-v2.stats.json` | the v2 numbers, as exported |
| `models/bride-sbai-phuoy-samloy-v1-normal.glb` | web tier: 46,892 triangles, 2.7 MB, 512 px textures |
| `models/bride-sbai-phuoy-samloy-v1-ultra.glb` | detail tier: 117,592 triangles, 7.7 MB, 1024 px textures |
| `models/bride-sbai-phuoy-samloy-v1.stats.json` | the numbers above, as exported |
| `attire.json` | every piece: Khmer name, source page, object name in the model, how certain it is, prompt wording |
| `SPEC.md` | what the booklet says, what we assumed, and 13 questions for a tailor |
| `textures/` | fabric tiles drawn by code: gold sarabap; sbai and top with the «ចាក់ចន្ទ» lattice and «ផ្កាចន្ទ» flower |
| `previews/v2/` | v2 renders: front, three-quarter, back, sbai and shoulder close-ups, each piece on its own, the video |
| `previews/` | v1 renders: eight angles and close-ups |
| `build/` | the scripts that rebuild all of the above |
| `sbai/` | the sbai phuoy on its own: GLB, full-length textures, previews, scripts ([README](./sbai/README.md)) |

Each piece is its own object in the GLB (`KA3D_sbai_phuoy`, `KA3D_samloy`, `KA3D_belt`, …), so a viewer can
highlight or hide one piece. The figure stands still, arms slightly away from the body; it has no skeleton yet.

## Checked against the Ministry booklet
| Point (MoCFA 2026) | Model |
|---|---|
| Sbai over the LEFT shoulder (pp. 18, 20, 25) | ✅ |
| Its end falls down her back (p. 20) and hangs free, so the groom can hold it | ✅ to about the knee |
| Samloy tube skirt, not chang kben (pp. 21, 25) | ✅ |
| Sbai phuoy: thick, rectangular, gold, bead embroidery (pp. 25, 33) | ✅ shape and colour; beads are a texture |
| Krola kom motifs: phka chan in chak chan (p. 34) | ✅ drawn from the description |
| Sampot samloy sarabap, gold (p. 33) | ✅ |
| Gold belt (p. 21) | ✅ |
| Three or more khsae chheang chains, pendant necklace, earrings, bangles, anklets, updo with hairpins (p. 21) | ✅ present, shapes simplified |
| Right shoulder bare, as in the booklet's photos (pp. 21, 23, 25, 33) | ✅ |

## Known differences and rough parts
- **Sbai on the shoulder:** v2 keeps the folded 22 cm band over the shoulder. In the booklet's photos (pp. 21, 25) the
  sbai opens wide there like a short cape over the upper arm, with a fringed edge in front. Still to decide.
- **Sbai across the chest:** in the booklet's photos the sbai seems to cover more of the bust. Here it is a band on the
  left and the patterned top covers the rest. Whether sbai and top are one sewn piece is the first tailor question.
- **Jewellery:** bead strings and plain rings stand in for the cast motifs the booklet names (twisted cord, betel
  flower, floral, ant nest). No finger rings yet.
- **Front pleats:** present, but coarse. (The v1 waist fan is removed in v2.)
- **Fabric colour:** more yellow and uniform than real sarabap.
- **Face and hands:** generic; eyes are simple spheres, no eyebrows. The face is not the point of this model.
- **Measurements:** all estimates (see `SPEC.md` §3). The booklet gives none.
- **Rings and footwear:** none; the figure is barefoot with anklets.

## Rebuild
Needs Python 3.13 with `bpy==5.3.0`, `numpy`, `Pillow`, and the MPFB2 add-on 2.0.18 installed into that Blender
(free; see [../REFERENCES.md](../REFERENCES.md)).
```bash
python build/texgen.py textures
```
```bash
SCENE_ARGS='{"tex":"textures","save_blend":"bride.blend"}' python build/bride.py
```
```bash
python build/export_tiers.py bride.blend models bride-sbai-phuoy-samloy-v1
```
(The scripts in `build/` are the v2 versions; v1's are in this folder's git history.)
Then v2 puts the sbai on with a cloth simulation (the sbai textures come from `sbai/build/sbai_tex.py`):
```bash
python sbai/build/sbai_tex.py sbai_tex
```
```bash
SCENE_ARGS='{"blend":"bride.blend","tex":"sbai_tex","save_blend":"bride_v2.blend","frames":80,"fold_w":0.22,"cloth":{"hold":0.85,"hold_back":0.7,"pin_k":4}}' python build/wear_sim.py
```
```bash
python build/export_tiers.py bride_v2.blend models bride-sbai-phuoy-samloy-v2
```
`build/asset_shots.py <blend> <out_dir>` renders each piece on its own. `build/turnaround.py` sets up the studio and camera for the preview renders (`SCENE_ARGS`: `blend`, `angle`, `shot`).

## Reuse and credit
CC BY 4.0. Credit: `"CamboVerse Attire — CamboVerse Center (CC BY 4.0)"`. Body mesh: MakeHuman, CC0-1.0
(`models/LICENSE-BODY.md`). When you publish a picture made from this model, say that it is a draft interpretation
and name the source of the dress: Ministry of Culture and Fine Arts, *Traditional Khmer Wedding* (2026).

## Help wanted
If you are a Khmer tailor, a wedding-costume shop or a textile specialist: the questions in `SPEC.md` §4 are what
this model most needs. Corrections are welcome as issues or pull requests.
