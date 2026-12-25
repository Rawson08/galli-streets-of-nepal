# Galli v006: corrected connections and tank lid

Open **Galli_Connections_v006.blend**. The saved viewport starts near the connected pole-top assembly. Editable components are in `01_EDITABLE_LINKED_MASTERS`; joined exports stay at the origin and hidden in `02_JOINED_EXPORTS`; two linked pole instances and the connected span are in `03_ANCHOR_CONSTRAINED_ASSEMBLY`.

- [Before/after preview](previews/Galli_v006_Connections_BeforeAfter.jpg)
- [Clamp/lid close-ups and wide readability](previews/Galli_v006_Closeup_QA.jpg)
- [Named asset catalogue](ASSET_CATALOGUE.md)
- [Reviewed import/regeneration guide](docs/README_reviewed.md)
- [Machine registry](asset_registry.json), [assembly recipe](assembly_recipe.json), [QA manifest](manifest.json)

Three single-mesh GLBs: corrected generic pole supports, a four-cable anchor-bound span and a detailed-lid water tank. The original v002 tank body geometry is preserved exactly. This is an illustrative prototype correction, with no verified match to specific Butwal equipment/buildings and no Unreal execution.

Blender 5.2.1 LTS generated and reopened the editable file, exported/reimported all three GLBs and rendered the included views. Source geometry, normals, material UV0, scales, bounds, shared-mesh reuse and endpoint constraints passed checks. Collision, unique lightmap UVs, additional LODs, engine performance and engineering safety validation remain pending. Category-specific triangle caps were not supplied for these parts.

The reproduction command and limitations are in the reviewed guide. Rebuild into a new directory to preserve prior work. `source/snapshot_prior_geometry.py` is optional provenance capture from the old v002 project; rebuilding this delivery only needs the already included snapshot and original comparison GLBs. A nonfatal Blender thumbnail-cache write warning occurred in this restricted cloud environment; the actual .blend was saved and independently reopened successfully.
