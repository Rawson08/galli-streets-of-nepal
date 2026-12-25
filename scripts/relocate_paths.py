r"""Point the absolute file paths stored inside generated Data/ index files at THIS checkout.

Why: the generators (Tools/make_*.py) write absolute paths into their index JSON files
(Data/gmesh_index.json, Data/parts/index.json, Data/assets_norm/index.json, ...), and the UE build
script reads them back. Files made on another machine (the data pack, or the original
D:\Testt\galli_ue workstation) therefore hold someone else's folders. This script rewrites every
such path prefix to the current repo root. It is idempotent and is run automatically by
`scripts/setup_content.py datapack` and `... build`.

    python scripts/relocate_paths.py            # rewrite in place (old files are moved to .trash/)
    python scripts/relocate_paths.py --check    # only report how many paths would change
"""
import glob
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from galli_paths import ROOT, WORKSPACE, TRASH  # noqa: E402

MARKER = os.path.join(ROOT, "Data", ".galli_root.json")   # remembers the root the files were last relocated to
SCAN = ["Data/**/*.json", "map_data/**/*.json"]
SPEC = re.compile(r"^Data/facades/[^/]+\.json$")            # 45k per-building specs hold no paths (index.json does)
PACK_WORKSPACE = "C:/galli_workspace"
PACK_ROOT = "C:/galli-streets-of-nepal"                    # neutral root that make_data_pack.py writes into the packs


def _norm(p):
    return p.replace("\\", "/").rstrip("/")


def prefix_map():
    """(old prefix, new prefix) pairs, longest first. Prefixes compared with forward slashes, case-insensitive."""
    m = [(ROOT, ROOT), (WORKSPACE, WORKSPACE),              # already right: keep (the repo may sit inside D:/Testt)
         (PACK_ROOT, ROOT), (PACK_WORKSPACE, WORKSPACE),
         ("D:/Testt/galli_ue", ROOT),
         ("D:/Testt/butwal_data", os.path.join(ROOT, "map_data")),
         ("D:/Testt/_bmad-output/v6/dot_inbox", os.path.join(ROOT, "Art", "dot")),
         ("D:/Testt/todelete", TRASH),
         ("D:/Testt", WORKSPACE)]
    if os.path.exists(MARKER):
        try:
            old = json.load(open(MARKER, encoding="utf-8")).get("root")
            if old and _norm(old).lower() != _norm(ROOT).lower():
                m.insert(0, (_norm(old), ROOT))
        except (OSError, ValueError):
            pass
    return sorted(((_norm(a), b) for a, b in m), key=lambda x: -len(x[0]))


ABS = re.compile(r"^[A-Za-z]:[\\/]")


def fix(value, pmap):
    if not (isinstance(value, str) and ABS.match(value)):
        return value
    v = _norm(value)
    for old, new in pmap:
        if v.lower() == old.lower() or v.lower().startswith(old.lower() + "/"):
            rest = v[len(old):].lstrip("/")
            out = os.path.join(new, *rest.split("/")) if rest else new
            return out + os.sep if value.endswith(("/", "\\")) else out
    return value


def walk(o, pmap, n):
    if isinstance(o, dict):
        return {k: walk(v, pmap, n) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v, pmap, n) for v in o]
    new = fix(o, pmap)
    if new != o:
        n[0] += 1
    return new


def main():
    check = "--check" in sys.argv
    pmap = prefix_map()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    total = files = 0
    for pat in SCAN:
        for f in glob.glob(os.path.join(ROOT, pat), recursive=True):
            rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
            if SPEC.match(rel) and not rel.endswith("/index.json"):
                continue
            try:
                with open(f, encoding="utf-8") as fh:
                    raw = fh.read()
                if not re.search(r"[A-Za-z]:(\\\\|/)", raw):
                    continue
                data = json.loads(raw)
            except (OSError, ValueError):
                continue
            n = [0]
            new = walk(data, pmap, n)
            if n[0]:
                files += 1
                total += n[0]
                if not check:
                    bak = os.path.join(TRASH, f"relocate_{stamp}", rel)
                    os.makedirs(os.path.dirname(bak), exist_ok=True)
                    shutil.copy2(f, bak)
                    indent = 1 if raw.startswith("{\n ") or raw.startswith("[\n ") else (2 if "\n  " in raw[:200] else None)
                    with open(f, "w", encoding="utf-8") as fh:
                        json.dump(new, fh, indent=indent, ensure_ascii=False)
    if not check:
        os.makedirs(os.path.dirname(MARKER), exist_ok=True)
        with open(MARKER, "w", encoding="utf-8") as fh:
            json.dump({"root": ROOT, "relocated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh, indent=1)
    print(f"{'would rewrite' if check else 'rewrote'} {total} paths in {files} files -> {ROOT}")


if __name__ == "__main__":
    main()
