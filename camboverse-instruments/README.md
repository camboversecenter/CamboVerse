# CamboVerse Instruments — Khmer musical instruments as open 3D models

Open 3D models of **22 Khmer musical instruments**, built part by part with code in Blender and released as glTF
(GLB) in two detail tiers, as part of the CamboVerse **Digital Public Good** (see [DPG.md](./DPG.md)).

> ⚠️ **Draft.** These are interpretive models of the general form of each instrument, at typical sizes that are
> **estimates**, not measurements of one instrument. They were built by code with AI assistance; no instrument maker or
> musician has reviewed them yet. Each instrument lists its open questions in [instruments.json](./instruments.json)
> and [SPEC.md](./SPEC.md). Corrections from makers, players and teachers are the most useful contribution.

## What is here
- **22 instruments**, each a single GLB per tier; every part is its own named mesh (`KI3D_<id>_<part>`), so a
  player or an animator can pick out a string, a key, a gong or a mallet.
- **Two tiers:** `normal` (light, 512 px textures, for the web app and phones) and `ultra` (smoother curves,
  1024 px textures, for close-ups and video).
- **No photo is used.** Every texture (wood grain, bamboo, skin, carved bands, lacquer) is drawn by code in
  `build/texgen.py`, and every shape is built by code in `build/instruments.py` and `build/more.py`.
- Previews: a turntable video of all 22 and a contact sheet in `previews/`.

## How to use
- **Units and axes:** metres; Blender +Z up (glTF +Y up after export); the player's side toward −Y (glTF +Z).
- Open any GLB in Blender (File → Import → glTF 2.0), three.js, Babylon.js, Godot, Unity or Unreal.
- Rebuild a model: `python texgen.py tex512 512`, then
  `blender -b -P instruments.py -- <id> normal tex512 out` (Blender 4.2 or newer; built with 5.3).
- Render views: `blender -b -P render_views.py -- <glb> <out-prefix> 540 32`; turntable: `turntable.py -- <glb> <dir> 96 540`.

## Licences
- Models, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Instruments — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0** ([../LICENSE](../LICENSE)).

## Folder layout
```
README.md         this page and the tracker
instruments.json  every instrument: Khmer name, romanisation, family, ensembles, size estimate, parts, certainty, questions
SPEC.md           how each model is built, what is simplified, questions for makers and players
models/           <id>-v1-normal.glb, <id>-v1-ultra.glb
previews/         turntable video of all 22, contact sheet
build/            texgen.py (textures), instruments.py + more.py (models), render_views.py, turntable.py
```

## Instrument tracker
Sizes: normal GLB / ultra GLB. Certainty: **high** simple form, well known · **medium** general form right, details
are our choices · **low** form simplified, review needed most.

| # | Instrument | What it is | Family | Certainty | Size | Status |
|---|---|---|---|---|---|---|
| 01 | «ទ្រអ៊ូ» tro ou | low two-string fiddle with a coconut-shell body | bowed string | medium | 154 KB / 1.6 MB | 📝 draft v1 |
| 02 | «ទ្រសោ» tro sau | high two-string fiddle with a hardwood tube body | bowed string | medium | 140 KB / 2.1 MB | 📝 draft v1 |
| 03 | «ស្គរដៃ ឬ ស្គរដី» skor dai | goblet hand drum | drum | medium | 73 KB / 0.9 MB | 📝 draft v1 |
| 04 | «ឃឹម» khim | hammered dulcimer | struck string | medium | 260 KB / 1.5 MB | 📝 draft v1 |
| 05 | «រនាតឯក» roneat aek | high xylophone in a boat-shaped trough | keyed percussion | medium | 267 KB / 1.4 MB | 📝 draft v1 |
| 06 | «រនាតធុង (រនាតធំ)» roneat thung (roneat thom) | low xylophone in a box-shaped trough | keyed percussion | medium | 181 KB / 1.3 MB | 📝 draft v1 |
| 07 | «ឆាប» chhap | pair of flat cymbals | cymbals | high | 20 KB / 0.0 MB | 📝 draft v1 |
| 08 | «ឈឹង» chhing | pair of small cup cymbals, the beat-keeper | cymbals | high | 23 KB / 0.0 MB | 📝 draft v1 |
| 09 | «គងវង់តូច» kong vong toch | small gong circle, 16 gongs | gong | medium | 287 KB / 1.1 MB | 📝 draft v1 |
| 10 | «គងវង់ធំ» kong vong thom | large gong circle, 16 gongs | gong | medium | 313 KB / 1.1 MB | 📝 draft v1 |
| 11 | «តាខេ» takhe | three-string floor zither (crocodile zither) | plucked string | low | 119 KB / 1.3 MB | 📝 draft v1 |
| 12 | «រនាតដែក» roneat dek | metal xylophone | keyed percussion | medium | 132 KB / 0.8 MB | 📝 draft v1 |
| 13 | «ស្គរសម្ភោរ» skor sampho | two-headed barrel drum on a stand | drum | medium | 127 KB / 1.5 MB | 📝 draft v1 |
| 14 | «ស្គរធំ» skor thom | pair of large barrel drums on stands | drum | medium | 166 KB / 1.0 MB | 📝 draft v1 |
| 15 | «ស្រឡៃ» sralai | quadruple-reed oboe | wind (reed) | medium | 62 KB / 0.6 MB | 📝 draft v1 |
| 16 | «ខ្លុយ» khloy | bamboo duct flutes (two sizes) | wind (flute) | medium | 44 KB / 0.1 MB | 📝 draft v1 |
| 17 | «ប៉ីអ» pey au | bamboo pipe with a free reed in a side mouthpiece | wind (free reed) | low | 49 KB / 0.1 MB | 📝 draft v1 |
| 18 | «ប៉ីពក» pey pok | long bamboo free-reed pipe | wind (free reed) | low | 34 KB / 0.1 MB | 📝 draft v1 |
| 19 | «សាដៀវ ឬ សាយដៀវ» sadiev | monochord stick zither with a half-gourd resonator | plucked string | low | 75 KB / 1.3 MB | 📝 draft v1 |
| 20 | «ចាប៉ីដងវែង» chapei dong veng | long-necked two-string lute | plucked string | medium | 103 KB / 1.3 MB | 📝 draft v1 |
| 21 | «ស្គរយីកេ» skor yike | bowl-shaped frame drum for yike theatre | drum | low | 64 KB / 0.8 MB | 📝 draft v1 |
| 22 | «ស្គរឆៃយ៉ាំ» skor chhayam | pair of tall goblet drums dressed in ruffled cloth | drum | medium | 149 KB / 1.2 MB | 📝 draft v1 |

Status key: ⏳ not started · 📝 draft · 🔎 specialist review · 📦 released
