r"""One-off migration (kept for transparency): rewrite hard-coded D:\Testt paths in Python
sources to galli_paths.gp(...). Safe to re-run (idempotent).

Run from the repo root:  python scripts/_portabilize.py
"""
import ast
import glob
import io
import os
import re
import tokenize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEP = r"(?:\\\\|\\|/)+"
PATHRE = re.compile(r"[A-Za-z]:" + SEP + r"Testt((?:" + SEP + r"[^\s\"'`,;)\]}]*)?)")
SEPRE = re.compile(SEP)


def map_rel(rest):
    """rest = path after D:/Testt (posix) -> (kind, value)."""
    r = rest.strip("/")
    low = r.lower()
    if low.startswith(("tools/butwal/.venv/scripts/python", "tools/atlas/.venv/scripts/python")):
        return "const", "PYTHON"
    if low.startswith("tools/blender-") and low.endswith("blender.exe"):
        return "const", "BLENDER"
    for old, new in (("galli_ue", ""), ("butwal_data", "map_data"), ("_bmad-output/v6/dot_inbox", "Art/dot"), ("tools", "pipeline"),
                     ("todelete", ".trash"),
                     ("sketchfab_token.txt", "secrets/sketchfab_token.txt"),
                     ("llm_config.json", "secrets/llm_config.json")):
        if r == old or r.startswith(old + "/"):
            return "path", (new + r[len(old):]).strip("/")
    return "path", ("@ws/" + r) if r else "@ws"


def text_sub(s):
    def f(m):
        rest = SEPRE.sub("/", m.group(1) or "")
        kind, v = map_rel(rest)
        if kind == "const":
            return {"PYTHON": "python", "BLENDER": "blender"}[v]
        return ("<workspace>/" + v[4:]) if v.startswith("@ws/") else (v or ".")
    return PATHRE.sub(f, s)


HEADER = (
    "try:  # portable repo paths (see galli_paths.py)\n"
    "    import os as _gos, sys as _gsys\n"
    "    _gsys.path.insert(0, _gos.environ.get(\"GALLI_ROOT\") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), \"{rel}\")))\n"
    "except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT\n"
    "    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get(\"GALLI_ROOT\", _gos.getcwd()))\n"
    "from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401\n"
)


def process(path):
    src = open(path, encoding="utf-8-sig").read()
    if not PATHRE.search(src):
        return 0
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    lines = src.splitlines(keepends=True)
    offs = [0]
    for ln in lines:
        offs.append(offs[-1] + len(ln))
    edits, need_import = [], False
    sig = [t for t in toks if t.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT,
                                             tokenize.INDENT, tokenize.DEDENT)]
    nxt = {id(sig[k]): (sig[k + 1] if k + 1 < len(sig) else None) for k in range(len(sig))}
    prv = {id(sig[k]): (sig[k - 1] if k else None) for k in range(len(sig))}
    for t in toks:
        if not PATHRE.search(t.string):
            continue
        a = offs[t.start[0] - 1] + t.start[1]
        b = offs[t.end[0] - 1] + t.end[1]
        new = None
        if t.type == tokenize.STRING:
            try:
                v = ast.literal_eval(t.string)
            except Exception:
                v = None
            is_doc = isinstance(v, str) and t.string.lstrip("rRbBuU").startswith(('"""', "'''"))
            m = PATHRE.fullmatch(v) if isinstance(v, str) and not is_doc else None
            if m:
                kind, val = map_rel(SEPRE.sub("/", m.group(1) or ""))
                if kind == "const":
                    new = val
                else:
                    new = f'gp("{val}")' + (' + "/"' if v.endswith(("/", "\\")) else "")
                need_import = True
                # implicit string concatenation ("D:\..." "rest") needs an explicit +
                n_, p_ = nxt.get(id(t)), prv.get(id(t))
                if n_ is not None and n_.type == tokenize.STRING:
                    new += " +"
                if p_ is not None and p_.type == tokenize.STRING:
                    new = "+ " + new
        if new is None:
            new = text_sub(t.string)
        if new != t.string:
            edits.append((a, b, new))
    for a, b, new in sorted(edits, reverse=True):
        src = src[:a] + new + src[b:]
    if need_import and "from galli_paths import" not in src:
        body = ast.parse(src).body
        i = 0
        if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                and isinstance(body[0].value.value, str):
            i = 1
        while i < len(body) and isinstance(body[i], ast.ImportFrom) and body[i].module == "__future__":
            i += 1
        lines = src.splitlines(keepends=True)
        ins = body[i - 1].end_lineno if i else 0
        if ins == 0:
            while ins < len(lines) and lines[ins].startswith(("#!", "# -*-")):
                ins += 1
        rel = os.path.relpath(ROOT, os.path.dirname(os.path.abspath(path))).replace(os.sep, "/")
        lines.insert(ins, HEADER.format(rel=rel))
        src = "".join(lines)
    compile(src, path, "exec")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(src)
    return len(edits)


if __name__ == "__main__":
    files = [f for pat in ("Tools/*.py", "pipeline/**/*.py", "scripts/*.py")
             for f in glob.glob(os.path.join(ROOT, pat), recursive=True)
             if not f.endswith("_portabilize.py")]
    total = 0
    for f in sorted(files):
        n = process(f)
        if n:
            print(n, os.path.relpath(f, ROOT))
            total += n
    print("total edits", total)
