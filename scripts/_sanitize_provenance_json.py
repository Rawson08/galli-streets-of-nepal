r"""One-off migration (kept for transparency): rewrite absolute D:\Testt paths inside TRACKED
provenance/state JSON files to readable repo-relative form (e.g. "map_data/roads.geojson",
"<workspace>/dot_work/survey/out"). These strings are documentation, not paths the code opens.
Generated index files are NOT touched here (see scripts/relocate_paths.py)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _portabilize import text_sub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["map_data/sources.meta.json", "pipeline/atlas/zones.json", "pipeline/sketchfab/download_state.json",
         "pipeline/sketchfab/quarantined.json", "pipeline/sketchfab/quarantined_mi8.json", "Data/building_rules.json",
         "Data/survey_derived/footpath_observations.json", "Data/survey_derived/markings_observations.json",
         "Data/survey_derived/sign_observations.json"]


def walk(o):
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v) for v in o]
    return text_sub(o) if isinstance(o, str) else o


for rel in FILES:
    p = os.path.join(ROOT, rel)
    raw = open(p, encoding="utf-8").read()
    indent = 1 if raw.startswith(("{\n ", "[\n ")) and not raw.startswith(("{\n  ", "[\n  ")) else 2
    new = walk(json.loads(raw))
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(new, fh, indent=indent, ensure_ascii=False)
    print("sanitized", rel)
