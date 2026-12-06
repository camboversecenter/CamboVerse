# CamboVerse Dance — Khmer dances as open 3D motion

Open, animated 3D skeletons of Khmer dances, made step by step from a published description of each dance.
Each release is a **pair (or group) of rigged figures with the whole dance as one animation**, plus the step list with
the Khmer names, released as part of the CamboVerse **Digital Public Good** (see [DPG.md](./DPG.md)).

**The authority is the published handbook of each dance.** For Robam Kous Trolaok this is the handbook made by the
Department of Performing Arts of the Ministry of Culture and Fine Arts with UNESCO funding (2000). Every step follows
the handbook: its order, the Khmer terms, the counts, and what the women and the men do. Where the handbook is unclear
we say so, and say what we chose. See [REFERENCES.md](./REFERENCES.md).

> ⚠️ **Draft.** These are interpretive animations authored by code in Blender, with AI assistance, from the handbook
> text and photos. They are **not the Ministry's official choreography**, not motion capture, and no Khmer dance teacher
> has reviewed them yet. Each dance lists its open questions. The figures are generic mannequins, not real people.

## Why skeletons
A video can only be watched. A rigged skeleton can be **improved**: anyone can open the GLB in Blender (or any glTF
tool), fix a step, slow a strike, or retarget the motion onto their own character, and send the change back.
- **CamboVerse:** dancing figures in the web app (glTF, two detail tiers).
- **Learning:** step by step, with the Khmer name, the handbook page and the bars of each step in `dance.json`.
- **Animators and game makers:** the bone names are the VRM 1.0 humanoid names, so the motion retargets onto
  VRM avatars, Mixamo-style rigs and most humanoid skeletons.
- **Teachers and dancers:** the most useful contribution is a correction. Open an issue or a pull request against a
  step in `dance.json` or `SPEC.md`.

## Licences
- Motion, meshes, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Dance — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0**, the repository's code licence ([../LICENSE](../LICENSE)).
- The handbooks are © all rights reserved. They are cited, not copied: no photo, drawing, lyric or long passage from
  them is in this folder.
- **No music.** The motion is released silent, timed in bars and beats. The recordings used for timing cannot be
  published; a new recording will be added later.

## Folder layout
```
NN-<dance>/
  README.md     the dance, how to use the files, what is still rough
  dance.json    every step: Khmer term, handbook page, bars, what the women and the men do, how certain it is
  SPEC.md       our reading of the handbook, part by part, the known gaps, questions for a dance teacher
  models/       <dance>-normal.glb, <dance>-ultra.glb, stats
  motion/       the raw joint positions per frame (JSON), to rebuild or analyse the motion
  previews/     silent preview video and a contact sheet of the steps
  build/        the scripts that rebuild the models from the joint data
```
Files over 50 MB never go in the repo; they are attached to a GitHub Release instead.

## Dance tracker
| # | Dance | Source | Status |
|---|---|---|---|
| 01 | [«របាំគោះត្រឡោក» Robam Kous Trolaok, the coconut-shell dance (one couple)](./01-robam-kous-trolaok/) | Handbook, MoCFA Dept. of Performing Arts / UNESCO 2000 | 📝 draft v1 |

Status key: ⏳ not started · 📝 draft · 🔎 specialist review · 📦 released
