# The seven types of sbai (draft v2)

The Ministry of Culture and Fine Arts booklet *Traditional Khmer Wedding* (MoCFA 2026, pp. 32–33) lists seven types of
sbai, "distinguished by their fabric, shape and manner of being worn". This folder has each one as a 3D asset, plus
renders of it worn on the CamboVerse figure.

> ⚠️ **Draft, booklet only.** The design of every sbai follows the booklet: its words and what its photos show
> (colour, plain or patterned, net or not, fringe or not). The booklet is the official reference; videos and other
> photos are derivative and are **not** used for the design. No booklet photo is bundled, traced, or used as a texture:
> every texture is drawn by code. The booklet gives no sizes, so all sizes are estimates.

| Sbai | MoCFA 2026 (pp. 32–33) | The asset | Model |
|---|---|---|---|
| **khviel** (sbai viel) | Royal Ballet and *Lakhon khol*; "its color varies depending on the character" | gold, densely embroidered gold on gold (flowers and fine scrolls), gold edges | `models/sbai-khviel-v2.glb` |
| **chhiang** | formerly Royal Ballet, *Lakhon khol*, weddings; now classical dance | a dark bead net (diamond lattice) on gold, gold edge bands | `models/sbai-chhiang-v1.glb` |
| **tat** | "a gold or silver fabric, often imported"; royal family and principal dancers | smooth pale champagne-gold lamé, no pattern, no fringe; orange-red reverse, as the photo shows at the back of the shoulder | `models/sbai-tat-v2.glb` |
| **thom** (sbai chrok ka, sbai phluoh) | classical dance, female characters, notably the *yakshini* | a broad gold cape with one thick dark-maroon net line, a narrow gold collar, a medallion at the front, gold edges; covers **both** shoulders and spreads wide over them, comes to a V at the waist; a plain yellow-gold panel hangs at her left side to mid-shin | `models/sbai-thom-v9.glb` (the cape as shaped on the figure) |
| **chib phli** | "fine and decorated with small pleats"; children of officials, servants, musicians | gold satin with pleats (about 2–3 cm) along its length | `models/sbai-chib-phli-v2.glb` |
| **phuoy** | "rectangular and elongated … thick fabric … generally gold or red"; weddings only | see [`../01-bride-sbai-phuoy-samloy/sbai/`](../01-bride-sbai-phuoy-samloy/sbai/) | — |
| **leat** | "fine, long, and generally undecorated"; women of all classes | plain gold-yellow silk with a self-coloured edge | `models/sbai-leat-v1.glb` |

The version numbers differ because khviel, tat, chib phli and thom were corrected to follow the booklet more strictly
(an earlier draft took details from other sources: a fringe and crinkle on the tat, a red end panel and fringe on the
thom). Draft v2 made the thom broader and closer to the booklet (v4 → v9). The earlier versions are not published
(the thom v4 model is in the git history).

![The seven sbai, each with the samloy the booklet shows with it](./previews/v2_seven_front.jpg)

## Each sbai with its own samloy (draft v2)
In the booklet each sbai is photographed with a different samloy, wrapped, not a straight tube. Draft v2 dresses the
figure that way: `previews/v2_<type>_front.jpg`, left to right khviel, chhiang, tat, thom, chib phli, phuoy, leat.
- **Colour:** each samloy takes the colour measured from the booklet photo (used as a number only, never as an image):

  | With | Samloy colour (sRGB 0–1) |
  |---|---|
  | khviel | 0.31, 0.13, 0.11 (reddish brown) |
  | chhiang | 0.39, 0.27, 0.11 (brown) |
  | tat | 0.48, 0.52, 0.24 (olive green) |
  | thom | 0.23, 0.15, 0.13 (dark brown) |
  | chib phli | 0.46, 0.15, 0.06 (rust) |
  | phuoy | 0.39, 0.22, 0.11 (orange brown) |
  | leat | 0.24, 0.13, 0.14 (dark plum brown) |

  The woven pattern keeps its light and dark; only the hue changes (`build/demo_style.py`).
