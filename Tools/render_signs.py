"""Render shop signboards to PNG in Data/facades/signs/.

1. Surveyed shop names (real names from the survey's survey; spec sign_source "survey" / legacy specs without sign_source):
   Microsoft Edge headless, which shapes Devanagari correctly (Pillow here has no raqm). One PNG per osm_id, 1024x128
   (8:1 board).
2. kit Facade_Gapfill_v002 fictional sample-shop boards (नमुना किराना / नमुना कपडा पसल / नमुना भोजनालय; original
   whole-phrase artwork, no real shop/logo): the kit's own artwork recoloured into variants dot_<phrase>_v<k>.png
   (k = 0 is the kit's original palette). The survey's antialiased TextMask alpha carries the glyphs and the inset border
   line is separated by projecting each pixel between the survey background and accent colours, so no font or re-shaping
   is involved. Output 1024x256 (power of two for mips; the board face in Tools/blender_facades.py keeps the
   artwork's 2048:336 aspect, so nothing is stretched on screen). Used by every spec whose dot_signs reference them.
Run: python -I Tools/render_signs.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import hashlib
import html
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image

SPECS = gp("Data/facades")
OUT = os.path.join(SPECS, "signs")
EDGE = [p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p)][0]
BOARDS = [("#c62828", "#ffffff"), ("#1565c0", "#ffffff"), ("#f9a825", "#1a1a1a"), ("#2e7d32", "#ffffff"), ("#ffffff", "#b71c1c")]
DOT = gp("Art/dot/World_Assets_v002/Facade_Gapfill_v002/signs")
DOT_PHRASES = {"grocer": "sample_grocer", "clothing": "sample_clothing", "eatery": "sample_eatery"}
# (background, text, border line) per variant k >= 1; Butwal board colours (red / blue / yellow / green / white / maroon /
# black / orange / teal). Each phrase takes a different 5-palette slice so the three phrases do not share colourways.
DOT_PALETTES = [("#c62828", "#ffffff", "#ffd54f"), ("#1565c0", "#ffffff", "#ffffff"), ("#f9c825", "#b71c1c", "#1a1a1a"),
                ("#2e7d32", "#ffffff", "#ffeb3b"), ("#fafafa", "#c62828", "#1565c0"), ("#6d1b1b", "#ffe082", "#ffe082"),
                ("#1b1b1b", "#ffd600", "#ffffff"), ("#ef6c00", "#ffffff", "#1a1a1a"), ("#00796b", "#ffffff", "#ffeb3b"),
                ("#ad1457", "#ffffff", "#ffeb3b"), ("#fff3e0", "#0d47a1", "#c62828"), ("#37474f", "#ffffff", "#ffb300")]
DOT_VARIANTS = 6  # building_rules.json shop_signs_dot.variants_per_phrase


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def render_dot_variants():
    defs = {d["id"]: d for d in json.load(open(os.path.join(DOT, "sign_definitions.json"), encoding="utf-8"))}
    n = 0
    for pi, (short, sid) in enumerate(DOT_PHRASES.items()):
        d = defs[sid]
        art = np.asarray(Image.open(os.path.join(DOT, f"{sid}__Artwork.png")).convert("RGB")).astype(np.float32)
        ta = np.asarray(Image.open(os.path.join(DOT, f"{sid}__TextMask.png")).convert("RGBA"))[..., 3].astype(np.float32) / 255.0
        bg, acc = hexrgb(d["background"]), hexrgb(d["accent"])
        dv = acc - bg
        tb = np.clip(((art - bg) @ dv) / float(dv @ dv), 0.0, 1.0) * (ta < 0.02)  # border-line coverage (outside glyphs)
        for k in range(DOT_VARIANTS):
            out = os.path.join(OUT, f"dot_{short}_v{k}.png")
            if k == 0:
                img = art
            else:
                b, f, a = (hexrgb(c) for c in DOT_PALETTES[(pi * 4 + k - 1) % len(DOT_PALETTES)])
                img = b * (1 - tb[..., None]) + a * tb[..., None]
                img = img * (1 - ta[..., None]) + f * ta[..., None]
            Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8)).resize((1024, 256), Image.LANCZOS).save(out)
            n += 1
    return n


def main():
    os.makedirs(OUT, exist_ok=True)
    index = json.load(open(os.path.join(SPECS, "index.json")))
    n = 0
    for it in index:
        s = json.load(open(it["spec"], encoding="utf-8"))
        if not s.get("sign") or s.get("sign_source") == "dot_sample_art":
            continue
        bg, fg = BOARDS[int(hashlib.md5(s["osm_id"].encode()).hexdigest()[:4], 16) % len(BOARDS)]
        page = f"""<!doctype html><meta charset="utf-8"><style>
html,body{{margin:0;width:1024px;height:128px;overflow:hidden;background:{bg}}}
div{{box-sizing:border-box;width:1024px;height:128px;display:flex;align-items:center;justify-content:center;
font-family:'Nirmala UI','Segoe UI',sans-serif;font-weight:700;font-size:72px;color:{fg};
border:6px solid {fg};white-space:nowrap;padding:0 24px}}</style><div>{html.escape(s['sign'])}</div>"""
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
            fh.write(page)
            src = fh.name
        out = os.path.join(OUT, f"{s['osm_id']}.png")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={out}",
                        "--window-size=1024,128", "file:///" + src.replace("\\", "/")], check=True, capture_output=True, timeout=60)
        os.replace(src, os.path.join(tempfile.gettempdir(), "galli_sign_last.html"))  # keep last page for debugging (no delete)
        n += 1
    print(f"signs rendered: {n} surveyed -> {OUT}")
    print(f"survey sample-shop board variants: {render_dot_variants()} -> {OUT}")


if __name__ == "__main__":
    main()
