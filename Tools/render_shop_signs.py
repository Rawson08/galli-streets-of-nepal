"""Generic Butwal-style shop signboards -> one 4096x4096 atlas for make_clutter.py (street clutter pass).

64 boards (1024x256 each, 4 columns x 16 rows) rendered with Microsoft Edge headless like render_signs.py, so the
Devanagari is shaped correctly. Names are generic, illustrative shop names typical of a Terai bazaar (no real
brands, logos or phone numbers). Writes Data/clutter/signs/<nn>.png, Data/clutter/sign_atlas.png and
Data/clutter/sign_atlas.json (cell order; make_clutter.py picks a cell per shop bay by building seed).
Run: python -I Tools/render_shop_signs.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import html
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_signs import EDGE  # noqa: E402

OUT = gp("Data/clutter")
CELL_W, CELL_H, COLS, ROWS = 1024, 256, 4, 16
# (background, text, accent band)
PAL = {"red": ("#c62828", "#ffffff", "#ffd54f"), "blue": ("#1565c0", "#ffffff", "#ffffff"), "yellow": ("#f9c825", "#b71c1c", "#1a1a1a"),
       "green": ("#2e7d32", "#ffffff", "#ffeb3b"), "white": ("#fafafa", "#c62828", "#1565c0"), "whiteb": ("#ffffff", "#0d47a1", "#c62828"),
       "orange": ("#ef6c00", "#ffffff", "#1a1a1a"), "magenta": ("#ad1457", "#ffffff", "#ffeb3b"), "maroon": ("#6d1b1b", "#ffe082", "#ffe082"),
       "teal": ("#00796b", "#ffffff", "#ffeb3b"), "black": ("#1b1b1b", "#ffd600", "#ffffff"), "bank": ("#0d3c8c", "#ffffff", "#f5c400")}
SUB_DEFAULT = "बुटवल, रुपन्देही"
# (Devanagari name, English name, palette, small line). Generic names only; 'momo' is never pluralised.
SIGNS = [
    ("श्री गणेश किराना पसल", "Shree Ganesh Kirana Pasal", "red", None),
    ("लक्ष्मी किराना स्टोर्स", "Laxmi Kirana Stores", "yellow", None),
    ("बुटवल मोबाइल सेन्टर", "Butwal Mobile Center", "blue", "Sales • Repair • Accessories"),
    ("मोबाइल रिपेयरिङ सेन्टर", "Mobile Repairing Center", "black", None),
    ("पूजा फेन्सी स्टोर्स", "Pooja Fancy Stores", "magenta", None),
    ("सिद्धार्थ हार्डवेयर", "Siddhartha Hardware", "green", None),
    ("तिनाउ हार्डवेयर एण्ड सेनिटरी", "Tinau Hardware & Sanitary", "whiteb", None),
    ("लुम्बिनी मेडिकल हल", "Lumbini Medical Hall", "green", "औषधि यहाँ पाइन्छ"),
    ("सञ्जीवनी फार्मेसी", "Sanjivani Pharmacy", "white", None),
    ("नयाँ मिठाई पसल", "Naya Mithai Pasal", "orange", None),
    ("श्री कृष्ण मिष्ठान्न भण्डार", "Shree Krishna Sweets", "maroon", None),
    ("सुन्दर कस्मेटिक्स", "Sundar Cosmetics", "magenta", None),
    ("मनकामना टेलर्स", "Manakamana Tailors", "teal", None),
    ("फेसन टेलरिङ", "Fashion Tailoring", "black", None),
    ("पाल्पा इलेक्ट्रोनिक्स", "Palpa Electronics", "blue", "TV • Fridge • Fan • Cooler"),
    ("हिमालय इलेक्ट्रिकल्स", "Himalaya Electricals", "yellow", None),
    ("हिमालयन मोमो सेन्टर", "Himalayan Momo Center", "red", "Veg • Buff • Chicken Momo"),
    ("दिदीबहिनी मोमो तथा खाजा घर", "Didi Bahini Momo & Khaja Ghar", "orange", None),
    ("होटल शान्ति एण्ड लज", "Hotel Shanti & Lodge", "maroon", "Rooms Available"),
    ("न्यू बुटवल गेस्ट हाउस", "New Butwal Guest House", "whiteb", None),
    ("मिलन बचत तथा ऋण सहकारी संस्था लि.", "Milan Saving & Credit Co-operative Ltd.", "bank", None),
    ("नमुना बचत तथा ऋण सहकारी", "Namuna Saving & Credit Co-op", "bank", None),
    ("रिचार्ज कार्ड यहाँ पाइन्छ", "Recharge Card Available Here", "magenta", "4G Data Pack • Top-up"),
    ("मोबाइल डाटा प्याक", "Data Pack & Top-up Here", "teal", "Recharge • SIM • Accessories"),
    ("रेमिट्यान्स सेवा", "Remittance Service", "bank", "Money Transfer • Bill Payment"),
    ("ज्ञान बुक्स एण्ड स्टेसनरी", "Gyan Books & Stationery", "green", None),
    ("चिया नास्ता पसल", "Chiya Nasta Pasal", "yellow", None),
    ("उपहार गिफ्ट सेन्टर", "Upahar Gift Center", "magenta", None),
    ("न्यू शू प्यालेस", "New Shoe Palace", "black", None),
    ("रेडिमेड कपडा पसल", "Readymade Cloth Store", "red", None),
    ("श्री साडी सेन्टर", "Shree Saree Center", "maroon", None),
    ("महालक्ष्मी ज्वेलर्स", "Mahalaxmi Jewellers", "maroon", "सुन चाँदीका गरगहना"),
    ("दृष्टि अप्टिकल्स", "Drishti Opticals", "whiteb", "Eye Test • Frames • Lens"),
    ("मुस्कान डेन्टल क्लिनिक", "Muskan Dental Clinic", "white", None),
    ("सिटी पोलिक्लिनिक", "City Polyclinic", "whiteb", "OPD • Lab • X-Ray"),
    ("किसान एग्रोभेट", "Kisan Agrovet", "green", "बीउ • मल • विषादी"),
    ("राज अटो पार्टस", "Raj Auto Parts", "black", "Bike Parts & Servicing"),
    ("न्यू टायर हाउस", "New Tyre House", "yellow", None),
    ("श्रेष्ठ फर्निचर उद्योग", "Shrestha Furniture Udhyog", "orange", None),
    ("भाँडाकुँडा भण्डार", "Utensils Bhandar", "teal", None),
    ("स्मृति फोटो स्टुडियो", "Smriti Photo Studio", "blue", None),
    ("नेट जोन साइबर", "Net Zone Cyber & Photocopy", "black", None),
    ("न्यू स्टाइल सैलुन", "New Style Salon", "red", None),
    ("सुनिता ब्युटी पार्लर", "Sunita Beauty Parlour", "magenta", None),
    ("साथी खाजा घर", "Sathi Khaja Ghar", "yellow", "Momo • Chowmein • Thukpa"),
    ("थकाली भान्छा घर", "Thakali Bhanchha Ghar", "maroon", None),
    ("बुटवल सेकुवा कर्नर", "Butwal Sekuwa Corner", "black", None),
    ("ताजा डेरी एण्ड बेकरी", "Taja Dairy & Bakery", "whiteb", None),
    ("ताजा फलफूल पसल", "Taja Fresh Fruit Shop", "green", None),
    ("ताजा मासु पसल", "Fresh Meat Shop", "red", None),
    ("रङ महल पेन्ट्स", "Rang Mahal Paints", "orange", None),
    ("गौतम सिमेन्ट छड सप्लायर्स", "Gautam Cement & Rod Suppliers", "whiteb", None),
    ("रोशनी ग्यास डिपो", "Roshani Gas Depot", "red", None),
    ("लुम्बिनी टुर्स एण्ड ट्राभल्स", "Lumbini Tours & Travels", "blue", "Bus • Air Ticketing"),
    ("ज्ञानोदय ट्युसन सेन्टर", "Gyanodaya Tuition Center", "green", None),
    ("स्मार्ट कम्प्युटर इन्स्टिच्युट", "Smart Computer Institute", "bank", None),
    ("प्लाष्टिक सामग्री पसल", "Plastic Items Store", "teal", None),
    ("मोबाइल एक्सेसरिज", "Mobile Accessories", "black", "Charger • Cover • Earphone"),
    ("सहारा मिनी मार्ट", "Sahara Mini Mart", "red", None),
    ("आफ्नो डिपार्टमेन्टल स्टोर", "Aafno Departmental Store", "blue", None),
    ("होटल गौतम एण्ड रेस्टुरेन्ट", "Hotel Gautam & Restaurant", "maroon", None),
    ("समय वाच सेन्टर", "Samaya Watch Center", "white", None),
    ("सिप सिलाई कटाई केन्द्र", "Sip Silai Katai Kendra", "teal", None),
    ("पान पसल", "Paan Pasal", "green", "Paan • Cold Drinks • Chiya"),
]
assert len(SIGNS) == COLS * ROWS and not any("momos" in (a + b + (c or "")).lower() for a, b, _, c in SIGNS)


def page(i, np_name, en_name, pal, sub):
    bg, fg, acc = PAL[pal]
    layout = i % 3  # 0: Devanagari big over English; 1: English big over Devanagari; 2: accent band at left
    big, small = (np_name, en_name) if layout != 1 else (en_name, np_name)
    big_px = 92 if len(big) <= 18 else 78 if len(big) <= 26 else 60
    small_px = 46 if len(small) <= 30 else 38
    band = f"<div class=b style='background:{acc}'></div>" if layout == 2 else ""
    return f"""<!doctype html><meta charset="utf-8"><style>