- **Wrapped:** soft diagonal folds running down to the front pleats, and the spare cloth as a short tail at her
  **left** hip (`build/samloy_wrap.py wrap`).
- **Chib phli:** worn with *sampot chong kben*, the cloth taken between the legs, so it reads as full trousers
  gathered on the shin, as the booklet photo shows (`build/samloy_wrap.py chong_kben`).

The figure's bodice is the same under all seven; the booklet shows small differences there that are not modelled yet.

## How each is worn
- **khviel, chhiang, tat, chib phli, leat:** as the phuoy: one width (22 cm folded), across the front, over the
  **left** shoulder, the end down the back (cloth simulation, `../01-bride-sbai-phuoy-samloy/build/wear_sim.py`).
- **thom:** one piece put on over the head (sbai chrok ka): it sits on both shoulders, a V in front tucked under the
  belt, a wide panel behind, a plain panel at the left side (`build/wear_thom2.py`).

## Previews
`previews/<type>_rod.jpg` (on its own, over a rod), `<type>_worn_full_0.jpg` (front), `<type>_worn_sbai_0.jpg`
(close-up), `<type>_worn_back_160.jpg` (back). Thom: `thom-v9_cape_back.jpg` (v9, on its own); `thom_cape_back.jpg` and `thom_worn_*.jpg` show the narrower v4.
The figure in the worn renders still wears the bride's gold samloy; in the booklet each sbai is shown with a different
samloy.

## Open questions (for a costume specialist)
1. Sizes of every type (all estimated at 40 × 240 cm, the thom cape about 50 cm across the shoulders).
2. How each samloy is really tied (the wrap tail, the chong kben) — our reading of the photos only.
3. **Thom, the back:** the booklet shows only the front. The back here hangs to mid-shin, the same level as the side
   panel the booklet shows. How is it really cut, and how long is it?
4. Thom: is it one sewn piece with a neck opening (as modelled), or a cloth draped and pinned?
5. Tat: is the orange-red at the back of the shoulder the reverse of the tat, or another cloth?
6. Still rough: the samloy folds are faint, and the thom's shoulder corners still come to a point.

## Rebuild
Needs Blender 5.x as a Python module (`bpy`), numpy and Pillow, plus `bride.py` from `../01-bride-sbai-phuoy-samloy/build/`.
```
python3 build/sbai7_tex.py <type> <tex_dir>                 # draws sbaiF_col / _orm / _nrm.png
SCENE_ARGS='{"type":"<type>","tex":"<tex_dir>","pose":"rod","view":"three_q","export_glb":"out.glb"}' python build/sbai7_object.py
SCENE_ARGS='{"blend":"<bride.blend>","tex_out":"<dir>","save_blend":"thom.blend","frames":80,"hw":0.21,"widen":1.25,"thick":0.004,"cloth":{"hold":0.5,"hold_front":1.0,"pin_k":4,"mass":0.3}}' python build/wear_thom2.py
python build/thom_asset.py thom.blend sbai-thom.glb cape.png
python build/samloy_wrap.py <worn.blend> <out.blend> wrap|chong_kben   # run with Blender's Python (bpy)
python build/demo_style.py <in.blend> <out.blend> 0.48,0.52,0.24        # samloy colour, sRGB 0-1
```
For the other five worn: `wear_sim.py` with `"tex"` = the type's texture folder, `"fringe": false`, and the type's
`"lining"`, `"thick"` and `"cloth"` mass (khviel 0.004 / 0.25, chhiang 0.005 / 0.3, tat 0.002 / 0.15,
chib phli 0.002 / 0.15, leat 0.0015 / 0.12).

Licence: as for the rest of CamboVerse Attire (see `../README.md` and `../DPG.md`).
