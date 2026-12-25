# Art/: original models made for this project

These assets were created **for Galli** and are not third-party downloads. They're released with the code under the repo's [MIT licence](../LICENSE): use, modify and redistribute them freely, including commercially. Exceptions are noted in each package's own notes; for example, Facade_Gapfill uses phrase graphics typeset with Microsoft Mangal, and the font itself is not included.

| Folder | What | Used by |
|---|---|---|
| [`dot/`](dot/) | Asset packages produced with AI-assisted modelling scripts (Blender Python), each with source scripts, exports (GLB/FBX), previews, QA logs and a manifest | `Tools/make_parts.py`, `Tools/make_paint_variants.py`, `Tools/make_vehicles.py`, `Tools/render_signs.py` |

## Adding art
- Prefer **GLB** exports with real-world scale in metres, plus the `.blend` source and a preview PNG.
- Name exports `<what>_w<width>_h<height>__LOD0.glb` (use `p` for decimal points, for example `w1p60`). Provide LOD1 for anything instanced more than 1,000 times.
- Add a `README.md` with dimensions, the real-world reference (evidence, as in [CONTRIBUTING.md](../CONTRIBUTING.md)) and the licence.
