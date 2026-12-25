# Galli facade gap-fill assets v002

A small additive art/material/recipe package. It reuses existing Galli geometry and supplies only one new geometry family: a timber window that was absent from the inspected registries/index. **All designs, dimensions and local assembly coordinates are illustrative modelling choices, not surveyed replicas or source-bound placements.** This is asset preparation; it does not approve or initiate any expanded world build.

## Deliverables

- Three fictional Nepali sample-shop signs: **नमुना किराना**, **नमुना कपडा पसल**, **नमुना भोजनालय**. These mean sample grocery, sample clothing shop and sample eatery. They identify no real business, logo, address or phone number. Each has a full-colour 2048 x 336 PNG, white transparent text mask and fully outlined SVG. Editable UTF-8 text/palettes are in `signs/sign_definitions.json` and `source/generate_signs.ps1`. No font is needed to use the ready artwork.
- Three original tileable 512 x 512 material sets: ceramic tiled band, painted ACP panels and running-bond brick. Each has BaseColor, packed ORM and NormalDX. `surface_materials.json` records channels, physical repeats, dimensions and files. No downloaded texture, photo, scan or copied wear pattern.
- A new original **1.60 x 1.40 m timber window**: eight-pane two-leaf appearance, near-view beads/bevels/hardware and a simpler distance mesh. LOD0 **7,020 triangles**; LOD1 **348**. Exact matched envelope approximately 1.70 x 0.22 x 1.445 m includes the sill. Roles Wood, Glass and Metal. The separate GLBs and editable `Timber_Window_v002.blend` are the only new exported geometry.
- Four concise assembly recipes in `recipes/ASSEMBLY_RECIPES.md` and four JSON files: RCC tiled band; glass/ACP commercial; old brick/timber windows; pastel residential/grille balcony. These reference existing meshes by version-qualified five-part identity. They are small front-bay examples, not completed buildings/facade meshes. No existing geometry is copied into this package or rebuilt.
- Actual-export CPU previews, source/provenance audit, validation reports, manifest and SHA-256 inventory.

## Fresh verification of existing parts

The read-only audit verifies **238 checksum entries** across Galli Parts v003, Quality Pairs v004, Parts v005 and Surface Study v007. It also checks 24 selected GLBs against r4 index hashes. The original packs and index remain unchanged. No suitable timber-window record was found in those four registries or the complete 142-entry r4 index; the wood house door is a door, not a window substitute.

Existing v005 glass-front geometry includes its frame, transom and right-hand door. The v005 sign-frame SignFace primitive is the outward Blender -Y face, with full UV0 coverage. Fresh GLB coordinate/UV checks establish U increasing to the viewer's right and image V from top to bottom. Nominal frame widths 1/2/3 m have **visible face widths 0.93/1.93/2.93 m**, all 0.48 m high. The included wide artwork targets the **3 m frame / 2.93 x 0.48 m visible face**. Its 2048 x 336 resolution rounds the aspect ratio within 0.2%; use an aspect-preserving inset if exact pixel proportions matter. Do not stretch it onto the 1 m or 2 m frames; reflow through the source instead.

## Sign import

Apply `__Artwork.png` as sRGB BaseColor to **SignFace only**, using the existing v005 SignFace UV0. The artwork is fully opaque; no alpha connection is needed. `__TextMask.png` has white RGB everywhere and alpha alone as antialiased coverage; use A, not RGB, for a separately tinted overlay. Clamp addressing. Keep the original UV orientation; no mirror or extra vertical flip. SVGs contain fixed graphic paths, backgrounds and borders; no embedded fonts, scripts or raster images. Source text can be edited/retypeset with an appropriately licensed local Mangal Bold font and a proper Indic shaping engine.

All three texts were shaped together with Windows WPF `FormattedText`, `ne-NP`, Mangal Bold v6.91. Glyph indices/cluster maps and font hash are recorded in `qa/sign_shaping.json`; missing glyph 0 is rejected. Visual review checks the lower u matra in नमुना, the pre-base i in किराना, the vowel signs and word spacing. No per-character manual arrangement or unresolved real-world inscription is involved.

## Surface import and physical scale

Use sRGB for BaseColor; disable sRGB for ORM and NormalDX. **ORM = R occlusion / G roughness / B metallic**, alpha 255. All three surfaces are nonmetallic: painted ACP represents the dielectric coating, not exposed aluminium. NormalDX is DirectX tangent-space normal data, with no extra green flip on the usual UE DirectX normal path. Blender previews flip green for its OpenGL normal convention. Do not invert twice. No displacement, modeled grout, brick relief or panel fixings are exported.

