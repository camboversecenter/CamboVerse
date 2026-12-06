# 01 — «របាំគោះត្រឡោក» Robam Kous Trolaok, the coconut-shell dance (draft v1)

A Khmer folk dance from Romeas Haek district, Svay Rieng province, danced by couples at weddings and celebrations.
Each dancer holds two polished coconut-shell halves and strikes them together: in their own hands, then with the
partner's. This release is **the whole dance for one couple, 146 bars (about 4 min 37 s)**: two animated skeletons
with simple mannequin bodies, following the four parts of the handbook (book pp.16–65).

> ⚠️ **Draft v1. Interpretive, not the Ministry's official choreography.** Authored by code in Blender, with AI
> assistance, from the handbook alone; not motion capture, and no Khmer dance teacher has reviewed it yet.
> The figures are generic mannequins, not real people. **Silent:** the motion is timed in bars and beats.

![One frame from each of the 45 steps](./previews/kous-pair-v1-steps.jpg)

Video: [`previews/kous-pair-v1-preview.mp4`](./previews/kous-pair-v1-preview.mp4), the whole dance rendered from the
normal-tier GLB, silent, with the bar, beat and step shown at the top.

## Files
| Path | What |
|---|---|
| `models/kous-pair-v1-normal.glb` | web tier: 2 skeletons × 19 bones, 1,936 triangles, keys at 15 fps, 3.4 MB |
| `models/kous-pair-v1-ultra.glb` | detail tier: the same skeletons, 7,056 triangles, keys at 30 fps, 6.9 MB |
| `models/kous-pair-v1.stats.json` | the numbers above, bone list and bone lengths, as exported |
| `motion/kous-pair-v1-woman-joints.json.gz`, `…-man-joints.json.gz` | the raw motion: every joint of every frame (30 fps), from which the GLBs are built |
| `dance.json` | every step: Khmer term, book and scan page, bars, what the woman and the man do, how certain it is, the bar times |
| `SPEC.md` | our reading of the handbook part by part, the known gaps, 17 questions for a Khmer dance teacher |
| `previews/` | the silent video and the contact sheet above |
| `build/` | the scripts that rebuild the GLBs from `motion/`, check them, and render the previews |

## Using the GLB
- **One animation drives both dancers:** `robam_kous_trolaok`, 277 s. The skeletons are `KousWoman` and `KousMan`;
  each has a skinned mesh `KousWomanBody` / `KousManBody`.
- **Bones** use the VRM 1.0 humanoid names: `hips`, `spine`, `chest`, `neck`, `head`, and for each side
  `leftShoulder`, `leftUpperArm`, `leftLowerArm`, `leftHand`, `leftUpperLeg`, `leftLowerLeg`, `leftFoot` (and
  `right…`). Rest pose: T-pose. Bone translations are keyed as well as rotations, so the joint positions are exact;
  a retargeter that uses rotations only will keep the poses but may change the reach slightly.
- **Stage:** metres, glTF +Y up, the audience toward glTF +Z. The man starts at the origin; the woman's spot is 0.70 m
  in front of his. **The man is offstage in bars 1–12**: he stands still in the wing, 1.6 m to the audience's left,
and walks in during bar 13. Hide him until then if your stage has no wings.
- **The shells** are part of each body mesh and ride on the hand bones.
- **Timing:** frame 1 = 0 s. `dance.json` → `timing.bar_starts_s` gives the start of each of the 146 bars; to put the
  dance on a new recording, map its bar times onto these.
- **In Blender:** File → Import → glTF 2.0. Set the scene to 30 fps **before** importing, or the importer will
  stretch the animation to 24 fps.
- **In three.js:** `GLTFLoader`, then one `AnimationMixer` on the scene and `mixer.clipAction(gltf.animations[0]).play()`.

## Checked against the handbook
| Part (book pages) | Bars | What happens |
|---|---|---|
| «វគ្គទី ១» Part 1 (pp.16–35) | 1–46 | The woman kneels in the frog sit and strikes; the man enters in bar 13, jumps in, and strikes with her from behind. |
| «វគ្គទី ២» Part 2 (pp.36–45) | 47–75 | She rises; both stand, strike high and low, left and right, turn, hop, and advance. |
| «វគ្គទី ៣» Part 3 (pp.46–57) | 76–112 | Lunges with half turns, the lines part, the chain, the horse-riding step, chest-to-chest strikes with a hop. |
| «វគ្គទី ៤» Part 4 (pp.58–65) | 113–146 | Face to face; he walks around her lifting the knees; hops to the next partner; both leave, lifting the knees. |

Step by step in [`dance.json`](./dance.json) and [`SPEC.md`](./SPEC.md). Each step says whether it **follows the
book**, is **interpreted**, or has a **count that differs from the book** (for example book p.33: 14 strikes in the
book, 12 here).

## What is still rough
- **One couple stands in for a group dance** of 5–7 couples; the lines, arches and circles of the floor patterns
  (book pp.66–81) are not modelled, and strikes with a neighbour go to an unseen neighbour.
- Several counts differ from the book (listed in `SPEC.md` §10). The «ឌុប» double strike is a single strike.
- No fingers and no face. The shells do not turn to face each other.
- Some raises and strikes are very quick (the upper arm turns up to ~110° between two frames at 30 fps).
- The checks made for this release, and the four motion faults they found and fixed, are in `SPEC.md` §10.13.

Corrections from teachers and dancers are the most welcome contribution: open an issue or a pull request against a
step in `dance.json`.

## Rebuild
```bash
blender -b -P build/build_glb.py -- motion/kous-pair-v1-woman-joints.json.gz motion/kous-pair-v1-man-joints.json.gz models/kous-pair-v1
blender -b -P build/check_glb.py -- models/kous-pair-v1-ultra.glb motion/kous-pair-v1-woman-joints.json.gz motion/kous-pair-v1-man-joints.json.gz
```
`check_glb.py` re-imports a GLB and compares every bone with the joint data (expect 0.0000 m). The joint data come
from our key-pose choreography solver, which is not in this release.

## Licence
Motion, meshes, renders and data: CC BY 4.0, credit `"CamboVerse Dance — CamboVerse Center (CC BY 4.0)"`.
Scripts in `build/`: Apache-2.0. The handbook is © all rights reserved and is cited, not copied
(see [../REFERENCES.md](../REFERENCES.md)).