html,body{{margin:0;width:{CELL_W}px;height:{CELL_H}px;overflow:hidden;background:{bg}}}
.w{{box-sizing:border-box;width:{CELL_W}px;height:{CELL_H}px;border:8px solid {acc};display:flex;
font-family:'Nirmala UI','Segoe UI',sans-serif;color:{fg};overflow:hidden}}
.b{{width:34px;flex:none}}
.t{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden;padding:0 14px}}
.g,.s,.x{{display:inline-block;max-width:none}}
.g{{font-weight:800;font-size:{big_px}px;line-height:1.08}}
.s{{font-weight:700;font-size:{small_px}px;line-height:1.1}}
.x{{font-weight:600;font-size:26px;line-height:1.2;opacity:.92;color:{acc if pal not in ('white', 'whiteb', 'yellow') else fg}}}
</style><div class=w>{band}<div class=t><div class=g>{html.escape(big)}</div><div class=s>{html.escape(small)}</div>
<div class=x>{html.escape(sub or SUB_DEFAULT)}</div></div>{band}</div>
<script>for(const e of document.querySelectorAll('.g,.s,.x')){{let f=parseFloat(getComputedStyle(e).fontSize);
while(e.scrollWidth>e.parentNode.clientWidth-28&&f>14){{f-=2;e.style.fontSize=f+'px'}}}}</script>"""


def main():
    sd = os.path.join(OUT, "signs")
    os.makedirs(sd, exist_ok=True)
    atlas = Image.new("RGB", (CELL_W * COLS, CELL_H * ROWS), (40, 40, 40))
    cells = []
    for i, (np_name, en_name, pal, sub) in enumerate(SIGNS):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
            fh.write(page(i, np_name, en_name, pal, sub))
            src = fh.name
        out = os.path.join(sd, f"{i:02d}.png")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={out}",
                        f"--window-size={CELL_W},{CELL_H}", "file:///" + src.replace("\\", "/")], check=True, capture_output=True, timeout=60)
        os.replace(src, os.path.join(tempfile.gettempdir(), "galli_shop_sign_last.html"))  # keep last page for debugging (no delete)
        im = Image.open(out).convert("RGB")
        if im.size != (CELL_W, CELL_H):
            im = im.resize((CELL_W, CELL_H))
        atlas.paste(im, ((i % COLS) * CELL_W, (i // COLS) * CELL_H))
        cells.append({"cell": i, "np": np_name, "en": en_name, "palette": pal})
    atlas.save(os.path.join(OUT, "sign_atlas.png"))
    json.dump({"cols": COLS, "rows": ROWS, "cell_px": [CELL_W, CELL_H], "cells": cells},
              open(os.path.join(OUT, "sign_atlas.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"shop signs rendered: {len(cells)} -> {OUT}\\sign_atlas.png")


if __name__ == "__main__":
    main()