| Material | Repeat area | Pattern starting dimensions |
|---|---|---|
| Ceramic tiled band | 0.8 x 0.8 m | 0.20 m square tiles; 3 mm illustrative grout; sage accent row |
| Painted ACP | 2 x 2 m | 1 m panels; 8 mm illustrative joints |
| Running-bond brick | 1 x 1 m | 0.25 m brick pitch, 12 courses/m; alternating half-brick offset; 9 mm joints |

Use **physical-metre object/local XZ projection on vertical fronts**, or a suitable triplanar/world-aligned material for other orientations. Choose consistent projection origins if adjacent parts need continuous grout/joints. The JSON gives repeat sizes, not texture scale guesses. All opposite edge pixels match exactly in all nine maps, including normal/ORM channels. Synthetic normal relief does not change silhouettes.

These maps are **not v007 UV0-specific bakes**. Do not replace v007 baked maps on arbitrary UV0 and assume the same texel scale. The recipes explicitly request new projected material overrides on selected roles while preserving mesh data; those overrides are not invented frozen-index `material_preset` identities. CPU assembly previews show projected BaseColor/roughness; separate surface swatches also show the supplied normal treatment.

## Recipe and geometry import

Metres; Blender +X along the front, +Y inward, +Z up, front -Y. Identity scale and transforms; standard glTF Y-up basis conversion. Preserve bottom-left nominal-opening pivots and negative sill/projection offsets. No recentering. The v007 opening wall is anchored at the opening: its panel spans local X=-1..2.6 and Z=-0.9..2.3 m, opening X=0..1.6 and Z=0..1.4. Thus placing both wall and window at `[1,0,0.9]` gives a 3.6 x 3.2 m sample bay with the opening correctly aligned.

LOD pairs remain within their authored package/variant: v004 grille/shutters, v005 glass/sign frame, and the local new timber pair. v003/v007 BASE references have no invented LOD1. No switch distance, Nanite policy or approved triangle budget is asserted. The local timber identity is `galli_world_v002 / timber_window / w1p60_h1p40 / LOD0 or LOD1 / null` and is declared in `local_registry_fragment.json`.

The frozen r4 schema restricts package IDs to galli_v002..v008. A **separate** `recipe.schema.extended.json` adds the local `galli_world_v002` namespace without changing the original schema/index. All four recipes are validated against this explicit extension and resolved against frozen selected resources plus the local fragment. An unmodified r4 validator cannot resolve the new timber identity automatically; merge/register it intentionally before using that validator. Surface/sign instructions live separately in `material_assignments.json`, because a named frozen material preset selects an exact carrier rather than arbitrary overrides.

`Timber_Window_v002.blend` contains just two editable joined meshes, at the common origin. LOD1 is hidden initially to avoid overlap; hide LOD0/unhide LOD1 when comparing. The model is static, with opaque glazing, no interior or openable rig. Closed component shells intersect at joins; they are not boolean-unioned. Finite overlapping UV0 islands are material coordinates, not a lightmap unwrap. No collision, lightmap UV, engine LOD group, UE shader asset, facade/building export or Unreal test is supplied.

## Provenance, font rights and rebuilding

All new surfaces, layouts and window geometry are original numerical/code-authored content. No real logo, third-party art, paid asset, download or installation. System Mangal was used locally for whole-phrase graphics, not redistributed. See `LICENSE_NOTES.md` for Microsoft graphic-output guidance and the separate font/software boundary.

All authoring and validation sources are in `source/`. They use existing Node, PowerShell/WPF and Blender 5.2.1 with its bundled Python. No external Python packages. Generate in a fresh copied staging folder; model/sign/texture outputs refuse replacement. The audit and recipes require the recorded existing dot_inbox packs. Existing models are runtime/import dependencies of the recipes, not included duplicates. The new sign graphics, textures and timber GLBs are independently usable.

Run sources in order: `audit_existing.cjs`, `generate_surfaces.cjs`, `generate_signs.ps1`, Blender `build_timber_window.py`, `build_recipes.cjs`, `verify_art_and_recipes.cjs`, Blender `verify_window.py`, Blender `render_examples.py`, and `contact_sheet.ps1`. CPU previews never save or export the assembled existing geometry. Rehash after any edit. `source/verify_inventory.ps1` is read-only verification of final package bytes.
