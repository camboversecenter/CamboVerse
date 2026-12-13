# CamboVerse Kun Khmer: the basic moves in 3D, for learning

Learning clips of Kun Khmer (គុនខ្មែរ). A plain mannequin shows each basic move (មេគុន) first slowly, then at full speed,
from the side and from the front. A see-through partner stands opposite, and a small light shows where each strike
lands. Right fist and foot are red, left ones are blue. Each move is labelled with its Khmer name, an English line,
and the book page it comes from.

> ⚠️ **Draft.** The poses are our reading of the book's text and photo sequences, built by code in Blender with AI
> assistance. **No Kun Khmer teacher has reviewed them yet.** The move names were read from the book and checked by
> the CamboVerse Center (two corrected: រង្វង់ and ដាល់ភ្ញច់). The figure is a generic mannequin, not a real person.

![The 8 parts of the punches clip](previews/kun-punches-v1_sheet.jpg)

## Kun Khmer, Bokator and army combat
Kun Khmer is the ring sport: punches, elbows, knees and kicks, with rules, fought to live music. Bokator (ល្បុក្កតោ) is
the older battlefield art, with animal stances, throws and weapons. The Royal Cambodian Armed Forces' manual mixes
both for soldiers. All three share the same basic moves, so the clips start from the manual's chapter 2.

## Clip 1: មេគុនដាល់, the basic punches (v1, 48 s)
Move list with times: [`moves.json`](./moves.json). The video itself is not in the repository (the repository ignores
`.mp4` files); rebuild it with the scripts below.

| # | Khmer | What it is | Book |
|---|---|---|---|
| 1 | ជំហរបក្សីចាំក្រុង | the guard: right foot and right hand forward, left behind | stance 10, p.14 |
| 2 | កណ្ដាប់ដៃសរជ័យ | straight punch with the front hand, to the chin | punch 9, p.18 |
| 3 | កណ្ដាប់ដៃវាយរង្វង់ព្រះច័ន្ទ | circling punch (hook): step in, hit the side of the face | punch 10, p.18 |
| 4 | កណ្ដាប់ដៃដំរីថ្វាយផ្កា | rising punch to the chin | punch 11, p.19 |
| 5 | កណ្ដាប់ដៃរួម | both fists together, straight to the face | punch 1, p.15 |
| 6 | ដាល់ភ្ញច់ | the fist swings from above down onto the face | punch 2, p.15 |
| 7 | ញាត់សើយ | both fists together, rising into the chin | punch 3, p.16 |
| 8 | ញាត់ខ្វែង | crossed fists, straight at the chin and the throat | punch 4, p.16 |

Not in this clip yet: the book's jumping and kneeling punches (5–8). Next sets in the book: elbows (មេគុនកែងដៃ),
kicks (មេគុនជើង), knees (មេគុនជង្គង់), blocks (មេគុនការពារ).

**Our choices (not in the book):** the punch hand for moves 2–4 and 6 is the front (right) hand; the speeds; how far
the step in goes; where the partner stands; the elbow angles. These are the first things a teacher should check.

## Source
- «ក្បាច់គុនកងយោធពលខេមរភូមិន្ទ», the Royal Cambodian Armed Forces' martial-arts manual (142 pages; the PDF is dated 2019), chapter 2.
  **Cited, not copied:** no photo, drawing or passage from it is in this folder; only the move names, a few words each.

## How it was made
- `build/kun.py` builds the scene for Blender (bpy 5.3) and for the KOMSAN Blender worker on RunPod. No armature: its
  own IK places every body part on every frame. Each move is a short list of key poses (`MOVES`), each pose given as
  pelvis, turn, lean, foot and fist positions and elbow and knee directions.
  `SCENE_ARGS`: `{"cam": "side" | "front", "moves": [...], "pick": [times]}` (`pick` renders single moments for checks).
- `build/kun_cut.py` puts the two views side by side and adds the labels (Noto Sans Khmer + Inter).
- Render: each view 960 × 1080, 30 fps, 64 samples, frames 1–1452. `kun.py` prints the timeline (`KUNINFO` line),
  saved as `build/kun-punches-v1.info.json`, which `kun_cut.py` uses for the labels.

```bash
python3 build/kun_cut.py kun-punches-v1.mp4 <fonts dir> build/kun-punches-v1.info.json side.mp4 front.mp4
```

## Licences
Renders, video and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)),
credit `"CamboVerse Kun Khmer — CamboVerse Center (CC BY 4.0)"`. Scripts: **Apache-2.0** ([../LICENSE](../LICENSE)).

## Help wanted
A Kun Khmer teacher's corrections are the most useful contribution: which hand, how deep the step, the angle of the
elbow, what the book means where it is short. Open an issue against a move in `moves.json`.
