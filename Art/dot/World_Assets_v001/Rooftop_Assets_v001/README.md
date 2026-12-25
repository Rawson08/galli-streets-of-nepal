# Galli rooftop assets v001

Thirteen reusable template variants, each with separate LOD0 and LOD1 GLBs, plus an editable Blender file and generation/verification sources. All dimensions, arrangements, colours and capacities are **modelling estimates, not survey measurements**. No source location, building, date, engineering rating or site placement is claimed. Unreal, its project and Saved/Tour were not inspected or launched.

## Families

- **Column stubs:** 0.30 x 0.30 m, with heights 0.30 / 0.55 / 0.80 m. Separate closed concrete solids; do not add these atop an already complete column unless the scene requires a stub. LOD0 has a 3 mm edge bevel; LOD1 is a simple box.
- **Rebar cages:** nominal 0.30 x 0.30 m column footprint, with exposed rod lengths 0.30 / 0.55 / 0.80 m. Four 16 mm diameter rods centred at X/Y 0.055 and 0.245 m, with 8 mm diameter illustrative ties. These are visual props, not reinforcement design. Place the cage's Z=0 plane at the column/cap top, independently of stub height. LOD1 uses fewer radial facets and two ties instead of three.
- **Column cap:** plain 0.30 x 0.30 x 0.06 m concrete cap, separate from the cage. It has no holes, reinforcement rating or overhang. A column cap is not a rebar safety mushroom cap; safety guards are not included. LOD1 removes the bevel.
- **Solar heater:** 2 x 1 m collector in its own plane, tilted 35 degrees, on an open stand; horizontal storage-tank appearance. The illustrative inner-cylinder proxy (r=0.20 m, length=1.25 m) has 157.08 L gross geometric volume, in the requested 100–200 L class. The visible outer enclosure is r=0.24 m and 1.40 m long. This is not a usable-capacity or thermal/pressure design claim. LOD1 removes collector mullions and reduces cylinder facets. Glass is opaque dark material, without a production glazing shader.
- **Blue and white water tanks:** colour variants of the verified **Galli Connections v006 seated-lid** tank; nominal body r=0.58 m, h=1.45 m. Full envelope is approximately 1.206 x 1.343 x 1.581 m. LOD0 retains its geometry, seated lid, handle and outlet. LOD1 removes only the twelve fine grip-rib shells from that same v006 mesh. Both retain exact source bounds and origin. No v002 LOD mesh is mixed in. Which version the project has already consumed remains unknown; explicitly select this version.
- **Open mono-pitch canopy:** 4 x 3 m roof footprint, four legs, rails and knee braces. Roof rises toward +Y; overall height 2.86 m. LOD0 roof is a closed folded corrugated sheet; LOD1 is a closed flat sloping volume with the same envelope. This is an open assembly, with no walls, floor, gutters, structural certification or roof collision.
- **Dish antenna:** 0.80 m diameter closed concave bowl, base, mast, feed arm and plain receiver. Faces toward -Y and upward. LOD1 reduces bowl angular facets and rod facets while preserving the same envelope. No brand, cable routing, aiming solution or radio specification.
- **Clothes-line frame:** 3 x 1.5 m nominal ground footprint; paired T-posts, diagonal feet and five sagging dark 10 mm diameter cords. Top envelope 1.825 m. No clothing or simulated cloth. LOD1 uses fewer cord segments/facets. Cord pieces overlap at joins and are static closed solids; no physics rig.

See `ASSET_CATALOGUE.md` for exact measured XYZ bounds and triangle counts, `manifest.json` for pivots/materials/files, and `previews/` for actual-export LOD comparisons. Triangle counts are disclosed authoring results; no approved runtime budget or LOD switch distances were supplied.

## Units, axes and pivots

Metres, Blender +X across the nominal front, +Y inward/depth, +Z up, front facing -Y. All GLBs contain exactly one identity-transform mesh object/node. Standard glTF uses Y-up; the basis is baked into mesh positions. Blender reimport restores the stated Z-up dimensions and offsets. **Do not recenter**. 1 m equals 100 UE centimetres; verify the importer conversion once rather than applying a guessed scale twice. Unreal import itself was not tested.

The default origin is the bottom-left-front nominal part footprint at Z=0. Individual exceptions and negative offsets are in the manifest:

