# Khmer Fashion: Varieties and Through the ages (garment kits)

Replaces the primitive capsule figure in these two tabs with the same museum-style
mannequin as Colour by day, standing, dressed by one of nine garment kits.

- Body: the CC0 MakeHuman hm08 base (checksum pinned in the script), relaxed pose.
- Garments: original CamboVerse work, CC-BY-4.0. Blouses, chang kben and trousers
  are cut from the mannequin's own surface and offset along its normals; skirts,
  sbai, crown, collar and belt are authored. No photographs or textures are used.
- Cloth materials are named by role (`skirt`, `top`, `krama-a`, `krama-b`, `hair`,
  `antique-gold`); the viewer tints them from `src/fashion.ts`.
- Rebuild: `blender --background --python scripts/build-fashion-kits-blender.py [-- kit ...]`
  (needs `public/models/local/makehuman-source/base.obj`; review renders go to the
  git-ignored `public/models/local/fashion-kits/`).

These are interpretive displays, not reconstructions of a named garment or period.
Era styles and Khmer labels still need review by a specialist and a native speaker.

## Update: rebuilt on the wedding-attire pipeline

The kits are now built by `camboverse-attire/04-varieties-and-ages/build/kits.py`, which reuses `01-bride-sbai-phuoy-samloy/build` (`body.py`, `bride.py`): the MPFB2 (CC0) body, garments cut from the body's own surface about 6-11 mm off the skin, a fitted tube skirt, and a woven-fabric texture drawn in code. This replaces the earlier `scripts/build-fashion-kits-blender.py` (MakeHuman base mesh, plain offset shells). Run instructions are in the header of `kits.py`.

Male mannequin: the same script run with `GENDER=male` (MPFB macro `gender=1`) writes `kits-body-male-<tier>.glb` and `kit-<id>-male-<tier>.glb`. Bare chest for the Angkor looks, shirts and trousers elsewhere. The viewer's Women / Men toggle picks the files.
