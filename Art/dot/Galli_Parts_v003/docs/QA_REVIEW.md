# Galli v003 source and report review

Reviewed 2026-10-13 UTC. This review reads the generator, config, manifest, source report, independent export-verification source and final export report; it also checks the GLB JSON transform/extension fields. It does not execute Blender, modify asset geometry, test Unreal or certify target-engine behavior.

## Findings

No blocking source-contract discrepancy found. All nine parts in the config are present in the manifest. Source QA entries match their manifest entries exactly. The nine GLB and preview paths exist. The generator passes a Python syntax parse. Recorded triangle counts total 2,320, and all per-part budgets pass.

The reviewed join function bakes component-local coordinates into one new mesh resource and creates one unparented object per part. It retains role materials and UV0 coordinates. The export loop checks identity object transforms, selects only the current joined part and writes a GLB. Independent inspection of the delivered GLBs is a separate check; a source boolean or export call alone does not prove the final file structure.

Metres, +X along the wall, -Y street-facing and +Z up are explicit authoring conventions. The glTF export requests Y-up conversion. Nominal pivots are at zero; window sill and parapet cap offsets are deliberate, and the gate geometry is inset from its nominal opening. These offsets must not trigger automatic re-centering.

The editable master preserves 156 component objects using 33 shared meshes. The generator moves only the editable master roots into a layout for browsing; joined export objects are reset to identity before saving the master. The saved exports are hidden in the viewport. The studio ground material is preview-only and is excluded by selected-object export.

## Integration caveats

- The source reports closed, positively oriented shells with no non-manifold edges, zero-area faces or loose vertices. The assembled object can contain overlapping or touching shells; no boolean-union or collision-ready claim follows.
- UV0 is present and finite in the source report. Shared component UVs overlap when joined. No unique atlas or lightmap UV channel has been produced.
- Glass is an opaque dark placeholder. The reviewed material setup does not create transparent glazing. Wood and SignFace are unused reserved roles.
- The balcony deliverable is a rail with returns, without a floor slab.
- LOD1 is not delivered. Approximately 25% of LOD0 is only a possible future target, not a measured result.
- Collision, lightmap UV generation, engine import, lighting and runtime validation remain integration tasks. Unreal has not been run or tested.
- Regeneration rebuilds from the config and does not consume manual edits to the `.blend` master. Regenerate in a copy or preserve manual edits separately.
- The generation log reports an unavailable Draco compression library, then successful GLB exports and master save. This is not evidence of compressed delivery. The additional read-only GLB check found no declared glTF extensions; independent file-structure checks pass.

## Provenance

Geometry is procedurally constructed from numeric boxes, bevels and an original shutter-slat profile in the reviewed source. No external geometry or texture imports are present. The manifest lists an empty third-party asset inventory and marks the designs illustrative and unverified. Nothing establishes a surveyed building match or architectural/structural accuracy.

## Independent export QA

`qa/glb_roundtrip_qa.json` records a pass for all nine parts using Blender 4.3.2. The reviewed verifier parses GLB structure separately from generation, checks one mesh and one node, exact role-name sets, normal and UV0 attributes, and triangle counts summed across material primitives. It then re-imports each GLB into an empty Blender scene.

- All nine report exactly one imported mesh object and identity transforms.
- Triangle counts and budgets match the manifest.
- All nine record zero bounds error relative to source, within the verifier's 0.00001 m tolerance, and finite imported vertex positions.
- The saved master reopens with nine joined export objects, no parents, zero locations and unit scale. Rotation was asserted by the generator before export; the saved-master reopening check does not separately assert rotation.
- A read-only GLB JSON cross-check confirms no node matrix fields and no declared glTF extensions in the delivered files. No Draco compression is used.
- The roundtrip log ends with `PARTS_GLB_CONTRACT_PASS 9`. Read-only extension-cache warnings did not prevent imports or the saved-master check.

These are file-structure and Blender-roundtrip checks, not a full glTF conformance validator, visual asset approval or engine validation. Normal attribute presence does not independently test every exported normal direction. No engine test is planned or claimed.

## Reviewed evidence

The following hashes identify the files read in this source/report pass; they are review evidence, not a cryptographic authenticity claim.

| Relative file | SHA-256 |
|---|---|
| `source/generate_parts.py` | `cf917df780fd1bf277763410ac157b4ca4f5943d4566842f46fce6dc35a139ec` |
| `source/parts_config.json` | `d52ee9c0de257a2c27eb31180daf4bf9be45f288176882ef3c49f7f3dbbac5b6` |
| `manifest.json` | `190dcb57ffc1f6a051398f39683290c781172e9b84f098171f9418a0e1ba260d` |
| `qa/source_geometry_qa.json` | `e891a410709619262ffeca27e0ef73342f79c8934cdb262022e8f3ac066ecfb6` |
| `source/verify_parts.py` | `4974a056bfc1caa19819885f2a719b882e1724547aa9badf03dec23e1cb25210` |
| `qa/glb_roundtrip_qa.json` | `f9b1d24d0e4fefce42ccf3a0f98ccf3f10500feb0b1ee7c89d94d708d53cc088` |

Final visual iteration: shutter guides now meet the hood without coplanar overlap; gate hinges sit in front of the frame; balcony crossrails meet rather than overlap corner posts. Final previews were inspected again. Triangle counts and all independent GLB checks remain unchanged and passing.
