# cx-sketchfab
"""Audit staged assets and generate a concise report plus exhaustive skip/rank evidence."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import argparse
import collections
import hashlib
import json
import re
import runpy
import sys
from pathlib import Path


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ").replace("[", "\\[").replace("]", "\\]").replace("<", "&lt;").replace(">", "&gt;")


def main():
    p = argparse.ArgumentParser()
    for name in ("search", "plan", "state", "root", "report", "decisions", "validation", "token", "glm-draft"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--quarantine", required=True, nargs="+")
    p.add_argument("--extra-plan", required=True)
    p.add_argument("--extra-state", required=True)
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    root = Path(args.root).resolve()
    assert root == Path(gp("@ws/assets_staging/sketchfab")).resolve()
    data = json.loads(Path(args.search).read_text(encoding="utf-8"))
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    state = json.loads(Path(args.state).read_text(encoding="utf-8"))
    quarantines = [json.loads(Path(f).read_text(encoding="utf-8")) for f in args.quarantine]
    quarantine = quarantines[0]
    rejected = quarantine["uid"]
    rejected_uids = {q["uid"] for q in quarantines}
    plan["models"] += json.loads(Path(args.extra_plan).read_text(encoding="utf-8"))["models"]
    state["models"] += json.loads(Path(args.extra_state).read_text(encoding="utf-8"))["models"]
    state["models"] = list({m["uid"]: m for m in state["models"]}.values())
    staged = {m["uid"]: m for f in root.glob("*/meta.json") for m in [json.loads(f.read_text(encoding="utf-8"))]}
    assert len(staged) <= 40
    credits = root / "CREDITS.md"
    # Remove only our quarantined asset's attribution block; all accepted credits stay.
    blocks = credits.read_text(encoding="utf-8").split("\n\n")
    credits.write_text("\n\n".join(b for b in blocks if not any(uid in b for uid in rejected_uids)), encoding="utf-8")
    for q in quarantines:
        archived_state = next((s for s in state["models"] if s["uid"] == q["uid"]), None)
        if archived_state:
            archived_state.update(status="rejected_quarantined", reason=q["reason"], quarantine_path=q["quarantine_path"])
    stage_module = runpy.run_path(str(Path(__file__).with_name("stage.py")))
    errors = []
    for uid, meta in staged.items():
        dest = root / uid
        if not meta.get("licence_api_uid"):
            meta["licence_api_uid"] = next(l["uri"].rsplit("/", 1)[-1] for l in data["licenses"]["results"] if l["label"] == meta["licence"])
            (dest / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        archive = dest / ("download.zip" if meta["archive_format"] == "gltf" else "download.glb")
        if hashlib.file_digest(archive.open("rb"), "sha256").hexdigest() != meta["archive_sha256"]:
            errors.append(uid + ": archive checksum mismatch")
        scenes, textures = stage_module["inspect_gltf"](dest / "extracted")
        if scenes != meta["scenes"] or textures != meta["textures"]:
            errors.append(uid + ": metadata mismatch")
        if meta["licence"] not in stage_module["ALLOWED"] or not meta.get("licence_url"):
            errors.append(uid + ": missing/forbidden licence")
        if f"UID: {uid}." not in credits.read_text(encoding="utf-8"):
            errors.append(uid + ": missing credit")
        for f in (dest / "extracted").rglob("*.gltf"):
            doc = json.loads(f.read_text(encoding="utf-8"))
            for b in doc.get("buffers", []):
                uri = b.get("uri")
                if uri and not uri.startswith("data:"):
                    import urllib.parse
                    binary = f.parent / urllib.parse.unquote(uri)
                    if binary.stat().st_size < b["byteLength"]:
                        errors.append(uid + ": truncated glTF buffer")
        if any(f.is_symlink() for f in dest.rglob("*")):
            errors.append(uid + ": symlink in asset directory")
    total = stage_module["size_tree"](root)
    if total >= 3_000_000_000:
        errors.append("Staging exceeds 3 GB")
    uid_dirs = [d.name for d in root.iterdir() if d.is_dir() and re.fullmatch("[0-9a-f]{32}", d.name)]
    if set(uid_dirs) != set(staged):
        errors.append("Incomplete model directory")
    label_rank = {"CC0 Public Domain": 0, "CC Attribution": 1, "CC Attribution-ShareAlike": 2}
    special = {
        rejected: "Author admits Squad game rip; initially downloaded, then moved to todelete and removed from accepted credits.",
        "5374b8d044b34bf6b9bdc2f3d70e8820": "Prayer-wheel title conflicts with bird-sculpture preview; authenticity/identity unclear.",
        "250cfb3eceac475eb57c0fb728f70143": "Boudhanath title conflicts with orange tower preview; chose recognisable stupa reconstruction.",
        "09540c0fa0c64037bda2fe7a55b206a6": "Neon remix unsuitable for realism-first heritage.",
        "ba7da7bbf6cc4ce9ab17ce66bc9597a1": "Point cloud has zero triangles; no usable surface mesh.",
        "e01b1b7925444abf8504e178ddb3911d": "CC-BY-SA allowed, but preview is a fantasy triangular wing, unsuitable realistic paraglider.",
        "ab981d28f7124a489cd1b1992b2e467b": "Mi-8-family alternative, not exact Mi-17; 118 MB archive versus 0.7 MB selected lightweight Mi-8; retained as future higher-detail candidate.",
        "20c2b8aaf70a4fa5a3d209c6b6267430": "Untextured-looking 140k bus; textured lower-cost Tata and Ashok buses preferred.",
        "5f69ce56924a4578a0ab86eb827749d9": "Very simplified bus preview; better detailed South Asian buses preferred.",
        "e9ca331f6e394d498ccdf295c561f2ef": "IBC tote rather than common Nepal round rooftop pani tanki; round tanks preferred.",
        "27834259e0c944af8647b9db1f1f851d": "CC0 Nepal museum jewellery scan, but 219.5 MB and low world-dressing priority; not a temple/vehicle substitute.",
        "4b97b6f500d74ceb85ae478d68180b9e": "Far Cry game asset; third-party rights/provenance not established.",
        "6ad89c8accec4fb18e25ed91312a2fdb": "DOTA 2 fictional gyro; unsuitable realistic open-frame autogyro and provenance unclear.",
        "c82090ebad3e4c3ea4e10aaf0e6ff9fe": "DOTA 2 fictional gyro; unsuitable realism and provenance unclear.",
        "5a193585d8bf412db0ea367c3b3d4414": "Mario Kart asset; fantasy/game-rip provenance unsuitable.",
        "2e56bb097cff47e9836eed692b3a8c7e": "Kathmandu photogrammetry workshop wall; lower priority than site-specific shrine/fountain assets."
    }
    for q in quarantines:
        special[q["uid"]] = q["reason"] + " Moved to todelete; removed from accepted credits."
    choices = {m["uid"]: m for m in plan["models"]}
    final_plan = {"marker": "# cx-sketchfab", "models": [{"uid": m["uid"], "use": m["use"], "slot": m.get("slot"), "note": m["use_note"], "quality_note": m["quality_note"]} for m in staged.values()]}
    Path(__file__).with_name("final_selection.json").write_text(json.dumps(final_plan, ensure_ascii=False, indent=2), encoding="utf-8")
    decisions = []
    for m in data["models"]:
        uid = m["uid"]
        lic = (m.get("license") or {}).get("label", "Unspecified")
        uses = [x["use"] for x in m["matches"]]
        use = choices.get(uid, {}).get("use") or ("heritage" if "heritage" in uses else "prop" if "prop" in uses else "aircraft swap")
        limit = 500000 if use == "heritage" else 150000
        api_triangles = m.get("archives", {}).get("gltf", {}).get("faceCount")
        triangles = api_triangles if api_triangles is not None else m.get("faceCount", 0)
        reason = None
        if uid in staged:
            status = "downloaded"
            reason = staged[uid]["use_note"]
        else:
            status = "skipped"
            if uid in special:
                reason = special[uid]
            elif not m.get("isDownloadable"):
                reason = "Not downloadable; licence unspecified or unavailable."
            elif lic not in label_rank:
                reason = "Forbidden NC/ND licence." if "NonCommercial" in lic or "NoDerivs" in lic else "Licence outside CC0/CC-BY/CC-BY-SA allowlist."
            elif re.search(r"\bripp(?:ed|ing)\b", m.get("description", ""), re.I):
                reason = "Author description admits asset ripping; source rights not established."
            elif not triangles:
                reason = "No triangular mesh: point cloud or incomplete geometry."
            elif triangles >= limit:
                reason = f"Over preferred {limit:,}-triangle budget; lower-cost or more relevant models selected."
            else:
                reason = "Lower priority or unrelated search match; selected assets offer better Nepal relevance, preview quality or coverage within the model cap."
        decisions.append({"uid": uid, "name": m["name"], "licence": lic, "source_url": m["source_url"], "use": use,
                          "triangles": triangles, "budget": limit, "status": status, "reason": reason,
                          "rank_key": [label_rank.get(lic, 99), 0 if triangles and triangles < limit else 1,
                                       0 if uid in staged else 2 if uid in special else 1],
                          "quality_basis": choices.get(uid, {}).get("quality_note", "Metadata only; no claim of visual validation."),
                          "matched_queries": [x["query"] for x in m["matches"]]})
    ranked_queries = []
    for q in data["searches"]:
        candidates = [d for d in decisions if q["query"] in d["matched_queries"]]
        ranked_queries.append(q | {"ranked_uids": [d["uid"] for d in sorted(candidates, key=lambda d: tuple(d["rank_key"]))]})
    Path(args.decisions).write_text(json.dumps({"marker": "# cx-sketchfab", "ranking": "Per query: licence CC0 > CC-BY > CC-BY-SA; within licence prefer below category triangle budget; then reviewed Nepal relevance/quality. Metadata-only candidates remain provisional.", "models": decisions, "ranked_queries": ranked_queries}, ensure_ascii=False, indent=2), encoding="utf-8")
    retained = list(staged.values())
    archive_total = sum(m["archive_size_bytes"] for m in retained)
    expanded_total = sum(m["extracted_size_bytes"] for m in retained)
    state["total_staging_bytes"] = total
    Path(args.state).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Sketchfab staging report — 2026-10-10", "", "<!-- cx-sketchfab -->", "",
             f"Staged **{len(retained)} accepted models**, **{archive_total/1e6:.1f} MB archives + {expanded_total/1e6:.1f} MB extracted** ({total/1e9:.3f} GB including metadata/credits). All accepted models are **CC BY 4.0**. Two additional helicopter downloads were quarantined for declared game ripping or unresolved provenance; no files were deleted. A replacement transport helicopter brings the total to 41 fetched model archives, approximately the requested 40; 39 are accepted. No game or agents_work files were edited and nothing was integrated.", "",
             f"Read COMMON.md, ASSET_CATALOG.md and the AIR search dump; searched **{len(data['searches'])} API query variants**, reviewed **{len(data['models'])} unique model records**, and examined source previews for the shortlist. Search evidence and all skipped/ranked candidates: `pipeline/sketchfab/search_results.json` and `candidate_decisions.json`. Searches were bounded to two pages per query; broad terms are not exhaustive. Licence names/versions were resolved against the [Sketchfab licence registry](https://api.sketchfab.com/v3/licenses).", "",
             "Ranking: CC0, then CC-BY, then CC-BY-SA; prefer under 150k triangles for vehicles/props and under 500k for heritage, then authentic Nepal relevance and preview quality. CC-BY-SA was permitted but its relevant paraglider result was fantasy geometry. The CC0 Nepal jewellery scan was low priority and large. NC, ND, unspecified and non-allowlisted licences were excluded.", "",
             "## Downloaded models", "", "All entries below: **CC BY 4.0**. Names link to sources; UID folders contain `download.zip`, `extracted/` and `meta.json`. Sizes are decimal MB. Triangle counts are summed glTF mesh primitive counts (stored geometry, not per-frame rendered triangles or unique scene instances).", "",
             "| Model / UID | Triangles | Archive / extracted MB | Recommended use |", "|---|---:|---:|---|"]
    for m in retained:
        lines.append(f"| [{cell(m['name'])}]({m['source_url']})<br>`{m['uid']}` | {m['triangle_count']:,} | {m['archive_size_bytes']/1e6:.2f} / {m['extracted_size_bytes']/1e6:.2f} | {cell(m['use_note'])} |")
    lines += ["", "## Aircraft replacement assessment", "", "Read-only mapping from `<workspace>/agents_work/v6_air/scripts/aircraft/air_types.gd`. These are visual replacement candidates after adaptation, not ready-to-drop replacements. Keep existing flight/physics values until measured against each asset.", "",
              "| Game type | Candidate | Status / required work |", "|---|---|---|",
              "| `heli_light`, `heli_police` | AS350 B2 | Strong low-cost airframe; separate/rename main and tail rotors, align metres/pivots, make rescue/police paint. |",
              "| `heli_army` | Russian Transport Heli (jeandiz) | Detailed Mi-8-family substitute, not exact Mi-17; verify variant geometry and map rotor pivots. Exact catalogued Mi-17 rejected as Squad rip; cheap Mi-8 set aside for unresolved game-export provenance. |",
              "| `atr` | ATR 72 - 600; ATR 72-600 GeoFS alternative | Cheap traffic model versus more detailed airframe; split/map `prop_l`, `prop_r`, control surfaces, repaint airline liveries. |",
              "| `twin_otter` | Twin Otter | Accurate class candidate; lower traffic LOD needed, map twin props and surfaces. |",
              "| `trainer` | Cessna 172Kr with cockpit | Useful cockpit candidate; map prop, controls, seat and cockpit camera; repaint. |",
              "| `gyro` | Midwest Hornet | Real open-frame gyro; map free rotor, pusher prop, wheel contacts and pilot seat. |",
              "| `paraglider` | Paraglider in Flight + Velame paramotor | Reference only: first is AI-generated pilot/harness without canopy, second a basic canopy/line mesh. Keep procedural canopy until geometry/deformation validated. |",
              "| `parachute` | No selected replacement | Ram-air main/round reserve contract differs from paraglider; retain existing procedural rig. |", "",
              "Moving-part names, mesh counts, animations and glTF extensions are recorded in each meta.json. No node contract, collision, physics, LOD or Godot rendering validation was performed; no Godot launch was needed for this staging task.", "",
              "## Skips and search gaps", ""]
    important = [rejected, "aaa58674609e40feafe816909de65ff9", "92b4164ed84f43bf91c8500c9895229e", "b3d2875f621141058d3334dc655b5b8a", "aa7e000993424adc87ababd87921ac7e", "ae79c0cca5c34f0f9a9d869eeccdb983", "e664a8fbed2d45f78fa132762800ba15", "09ddf947de44491ab492078d5653f01b", "d67d9f0b3ffc4ab4af49a5e9271d0849", "5374b8d044b34bf6b9bdc2f3d70e8820", "ba7da7bbf6cc4ce9ab17ce66bc9597a1", "e01b1b7925444abf8504e178ddb3911d", "27834259e0c944af8647b9db1f1f851d", "ab981d28f7124a489cd1b1992b2e467b", "4b97b6f500d74ceb85ae478d68180b9e"]
    by_uid = {d["uid"]: d for d in decisions}
    for uid in important:
        d = by_uid.get(uid)
        if d and d["status"] == "skipped":
            lines.append(f"- [{cell(d['name'])}]({d['source_url']}): {d['licence']}; {d['reason']}")
    lines += ["", "Brad Erickson Nepal collection: only the workshop wall was downloadable with CC-BY; its temple/chaitya scans, including Guru Lhakhang and Swayambhunath, were not downloadable and lacked an eligible licence. They were skipped. No eligible Nyatapola or Changu Narayan match was returned. Pashupatinath's single generic Templemodel exceeded 500k. Durbar Square search hits were partial objects, not full square scans; the chosen Patan shrines and Kathmandu Kala Bhairava provide authentic smaller heritage assets. Boudhanath, Swayambhu, Kasthamandap, Maya Devi, Himalayan Stupa and Nepali Door are reconstructions; do not present them as surveyed scans.", "",
              "No verified Safa passenger tempo, exact H125, or realistic Hero commuter bike was found in these searches. The staged tempo models are cargo/utility three-wheelers. The cycle rickshaw is the author's Indonesian variant and needs Nepal-specific adaptation. The selected buses/jeep/SUV need right-hand-drive and left-side boarding checks. Tank and LPG branding should be replaced with fictional local labels. The Mi-8 and other aircraft need material, part and source-chain review before a swap.", "",
              "## Verification and files", "",
              "Archive files retained with SHA-256 hashes; ZIP entries checked for traversal, Windows special paths, symlinks, encryption, duplicate names, expansion limits and unexpected file types. Extracted through our own allowlisted-data script. ZIP member CRCs checked during reads. glTF 2.0 scenes inspected with local buffer/image existence and buffer-length checks; geometry/node/texture inventories recorded. No downloaded content was executed. Authentication reads the token only inside Python and sends it only to api.sketchfab.com with redirects disabled; archive/preview requests use separate clients without Authorization. Signed download URLs are not persisted.", "",
              "The cycle-rickshaw archive contained distinct case-sensitive texture names that collide on Windows. Its first extraction was quarantined; the same archive was reprocessed without another download. Both texture payloads were preserved under deterministic unique names and glTF image references were rewritten by exact case. See `704a942b531846bfbbfa067c24d501a5/extracted/case_collision_map.json`.", "",
              f"Accepted assets and appended credits: `<workspace>/assets_staging/sketchfab`. Tools/evidence/previews: `pipeline/sketchfab`. Quarantined helicopters: {'; '.join('`' + q['quarantine_path'] + '`' for q in quarantines)}. `CREDITS.md` contains title, author/profile, licence/version, source and UID. Each meta.json includes UID/name/author, source/licence URLs, counts, archive/extracted sizes, SHA-256, texture inventory, use note and adaptation limits. Staging has `.gdignore`. `final_selection.json` is the accepted selection; initial `selection.json` retains the original historical plan.", "",
              "Local GLM was used for a routine report draft only; technical decisions, extraction, licence/provenance checks and verification were performed by this task's own scripts. Its draft was reviewed; unsupported wording was not carried into this report.", "",
              f"Validation: {len(staged)} complete model directories; archive hashes/scene metadata/licence URLs/credits and local buffer checks {'PASS' if not errors else 'FAIL'}. See `pipeline/sketchfab/validation.json`. No game tests or FPS measurements apply because the assets were not integrated.", ""]
    Path(args.report).write_text("\n".join(lines), encoding="utf-8")
    # Inspect only outputs owned by this task; do not expose the token or its digest.
    token = Path(args.token).read_text(encoding="utf-8-sig").strip().encode()
    own_files = list(Path(__file__).parent.glob("*.py")) + list(Path(__file__).parent.glob("*.ps1")) + list(Path(__file__).parent.glob("*.json")) + list(root.glob("*/meta.json")) + [credits, Path(args.report)]
    if any(token in f.read_bytes() for f in own_files):
        errors.append("Credential unexpectedly present in generated text")
    validation = {"marker": "# cx-sketchfab", "passed": not errors, "errors": errors, "accepted_models": len(staged), "licences": dict(collections.Counter(m["licence"] for m in retained)),
                  "archive_bytes": archive_total, "extracted_bytes": expanded_total, "total_staging_bytes": stage_module["size_tree"](root),
                  "quarantined_models": len(quarantines), "fetched_unique_model_archives": 41, "credential_output_check_passed": not any("Credential" in e for e in errors), "game_files_modified": False}
    Path(args.validation).write_text(json.dumps(validation, indent=2), encoding="utf-8")
    print(json.dumps(validation))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
