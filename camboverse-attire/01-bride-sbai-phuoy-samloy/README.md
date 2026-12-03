# 01 — The bride: «ស្បៃភួយ» sbai phuoy + «សម្លុយ» samloy (draft v1)

The bride's half of the «ព្រះថោងតោងស្បៃ» Preah Thong Taong Sbai ensemble, the wedding "Grand Attire"
(MoCFA 2026, pp. 20–25, 33–34): a gold **sbai phuoy** over the **left** shoulder with its end falling down the back, a
fitted top, a gold **sarabap samloy** (tube skirt), a gold belt, the bridal jewellery, and an updo with a gold fan of
hairpins. This ensemble has **no chang kben** (p. 21).

> ⚠️ **Draft v1.** An interpretive model authored in Blender by code, with AI assistance, from the Ministry booklet
> alone. Not a scan, not an official pattern. The figure is a generic mannequin, not a real person.

![Turnaround](./previews/turnaround.jpg)
![Close-ups](./previews/closeups.jpg)

## Files
| Path | What |
|---|---|
| `models/bride-sbai-phuoy-samloy-v1-normal.glb` | web tier: 46,892 triangles, 2.7 MB, 512 px textures |
| `models/bride-sbai-phuoy-samloy-v1-ultra.glb` | detail tier: 117,592 triangles, 7.7 MB, 1024 px textures |
| `models/bride-sbai-phuoy-samloy-v1.stats.json` | the numbers above, as exported |
| `attire.json` | every piece: Khmer name, source page, object name in the model, how certain it is, prompt wording |
| `SPEC.md` | what the booklet says, what we assumed, and 13 questions for a tailor |
| `textures/` | fabric tiles drawn by code: gold sarabap; sbai and top with the «ចាក់ចន្ទ» lattice and «ផ្កាចន្ទ» flower |
| `previews/` | renders of the model: eight angles and close-ups |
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
- **Drape:** the sbai is stiff and its edge lifts at the shoulder; in the booklet it lies soft and gathered. It was
  placed by geometry, not by a cloth simulation.
- **Sbai across the chest:** in the booklet's photos the sbai seems to cover more of the bust. Here it is a band on the
  left and the patterned top covers the rest. Whether sbai and top are one sewn piece is the first tailor question.
- **Jewellery:** bead strings and plain rings stand in for the cast motifs the booklet names (twisted cord, betel
  flower, floral, ant nest). No finger rings yet.
- **Waist fan and front pleats:** present, but coarse.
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
`build/turnaround.py` sets up the studio and camera for the preview renders (`SCENE_ARGS`: `blend`, `angle`, `shot`).

## Reuse and credit
CC BY 4.0. Credit: `"CamboVerse Attire — CamboVerse Center (CC BY 4.0)"`. Body mesh: MakeHuman, CC0-1.0
(`models/LICENSE-BODY.md`). When you publish a picture made from this model, say that it is a draft interpretation
and name the source of the dress: Ministry of Culture and Fine Arts, *Traditional Khmer Wedding* (2026).

## Help wanted
If you are a Khmer tailor, a wedding-costume shop or a textile specialist: the questions in `SPEC.md` §4 are what
this model most needs. Corrections are welcome as issues or pull requests.
