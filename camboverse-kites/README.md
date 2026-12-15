# CamboVerse Kites: ខ្លែងអេក, the Khmer humming kite, in 3D

Open 3D models of the **khleng ek** (ខ្លែងអេក), the Cambodian kite that sings in the wind, built part by part
with code in Blender and released as glTF (GLB) in two detail tiers. There are two designs on the same frame: the
plain kite in brown paper, and a kite painted for a festival.

| Plain | Painted |
|---|---|
| ![The plain khleng ek against the sky](previews/khleng-ek-v2_front.jpg) | ![The painted khleng ek against the sky](previews/khleng-ek-painted-v2_front.jpg) |

> ⚠️ **Draft.** The outline is read from photographs of festival kites, and every size is an **estimate**. The
> painted design was made for this model; it is not a documented pattern. Both were built by code with AI assistance,
> and no kite maker has reviewed them yet. Open questions are listed in [kites.json](./kites.json). Corrections from
> kite makers, painters and flyers are the most useful contribution.

## What is here

| File | What it is |
|---|---|
| `models/khleng-ek-v2-normal.glb`, `models/khleng-ek-painted-v2-normal.glb` | light tier for the web app and phones: 512 px paper texture, 6-sided sticks (about 290 KB) |
| `models/khleng-ek-v2-ultra.glb`, `models/khleng-ek-painted-v2-ultra.glb` | smoother tier for close-ups: 1024 px paper texture, 10-sided sticks (about 820 KB) |
| `kites.json` | the manifest: names, design, sizes, certainty, open questions, file sizes and triangle counts |
| `previews/` | renders against the sky: from the front (as seen flying), a three-quarter view, and the back (the frame) |
| `build/kite.py` | builds a model and draws its textures |
| `build/render_sky.py` | renders the previews from a GLB |

The models are in the app's **🧊 3D Gallery → Kites**, where each part lights up when it is chosen.

## The parts

Every part is its own named mesh, `KI3D_<id>_<part>`, where the id is `khleng_ek` (plain) or `khleng_ek_painted`.
This is the same scheme as [camboverse-instruments](../camboverse-instruments/): the ek makes the kite a musical
instrument too.

| Part | Mesh names | Notes |
|---|---|---|
| The ek (អេក), the humming bow | `ek_bow`, `ek_post`, `ek_tie1`, `ek_tie2` | a bamboo bow, 2.24 m, wider than the wing, on one short post low over it, tied down at two points |
| The ek string | `ek_string` | a fine strip of rattan or bamboo, stretched tight; the part that vibrates |
| Paper cover | `cover` | plain: brown kraft paper with glued sheet overlaps and a red and black border. Painted: see below |
| Bamboo frame | `spine`, `spar_top`, `spar_lobe`, `rib1`–`rib4`, `rib_outline` | behind the paper; it shows through as darker lines, as it does against the sky |
| Red tassels | `tassel1`–`tassel4` | at the horn tips of the wing and at the curled tips |
| Bridle | `bridle`, `bridle_ring` | on the face; an estimate |

## What is known and what is estimated

**From written sources** (see Sources):
- The ek is a bow fashioned from bamboo, at the front of the kite, with a fine strip of bamboo or rattan stretched
  tightly across it; it hums in the wind, and a skilled maker can get several tones from it.
- The frame is thin bamboo ribs, soaked to bend, tied with cotton thread on a wooden jig. The kite must be symmetrical.
- Old kites were covered with silk; most are now covered with brown paper, such as cement-bag paper, glued with
  sticky-rice paste. Some are painted with simple patterns in red and black; festival kites are often painted all over.
- Kleng-ek are large: more than a metre long and wide, and the biggest pass four metres across.

**Read from photographs** (outline and proportions only; no photo is in this repository or used as texture):
- the wide wing with an upturned horn at each outer tip and a rounded lobe bulging below it;
- the short, wide neck; the broad-shouldered lower lobe ending in two curls that hook out and down;
- the long, thin pointed tail;
- the ek low over the wing, wider than it; red tassels at the tips; plain golden-brown paper with the frame showing
  through; and, on festival kites, painting over the whole face.

**Chosen or estimated:**
- all sizes: wingspan 1.9 m, height 2.0 m, ek 2.24 m (a mid-size festival kite);
- the wings sweep back 16 cm at the tips;
- the number and place of the ribs (two each side, one across the lower lobe);
- the two cords tying the ek down, and the bridle (no source describes either);
- the plain kite's red and black border, one simple pattern of the kind the sources describe;
- **the whole painted design**: a green field; a lotus medallion at the heart of the wing and a smaller one on the
  lower lobe; gold scrolls (ក្បាច់) curling in the wing lobes and the lower lobe; flame leaves along the wing;
  chevrons on the neck and the tail; a red, gold and black border. It is drawn freely by code in the spirit of Khmer
  ornament and copies no kite. Which motifs kite painters really use, and what they mean, is an open question.

The kite in photographs comes in many outlines: one source reports 27 designs. This model is one form, not the
standard one.

## Changes

- **v2:** sharper upturned horn tips on the wing; a shorter, wider neck; broader shoulders on the lower lobe; curls
  that hook more clearly; a longer, thinner tail (height 1.6 → 2.0 m); more wing curve (10 → 16 cm); a longer ek
  (2.0 → 2.24 m) set lower over the wing; and the new painted design.
- **v1:** first plain model.

## Rebuild

Needs Blender 4.2 or newer (built with 5.3). The textures are drawn with numpy, which Blender includes; no other
package is needed. Arguments: tier, output folder, version, design.

```bash
blender -b --factory-startup -P build/kite.py -- normal out v2 plain
```

```bash
blender -b --factory-startup -P build/kite.py -- ultra out v2 plain
```

```bash
blender -b --factory-startup -P build/kite.py -- normal out v2 painted
```

```bash
blender -b --factory-startup -P build/kite.py -- ultra out v2 painted
```

```bash
blender -b --factory-startup -P build/render_sky.py -- models/khleng-ek-painted-v2-ultra.glb previews/khleng-ek-painted-v2 900 48
```

`kite.py` writes `out/<name>-v2-<tier>.glb` and the textures it drew in `out/tex-<name>-<tier>/`; copy the GLBs to
`models/` and update the sizes in `kites.json` (the test in `src/kiteParts.test.ts` checks that they match).

## Sources

Used only to understand the kite. None of their text or photos is in this repository.

- Twin Villas Siem Reap, "The Quiet Craft of Khmer Kites: A Morning in Svay Dangkum" (making: ribs, jig, thread, paper,
  paste, red and black patterns, the bow-shaped reed).
- subVision, "planet kite: Cambodia" (the bow at the front, its bamboo and rattan strip, size, silk and paper, tones).
- Cambodge Mag, "Kep, Art Week: the weekend the sky sings" (frame, covering, painting, the ek).
- Cambodia Hotel Association, "Siem Reap Khleng Ek Kite Festival" (the ek; sizes of the largest kites).
- Photographs of festival kites found by web image search: outline and proportions only.

## Licences

- Models, renders and data: **CC BY 4.0** ([../camboverse-provinces/LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)).
  Credit: `"CamboVerse Kites — CamboVerse Center (CC BY 4.0)"`.
- Build scripts (`build/`): **Apache-2.0** ([../LICENSE](../LICENSE)).
