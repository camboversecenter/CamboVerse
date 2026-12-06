# The groom (draft v2)

The Ministry of Culture and Fine Arts booklet *Traditional Khmer Wedding* (MoCFA 2026, "Traditional Khmer Groom's
Attire", pp. 26–28) shows the groom in three outfits. This folder has each one as a 3D figure, built only from what
the booklet says and shows.

> ⚠️ **Draft, booklet only.** No booklet photo is bundled, traced, or used as a texture. Colours were measured from
> its photos and are used as numbers only; every pattern is drawn by code (`build/groom_tex.py`). The booklet gives no
> sizes; the main heights were measured on its photos as fractions of the groom's height (below), the rest are estimates.

![The groom's three outfits](./previews/groom_three_outfits.jpg)

| Outfit | MoCFA 2026 | The model | File |
|---|---|---|---|
| **Chang kben + av kot kar** | p. 26: "The groom traditionally wears a *Chang Kben* skirt in a colour coordinated with the bride's attire, most commonly gold"; p. 28: a high-collared tunic (*av kar kot*) | pale champagne-gold tunic with a standing collar, buttoned down the front, flap pockets on the chest and below the belt, to the upper thigh; orange-gold chang kben, full in the leg, gathered at mid-calf; dark socks, black shoes (as the photos show) | `models/groom-kben-v2.glb` |
| **Samloy + av kot kar** | p. 27: "a *Samloy* skirt made of *Lboeuk*, *Sarabap*, or *Pha Muong* silk, typically in gold, deep red, or a combination of red tones, particularly for the *Sompeas Phtim* ceremony" | the same tunic in silver-grey, longer and slimmer; a rust-orange ikat samloy to the ankle with a gold border near the hem and a fold down the front | `models/groom-samloy-v2.glb` |
| **Av phay over a sarabap shirt** (Grand Attire, *Preah Thong Toang Sbai*) | p. 28: "a *Sarabap* shirt or a high-collared tunic (*av kar kot*), with *Av Phay* worn over it, known in royal terminology as *Preah Phousa Phay*"; p. 20: "a splendid outer ceremonial robe (*av phay*) decorated with intricate beadwork" | a deep-red sarabap shirt; the av phay: gold brocade with a brown diamond lattice, open down the front, to the lower shin, wide sleeves, a wide creamy-gold embroidered border along the front edges, round the neck and at the hem; a gold-brown samloy; hands joined at the belly, at the robe's front edges | `models/groom-phay-v2.glb` |

All three wear the decorative belt (*khsae khem khat*) and the pendant necklace (*khsae kor bantaung chi*) that p. 28
names: a narrow gold band with a round buckle, and a large lozenge-shaped gold pendant on a chain.

### Heights measured on the booklet's photos (fractions of his height)
| Point | Pages | Height |
|---|---|---|
| Belt centre | pp. 26–27 | 0.61 |
| Tunic hem | pp. 26–27 | 0.455 |
| Chang kben cuff | p. 26 | 0.19 |

### Changes in v2
- The belt is raised from 0.54 to 0.61 of his height, as on pp. 26–27 (v1 had it about 12 cm too low).
- The tunic hem and the chang kben cuff follow the measured heights.
- Av phay: the robe now covers the higher belt at the back; samloy: its top stays hidden under the tunic.

## Previews
`previews/groom-<outfit>_full_0.jpg` (front), `_full_35.jpg` (three-quarter), `_full_160.jpg` (back),
`_chest_0.jpg` (close-up), `_sheet.jpg` (all four). `<outfit>` is `kben`, `samloy` or `phay`.

## Open questions (for a costume specialist)
1. How the chang kben is really wrapped and tucked between the legs; here it reads as full trousers.
2. The av phay: its length, the width of its sleeves and border, and how it hangs. The booklet's falls looser, like
   heavy cloth; ours still follows the arms (a cloth simulation would help).
3. Feet in the Grand Attire: the booklet does not show them; the model keeps the black shoes of pp. 26–27.
4. The patterns: the ikat and the brocade are our own simple drawings in the booklet's colours, not real weaves.
5. The face and hair are plain placeholders.

## Rebuild
Needs Blender 5.x as a Python module (`bpy`), numpy, Pillow, and the MPFB2 add-on (CC0 MakeHuman body). Uses
`bride.py` and `body.py` from `../01-bride-sbai-phuoy-samloy/build/`.
```
python3 build/groom_tex.py textures                       # draws the four cloth textures
SCENE_ARGS='{"outfit":"kben","save_blend":"groom-kben.blend"}' python build/groom.py
SCENE_ARGS='{"outfit":"samloy","save_blend":"groom-samloy.blend"}' python build/groom.py
SCENE_ARGS='{"outfit":"phay","arm":48,"swing":-5,"elbow":22,"elbow_in":20,"save_blend":"groom-phay.blend"}' python build/groom.py
python build/glb_export.py groom-phay.blend groom-phay.glb
```
Renders: `../01-bride-sbai-phuoy-samloy/build/turnaround.py` with `"bg": [0.74, 0.60, 0.39]` and `"exposure": -0.6`.

Licence: as for the rest of CamboVerse Attire (see `../README.md` and `../DPG.md`).
