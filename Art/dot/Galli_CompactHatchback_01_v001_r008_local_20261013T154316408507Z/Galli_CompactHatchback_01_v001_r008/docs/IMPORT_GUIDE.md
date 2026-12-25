# Import and assembly guide

## File selection

- `exports/Galli_CompactHatchback_01_LOD0.glb`: near mesh and wheel-pivot hierarchy
- `exports/Galli_CompactHatchback_01_LOD1.glb`: middle-distance alternative
- `exports/Galli_CompactHatchback_01_LOD2.glb`: far alternative
- `exports/Galli_CompactHatchback_01_Collision.glb`: separate collision proposal, never the visible car

Each visual export has eight mesh instances: coachwork/trim, glass, lamps, interior, and four wheels. The root has four named `Hub_FL`, `Hub_FR`, `Hub_RL`, `Hub_RR` empty transforms; each owns its wheel mesh. Their suffix identifies the LOD. Do not place all three LOD exports visibly on top of one another.

## Coordinate check

Blender: +X front, +Y left, +Z up, one unit = one metre. GLB uses standard Y-up export, so Blender (X,Y,Z) maps to glTF (X,Z,−Y). Importers may apply their own scene conversion. Verify orientation and size with a metric ruler after import; do not blindly apply an additional 100× scaling to an importer that already converts metres to engine centimetres.

Reference hub centers in Blender metres:

| Hub | X | Y | Z |
|---|---:|---:|---:|
| FL | 1.140 | 0.6575 | 0.2811 |
| FR | 1.140 | -0.6575 | 0.2811 |
| RL | -1.240 | 0.6600 | 0.2811 |
| RR | -1.240 | -0.6600 | 0.2811 |

Wheel mesh coordinates are centered on the axle. In Blender, rotate wheel mesh local Y for rolling; use the hub's local Z as a steering-pivot starting point. Handedness and rotation direction need checking after engine-axis conversion. No constraints, bones, wheel physics or steering animation are supplied.

## Unreal or another real-time engine

1. Import the LOD0 scene preserving named components/hierarchy if the importer supports it. Confirm the body is roughly 3.53 m before external projections, and the complete mirror-to-mirror envelope is roughly 1.792 m.
2. Keep the four wheels separate if later driving animation is planned. Build an actor/prefab containing the four static body components and wheels. If importing only static meshes loses empty transforms, reconstruct wheel hubs from the coordinates above.
3. Assign LOD1/LOD2 as corresponding alternative component meshes or configure the engine's supported per-mesh LOD workflow. There is no automatic glTF LOD extension here. Inspect transitions at intended gameplay distances. LOD1 preserves the authored coachwork; LOD2 deliberately reduces curved details and grille/tyre complexity.
4. Review all material sections. Standard base color / metallic / roughness values are provided. Match clearcoat and transparent/transmissive glass manually if the importer does not map their glTF extensions. Lamp materials are static, lightly emissive factors, not functioning headlights/brake lights.
5. Import collision separately and explicitly configure it. `UCX_…` is a descriptive naming convention; automatic Unreal UCX recognition through this GLB workflow is not verified. The proposal contains one closed chassis box and one closed convex sloped cabin hull, 24 triangles in total. They overlap intentionally and do not model mirror/antenna/tyre collisions. Replace or tune them for a driving vehicle.
6. Generate a suitable lightmap UV channel if static baked lighting is required. Validate normals/back-face settings, glass sorting, shadows and collision in the actual engine.
7. Profile triangles, material sections and instancing under the intended traffic density. This package has not been benchmarked in the project or engine.

The Blender studio ground, lights and preview camera are intentionally excluded from GLB exports. Source-reference images are not in this package. No engine-level setup is claimed as completed.
