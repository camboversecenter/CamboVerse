# «ស្បៃភួយ» Sbai phuoy — the bride's sbai on its own (v1)

The gold sbai phuoy of the «ព្រះថោងតោងស្បៃ» Preah Thong Taong Sbai ensemble, as a separate 3D asset: one long
rectangle of thick, lined, bead-embroidered cloth with a gold fringe at both ends.

> ⚠️ **Draft.** The design is drawn by code from the **words** of the Ministry of Culture and Fine Arts booklet
> «Traditional Khmer Wedding» (MoCFA 2026, pp. 25, 33–34). No photo from the booklet is used as a texture or in any
> file here. The size (40 × 240 cm) is an estimate until a real sbai is measured.

![Laid flat](./previews/flat_top.jpg)
![Hung over a rod](./previews/rod_three_q.jpg)

## Files
| Path | What |
|---|---|
| `models/sbai-phuoy-v1.glb` | the sbai laid flat: cloth (`KA3D_sbai_phuoy`), lining, fringe (`KA3D_sbai_fringe`); textures embedded |
| `textures/sbaiF_col.png` | colour, the whole sbai in one image: 40 cm across (u) × 240 cm along (v), 1024 × 6144 px |
| `textures/sbaiF_orm.png` | packed: R occlusion, G roughness, B metallic |
| `textures/sbaiF_nrm.png` | normal map (raised bead embroidery) |
| `previews/` | renders: flat from above, the fringed end, hung over a rod (front and three-quarter) |
| `build/sbai_tex.py` | draws the three textures (`python3 sbai_tex.py <out_dir>`, needs numpy and Pillow) |
| `build/sbai_object.py` | builds the object in Blender and exports the GLB (settings in `SCENE_ARGS`, see its header) |

## Design, from the booklet's words
| MoCFA 2026 | Asset |
|---|---|
| "rectangular and elongated … thick fabric … generally gold or red" (p. 33) | gold, 40 × 240 cm, 3 mm, lined |
| "exquisite bead embroidery" (p. 25) | beads in the texture and the normal map |
| Krola kom: «ផ្កាចន្ទ» phka chan flowers in the «ចាក់ចន្ទ» chak chan lattice (p. 34) | a 45° lattice with a flower in every cell |
| "leaves, flowers and scroll motifs" (p. 34) | scroll-and-leaf bands along both long edges |
| fringe at the end | gold fringe, 4 cm, both ends |

## How it is worn (work in progress)
On the bride the sbai is folded lengthwise so both bordered edges show (22 cm wide), wrapped once round the waist,
taken up across the front, over the **left** shoulder, and its end falls straight down the back. The worn version
is being checked with a cloth simulation and is not in this folder yet; the bride model in `../models/` still has
the older v1 draping.

Licence: as for the rest of this folder (see `../README.md` and `../../DPG.md`).
