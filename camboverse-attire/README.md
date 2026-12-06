# CamboVerse Attire — Khmer traditional dress in 3D

Open 3D models of Khmer traditional dress, built piece by piece from the official description of each garment.
Each model is a **neutral mannequin wearing one documented outfit**, released as part of the CamboVerse
**Digital Public Good** (see [DPG.md](./DPG.md)).

**The authority is the Ministry of Culture and Fine Arts.** Every outfit follows the Ministry's booklet
*Traditional Khmer Wedding* (2026): garment names, silks, the way each piece is worn, and the jewellery. Where the
booklet and any other CamboVerse style rule disagree, **the booklet wins** (for example, the bridal sbai look leaves the
right shoulder bare, as the Ministry shows it). See [REFERENCES.md](./REFERENCES.md).

> ⚠️ **Draft.** These are interpretive models authored in Blender by code, with AI assistance. They are not scans and
> not authoritative costume reconstructions. Measurements are estimates until a Khmer tailor or wedding-costume
> specialist has reviewed them; each outfit lists its open questions. The mannequin is a generic figure, not a real person.

## What the models are for
- **CamboVerse:** a 3D figure to view from any side in the web app (GLB, two detail tiers).
- **Learning:** each piece is a separate, named object (sbai, samloy, belt, bangles …) with its Khmer name in `attire.json`.
- **Correct pictures:** renders of a model are reference images for artists and for image models, which otherwise
  draw generic or foreign dress. `attire.json` also carries the wording to use in a prompt.

## Licences
- Garment meshes, textures, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Attire — CamboVerse Center (CC BY 4.0)"`.
- The body under the clothes: the MakeHuman base mesh, **CC0-1.0** (each outfit's `models/LICENSE-BODY.md`).
- Build scripts (`build/`): **Apache-2.0**, the repository's code licence ([../LICENSE](../LICENSE)).
- The Ministry booklet itself is © all rights reserved. It is cited, not copied: no photograph from it is bundled,
  traced, or used as a texture or as training data.

## Folder layout
```
NN-<outfit>/
  README.md     the outfit, what each piece is, how it was checked, what is still rough
  attire.json   every piece: Khmer name, romanisation, source page, object name in the model, prompt wording
  SPEC.md       the garment spec: what the booklet says, what we assumed, questions for a tailor
  models/       <outfit>-normal.glb, <outfit>-ultra.glb, stats, body licence
  textures/     the fabric tiles (PNG), drawn by code
  previews/     renders of the model (turnaround and close-ups)
  build/        the scripts that rebuild everything
```
Files over 50 MB never go in the repo; they are attached to a GitHub Release instead.

## Outfit tracker
| # | Outfit | Source | Status |
|---|---|---|---|
| 01 | [The bride: «ស្បៃភួយ» sbai phuoy + «សម្លុយ» samloy](./01-bride-sbai-phuoy-samloy/) | MoCFA 2026, pp. 20–25, 33–34 | 📝 draft v2 |
| 02 | [The groom: «អាវផាយ» av phay + «អាវកការ» av kot kar + samloy or chang kben](./02-groom-av-phay-av-kot-kar/) | MoCFA 2026, pp. 26–28 | 📝 draft v1 |
| 03 | [The seven types of sbai](./03-sbai-seven-types/) (khviel, chhiang, tat, thom, chib phli, phuoy, leat) | MoCFA 2026, pp. 32–33 | 📝 draft v2 |

Status key: ⏳ not started · 📝 draft · 🔎 specialist review · 📦 released
