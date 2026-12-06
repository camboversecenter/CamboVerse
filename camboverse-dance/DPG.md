# How CamboVerse Dance meets the DPG Standard

This collection is part of the CamboVerse Digital Public Good. This page goes through the nine indicators of the
[DPG Standard](https://digitalpublicgoods.net/standard/).

| # | Indicator | How we meet it |
|---|---|---|
| 1 | **Relevance to the SDGs** | SDG 11.4 (protect cultural heritage): Khmer dances recorded as open 3D motion, step by step, with the Khmer terms and the handbook pages. SDG 4 (Quality Education): free motion and data for lessons about Khmer dance. |
| 2 | **Open licence** | Motion, meshes, renders and data: CC BY 4.0 ([LICENSE-MEDIA](../camboverse-provinces/LICENSE-MEDIA)). Code: Apache-2.0 ([../LICENSE](../LICENSE)). |
| 3 | **Clear ownership** | Owned and published by the CamboVerse Center. The mannequins are built by code (no third-party mesh), and every GLB is rebuilt from the joint data in `motion/` by the scripts in `build/`, so anyone can trace how each file was made. |
| 4 | **Platform independence** | Open formats only: glTF binary (GLB), MP4 (H.264), JPEG, JSON, UTF-8 text, Python. The models are built with Blender (free software); the GLBs need neither Blender nor any paid tool. |
| 5 | **Documentation** | This folder's README, one README, `SPEC.md` and `dance.json` per dance, and [REFERENCES.md](./REFERENCES.md). |
| 6 | **Non-PII data extraction** | Every file can be downloaded straight from the repository. Steps, bars and joint positions are plain JSON. |
| 7 | **Privacy and applicable laws** | No personal data. The figures are generic mannequins, not a likeness of any person; no dancer was filmed or captured. The handbooks are copyright: they are cited as the reference and none of their photos, drawings or lyrics is reproduced. No music is included. |
| 8 | **Standards and best practices** | glTF 2.0 with skins and one animation, VRM 1.0 humanoid bone names, Unicode Khmer, SPDX licence IDs, metres and seconds, two detail tiers with recorded sizes. |
| 9 | **Do no harm** | Khmer dance is shown with respect and follows the published handbook; nothing is mixed in from other countries' dances. The figures are adults. Every dance is labelled a draft interpretation, not the Ministry's official choreography, until specialists have reviewed it. |
