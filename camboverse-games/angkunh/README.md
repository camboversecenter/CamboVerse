# អង្គញ់ Angkunh: the seed, the field and the six levels in 3D

A traditional Khmer seed-throwing game, played with large flat seeds (កោយ). One side plants its seeds in the ground;
the other side knocks them down from a line 3–4 m away, level by level. These files are for AI reference and as
game assets.

**Source:** «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Commission des Mœurs et Coutumes du Cambodge,
Institut Bouddhique, Phnom Penh 1964, chapter 10 (book pp.34–43). The owner confirmed this official book as the
reference. Full rules, Khmer and English, with book pages: [`rules.md`](./rules.md). The book is used to understand the
game only. No scan or illustration from it is in this repository.

![All the renders](previews/angkunh_sheet.jpg)

## Files (`glb/`)

| File | What it is |
|---|---|
| `angkunh_seed.glb` | one seed (កោយ), 5.0 × 4.6 × 1.6 cm |
| `angkunh_field_5.glb` | the field with 5 planted seeds (កោយដាំ) in their holes (រន្ធ), the line (ទី) at 3.5 m, the 5 throwing seeds (កោយបោះ) |
| `angkunh_field_3.glb` | the same with 3 seeds a side |
| `angkunh_pose_1_baoh.glb` | ថ្នាក់ទី ១ បោះ · throw from the line (p.35–36) |
| `angkunh_pose_2_si_kaol.glb` | ថ្នាក់ទី ២ ស៊ីគោល · kneel, flick the seed off the top of the knee (p.36–37) |
| `angkunh_pose_3_si_paret.glb` | ថ្នាក់ទី ៣ ស៊ីប៉ារេត · flick the seed along the ground (p.38) |
| `angkunh_pose_4_trakong.glb` | ថ្នាក់ទី ៤ ត្រកង · roll the seed on its rim like a wheel (p.38–39) |
| `angkunh_pose_5_chak_khtek.glb` | ថ្នាក់ទី ៥ ចាក់ខ្ទែក · the seed on top of the foot, flicked with the toes (p.39–40) |
| `angkunh_pose_6_jos.glb` | ជោះ · the penalty: a seed on the loser's knee, tapped by a second seed (ជោះបាយក្រដាក់, p.40–41) |

Level 6 (បោះជោះ, the final throw) is the same movement as level 1, so it uses the level 1 pose.

**Units and axes:** metres, Blender Z-up (the GLB export turns it to glTF Y-up). The planted seeds are at the origin;
the line is at +3.5 m.

## What is ours, not the book's
- **The seed's size and shape:** book pages 32–33 are missing from our scan. We used the common large flat round seed.
- **The spacing of the planted seeds:** 17 cm. The book gives the "flying crow" shape but no distance.
- **The figure:** the plain mannequin from the Kun Khmer clips. It is posed but not rigged and not animated, with no
  face and no Khmer dress.
- **The poses:** our reading of the book's text. No player has checked them yet.

## Rebuild
`build/ak.py` builds everything with Blender (bpy). It is our own code.

```
python ak.py -- <out_dir> all       # glb | renders | all
```
