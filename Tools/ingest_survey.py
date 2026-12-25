"""survey survey (<workspace>/dot_work/survey/out/buildings.csv) -> Data/survey_overrides.json for make_meshes / make_street.

Per osm_id: storeys, height_m (only if the surveyor gave a non-formula value), structure_type, shop_type, shop_names,
keep_name, facade colour/material, sv_capture, confidence. Rows that are not roofed buildings (open yards, compound walls,
parking, vacant, demolished) are flagged so the build draws no box there. Read-only on the survey's files.
Run: python -I Tools/ingest_survey.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import csv
import json
import os
import sys
import io
import hashlib
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from balcony_observations import observation_from_row
from ground_use_observations import observation_from_row as ground_use_from_row

SRC = gp("@ws/dot_work/survey/out/buildings.csv")
OUT = gp("Data/survey_overrides.json")
NOT_BUILDING = {"open_gated_yard_or_market", "compound_wall_only", "parking", "vacant_plot", "demolished"}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pick_source():
    """survey handoff s6: prefer the newest batch folder with READY.json (written last); else the top-level CSV."""
    bdir = os.path.join(os.path.dirname(SRC), "batches")
    if os.path.isdir(bdir):
        ready = sorted(d for d in os.listdir(bdir) if os.path.exists(os.path.join(bdir, d, "READY.json"))
                       and os.path.exists(os.path.join(bdir, d, "buildings.csv")))
        if ready:  # each batch holds only its own rows: merge all completed batches, later ones win
            return [os.path.join(bdir, d, "buildings.csv") for d in ready], f"{len(ready)} batches up to {ready[-1]}"
    return [SRC], "top-level CSV"


def record_from_row(r, source=None):
    """Pure conversion; balcony/ground-use unknowns stay null with provenance."""
    st = (r.get("structure_type") or "building").strip()
    storeys = num(r.get("storeys"))
    rec = {"structure_type": st, "no_box": st in NOT_BUILDING,
           "storeys": int(storeys) if storeys else None,
           "shop_type": r.get("shop_type") or None, "shop_names": r.get("shop_names") or None,
           "keep_name": (r.get("keep_name") or "").lower() == "yes",
           "facade_colour": r.get("facade_colour") or None, "facade_material": r.get("facade_material") or None,
           "sv_capture": r.get("sv_capture") or None, "confidence": r.get("confidence") or None,
           "rooftop_structure": (r.get("rooftop_structure") or "").strip() or None}
    obs = observation_from_row(r, source)
    rec.update(balconies=obs["value"], balcony_observation=obs)
    ground_use = ground_use_from_row(r, source)
    rec.update(ground_floor_use=ground_use["value"], ground_use_observation=ground_use)
    h = num(r.get("est_height_m"))
    if h and rec["storeys"] and abs(h - rec["storeys"] * 3.0) > 0.25:
        rec["height_m"] = h
    return rec


def source_rows(paths):
    """Read once per file: row evidence and hash always describe the same bytes."""
    for name in paths:
        path = Path(name).resolve()
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        for ordinal, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 1):
            yield row, dict(source_file=str(path), source_file_sha256=digest,
                            csv_record_ordinal=ordinal)


def main():
    srcs, label = pick_source()
    print(f"survey source: {label}")
    srcs = [p for p in srcs if os.path.exists(p)]
    if not srcs:
        print("no survey output yet")
        return
    out = {}
    for r, source in source_rows(srcs):
        oid = (r.get("osm_id") or "").strip()
        if oid:
            out[oid] = record_from_row(r, source)
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    n_nb = sum(1 for v in out.values() if v["no_box"])
    print(f"survey overrides: {len(out)} buildings ({n_nb} not roofed buildings) -> {OUT}")


if __name__ == "__main__":
    main()
