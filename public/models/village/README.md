# Khmer Village asset kit

Original stylized assets created in Blender for CamboVerse. No third-party
models, photographs or textures. These are concept illustrations, not scans
or verified reconstructions of a named village, house or religious site.

License: [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
Attribution: **CamboVerse contributors**. Retain attribution and indicate changes.

Each asset is exported in `normal` and `ultra` detail with matching dimensions
and a ground-level pivot. GLBs use vertex colors, one material and one mesh.
See `manifest.json` for sizes and triangle counts.

Source libraries: `assets/village/village-normal.blend` and
`assets/village/village-ultra.blend`. Rebuild with Blender in background using
`scripts/build-village.py`; validate with `node scripts/check-village.mjs`.
Generator and application code are Apache-2.0, separate from the asset license.

## Traditional houses (`house-<type>-<mode>.glb`)

The eight `house-<type>-normal.glb` / `-ultra.glb` files are made from the house models in
`camboverse-houses/models/` (see that folder's README for sources, what was measured and what was estimated).
They are not built in Blender: `node scripts/build-village-houses.mjs` converts them.

- Both modes: each part's flat colour is baked into vertex colours, and the parts are merged into one mesh with
  one material, to match the instanced village renderer. Quantized and meshopt-compressed
  (`EXT_meshopt_compression`), so load them with `useGLTF(url, false, true)`.
- Normal: the wall battens are dropped, normals are removed (three.js shades flat), and the mesh is simplified.
- Ultra: every part kept, with normals.

| | Normal | Ultra |
|---|---|---|
| All eight houses | 175 KB, 36,710 triangles | 933 KB, 91,312 triangles |
| Largest (koh-dach) | 31 KB | 165 KB |

Licence: none is stated yet in `camboverse-houses/`; the project default for content is CC-BY. Confirm before release.