- Canopy origin is the **actual low roof corner**, on the top surface at X=0/Y=0/Z=0. The 4 m low edge runs +X; the high edge is Y=3. Legs extend down to Z=-2.26 m and the overall maximum Z is +0.60 m. For a roof deck at world Z=H, place this asset at Z=H+2.26 m to stand the legs on that deck. For roof-edge attachment use the origin directly. These offsets are model estimates; do not recenter.
- Rebar uses the nominal column-footprint corner; rods are inset. Translate Z to the concrete top. Optional cap and cage are independent objects/resources. Do not stack the full cap thickness twice.
- Tank origin exactly matches v006. Body axis is X/Y 0.58/0.58 m. Ribs project to X=-0.023 m and outlet to Y=-0.16 m; preserve those offsets.
- Dish origin is its base-plate lower-left-front corner; the bowl projects beyond the base. Its exact negative bounds are intentional.
- Solar origin is the collector's nominal left/front ground reference; stand/collector begin above that plane. No geographic north/south heading is implied.

## Materials and UVs

Only original constant PBR colours are included; no images, textures or external material dependencies. Shared role materials: Concrete, Metal, Frame, Glass, Rebar, Plastic_Blue, Plastic_White and Cord. Tank Plastic_Blue/Plastic_White are colour variants of the existing Plastic role, not a new shape. Metal/Frame use simple metallic factors; other roles are nonmetallic. Review physical surface values and weathering in the project's shared materials later.

All exports have finite UV0, using repeated per-face planar islands. They overlap intentionally and are **not a lightmap unwrap**. Recolour by shared material role. No baked normal maps, collision, lightmap UVs, engine LOD groups or Nanite settings are authored. Multiple material primitives remain multiple render sections despite one mesh object. Thin rods/cords may disappear at distance; choose visibility/LOD distances in engine after testing.

## Existing-kit inspection and provenance

Read-only inspection covered Galli Parts v003/v005, Modular Kit v001_r2, Asset Library v002 Study, and the coordinator-specified Connections v006 tank and metadata. Existing tank, tank stand, corrugated roof sheet, stall frame, stairhead and general pillars were found. No duplicate black tank, separate stand, sheet-only roof or stairhead is delivered. The 0.30 m square short stubs differ from the existing 0.30 x 0.25 x 3 m wall pillar. The canopy is a new complete open rooftop assembly.

All new meshes are independently authored procedural geometry. Tank variants derive only from the project's original v006 model identified by SHA-256 `c7ebbbbee74ad454a92e66502398d2245f5d5697e7fb2d32d5b051cf7d32a4a6`. Source references and hashes are recorded in the manifest; source kits were not changed. No third-party models, materials, photos, downloads, installations or font assets are used.

## Editable source and rebuilding

`Rooftop_Assets_v001.blend` contains all 26 named identity-transform export meshes. They occupy the origin by design; only the first is initially visible. Hide it and unhide the desired LOD using the Outliner; do not display all overlapping exports together. Objects/materials remain editable; component shells are joined into one mesh per export. `source/generate_rooftops.py` contains the dimensions and family construction logic. Source parameters, not arbitrary nonuniform instance scale, are the intended way to change proportions.

Use an available Blender 5.2.1 installation; no installation/download is needed. Generation refuses an existing output blend/GLBs, so rebuild in a fresh copied folder with `source/` and empty output directories. The generator's `OLD` path must point to the existing v006 reference kit for tank derivation. That original GLB is a read-only regeneration dependency, not an external dependency for using the delivered models. The saved blend contains all geometry needed for direct editing.

```
blender --background --factory-startup --offline-mode --threads 4 --python source/generate_rooftops.py
blender --background --factory-startup --offline-mode --threads 4 --python source/verify_rooftops.py
blender --background --factory-startup --offline-mode --threads 4 --python source/render_previews.py
```

Generation and verification use Blender's bundled Python only. Renders use Cycles CPU; no GPU or Unreal rendering. `source/contact_sheets.ps1` composes the render PNGs with Windows System.Drawing; no extra Python libraries are required. The generation program checks geometry before saving, and independent validation reads actual GLB bytes and reimports each file.

## Verification and limitations

Passing QA covers one mesh/node, identity transforms, units/envelopes, triangle counts and winding, finite UVs/normals, unit normals, closed outward component shells, no loose/zero-area geometry, no external resources, strict LOD triangle reduction, paired origins/material roles/bounds and exact v006 tank envelopes. The assembled solids can intersect/overlap; this is not a watertight CSG union, engineering assembly, deformation rig or collision solution.

`qa/geometry_and_glb_validation.json` contains actual-export checks. Visual review is recorded separately after CPU previews are inspected. Hash inventory covers all package files except itself. Asset use still requires scene-specific evidence and UE import/collision/performance review. No claim of production readiness, structural safety or surveyed rooftop layout is made.
