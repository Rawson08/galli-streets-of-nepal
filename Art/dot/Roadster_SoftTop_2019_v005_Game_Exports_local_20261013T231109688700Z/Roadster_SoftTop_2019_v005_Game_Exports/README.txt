2019 SOFT-TOP ROADSTER | v005 PALETTE-OPTIMIZED GAME STUDY
Original editable geometry | Roof down | Unbadged | 13 October 2026

RESULT
Material sections are reduced from v004's 40 / 40 / 39 to 7 / 7 / 7.
Every LOD now uses three materials: one opaque palette shader, windshield
and lamp-cover transparency. Six render objects remain: chassis, glazing,
and four separately pivoted wheels. Geometry, triangle winding, normals,
UV1, transforms and wheel instancing match v004 exactly in exported GLBs.
This is a measured asset-section reduction, not a measured UE draw-call,
frame-rate or GPU-memory result. No Unreal Engine execution occurred.

START HERE
- Game_Exports kit: GLB/FBX LODs, external PNG palette textures, review images,
  current QA reports and import instructions.
- Prepared_Game_Scene kit: game_scene.blend with packed textures, LODs and
  collision setup; optimization/review sources and documentation.
- Editable_Source kit: unchanged high-detail editable.blend, reproducible
  geometry/material scripts/config, current QA and all review previews.
Each ZIP has FILE_MANIFEST.json and SHA256SUMS.txt for its contained files.
All kits are individually useful; the prepared game files are the runtime
starting point. The higher-detail master retains its original materials and
modelling UVs for editability. Prior delivered v004 files remain unchanged.

BUDGETS (including four wheel instances)
LOD0: 104,444 triangles, 6 render objects, 7 material sections
LOD1:  43,493 triangles, 6 render objects, 7 material sections
LOD2:  15,377 triangles, 6 render objects, 7 material sections
Master: 368,157 triangles in 22 modelling meshes, unchanged from v004.
Collision: 10 convex setup proxies, 312 triangles.

IMPORTANT TEXTURE SETUP
Four original 256 x 256 PNG palette maps carry the existing face-level
colors, metal/roughness, clearcoat weight and emission. These are generated
constant-value textures, not photographs or high-poly detail bakes.
- BaseColor and Emission: sRGB
- ORM: linear/non-color; G roughness, B metallic; R is constant 1
- Coat: linear/non-color; R clearcoat weight; shared coat roughness 0.15
- UV0 indexes palette cells. UV1 retains v004's packed per-mesh layout.
Use Nearest filtering and NoMipmaps for all four maps in UE. The GLBs carry
nearest/no-mip samplers, but do not assume the importer retains these settings.
Default mip generation may mix adjacent palette colors at distance. See
  docs/PALETTE_AND_UE_SETUP.txt
The four raw RGBA8 images total 1 MiB without mips, shared by all LODs and
instances using this palette. Actual engine compression/streaming costs vary.
Eight-bit quantization changes colors slightly; it is measured, not hidden.
The largest linear base-color channel change is 0.003127; scalar metal and
roughness changes are at most 0.001961. Exact source color equality is not claimed.

GEOMETRY, SCALE AND PIVOTS
Authoring: metres; +X forward, +Y vehicle left, +Z up.
GLB: authoring (x,y,z) -> (x,z,-y), therefore +X front, +Y up, -Z left.
Published reference: 3.915 m length, 1.735 m body width, 2.310 m wheelbase.
LOD0 full envelope including mirrors/tread:
3.914858103 x 1.982483506 x 1.236039579 m in authoring axes.
Four hubs are axle-centred; local wheel roll axis is authoring Y.
FL (1.170, 0.7475, 0.30815); FR (1.170, -0.7475, 0.30815)
RL (-1.140, 0.7525, 0.30815); RR (-1.140, -0.7525, 0.30815)
Calipers remain fixed to the chassis. Separate LOD files are not a configured
UE LOD chain, and the vehicle has no Chaos rig or driving controls.

QUALITY AND LIMITS
Current GLB checks, palette-fidelity tests, selected rest-pose clearance
checks and Blender GLB/FBX roundtrips are documented in docs/QA_SUMMARY.txt.
Actual v005 Blender renders show the unchanged model and new atlas shader.
The body is still a photo-estimated styling study, not an accepted or certified
1:1 replica. v005 optimizes materials; it does not claim new body accuracy.
LOD2 is visibly faceted at close range. Lightmap baking, LOD transitions,
steering/suspension sweeps, target performance and UE material/collision
association remain untested. FBX may need explicit PBR texture wiring.

RIGHTS
Original geometry/material construction; no downloaded vehicle meshes,
photo textures, source-reference image redistribution or brand badges.
The recognizable real vehicle design is not manufacturer licensed. Removing
badges does not itself resolve commercial design/trademark rights; obtain
appropriate clearance for the intended release. No printing assets included.
